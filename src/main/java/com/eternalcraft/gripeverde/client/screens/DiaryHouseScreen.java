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
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;

import java.util.ArrayList;
import java.util.List;

/**
 * v0.296.0 - "La casa": una hoja con los interruptores de la casa (musica,
 * ambiente, movimiento, destellos y pantallas propias). Son los mismos
 * valores de {@code gripeverde-client.toml}, sin salir del cuaderno.
 *
 * v0.301.0: cada boton explica lo que hace cuando la mano se le acerca, los
 * nombres caben enteros y el cuadro de cifras ya no esta.
 */
@OnlyIn(Dist.CLIENT)
public class DiaryHouseScreen extends Screen {

    private static final int PANEL_MAX_W = 360;
    private static final int PANEL_MAX_H = 260;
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
    private boolean uiVolumeDirty;
    private boolean narrowLayout;
    private int housePage;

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
        this.panelW = Math.max(1, Math.min(PANEL_MAX_W, this.width - 16));
        this.panelH = Math.max(1, Math.min(PANEL_MAX_H, this.height - 8));
        this.panelX = (this.width - this.panelW) / 2;
        this.panelY = (this.height - this.panelH) / 2;
        this.narrowLayout = this.panelW < 300;
        this.compactHeader = this.panelH < 200 || this.narrowLayout;
        this.showHelpStrip = this.panelH >= 230 && !this.narrowLayout;
        this.titleY = this.panelY + (this.compactHeader ? 4 : 14);
        this.gridTop = this.titleY + (this.narrowLayout ? 36 : this.compactHeader ? 22 : 46);
        int backTop = this.panelY + this.panelH - 28;
        int contentBottom = this.showHelpStrip ? this.panelY + this.panelH - 52 : backTop - 4;
        this.rowStep = Math.max(16, Math.min(ROW_H, (contentBottom - this.gridTop) / 5));
        int inset = this.narrowLayout ? 10 : 16;
        this.toggleW = this.narrowLayout ? this.panelW - inset * 2
            : (this.panelW - inset * 2 - COL_GAP) / 2;
        int col1 = this.panelX + inset;
        int col2 = this.narrowLayout ? col1 : col1 + this.toggleW + COL_GAP;

        if (this.narrowLayout) {
            int tabW = (this.panelW - 24) / 2;
            addPageButton(col1, this.titleY + 12, tabW, 0, "Audio", "Audio");
            addPageButton(col1 + tabW + 4, this.titleY + 12, tabW, 1, "Pantalla", "Display");
        }

