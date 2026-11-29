package com.eternalcraft.gripeverde.client.screens;

import com.eternalcraft.gripeverde.client.lore.Discoveries;
import com.eternalcraft.gripeverde.client.audio.MenuMusic;
import com.eternalcraft.gripeverde.client.audio.MenuAmbience;
import com.eternalcraft.gripeverde.client.render.DiaryChrome;
import com.eternalcraft.gripeverde.client.render.PaperTexture;
import com.eternalcraft.gripeverde.client.render.QuarantineSceneRenderer;
import com.eternalcraft.gripeverde.client.widgets.DiaryButton;
import com.eternalcraft.gripeverde.client.widgets.DiarySlider;
import com.eternalcraft.gripeverde.client.widgets.DiaryPointerSlider;
import com.eternalcraft.gripeverde.client.widgets.DiaryToggle;
import com.eternalcraft.gripeverde.config.ClientConfig;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;

import java.util.ArrayList;
import java.util.List;

/**
 * v0.296.0 - "La casa": una hoja con los interruptores de la casa (musica,
 * ambiente, movimiento, destellos y el reloj de la partida). Son los mismos
 * valores de {@code gripeverde-client.toml}, sin salir del cuaderno.
 *
 * v0.301.0: cada boton explica lo que hace cuando la mano se le acerca, los
 * nombres caben enteros y el cuadro de cifras ya no esta.
 */
@OnlyIn(Dist.CLIENT)
public class DiaryHouseScreen extends Screen {

    private static final int PANEL_MAX_W = 360;
    private static final int PANEL_MAX_H = 320;
    private static final int TOGGLE_H = 22;
    private static final int ROW_H = 26;
    private static final int COL_GAP = 10;

    private final Screen parent;
    private int panelX;
    private int panelY;
    private int panelW;
    private int panelH;
    /** v0.316.0: paso entre renglones cuando la ventana viene baja. */
    private int rowStep = ROW_H;
    private int titleY;
    private int gridTop;
    private int toggleW;
    private boolean compactHeader;
    private boolean showHelpStrip;

    private final List<AbstractWidget> widgetsWithHelp = new ArrayList<>();
    private final List<String> helps = new ArrayList<>();

    public DiaryHouseScreen(Screen parent) {
        super(Component.literal("La casa"));
        this.parent = parent;
    }

    private static boolean en() {
        return Discoveries.isEnglish();
    }

    private static Component label(String es, String english) {
        return Component.literal(en() ? english : es);
    }

    private static String help(String es, String english) {
        return en() ? english : es;
    }

