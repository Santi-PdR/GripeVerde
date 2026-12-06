package com.eternalcraft.gripeverde.client.screens;

import com.eternalcraft.gripeverde.client.render.DiaryChrome;
import com.eternalcraft.gripeverde.client.render.DiaryTheme;
import com.eternalcraft.gripeverde.client.render.PaperTexture;
import com.eternalcraft.gripeverde.client.render.QuarantineSceneRenderer;
import com.eternalcraft.gripeverde.client.widgets.DiaryButton;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Renderable;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

/**
 * DiaryCreditsScreen v2.0 - Official quarantine registry
 * Professional overhaul: looks like sealed official document with ledger, stamps, hierarchy.
 */
public class DiaryCreditsScreen extends Screen {

    private static final int PANEL_W = 360;
    private static final int PANEL_H = 320;

    private final Screen lastScreen;
    private int panelX, panelY, panelW, panelH;
    // Body only: header/footer never scroll or receive painted-over text.
    private record RegistryLine(String text, int color, boolean centered, int top) {}
    private final java.util.List<RegistryLine> registryLines = new java.util.ArrayList<>();
    private final java.util.List<Integer> paragraphOffsets = new java.util.ArrayList<>();
    private int registryHeight;
    private net.minecraft.client.gui.Font registryFont;
    private int registryWidth = -1, registryLineHeight, registryFiles = -1, registryKeepsakes = -1;
    private boolean registryEnglish;
    private double registryScroll;
    private boolean draggingRegistry;
    private double registryGrab;
    private int registryBookmark = -1;
    private double bookmarkFraction;
    private String registryNotice = "";

    private int bodyTop() { return this.panelY + 68; }
    private int bodyBottom() { return Math.max(bodyTop(), this.panelY + this.panelH - 60); }
    private int maxRegistryScroll() {
        ensureRegistry();
        return Math.max(0, registryHeight - (bodyBottom() - bodyTop()));
    }
    private void scrollRegistry(double delta) {
        if (!Double.isFinite(delta)) return;
        this.registryScroll = Math.max(0, Math.min(maxRegistryScroll(), this.registryScroll + delta));
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double delta) {
        if (mouseX >= panelX + 18 && mouseX < panelX + panelW - 18
                && mouseY >= bodyTop() && mouseY < bodyBottom() && maxRegistryScroll() > 0
                && Double.isFinite(delta) && delta != 0) {
            scrollRegistry(-delta * 22);
            return true;
        }
        return super.mouseScrolled(mouseX, mouseY, delta);
    }

    @Override
    public boolean keyPressed(int key, int scanCode, int modifiers) {
        // Page Up / Page Down / Home / End; Tab and activation remain native.
        if (maxRegistryScroll() > 0) {
            int page = Math.max(11, bodyBottom() - bodyTop() - 11);
            switch (key) {
                case 266 -> { scrollRegistry(-page); return true; }
                case 267 -> { scrollRegistry(page); return true; }
                case 268 -> { scrollRegistry(-maxRegistryScroll()); return true; }
                case 269 -> { scrollRegistry(maxRegistryScroll()); return true; }
                default -> { }
            }
        }
        return super.keyPressed(key, scanCode, modifiers);
    }

    public DiaryCreditsScreen(Screen parent) {
        super(Component.translatable("gripeverde.options.credits.title"));
        this.lastScreen = parent;
    }

    // v0.272.0: la hoja solo suena la primera vez que se abre, no al redimensionar.
    private boolean paperSoundDone = false;

