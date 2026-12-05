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
    private record HouseState(float music, float ambience, double ui, boolean musicOn, boolean ambienceOn,
                              boolean reduced, boolean flashes) {}
    private HouseState beforeQuickChange;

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
        addWithHelp(new DiaryButton(this.panelX + this.panelW - 32, this.titleY - 2, 22, 14,
            Component.literal("…"), DiaryButton.Icon.NONE, DiaryButton.Variant.SECONDARY,
            DiaryButton.SoundProfile.OPTION_OPEN, this::showQuickSettings),
            help("Perfiles rápidos, pruebas de sonido y resumen", "Quick profiles, sound tests and summary"));
    }

    private HouseState captureHouse() {
        return new HouseState(MenuMusic.getUserVolume(), MenuAmbience.getUserVolume(), ClientConfig.UI_VOLUME.get(),
            ClientConfig.MENU_MUSIC_ENABLED.get(), ClientConfig.AMBIENCE_ENABLED.get(),
            ClientConfig.REDUCED_MOTION.get(), ClientConfig.REDUCE_FLASHES.get());
    }
    private void applyHouseState(HouseState state) {
        // Restore gains before enabling either channel; never touch the music library.
        if (Float.compare(MenuMusic.getUserVolume(), state.music()) != 0) MenuMusic.setUserVolume(state.music());
        if (Float.compare(MenuAmbience.getUserVolume(), state.ambience()) != 0) MenuAmbience.setUserVolume(state.ambience());
        if (Double.compare(ClientConfig.UI_VOLUME.get(), state.ui()) != 0 || uiVolumeDirty) {
            ClientConfig.UI_VOLUME.set(state.ui());
            ClientConfig.UI_VOLUME.save();
        }
        uiVolumeDirty = false;
        if (ClientConfig.MENU_MUSIC_ENABLED.get() != state.musicOn()) setBool(ClientConfig.MENU_MUSIC_ENABLED, state.musicOn());
        if (ClientConfig.AMBIENCE_ENABLED.get() != state.ambienceOn()) setBool(ClientConfig.AMBIENCE_ENABLED, state.ambienceOn());
        if (ClientConfig.REDUCED_MOTION.get() != state.reduced()) setBool(ClientConfig.REDUCED_MOTION, state.reduced());
        if (ClientConfig.REDUCE_FLASHES.get() != state.flashes()) setBool(ClientConfig.REDUCE_FLASHES, state.flashes());
    }
    private void applyQuickProfile(int profile) {
        if (profile < 0 || profile > 5) return;
        beforeQuickChange = captureHouse();
        HouseState old = beforeQuickChange;
        HouseState next = switch (profile) {
            case 0 -> new HouseState(0.18f, 0.25f, 0.35, old.musicOn(), old.ambienceOn(), old.reduced(), old.flashes());
            case 1 -> new HouseState(old.music(), old.ambience(), old.ui(), old.musicOn(), old.ambienceOn(), true, true);
            case 2 -> new HouseState(old.music(), old.ambience(), old.ui(), false, true, old.reduced(), old.flashes());
            case 3 -> new HouseState(old.music(), old.ambience(), old.ui(), true, false, old.reduced(), old.flashes());
            case 4 -> new HouseState(old.music(), old.ambience(), old.ui(), false, false, old.reduced(), old.flashes());
            default -> new HouseState(old.music(), old.ambience(), 0, old.musicOn(), old.ambienceOn(), old.reduced(), old.flashes());
        };
        applyHouseState(next);
    }
    private void undoQuickProfile() {
        if (beforeQuickChange == null) return;
        HouseState state = beforeQuickChange;
        applyHouseState(state);
        beforeQuickChange = null;
    }
    private String houseSummary() {
        HouseState state = captureHouse();
        String on = en() ? "On" : "Sí", off = en() ? "Off" : "No";
        return help("Música: ", "Music: ") + (state.musicOn() ? on : off) + " · " + pct(state.music())
            + "\n" + help("Ambiente: ", "Ambience: ") + (state.ambienceOn() ? on : off) + " · " + pct(state.ambience())
            + "\n" + help("Interfaz: ", "Interface: ") + pct(state.ui())
            + "\n" + help("Menos movimiento: ", "Less motion: ") + (state.reduced() ? on : off)
            + "\n" + help("Sin destellos: ", "No flashes: ") + (state.flashes() ? on : off)
            + "\n\n" + help("Ajustes locales de menús. Los perfiles no cambian la biblioteca, el servidor, la portada ni la pausa propias.",
                "Local menu settings. Profiles do not change the library, server or custom title/pause screens.");
    }
    private void showHouseInformation(String esTitle, String enTitle, String es, String english) {
        this.minecraft.setScreen(DiaryConfirmScreen.information(label(esTitle, enTitle), label(es, english), this));
    }
    private void previewHouseSound(int sample) {
        if (ClientConfig.UI_VOLUME.get() <= 0) return;
        try {
            switch (sample) {
                case 0 -> com.eternalcraft.gripeverde.client.audio.UiSounds.testSound();
                case 1 -> com.eternalcraft.gripeverde.client.audio.UiSounds.notification();
                case 2 -> com.eternalcraft.gripeverde.client.audio.UiSounds.tab();
                case 3 -> com.eternalcraft.gripeverde.client.audio.UiSounds.error();
                default -> { }
            }
        } catch (RuntimeException unavailable) { /* Keep settings usable without an audio device. */ }
    }
    private void showQuickSettings() {
        persistVolumePreviews();
        List<DiaryMusicToolsScreen.Action> actions = new ArrayList<>();
        String[] es = {"Perfil tranquilo", "Lectura cómoda", "Solo ambiente", "Solo música", "Silenciar música y ambiente", "Silenciar interfaz"};
        String[] english = {"Quiet profile", "Comfortable reading", "Ambience only", "Music only", "Mute music and ambience", "Mute interface"};
        String[] detailsEs = {"Volúmenes: música 18%, ambiente 25%, interfaz 35%. Conserva interruptores y efectos.",
            "Activa menos movimiento y sin destellos. Conserva todo el audio.",
            "Apaga música y activa ambiente. Conserva los volúmenes.", "Activa música y apaga ambiente. Conserva los volúmenes.",
            "Apaga ambos canales de menú, no la interfaz ni el audio del juego.", "Interfaz al 0%; conserva música y ambiente. Puedes deshacer aquí."};
        String[] detailsEn = {"Volumes: music 18%, ambience 25%, interface 35%. Keeps switches and effects.",
            "Enables less motion and no flashes. Keeps all audio settings.",
            "Turns music off and ambience on. Keeps volumes.", "Turns music on and ambience off. Keeps volumes.",
            "Turns both menu channels off, not interface or game audio.", "Interface at 0%; keeps music and ambience. Undo is available here."};
        for (int i = 0; i < es.length; i++) {
            final int profile = i;
            actions.add(new DiaryMusicToolsScreen.Action(() -> help(es[profile], english[profile]), () -> true,
                () -> applyQuickProfile(profile), () -> "", () -> help(detailsEs[profile], detailsEn[profile])));
        }
        actions.add(new DiaryMusicToolsScreen.Action(() -> help("Deshacer último perfil", "Undo last profile"),
            () -> beforeQuickChange != null, this::undoQuickProfile,
            () -> help("Todavía no aplicaste un perfil en esta visita", "No profile applied during this visit"),
            () -> help("Restaura audio y efectos anteriores al último perfil", "Restores audio and effects from before the last profile")));
        actions.add(new DiaryMusicToolsScreen.Action(() -> help("Resumen actual", "Current summary"), () -> true,
            () -> minecraft.setScreen(DiaryConfirmScreen.information(label("Estado de la casa", "House settings"),
                Component.literal(houseSummary()), this))));
        String[] soundEs = {"Probar interfaz", "Probar aviso", "Probar página", "Probar alerta"};
        String[] soundEn = {"Test interface", "Test notification", "Test page", "Test alert"};
        for (int i = 0; i < soundEs.length; i++) {
            final int sample = i;
            actions.add(new DiaryMusicToolsScreen.Action(() -> help(soundEs[sample], soundEn[sample]),
                () -> ClientConfig.UI_VOLUME.get() > 0, () -> previewHouseSound(sample),
                () -> help("Interfaz al 0%; sube su volumen o deshaz el perfil", "Interface at 0%; raise its volume or undo the profile"),
                () -> help("Muestra breve al volumen configurado; también respeta el sonido de Minecraft", "Short sample at configured volume; also respects Minecraft sound settings")));
        }
        actions.add(new DiaryMusicToolsScreen.Action(() -> help("Por qué no suena", "Why there is no sound"), () -> true,
            () -> showHouseInformation("Ayuda de audio", "Audio help",
                "Música y ambiente tienen interruptores y volúmenes propios. Interfaz controla botones y avisos. Revisa también el volumen maestro y las categorías de sonido de Minecraft. Las muestras no fuerzan el volumen ni descargan audio. Silenciar menús no silencia la partida.",
                "Music and ambience have separate switches and volumes. Interface controls buttons and notices. Also check Minecraft master volume and sound categories. Samples never force the volume or download audio. Muting menus does not mute gameplay.")));
        actions.add(new DiaryMusicToolsScreen.Action(() -> help("Movimiento y destellos", "Motion and flashes"), () -> true,
            () -> showHouseInformation("Comodidad visual", "Visual comfort",
                "Menos movimiento reduce animaciones de la interfaz y el ambiente. Sin destellos desactiva los relámpagos de la tormenta. Lectura cómoda activa ambos sin cambiar el audio. Son ajustes locales; no sustituyen las opciones de accesibilidad de Minecraft.",
                "Less motion reduces interface and ambience animation. No flashes disables storm lightning. Comfortable reading enables both without changing audio. These are local settings, not a replacement for Minecraft accessibility options.")));
        minecraft.setScreen(new DiaryMusicToolsScreen(this, label("La casa: ajustes rápidos", "House: quick settings"), actions));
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

        String title = DiaryChrome.fitCached(this.font, en() ? "The house" : "La casa", this.panelW - 84);
        int titleW = DiaryChrome.widthCached(this.font, title);
        g.drawString(this.font, title, this.width / 2 - 16 - titleW / 2, this.titleY,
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