    @Override
    protected void init() {
        this.widgetsWithHelp.clear();
        this.helps.clear();
        this.panelW = Math.min(PANEL_MAX_W, this.width - 40);
        this.panelH = Math.min(PANEL_MAX_H, this.height - 24);
        this.panelX = (this.width - this.panelW) / 2;
        this.panelY = (this.height - this.panelH) / 2;
        this.compactHeader = this.panelH < 200;
        this.showHelpStrip = this.panelH >= 200;
        this.titleY = this.panelY + (this.compactHeader ? 8 : 14);
        this.gridTop = this.titleY + (this.compactHeader ? 30 : 46);
        // Reserve footer, optional help strip and corner control before sizing
        // the three toggle rows. Reducing the step alone made 22px hitboxes overlap.
        int backTop = this.panelY + this.panelH - 32;
        int cornerLimit = (this.showHelpStrip ? this.panelY + this.panelH - 46 : backTop)
            - 6 - TOGGLE_H;
        this.rowStep = Math.max(14, Math.min(ROW_H,
            (cornerLimit - 4 - this.gridTop) / 3));
        this.toggleW = (this.panelW - 32 - COL_GAP) / 2;

        int col1 = this.panelX + 16;
        int col2 = col1 + this.toggleW + COL_GAP;

        addToggle(col1, row(0), ClientConfig.MENU_MUSIC_ENABLED,
            "Musica", "Music",
            help("Enciende o apaga el gramofono de la portada.",
                "Turns the title screen gramophone on or off."));
        addToggle(col2, row(0), ClientConfig.AMBIENCE_ENABLED,
            "Ambiente", "Ambience",
            help("Los ruidos de la casa: maderas, lluvia y pasos lejanos.",
                "The house's noises: timber, rain and faraway steps."));
        addToggle(col1, row(1), ClientConfig.REDUCED_MOTION,
            "Mov. corto", "Short motion",
            help("Menos vaiven en el ambiente y en los avisos.",
                "Less sway in the ambience and in the notices."));
        addToggle(col2, row(1), ClientConfig.REDUCE_FLASHES,
            "Destellos", "Flashes",
            help("Apaga los relampagos de la tormenta. Para ojos sensibles.",
                "Turns off storm lightning. For sensitive eyes."));
        addToggle(col1, row(2), ClientConfig.HUD_WATCH_ENABLED,
            "Reloj", "Watch",
            help("El reloj de bolsillo en la esquina, mientras se juega.",
                "The pocket watch in the corner, while playing."));
        // v0.363.0: fuera el pestillo de coordenadas (las escribe el mapa). En
        // su sitio, el pestillo de la pausa propia, que estaba solo en el
        // archivo de configuracion.
        addToggle(col2, row(2), ClientConfig.REPLACE_PAUSE,
            "Pausa propia", "Own pause",
            help("Usa la hoja de pausa de la casa en vez de la del juego.",
                "Uses the house's pause sheet instead of the game's."));

        int cursor = row(3);
        boolean roomy = this.panelH >= 300;
        if (roomy) {
            DiarySlider music = createMusicSlider(col1, cursor, this.toggleW);
            addWithHelp(music, help("Volumen del gramofono de la portada.",
                "Volume of the title screen gramophone."));

            DiarySlider ambience = createAmbienceSlider(col2, cursor, this.toggleW);
            addWithHelp(ambience, help("Volumen de los ruidos de la casa.",
                "Volume of the house's noises."));

            cursor += 24;
            DiarySlider ui = new DiarySlider(
                col1, cursor, this.panelW - 32, 20, ClientConfig.UI_VOLUME.get(),
                v -> (en() ? "interface " : "interfaz ") + pct(v),
                v -> ClientConfig.UI_VOLUME.set(v),
                true, () -> ClientConfig.UI_VOLUME.save());
            addWithHelp(ui, help("Volumen de los sellos y las hojas al abrirse.",
                "Volume of the seals and sheets as they open."));
            cursor += 24;
        }

        // v0.316.0: y si aun asi no cabe, el pestillo se pega al pie.
        final int cornerY = Math.min(cursor, cornerLimit);
        DiaryButton corner = new DiaryButton(
            this.panelX + 16, cornerY, this.panelW - 32, TOGGLE_H,
            cornerLabel(),
            DiaryButton.Icon.GEAR, DiaryButton.Variant.SECONDARY, DiaryButton.SoundProfile.OPTION_OPEN,
            () -> {
                int next = (ClientConfig.HUD_WATCH_CORNER.get() + 1) % 3;
                ClientConfig.HUD_WATCH_CORNER.set(next);
                ClientConfig.HUD_WATCH_CORNER.save();
                this.rebuildWidgets();
            });
        addWithHelp(corner, help("Donde se cuelga el reloj de la partida. Aprieta para cambiarlo.",
            "Where the in-game watch hangs. Click to change it."));

        int backW = (this.panelW - 32 - 12) / 3;
        int backY = this.panelY + this.panelH - 32;
        int rowX = this.panelX + 16;
        addRenderableWidget(new DiaryButton(
            rowX, backY, backW, 22,
            label("Biblioteca", "Library"),
            DiaryButton.Icon.SCROLL, DiaryButton.Variant.SECONDARY, DiaryButton.SoundProfile.OPTION_OPEN,
            () -> this.minecraft.setScreen(new DiaryMusicLibraryScreen(this))));
        DiaryButton reset = new DiaryButton(
            rowX + backW + 6, backY, backW, 22,
            label("Restaurar", "Reset"),
            DiaryButton.Icon.SCROLL, DiaryButton.Variant.SECONDARY, DiaryButton.SoundProfile.BACK,
            this::resetHouse);
        addWithHelp(reset, help("Devuelve pestillos, volumenes y esquina a como vienen de fabrica.",
            "Returns latches, volumes and corner to their factory values."));

        addRenderableWidget(new DiaryButton(
            rowX + (backW + 6) * 2, backY, backW, 22,
            Component.translatable("gripeverde.options.button.done"),
            DiaryButton.Icon.DOOR, DiaryButton.Variant.PRIMARY, DiaryButton.SoundProfile.BACK,
            this::onClose
        ));
    }