    @Override
    protected void init() {
        // v0.272.0: la hoja se abre con ruido de papel, una vez por apertura.
        if (!this.paperSoundDone) {
            this.paperSoundDone = true;
            try {
                com.eternalcraft.gripeverde.client.audio.UiSounds.open();
            } catch (Throwable ignored) {
            }
        }
        this.draggingRegistry = false;
        PanelHelper.init(this);
        this.panelW = Math.min(PANEL_W, this.width - 36);
        this.panelH = Math.min(PANEL_H, this.height - 36);
        this.panelX = (this.width - this.panelW) / 2;
        this.panelY = (this.height - this.panelH) / 2;
        this.clearWidgets();
        scrollRegistry(0);

        // Ya no hay boton "Créditos" - esta pantalla ES los créditos
        // v0.296.0: la casa tiene su propia hoja con los interruptores.
        int backW = Math.min(122, Math.max(40, (this.panelW - 44) / 2));
        int houseW = backW;
        int backH = 22;
        // v0.364.0: las dos fichas se apoyaban en el canto roto del pie y la
        // pareja quedaba corrida a la izquierda. Ahora suben y se centran sobre
        // la hoja, con su filete encima.
        int backY = this.panelY + this.panelH - 46;
        int pairW = houseW + 8 + backW;
        int pairX = this.panelX + (this.panelW - pairW) / 2;
        boolean en = com.eternalcraft.gripeverde.client.lore.Discoveries.isEnglish();
        addRenderableWidget(new DiaryButton(
            pairX, backY, houseW, backH,
            Component.literal(en ? "The house" : "La casa"),
            DiaryButton.Icon.GEAR, DiaryButton.Variant.SECONDARY, DiaryButton.SoundProfile.OPTION_OPEN,
            () -> this.minecraft.setScreen(new DiaryHouseScreen(this))
        ));
        addRenderableWidget(new DiaryButton(
            pairX + houseW + 8, backY, backW, backH,
            Component.translatable("gripeverde.options.button.done"),
            DiaryButton.Icon.DOOR, DiaryButton.Variant.PRIMARY, DiaryButton.SoundProfile.BACK,
            this::onClose
        ));
        DiaryButton index = addRenderableWidget(new DiaryButton(panelX + panelW - 40, panelY + 10, 22, 16,
            Component.literal("…"), DiaryButton.Icon.NONE, DiaryButton.Variant.SECONDARY,
            DiaryButton.SoundProfile.OPTION_OPEN, this::showRegistryIndex));
        index.setTooltip(net.minecraft.client.gui.components.Tooltip.create(Component.literal(
            creditsText("Índice, marcador y copia del documento", "Index, bookmark and document copy"))));
    }

    @Override
    public void tick() {
        super.tick();
        QuarantineSceneRenderer.tick(1f / 20f);
    }

    // v0.202.0: textos de la cabecera (y del pie) medidos una vez.
    private net.minecraft.client.gui.Font textFont;
    private int textPanelW = -1;
    private boolean textEnglish = false;
    private String textTitleSrc = "";
    private String headerTitle = "";
    private int headerTitleW = 0;
    private String headerSubtitle = "";
    private int headerSubW = 0;
    private String headerFlavor = "";
    private int headerFlavorW = 0;