        if (!this.narrowLayout || this.housePage == 0) {
            addToggle(col1, row(0), ClientConfig.MENU_MUSIC_ENABLED,
                "Musica", "Music",
                help("Enciende o apaga el gramofono de la portada.",
                    "Turns the title screen gramophone on or off."));
            addToggle(col2, row(this.narrowLayout ? 1 : 0), ClientConfig.AMBIENCE_ENABLED,
                "Ambiente", "Ambience",
                help("Los ruidos de la casa: maderas, lluvia y pasos lejanos.",
                    "The house's noises: timber, rain and faraway steps."));
        }
        if (!this.narrowLayout || this.housePage == 1) {
            addToggle(col1, row(this.narrowLayout ? 0 : 1), ClientConfig.REDUCED_MOTION,
                "Menos movimiento", "Less motion",
                help("Menos vaiven en el ambiente y en los avisos.",
                    "Less sway in the ambience and in the notices."));
            addToggle(col2, row(1), ClientConfig.REDUCE_FLASHES,
                "Sin destellos", "No flashes",
                help("Apaga los relampagos de la tormenta. Para ojos sensibles.",
                    "Turns off storm lightning. For sensitive eyes."));
            addToggle(col1, row(2), ClientConfig.REPLACE_TITLE,
                "Portada propia", "Own title",
                help("Usa la portada del diario. No cambia la pantalla actual ni afecta al servidor.",
                    "Uses the diary title screen. Does not change the current screen or the server."));
            addToggle(col2, row(this.narrowLayout ? 3 : 2), ClientConfig.REPLACE_PAUSE,
                "Pausa propia", "Own pause",
                help("Usa la hoja de pausa de la casa en vez de la del juego.",
                    "Uses the house's pause sheet instead of the game's."));

        }
        if (!this.narrowLayout || this.housePage == 0) {
            int sliderH = Math.max(16, Math.min(20, this.rowStep - 2));
            DiarySlider music = createMusicSlider(col1, row(this.narrowLayout ? 2 : 3), this.toggleW, sliderH);
            addWithHelp(music, help("Volumen de la musica, solo en menus; no suena durante la partida.",
                "Music volume, menus only; never plays during gameplay."));
            DiarySlider ambience = createAmbienceSlider(col2, row(3), this.toggleW, sliderH);
            addWithHelp(ambience, help("Volumen ambiental, solo en menus.", "Ambience volume, menus only."));
            DiarySlider ui = new DiarySlider(
                col1, row(4), this.panelW - inset * 2, sliderH, ClientConfig.UI_VOLUME.get(),
                v -> (en() ? "interface " : "interfaz ") + pct(v),
                v -> { ClientConfig.UI_VOLUME.set(v); this.uiVolumeDirty = true; },
                true, this::persistVolumePreviews);
            addWithHelp(ui, help("Volumen de botones y avisos. Flechas ajustan; Inicio/Fin llevan al minimo/maximo.",
                "Buttons and notices volume. Arrows adjust; Home/End set minimum/maximum."));

        }
        int backW = (this.panelW - inset * 2 - 12) / 3;
        int backY = backTop;
        int rowX = col1;
        DiaryButton.Icon footerIcon = this.narrowLayout ? DiaryButton.Icon.NONE : DiaryButton.Icon.SCROLL;
        addWithHelp(new DiaryButton(
            rowX, backY, backW, 20,
            this.narrowLayout ? label("Musica", "Music") : label("Biblioteca", "Library"),
            footerIcon, DiaryButton.Variant.SECONDARY, DiaryButton.SoundProfile.OPTION_OPEN,
            () -> this.minecraft.setScreen(new DiaryMusicLibraryScreen(this))),
            help("Canciones locales y del mod: importar, mezclar y organizar.",
                "Local and bundled tracks: import, mix and organize."));
        DiaryButton reset = new DiaryButton(
            rowX + backW + 6, backY, backW, 20,
            this.narrowLayout ? label("Reset", "Reset") : label("Restaurar audio", "Reset audio"),
            footerIcon, DiaryButton.Variant.SECONDARY, DiaryButton.SoundProfile.BACK,
            this::resetHouse);
        addWithHelp(reset, help("Restaura solo audio. Conserva accesibilidad, pantallas y biblioteca; sin borrar canciones.",
            "Resets audio only. Keeps accessibility, screen preferences and library; no tracks deleted."));