    @Override
    public void tick() {
        super.tick();
        QuarantineSceneRenderer.tick(1f / 20f);
    }

    private static DiarySlider createMusicSlider(int x, int y, int width) {
        return new DiarySlider(x, y, width, 20, MenuMusic.getUserVolume(),
            v -> (en() ? "music " : "musica ") + pct(v),
            v -> MenuMusic.setUserVolumeLive((float) v),
            true, () -> MenuMusic.setUserVolume(MenuMusic.getUserVolume()));
    }

    private static DiarySlider createAmbienceSlider(int x, int y, int width) {
        return new DiarySlider(x, y, width, 20, MenuAmbience.getUserVolume(),
            v -> (en() ? "ambience " : "ambiente ") + pct(v),
            v -> MenuAmbience.setUserVolumeLive((float) v),
            true, () -> MenuAmbience.setUserVolume(MenuAmbience.getUserVolume()));
    }

    private void addWithHelp(AbstractWidget widget, String helpLine) {
        this.widgetsWithHelp.add(widget);
        this.helps.add(helpLine);
        addRenderableWidget(widget);
    }

    private static String pct(double value) {
        return Math.round(Math.max(0.0, Math.min(1.0, value)) * 100.0) + "%";
    }

    private int row(int index) {
        return this.gridTop + index * this.rowStep;
    }

    private Component cornerLabel() {
        int corner = ClientConfig.HUD_WATCH_CORNER.get();
        String where = switch (corner) {
            case 1 -> en() ? "top right" : "arriba derecha";
            case 2 -> en() ? "bottom" : "abajo";
            default -> en() ? "top left" : "arriba izquierda";
        };
        // v0.305.0: si hay mapa arriba, se dice, porque el reloj se aparta solo.
        String extra = "";
        try {
            if (net.minecraftforge.fml.ModList.get().isLoaded("journeymap")
                    || net.minecraftforge.fml.ModList.get().isLoaded("xaerominimap")
                    || net.minecraftforge.fml.ModList.get().isLoaded("xaeroworldmap")) {
                extra = en() ? "  (map up)" : "  (con mapa)";
            }
        } catch (Throwable ignored) {
        }
        return label("Esquina: " + where + extra, "Corner: " + where + extra);
    }