    private void refreshTextCache() {
        String titleSrc = this.title.getString();
        boolean en = isEnglish();
        if (this.textFont == this.font && this.textPanelW == this.panelW
                && this.textEnglish == en && this.textTitleSrc.equals(titleSrc)) {
            return;
        }
        this.textFont = this.font;
        this.textPanelW = this.panelW;
        this.textEnglish = en;
        this.textTitleSrc = titleSrc;
        int limit = Math.max(0, this.panelW - 32);
        this.headerTitle = DiaryChrome.fitText(this.font, titleSrc, Math.max(0, panelW - 96));
        this.headerTitleW = this.font.width(this.headerTitle);
        this.headerSubtitle = DiaryChrome.fitText(this.font,
            "- " + DiaryChrome.tr("gripeverde.options.credits.subtitle") + " -", limit);
        this.headerSubW = this.font.width(this.headerSubtitle);
        this.headerFlavor = DiaryChrome.fitText(this.font,
            DiaryChrome.tr("gripeverde.options.credits.flavor"), limit);
        this.headerFlavorW = this.font.width(this.headerFlavor);

    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        QuarantineSceneRenderer.renderDiaryBackground(g, this.width, this.height);

        DiaryChrome.drawPanelShadow(g, panelX, panelY, panelW, panelH);
        // v0.222.0: hoja rasgada, como el resto del cuaderno.
        PaperTexture.drawTornSheet(g, panelX, panelY, panelW, panelH, PaperTexture.PaperKind.OFFICIAL);
        drawOfficialFrame(g);

        int cx = this.width / 2;
        int titleY = panelY + 14;
        // v0.202.0: la cabecera se ajustaba y se medía en cada cuadro; ahora se
        // arma una vez por título, idioma y ancho de panel.
        refreshTextCache();
        g.drawString(this.font, this.headerTitle, cx - 18 - this.headerTitleW / 2, titleY, DiaryChrome.INK_TITLE, false);
        g.drawString(this.font, this.headerSubtitle, cx - this.headerSubW / 2, titleY + 14, DiaryChrome.INK_SUBTITLE, false);
        g.drawString(this.font, this.headerFlavor, cx - this.headerFlavorW / 2, titleY + 26, DiaryChrome.INK_FLAVOR, false);

        int divY1 = titleY + 44;
        DiaryChrome.drawInkDividerBetween(g, panelX + 18, panelX + panelW - 18, divY1);

        int maximum = maxRegistryScroll();
        String progress = (maximum == 0 ? 100 : (int) Math.round(100 * registryScroll / maximum)) + "%";
        int progressX = panelX + panelW - 24 - font.width(progress);
        g.fill(progressX - 2, panelY + 54, panelX + panelW - 22, panelY + 65, 0xFFE8D7B1);
        g.drawString(font, progress, progressX, panelY + 54, DiaryChrome.INK_SUBTITLE, false);

        if (!registryNotice.isEmpty()) {
            int left = panelX + 24;
            String notice = DiaryChrome.fitText(font, registryNotice, Math.max(0, progressX - left - 8));
            g.fill(left - 2, panelY + 54, progressX - 6, panelY + 65, 0xFFE8D7B1);
            g.drawString(font, notice, left, panelY + 54, DiaryChrome.INK_SUBTITLE, false);
        }

        if (bodyBottom() > bodyTop()) {
            g.flush();
            g.enableScissor(panelX + 18, bodyTop(), panelX + panelW - 18, bodyBottom());
            try {
                renderRegistryEntries(g, bodyTop() - (int) this.registryScroll);
            } finally {
                try {
                    g.flush();
                } finally {
                    g.disableScissor();
                }
            }
            if (maxRegistryScroll() > 0) {
                int trackX = registryTrackX();
                int thumbY = registryThumbTop();
                g.fill(trackX, bodyTop(), trackX + 3, bodyBottom(), 0x306B5533);
                g.fill(trackX, thumbY, trackX + 3, thumbY + registryThumbHeight(),
                    draggingRegistry ? 0xFF78452D : 0xB06B5533);
            }
        }

        // v0.364.0: el filete del pie baja de las fichas: ahora ellas ocupan
        // 46..24 px sobre la base y el filete queda por encima, sin cruzarlas.
        int divY2 = panelY + panelH - 54;
        DiaryChrome.drawInkDividerBetween(g, panelX + 18, panelX + panelW - 18, divY2);
        DiaryChrome.drawCornerOrnaments(g, panelX, panelY, panelW, panelH);
        DiaryChrome.drawRegistryTag(g, panelX, panelY, panelW, panelH, "REG. IX");

        for (Renderable r : this.renderables) {
            r.render(g, mouseX, mouseY, partialTick);
        }

        // v0.21.26: sello de cera removido.
        try {
            com.eternalcraft.gripeverde.client.lore.Marginalia.poll();
            com.eternalcraft.gripeverde.client.lore.Marginalia.drawHorizontal(g, this.width / 2, panelY - 12);
            com.eternalcraft.gripeverde.client.lore.Discoveries.drawToast(g, this.width);
        } catch (Throwable ignored) {}
    }