        addWithHelp(new DiaryButton(
            rowX + (backW + 6) * 2, backY, backW, 20,
            Component.translatable("gripeverde.options.button.done"),
            this.narrowLayout ? DiaryButton.Icon.NONE : DiaryButton.Icon.DOOR, DiaryButton.Variant.PRIMARY, DiaryButton.SoundProfile.BACK,
            this::onClose
        ), help("Guardar los volumenes pendientes y volver. Esc tambien vuelve.",
                "Save pending volumes and return. Esc also returns."));
    }

    private void addPageButton(int x, int y, int w, int page, String es, String english) {
        DiaryButton tab = new DiaryButton(x, y, w, 16, label(es, english),
            DiaryButton.Icon.NONE, DiaryButton.Variant.SECONDARY, DiaryButton.SoundProfile.OPTION_OPEN,
            () -> {
                persistVolumePreviews();
                this.housePage = page;
                this.rebuildWidgets();
            });
        tab.active = this.housePage != page;
        addWithHelp(tab, help("Ajustes de " + es.toLowerCase(java.util.Locale.ROOT), english + " settings"));
    }

    @Override
    public void tick() {
        super.tick();
        QuarantineSceneRenderer.tick(1f / 20f);
    }

    private static DiarySlider createMusicSlider(int x, int y, int width, int height) {
        return new DiarySlider(x, y, width, height, MenuMusic.getUserVolume(),
            v -> (en() ? "music " : "musica ") + pct(v),
            v -> MenuMusic.setUserVolumeLive((float) v),
            true, () -> MenuMusic.setUserVolume(MenuMusic.getUserVolume()));
    }

    private static DiarySlider createAmbienceSlider(int x, int y, int width, int height) {
        return new DiarySlider(x, y, width, height, MenuAmbience.getUserVolume(),
            v -> (en() ? "ambience " : "ambiente ") + pct(v),
            v -> MenuAmbience.setUserVolumeLive((float) v),
            true, () -> MenuAmbience.setUserVolume(MenuAmbience.getUserVolume()));
    }

    private void addWithHelp(AbstractWidget widget, String helpLine) {
        widget.setTooltip(Tooltip.create(Component.literal(helpLine)));
        this.widgetsWithHelp.add(widget);
        this.helps.add(helpLine);
        addRenderableWidget(widget);
    }

    private static String pct(double value) {
        if (!Double.isFinite(value)) value = 0;
        return Math.round(Math.max(0.0, Math.min(1.0, value)) * 100.0) + "%";
    }

    private int row(int index) {
        return this.gridTop + index * this.rowStep;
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
        if (!this.narrowLayout && !this.compactHeader) {
            String sub = DiaryChrome.fitCached(this.font, en() ? "- what the house keeps on -" : "- lo que la casa tiene puesto -", this.panelW - 32);
            int subW = DiaryChrome.widthCached(this.font, sub);
            g.drawString(this.font, sub, this.width / 2 - subW / 2, this.titleY + (this.compactHeader ? 12 : 14),
                DiaryChrome.INK_SUBTITLE, false);
        }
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
        if (helpLine == null) {
            for (int i = 0; i < this.widgetsWithHelp.size(); i++) {
                AbstractWidget w = this.widgetsWithHelp.get(i);
                if (w.visible && w.isFocused()) {
                    helpLine = this.helps.get(i);
                    break;
                }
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

    /** Save only changed previews; also called on resize/external screen replacement. */
    private void persistVolumePreviews() {
        float music = MenuMusic.getUserVolume();
        if (Math.abs(ClientConfig.MUSIC_VOLUME.get() - music) > 0.000001)
            MenuMusic.setUserVolume(music);
        float ambience = MenuAmbience.getUserVolume();
        if (Math.abs(ClientConfig.AMBIENCE_VOLUME.get() - ambience) > 0.000001)
            MenuAmbience.setUserVolume(ambience);
        if (this.uiVolumeDirty) {
            ClientConfig.UI_VOLUME.save();
            this.uiVolumeDirty = false;
        }
    }

    @Override
    public void resize(Minecraft minecraft, int width, int height) {
        this.persistVolumePreviews();
        super.resize(minecraft, width, height);
    }

    @Override
    public void removed() {
        this.persistVolumePreviews();
        super.removed();
    }

    /** v0.297.0: vuelve a los valores de fabrica de la casa (los del archivo). */
    private void resetHouse() {
        MenuMusic.setUserVolume(0.4f);
        MenuAmbience.setUserVolume(1.0f);
        // Restore gains before restarting audio, not after a burst at the old gain.
        setBool(ClientConfig.MENU_MUSIC_ENABLED, true);
        setBool(ClientConfig.AMBIENCE_ENABLED, true);
        ClientConfig.UI_VOLUME.set(1.0);
        ClientConfig.UI_VOLUME.save();
        this.uiVolumeDirty = false;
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