    private void addToggle(int x, int y, net.minecraftforge.common.ForgeConfigSpec.BooleanValue value,
                           String es, String english, String helpLine) {
        DiaryToggle toggle = new DiaryToggle(
            x, y, this.toggleW, Math.min(TOGGLE_H, this.rowStep - 2),
            value::get,
            v -> setBool(value, v),
            label(es, english),
            (v) -> v ? Component.literal(en() ? "on" : "si") : Component.literal(en() ? "off" : "no"),
            null);
        addWithHelp(toggle, helpLine);
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        QuarantineSceneRenderer.renderDiaryBackground(g, this.width, this.height);
        DiaryChrome.drawPanelShadow(g, this.panelX, this.panelY, this.panelW, this.panelH);
        PaperTexture.drawTornSheet(g, this.panelX, this.panelY, this.panelW, this.panelH,
            PaperTexture.PaperKind.OFFICIAL);

        String title = DiaryChrome.fitCached(this.font, en() ? "The house" : "La casa", this.panelW - 32);
        int titleW = DiaryChrome.widthCached(this.font, title);
        g.drawString(this.font, title, this.width / 2 - titleW / 2, this.titleY,
            DiaryChrome.INK_TITLE, false);
        String sub = DiaryChrome.fitCached(this.font, en() ? "- what the house keeps on -" : "- lo que la casa tiene puesto -", this.panelW - 32);
        int subW = DiaryChrome.widthCached(this.font, sub);
        g.drawString(this.font, sub, this.width / 2 - subW / 2, this.titleY + (this.compactHeader ? 12 : 14),
            DiaryChrome.INK_SUBTITLE, false);
        DiaryChrome.drawInkDividerBetween(g, this.panelX + 18, this.panelX + this.panelW - 18,
            this.gridTop - 6);

        super.render(g, mouseX, mouseY, partialTick);

        // v0.301.0: la linea que explica el boton que se esta mirando.
        String helpLine = null;
        for (int i = 0; i < this.widgetsWithHelp.size(); i++) {
            AbstractWidget w = this.widgetsWithHelp.get(i);
            if (w.visible && w.isMouseOver(mouseX, mouseY)) {
                helpLine = this.helps.get(i);
                break;
            }
        }
        // v0.316.0: la franja sobre los botones es una sola. Con el raton en
        // un pestillo la ocupa la explicacion; si no, el folio y el registro.
        // Antes el folio caia justo encima del boton Volver.
        if (!this.showHelpStrip) return;
        int stripY = this.panelY + this.panelH - 46;
        if (helpLine != null) {
            String fitted = DiaryChrome.fitText(this.font, helpLine, Math.max(60, this.panelW - 40));
            int hw = DiaryChrome.widthCached(this.font, fitted);
            g.drawString(this.font, fitted, this.width / 2 - hw / 2, stripY,
                DiaryChrome.INK_SUBTITLE, false);
        } else {
            String folio = en() ? "sheet XIX  ·  Esc back" : "hoja XIX  ·  Esc vuelve";
            String registry = "REG. XIX";
            int regW = DiaryChrome.widthCached(this.font, registry);
            folio = DiaryChrome.fitCached(this.font, folio, Math.max(0, this.panelW - 32 - regW));
            int folioW = DiaryChrome.widthCached(this.font, folio);
            g.drawString(this.font, folio, this.panelX + this.panelW - 12 - folioW, stripY,
                DiaryChrome.INK_SUBTITLE, false);
            g.drawString(this.font, registry, this.panelX + 12, stripY,
                DiaryChrome.INK_SUBTITLE, false);
        }
    }

    /** v0.297.0: vuelve a los valores de fabrica de la casa (los del archivo). */
    private void resetHouse() {
        setBool(ClientConfig.REDUCED_MOTION, false);
        setBool(ClientConfig.REDUCE_FLASHES, false);
        setBool(ClientConfig.HUD_WATCH_ENABLED, true);
        setBool(ClientConfig.REPLACE_PAUSE, true);
        setBool(ClientConfig.REPLACE_TITLE, true);
        ClientConfig.HUD_WATCH_CORNER.set(0);
        ClientConfig.HUD_WATCH_CORNER.save();
        MenuMusic.setUserVolume(0.4f);
        MenuAmbience.setUserVolume(1.0f);
        // Restore gains before restarting audio, not after a burst at the old gain.
        setBool(ClientConfig.MENU_MUSIC_ENABLED, true);
        setBool(ClientConfig.AMBIENCE_ENABLED, true);
        ClientConfig.UI_VOLUME.set(1.0);
        ClientConfig.UI_VOLUME.save();
        this.rebuildWidgets();
    }

    private static void setBool(net.minecraftforge.common.ForgeConfigSpec.BooleanValue value, boolean v) {
        if (value == ClientConfig.AMBIENCE_ENABLED) {
            MenuAmbience.setMuted(!v);
            if (v) MenuAmbience.start();
            return;
        }
        value.set(v);
        value.save();
        if (value == ClientConfig.MENU_MUSIC_ENABLED) {
            if (v) MenuMusic.start();
            else MenuMusic.stop();
        }
    }

    @Override
    public boolean mouseReleased(double mouseX, double mouseY, int button) {
        if (DiaryPointerSlider.releaseCaptured(this, mouseX, mouseY, button)) return true;
        return super.mouseReleased(mouseX, mouseY, button);
    }

    @Override
    public void onClose() {
        // v0.386.0: como el resto de las hojas, cerrar suena a puerta.
        try {
            com.eternalcraft.gripeverde.client.audio.UiSounds.back();
        } catch (Throwable ignored) {
        }
        if (this.minecraft != null) {
            this.minecraft.setScreen(this.parent);
        }
    }
}