    private int registryTrackX() { return panelX + panelW - 21; }
    private int registryThumbHeight() {
        int track = Math.max(0, bodyBottom() - bodyTop());
        return Math.min(track, Math.max(8, track * track / Math.max(1, registryHeight)));
    }
    private int registryThumbTop() {
        int travel = bodyBottom() - bodyTop() - registryThumbHeight();
        return bodyTop() + (maxRegistryScroll() == 0 ? 0
            : (int) (travel * registryScroll / maxRegistryScroll()));
    }
    private void dragRegistryTo(double mouseY) {
        int travel = bodyBottom() - bodyTop() - registryThumbHeight();
        if (!Double.isFinite(mouseY) || travel <= 0) return;
        double fraction = Math.max(0, Math.min(1, (mouseY - registryGrab - bodyTop()) / travel));
        registryScroll = fraction * maxRegistryScroll();
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        if (button == 0) draggingRegistry = false;
        if (button == 0 && Double.isFinite(mouseX) && Double.isFinite(mouseY)
                && maxRegistryScroll() > 0 && bodyBottom() > bodyTop()
                && mouseX >= registryTrackX() - 2 && mouseX < registryTrackX() + 5
                && mouseY >= bodyTop() && mouseY < bodyBottom()) {
            int thumbTop = registryThumbTop();
            registryGrab = mouseY >= thumbTop && mouseY < thumbTop + registryThumbHeight()
                ? mouseY - thumbTop : registryThumbHeight() / 2.0;
            draggingRegistry = true;
            dragRegistryTo(mouseY);
            return true;
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    @Override
    public boolean mouseDragged(double mouseX, double mouseY, int button, double dx, double dy) {
        if (draggingRegistry && button == 0) {
            dragRegistryTo(mouseY);
            return true;
        }
        return super.mouseDragged(mouseX, mouseY, button, dx, dy);
    }

    @Override
    public boolean mouseReleased(double mouseX, double mouseY, int button) {
        if (draggingRegistry && button == 0) {
            draggingRegistry = false;
            return true;
        }
        return super.mouseReleased(mouseX, mouseY, button);
    }

    @Override
    public void removed() {
        draggingRegistry = false;
        super.removed();
    }

    private String creditsText(String es, String english) { return isEnglish() ? english : es; }
    private int currentRegistryParagraph() {
        ensureRegistry();
        int paragraph = 0;
        for (int i = 0; i < paragraphOffsets.size(); i++) if (paragraphOffsets.get(i) <= registryScroll) paragraph = i;
        return paragraph;
    }
    private void jumpRegistryParagraph(int paragraph) {
        ensureRegistry();
        if (paragraph < 0 || paragraph >= paragraphOffsets.size()) return;
        draggingRegistry = false;
        registryScroll = Math.min(maxRegistryScroll(), paragraphOffsets.get(paragraph));
    }
    private void stepRegistryParagraph(int direction) {
        ensureRegistry();
        draggingRegistry = false;
        if (direction > 0) {
            for (int top : paragraphOffsets) if (top > registryScroll + 0.5) {
                scrollRegistry(top - registryScroll); return;
            }
            scrollRegistry(maxRegistryScroll());
        } else if (direction < 0) {
            for (int i = paragraphOffsets.size() - 1; i >= 0; i--) if (paragraphOffsets.get(i) < registryScroll - 0.5) {
                jumpRegistryParagraph(i); return;
            }
            scrollRegistry(-maxRegistryScroll());
        }
    }
    private void saveRegistryBookmark() {
        registryBookmark = currentRegistryParagraph();
        int top = paragraphOffsets.get(registryBookmark);
        int end = registryBookmark + 1 < paragraphOffsets.size() ? paragraphOffsets.get(registryBookmark + 1) : registryHeight;
        bookmarkFraction = end <= top ? 0 : Math.max(0, Math.min(1, (registryScroll - top) / (end - top)));
        registryNotice = creditsText("Marcador guardado", "Bookmark saved");
    }
    private void restoreRegistryBookmark() {
        ensureRegistry();
        if (registryBookmark < 0 || registryBookmark >= paragraphOffsets.size()) return;
        int top = paragraphOffsets.get(registryBookmark);
        int end = registryBookmark + 1 < paragraphOffsets.size() ? paragraphOffsets.get(registryBookmark + 1) : registryHeight;
        draggingRegistry = false;
        registryScroll = Math.max(0, Math.min(maxRegistryScroll(), top + bookmarkFraction * (end - top)));
        registryNotice = creditsText("Marcador recuperado", "Bookmark restored");
    }
    private void clearRegistryBookmark() {
        registryBookmark = -1;
        bookmarkFraction = 0;
        registryNotice = creditsText("Marcador borrado", "Bookmark cleared");
    }
    private String registryPlainText() {
        ensureRegistry();
        java.util.StringJoiner document = new java.util.StringJoiner("\n\n");
        for (int i = 0; i < paragraphOffsets.size(); i++) {
            int start = paragraphOffsets.get(i), end = i + 1 < paragraphOffsets.size() ? paragraphOffsets.get(i + 1) : registryHeight;
            java.util.StringJoiner paragraph = new java.util.StringJoiner(" ");
            for (RegistryLine line : registryLines) if (line.top() >= start && line.top() < end) paragraph.add(line.text());
            document.add(paragraph.toString());
        }
        return document.toString();
    }
    private void copyRegistry() {
        if (minecraft == null) return;
        try {
            minecraft.keyboardHandler.setClipboard(registryPlainText());
            registryNotice = creditsText("Créditos copiados", "Credits copied");
        } catch (RuntimeException unavailable) {
            registryNotice = creditsText("Portapapeles no disponible", "Clipboard unavailable");
        }
    }
    private void showRegistryIndex() {
        ensureRegistry();
        java.util.List<DiaryMusicToolsScreen.Action> actions = new java.util.ArrayList<>();
        String[] es = {"Equipo y autoría", "Fuentes del cuaderno", "Referencias históricas", "Literatura y vestuario", "Progreso del archivo"};
        String[] english = {"Team and authors", "Notebook sources", "Historical references", "Literature and dress", "Archive progress"};
        int[] paragraphs = {0, 5, 6, 7, 11};
        for (int i = 0; i < paragraphs.length; i++) {
            final int section = i;
            actions.add(new DiaryMusicToolsScreen.Action(() -> creditsText(es[section], english[section]), () -> true,
                () -> { jumpRegistryParagraph(paragraphs[section]); minecraft.setScreen(this); }, () -> "",
                () -> creditsText("Ir a esta sección sin perder el marcador", "Jump to this section without losing the bookmark")));
        }
        actions.add(new DiaryMusicToolsScreen.Action(() -> creditsText("Inicio del documento", "Document start"), () -> registryScroll > 0,
            () -> { jumpRegistryParagraph(0); minecraft.setScreen(this); }, () -> creditsText("Ya estás al inicio", "Already at the start")));
        actions.add(new DiaryMusicToolsScreen.Action(() -> creditsText("Final del documento", "Document end"), () -> registryScroll < maxRegistryScroll(),
            () -> { scrollRegistry(maxRegistryScroll()); minecraft.setScreen(this); }, () -> creditsText("Ya estás al final", "Already at the end")));
        actions.add(new DiaryMusicToolsScreen.Action(() -> creditsText("Párrafo anterior", "Previous paragraph"), () -> registryScroll > 0,
            () -> { stepRegistryParagraph(-1); minecraft.setScreen(this); }, () -> creditsText("No hay párrafo anterior", "No previous paragraph")));
        actions.add(new DiaryMusicToolsScreen.Action(() -> creditsText("Párrafo siguiente", "Next paragraph"), () -> registryScroll < maxRegistryScroll(),
            () -> { stepRegistryParagraph(1); minecraft.setScreen(this); }, () -> creditsText("No hay más texto para avanzar", "No more text ahead")));
        actions.add(new DiaryMusicToolsScreen.Action(() -> creditsText("Guardar marcador aquí", "Bookmark this position"), () -> true,
            () -> { saveRegistryBookmark(); minecraft.setScreen(this); }, () -> "",
            () -> creditsText("Marcador de esta visita; se adapta al ancho y al idioma", "Bookmark for this visit; adapts to width and language")));
        actions.add(new DiaryMusicToolsScreen.Action(() -> creditsText("Volver al marcador", "Return to bookmark"), () -> registryBookmark >= 0,
            () -> { restoreRegistryBookmark(); minecraft.setScreen(this); }, () -> creditsText("Guarda un marcador primero", "Save a bookmark first")));
        actions.add(new DiaryMusicToolsScreen.Action(() -> creditsText("Borrar marcador", "Clear bookmark"), () -> registryBookmark >= 0,
            this::clearRegistryBookmark, () -> creditsText("No hay marcador guardado", "No saved bookmark")));
        actions.add(new DiaryMusicToolsScreen.Action(() -> creditsText("Copiar créditos completos", "Copy complete credits"), () -> true,
            () -> { copyRegistry(); minecraft.setScreen(this); }, () -> "",
            () -> creditsText("Copia solo el texto de este documento; no abre enlaces", "Copies this document's text only; opens no links")));
        minecraft.setScreen(new DiaryMusicToolsScreen(this, Component.literal(creditsText("Índice de Créditos", "Credits index")), actions));
    }

    /** Wrap complete paragraphs, including words wider than the page, without splitting code points. */
    private java.util.List<String> wrapRegistryText(String text) {
        int limit = Math.max(1, panelW - 52);
        java.util.List<String> result = new java.util.ArrayList<>();
        StringBuilder line = new StringBuilder();
        for (String word : text.split("\\s+")) {
            if (word.isEmpty()) continue;
            String trial = line.length() == 0 ? word : line + " " + word;
            if (font.width(trial) <= limit) { line.setLength(0); line.append(trial); continue; }
            if (line.length() > 0) { result.add(line.toString()); line.setLength(0); }
            for (int i = 0; i < word.length();) {
                int next = i + Character.charCount(word.codePointAt(i));
                String glyph = word.substring(i, next);
                if (line.length() > 0 && font.width(line + glyph) > limit) {
                    result.add(line.toString()); line.setLength(0);
                }
                line.append(glyph); i = next;
            }
        }
        if (line.length() > 0) result.add(line.toString());
        return result;
    }

    private void addRegistryParagraph(String text, int color, boolean centered, int gap) {
        paragraphOffsets.add(registryHeight);
        for (String line : wrapRegistryText(text)) {
            registryLines.add(new RegistryLine(line, color, centered, registryHeight));
            registryHeight += font.lineHeight + 2;
        }
        registryHeight += gap;
    }

    private void ensureRegistry() {
        int files = 0, keepsakes = 0;
        try {
            files = com.eternalcraft.gripeverde.client.lore.ChroniclerMemory.discoveredCount();
            keepsakes = com.eternalcraft.gripeverde.client.lore.ChroniclerMemory.collectibleCount();
        } catch (RuntimeException unavailable) { /* Credits remain readable without lore counters. */ }
        boolean en = isEnglish();
        if (registryFont == font && registryWidth == panelW && registryLineHeight == font.lineHeight
                && registryEnglish == en && registryFiles == files && registryKeepsakes == keepsakes) return;
        int anchor = 0;
        for (int i = 0; i < paragraphOffsets.size(); i++) {
            if (paragraphOffsets.get(i) <= registryScroll) anchor = i;
        }
        int oldTop = paragraphOffsets.isEmpty() ? 0 : paragraphOffsets.get(anchor);
        int oldEnd = anchor + 1 < paragraphOffsets.size() ? paragraphOffsets.get(anchor + 1) : registryHeight;
        double fraction = oldEnd > oldTop ? Math.max(0, Math.min(1, (registryScroll - oldTop) / (oldEnd - oldTop))) : 0;
        registryFont = font; registryWidth = panelW; registryLineHeight = font.lineHeight;
        registryEnglish = en; registryFiles = files; registryKeepsakes = keepsakes;
        registryLines.clear(); paragraphOffsets.clear(); registryHeight = 0;
        addRegistryParagraph(en ? "Studio: EternalCraft" : "Estudio: EternalCraft", DiaryTheme.INK_FADED, false, 4);
        addRegistryParagraph(en ? "Chronicler: S. Pereira" : "Cronista: S. Pereira", DiaryTheme.INK_FADED, false, 0);
        addRegistryParagraph("Director: A. Vergil", DiaryTheme.INK_FADED, false, 4);
        addRegistryParagraph(en ? "City blueprints: Streets, lamps and docks" : "Planos de la ciudad: Calles, faroles y muelles", DiaryTheme.INK_FADED, false, 0);
        addRegistryParagraph(en ? "Paper & ink: Parchment, bindings and wax" : "Papel y tinta: Pergamino, encuadernaciones y cera", DiaryTheme.INK_FADED, false, 8);
        addRegistryParagraph(en ? "Sources of the notebook" : "Fuentes del cuaderno", DiaryChrome.INK_TITLE, false, 4);
        addRegistryParagraph(en ? "History: Ragusa, 1377 - the forty days. Philadelphia, 1793 - the yellow fever. Hamburg, 1892 - the cholera. Porto, 1899 - the plague."
            : "Historia: Ragusa, 1377 - los cuarenta dias. Filadelfia, 1793 - la fiebre amarilla. Hamburgo, 1892 - el colera. Oporto, 1899 - la peste.", DiaryTheme.INK_FADED, false, 5);
        addRegistryParagraph(en ? "Literature & dress: Arabic ghul, One Thousand and One Nights; the cuirass of 1800's heavy cavalry."
            : "Literatura y vestuario: El ghul arabe, Las mil y una noches; la coraza de la caballeria pesada de 1800.", DiaryTheme.INK_FADED, false, 5);
        addRegistryParagraph(en ? "the outbreak was entered at 11:52" : "el brote se anoto a las 11:52", DiaryTheme.withAlpha(DiaryTheme.REDCOAT_DARK, 150), false, 6);
        addRegistryParagraph("v" + com.eternalcraft.gripeverde.GripeVerdeMod.VERSION, DiaryTheme.withAlpha(DiaryTheme.SEPIA_MID, 160), true, 0);
        addRegistryParagraph("Minecraft 1.20.1 · Forge 47.4", DiaryTheme.withAlpha(DiaryTheme.SEPIA_MID, 160), true, 0);
        addRegistryParagraph(en ? "files read: " + files + " · drawer keepsakes: " + keepsakes
            : "fichas leidas: " + files + " · objetos del cajon: " + keepsakes, DiaryTheme.withAlpha(DiaryTheme.SEPIA_MID, 160), true, 0);
        addRegistryParagraph(en ? "Sealed under quarantine act 1897" : "Sellado bajo acta de cuarentena 1897", DiaryTheme.withAlpha(DiaryTheme.SEPIA_MID, 170), true, 0);
        anchor = Math.min(anchor, paragraphOffsets.size() - 1);
        int newTop = paragraphOffsets.get(anchor);
        int newEnd = anchor + 1 < paragraphOffsets.size() ? paragraphOffsets.get(anchor + 1) : registryHeight;
        registryScroll = Math.max(0, Math.min(newTop + fraction * (newEnd - newTop),
            Math.max(0, registryHeight - (bodyBottom() - bodyTop()))));
    }

    private void renderRegistryEntries(GuiGraphics g, int startY) {
        ensureRegistry();
        for (RegistryLine line : registryLines) {
            int x = line.centered() ? panelX + (panelW - font.width(line.text())) / 2 : panelX + 24;
            g.drawString(font, line.text(), x, startY + line.top(), line.color(), false);
        }
    }

    private void drawOfficialFrame(GuiGraphics g) {
        int border = DiaryTheme.withAlpha(DiaryTheme.BRONZE_DARK, 110);
        g.fill(panelX, panelY, panelX + panelW, panelY + 1, border);
        g.fill(panelX, panelY + panelH - 1, panelX + panelW, panelY + panelH, border);
        g.fill(panelX, panelY, panelX + 1, panelY + panelH, border);
        g.fill(panelX + panelW - 1, panelY, panelX + panelW, panelY + panelH, border);
        // Inner rivets
        int rivet = DiaryTheme.withAlpha(DiaryTheme.GOLD_TARNISHED, 90);
        g.fill(panelX + 8, panelY + 8, panelX + 10, panelY + 10, rivet);
        g.fill(panelX + panelW - 10, panelY + 8, panelX + panelW - 8, panelY + 10, rivet);
        g.fill(panelX + 8, panelY + panelH - 10, panelX + 10, panelY + panelH - 8, rivet);
        g.fill(panelX + panelW - 10, panelY + panelH - 10, panelX + panelW - 8, panelY + panelH - 8, rivet);
    }

    private boolean isEnglish() {
        return com.eternalcraft.gripeverde.client.lore.Discoveries.isEnglish();
    }

    @Override public void renderBackground(GuiGraphics g) {}

    @Override public void onClose() {
        // v0.264.0: salir de una hoja suena a puerta, como el resto de la casa.
        try {
            com.eternalcraft.gripeverde.client.audio.UiSounds.back();
        } catch (Throwable ignored) {
        }
        this.minecraft.setScreen(this.lastScreen);
    }

    // Helper to avoid duplicate init logic
    private static final class PanelHelper {
        static void init(Screen s) {}
    }
}
