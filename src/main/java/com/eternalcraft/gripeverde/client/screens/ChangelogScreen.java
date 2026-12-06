package com.eternalcraft.gripeverde.client.screens;

import com.eternalcraft.gripeverde.client.render.DiaryChrome;
import com.eternalcraft.gripeverde.client.render.NotebookSearch;
import com.eternalcraft.gripeverde.client.render.DiaryTheme;
import com.eternalcraft.gripeverde.client.render.DiaryTypography;
import com.eternalcraft.gripeverde.client.widgets.SlimButton;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;
import org.lwjgl.glfw.GLFW;

import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

public class ChangelogScreen extends Screen {

    private static final int PANEL_MX   = 56;
    private static final int PANEL_TOP  = 34;
    private static final int PANEL_BOT  = 54;
    private static final int PAD_X      = 18;
    private static final int PAD_Y      = 30;
    private static final int CLOSE_W    = 130;
    private static final int CLOSE_H    = 28;
    private static final int SCROLL_SPD = 28;

    // v0.182.0: la cronica respira. Cada renglon gana un pixel, los titulos dos y
    // el hueco entre parrafos tres; el filete de version pasa de 12 a 16 para que
    // las entradas no se toquen.
    private static final int LINE_H    = 12;
    private static final int H1_LINE_H = 18;
    private static final int H2_LINE_H = 14;
    private static final int BOLD_LINE_H = 14;
    private static final int GAP_H     = 13;
    private static final int SEP_H     = 16;

    private enum LT { H1, H2, BULLET, TEXT, GAP, SEPARATOR, BOLD, STRIKE }

    /**
     * v0.199.0: las lineas en que se parte un renglon solo dependen de su texto
     * y del ancho disponible. Se guardan y se reusan en todos los cuadros, y
     * tambien al medir el alto del renglon, que hacia el mismo corte.
     */
    private static final class WrapCache {
        private Font font;
        private String source;
        private int width = -1;
        private List<FormattedCharSequence> lines;

        List<FormattedCharSequence> of(Font font, String text, int available) {
            if (this.font == font && this.lines != null && this.width == available && this.source == text) {
                return this.lines;
            }
            List<FormattedCharSequence> wrapped = font.split(Component.literal(text), available);
            this.font = font;
            this.source = text;
            this.width = available;
            this.lines = wrapped;
            return wrapped;
        }
    }

    private static final class Row {
        final LT type;
        final String text;
        /** El renglon entero: lo que miden los altos y lo que escribe el cuerpo. */
        final WrapCache whole = new WrapCache();
        /** El cuerpo del H1, sin la capital grande. */
        final WrapCache body = new WrapCache();
        Row(LT t, String s) { this.type = t; this.text = s; }
    }

    private final Screen parent;
    private final List<Row> rows = new ArrayList<>();
    private boolean loadError = false;
    private int scrollY = 0;
    private double smoothScrollY = 0.0D;
    private double targetScrollY = 0.0D;
    private static int lastScrollY = 0;
    private static int lastVersionsScrollY = 0;
    private boolean initialized;  // Remembered across reopens
    // v0.276.0: donde estaba el lector al abrir, para dejarle una marca.
    private int openedAtScrollY = -1;
    // v0.280.0: donde estaba el lector antes de abrir la lupa.
    private int scrollBeforeSearch = -1;
    // v0.290.0: palabras del cuaderno y dias que se han leido en esta sesion.
    private int wordCount = -1;
    private static final java.util.Set<Integer> seenDays = new java.util.HashSet<>();
    private boolean searchWasOpen = false;
    // v0.276.0: el golpe de tapa al llegar al final, una sola vez.
    private boolean endKnocked = false;
    private int maxScroll = 0;
    private int contentTotalH = 0;
    private int lastContentW = -1;
    private boolean draggingScrollbar = false;
    private double scrollbarGrabY;

    // v0.24.0: la cronica se abre donde quedo la pluma (entrada de la version instalada)
    private Row newVersionRow = null;
    private boolean arrivedFreshVersion = false;
    // v0.28.0: si el gabinete avanzo mas de una edicion desde la ultima
    // lectura, TODAS las entradas saltadas amanecen con lacre, no solo la
    // vigente (la pluma, en cambio, escribe unicamente la mas nueva).
    private final java.util.List<Row> freshRows = new java.util.ArrayList<>();
    private static final java.util.regex.Pattern VERSION_HEAD =
        java.util.regex.Pattern.compile("^(?:Version\\s+)?(\\d+)\\.(\\d+)\\.(\\d+)");

    // v0.29.0: la lupa de la bitacora — un cuadrito al pie, a la derecha,
    // donde el lector escribe una palabra y la cronica lo lleva de una
    // aparicion a la siguiente (Enter/Shift+Enter). Esc la cierra y la
    // bitacora olvida la pregunta. Se abre con la lupa o con "/".
    private static final int SEARCH_W = 96;
    private static final int SEARCH_H = 12;
    private static final int SEARCH_MAX = 24;
    private boolean searchOpen = false;
    private final StringBuilder searchText = new StringBuilder();
    private final java.util.List<Integer> searchHits = new java.util.ArrayList<>();
    private int searchHitPos = -1;
    // v0.268.0: la lupa recuerda la ultima pregunta entre aperturas.
    private static String lastQuery = "";

    // v0.27.0 (V4): la entrada recien llegada se escribe letra a letra en
    // esta visita, y solo en esta. Un gesto del lector (click) la completa
    // al instante; con movimiento reducido la hoja llega entera.
    // v0.29.0: — el rasguño acompaña por tramos.
    // v0.30.0 (feedback del owner): nada de "una parte si, otra no" — la
    // escritura cubre TODA la bitacora desde la entrada vigente hasta el
    // final: mientras el lector baja, la pluma lo va alcanzando; lo que
    // quedo mas de media pantalla por encima se considera ya impreso
    // (bajar de golpe con la barra jamas deja huecos), y el click sigue
    // completando todo al instante.
    private static final int PEN_CPS = 340;
    // Gracia para que el pliegue de 0.26.0 termine de destapar la hoja
    // antes del primer trazo (la pluma no escribe bajo la cortina).
    private static final long PEN_GRACE_MS = 300L;
    private boolean penActive = false;
    private int penRowStart = -1;
    private int penRowEnd = -1;
    private int penTotalChars = 0;
    private int penWrittenChars = 0;
    private long penLastUpdateMs = 0L;
    private long penGraceRemainingMs = PEN_GRACE_MS;
    private long penRateRemainder = 0L;
    private int penScratchChars = 0;
    private long lastPenScratchMs = 0L;

    // v0.184.0: fuera los secretos de clic (marcas del encuadernador y folio
    // escondido). Los unicos huevos que quedan son los del fondo.

    /**
     * v0.221.0: la misma hoja sirve para dos lecturas. La bitacora tecnica
     * (registro de versiones) y el diario de supervivencia, que es lo que el
     * lector pidio ver en la portada: el cuaderno de quien aguanta el brote,
     * con sus fechas, sus tachaduras y sus notas al margen.
     */
    private final boolean diaryMode;
    // v0.227.0: la hoja de indice del diario (fechas, para saltar sin recorrer).
    private boolean indexOpen = false;
    // v0.231.0: la hoja muestra como mucho doce fechas y tiene su propio
    // desplazamiento; el diario que hay detras no se mueve.
    private int indexScroll = 0;
    private static final int INDEX_LINE_H = 13;
    private static final int INDEX_MAX_ROWS = 12;
    private int[] diarySectionRows = new int[0];
    private String[] diarySectionLabels = new String[0];
    // v0.234.0: el indice cuelga las fechas de su mes; estas son las filas que
    // se dibujan (-1 en indexRowSection = cabecera de mes, no pulsable).
    private int[] indexRowSection = new int[0];
    private String[] indexRowLabel = new String[0];
    private boolean[] indexRowIsMonth = new boolean[0];

    public ChangelogScreen(Screen parent) {
        this(parent, false);
    }

    public ChangelogScreen(Screen parent, boolean diaryMode) {
        super(Component.literal(diaryMode ? pickDiaryTitle() : pickChangelogTitle()));
        this.parent = parent;
        this.diaryMode = diaryMode;
    }

    private static String pickDiaryTitle() {
        boolean english = false;
        try {
            english = com.eternalcraft.gripeverde.client.lore.Discoveries.isEnglish();
        } catch (Throwable ignored) {}
        return english ? "Survival diary" : "Diario de supervivencia";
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
        this.clearWidgets();
        this.draggingScrollbar = false;
        double resume = this.initialized ? this.targetScrollY
            : (this.diaryMode ? lastScrollY : lastVersionsScrollY);
        this.scrollY = (int) Math.round(resume);
        this.smoothScrollY = resume;
        this.targetScrollY = resume;
        if (!this.initialized) this.openedAtScrollY = (int) Math.round(resume);
        this.loadError = false;
        this.wordCount = -1;
        this.rows.clear();
        this.rowHeightCacheW = -1;   // v0.184.0: la cronica cambio, alto nuevo
        this.lastContentW = -1;
        this.indexOpen = false;
        this.indexScroll = 0;

        loadAndParse();
        recalcMaxScroll();
        if (!this.initialized) jumpToFreshVersion();
        else {
            this.newVersionRow = null;
            this.freshRows.clear();
            this.penActive = false;
        }
        if (this.diaryMode) buildDiarySections();
        if (this.searchText.length() > 0) {
            searchRecalc();
            setScrollTarget(resume, true);
        }
        this.initialized = true;

        int closeW = Math.max(84, Math.min(CLOSE_W, panelW() - 24));
        int bx = panelX() + (panelW() - closeW) / 2;
        int by = this.height - CLOSE_H - 10;
        this.addRenderableWidget(new SlimButton(bx, by, closeW, CLOSE_H,
            Component.translatable("gripeverde.changelog.button.close"),
            this::onClose));

        // v0.221.0: el diario es lo de la portada; el registro tecnico de
        // versiones sigue a mano, en un boton chico a la izquierda del pie.
        // v0.324.0: las dos fichas del pie se piden sitio antes de dibujarse.
        // Con la hoja angosta caian debajo del boton Volver; ahora, si no caben
        // al costado, suben un renglon en vez de perderse.
        if (this.diaryMode && panelW() >= 172) {
            boolean english = isEnglishSelected();
            int logW = 76;
            int idxW = 68;
            boolean beside = panelX() + 10 + logW + 6 + idxW + 8 < bx;
            int fY = beside ? by + 6 : by - 24;
            if (fY > panelY() + 30) {
                this.addRenderableWidget(new SlimButton(panelX() + 10, fY, logW, 18,
                    Component.literal(english ? "Versions" : "Versiones"),
                    () -> this.minecraft.setScreen(new ChangelogScreen(this, false))));
                this.addRenderableWidget(new SlimButton(panelX() + 10 + logW + 6, fY, idxW, 18,
                    Component.literal(english ? "Index" : "Índice"),
                    this::toggleIndex));
            }
        }
    }

    private void loadAndParse() {
        String lang = "en_us";
        try {
            lang = Minecraft.getInstance().getLanguageManager().getSelected();
            if (lang == null || lang.isBlank()) lang = "en_us";
        } catch (Exception ignored) {}

        boolean ok = false;
        for (String candidate : ChangelogLocales.candidates(lang)) {
            if (tryLoad(candidate)) {
                ok = true;
                break;
            }
        }
        this.loadError = !ok;
    }

    private boolean tryLoad(String lang) {
        try {
            String path = this.diaryMode
                ? (lang != null && lang.toLowerCase(java.util.Locale.ROOT).startsWith("en")
                    ? "diary/bitacora_en.md" : "diary/bitacora_es.md")
                : "changelog/" + lang + ".md";
            ResourceLocation loc = new ResourceLocation("gripeverde", path);
            List<Row> loadedRows = new ArrayList<>();
            try (InputStream in = this.minecraft.getResourceManager().open(loc);
                 BufferedReader br = new BufferedReader(new InputStreamReader(in, StandardCharsets.UTF_8))) {
                String line;
                while ((line = br.readLine()) != null) {
                    try {
                        Row row = parseLine(line);
                        if (row != null) loadedRows.add(row);
                    } catch (Exception ignoredLine) {
                        // Individual malformed rows do not lose the document.
                    }
                }
            }
            // Commit only after the stream closed successfully. A failed
            // language/resource read must not pollute the fallback document.
            this.rows.addAll(loadedRows);
            return true;
        } catch (Exception e) {
            return false;
        }
    }

    private static Row parseLine(String raw) {
        if (raw == null) return null;
        String s = raw;
        if (s.isBlank())            return new Row(LT.GAP, "");
        if (s.startsWith("---"))    return new Row(LT.SEPARATOR, "");
        if (s.startsWith("# "))     return new Row(LT.GAP, "");
        if (s.startsWith("## "))    return new Row(LT.H1, s.substring(3).trim());
        if (s.startsWith("### "))   return new Row(LT.H2, s.substring(4).trim());
        if (s.startsWith("- "))     return new Row(LT.BULLET, s.substring(2).trim());
        // v0.221.0: renglon tachado, como quien se arrepiente a mitad de frase.
        if (s.startsWith("~~ "))    return new Row(LT.STRIKE, s.substring(3).trim());
        String trimmed = s.trim();
        if (trimmed.length() >= 4 && trimmed.startsWith("**") && trimmed.endsWith("**")) {
            return new Row(LT.BOLD, trimmed.substring(2, trimmed.length() - 2).trim());
        }
        return new Row(LT.TEXT, trimmed);
    }

    private int lineHeightFor(LT t) {
        return switch (t) {
            case H1   -> H1_LINE_H;
            case H2   -> H2_LINE_H;
            case BOLD -> BOLD_LINE_H;
            default   -> LINE_H;
        };
    }

    // v0.184.0: alto de cada renglon memorizado. Antes, para saber donde cae el
    // scroll, se volvia a partir el texto de TODA la cronica en cada frame:
    // miles de cortes de linea por cuadro en la cronica completa. Ahora se
    // mide una vez por ancho de hoja y se guarda.
    private int[] rowHeightCache = new int[0];
    private int rowHeightCacheW = -1;
    private Font rowHeightFont;

    // v0.199.0: el folio del pie se armaba y se medía en cada cuadro; ahora se
    // guarda y sólo se rehace cuando cambia la página o la fuente.
    private String countSearchText = "";
    private int countSearchW = 0;
    private int countSearchHits = -1;
    private int countSearchPos = -2;
    private boolean countSearchEmpty = false;
    private Font countSearchFont;
    private boolean countSearchEnglish;

    private String cachedFolio = "";
    private int cachedFolioWidth = 0;
    private int cachedFolioCur = -1;
    private int cachedFolioPages = -1;
    private Font cachedFolioFont;
    private boolean foliosReady = false;
    /** v0.328.0: ancho con el que se midio el folio la ultima vez. */
    private int cachedFolioPanelW = -1;

    private void ensureRowHeights(int contentW) {
        if (this.rowHeightFont == this.font && this.rowHeightCacheW == contentW && this.rowHeightCache.length == rows.size()) return;
        int n = rows.size();
        int[] cache = new int[n];
        for (int i = 0; i < n; i++) cache[i] = rowHeight(rows.get(i), contentW);
        this.rowHeightCache = cache;
        this.rowHeightCacheW = contentW;
        this.rowHeightFont = this.font;
    }

    private int heightAt(int index, int contentW) {
        ensureRowHeights(contentW);
        if (index < 0 || index >= this.rowHeightCache.length) return 0;
        return this.rowHeightCache[index];
    }

    private int rowHeight(Row row, int contentW) {
        switch (row.type) {
            case GAP:       return GAP_H;
            case SEPARATOR: return SEP_H;
            default: {
                int indent = (row.type == LT.BULLET) ? 10 : 0;
                int prefixW = (row.type == LT.BULLET) ? DiaryChrome.widthCached(this.font, "\u2022 ") : 0;
                int available = Math.max(20, contentW - indent - prefixW);
                int lines = Math.max(1, row.whole.of(this.font, row.text, available).size());
                return lines * lineHeightFor(row.type);
            }
        }
    }

    private void recalcMaxScroll() {
        int cw = contentW();
        this.lastContentW = cw;
        int total = 0;
        ensureRowHeights(cw);
        for (int h : this.rowHeightCache) total += h;
        this.contentTotalH = total;
        int visible = contentH();
        this.maxScroll = Math.max(0, total - visible);
        clampScroll();
    }

    private void clampScroll() {
        if (targetScrollY < 0.0D) targetScrollY = 0.0D;
        if (targetScrollY > maxScroll) targetScrollY = maxScroll;
        if (smoothScrollY < 0.0D) smoothScrollY = 0.0D;
        if (smoothScrollY > maxScroll) smoothScrollY = maxScroll;
        scrollY = (int)Math.round(smoothScrollY);
    }

    private void setScrollTarget(double value, boolean snap) {
        targetScrollY = Math.max(0.0D, Math.min(maxScroll, value));
        if (snap || com.eternalcraft.gripeverde.client.render.QuarantineSceneRenderer.hasActiveWorld()) {
            smoothScrollY = targetScrollY;
        }
        scrollY = (int)Math.round(smoothScrollY);
    }

    private void tickSmoothScroll() {
        if (com.eternalcraft.gripeverde.client.render.QuarantineSceneRenderer.hasActiveWorld()) {
            smoothScrollY = targetScrollY;
            clampScroll();
            return;
        }
        double diff = targetScrollY - smoothScrollY;
        if (Math.abs(diff) < 0.35D) {
            smoothScrollY = targetScrollY;
        } else {
            smoothScrollY += diff * 0.46D;
        }
        clampScroll();
    }


    private void scrollToTopOrBottom(boolean bottom) {
        setScrollTarget(bottom ? maxScroll : 0, false);
    }

    private void scrollBy(int d) { setScrollTarget(targetScrollY + d, false); }

    private void scrollByWithSound(int d) {
        double before = targetScrollY;
        scrollBy(d);
        if (Math.abs(before - targetScrollY) > 0.1D) {
            long now = net.minecraft.Util.getMillis();
            if (now - lastScrollSoundMs > 120L) {
                com.eternalcraft.gripeverde.client.audio.UiSounds.scroll();
                lastScrollSoundMs = now;
            }
        }
    }

    private int scrollbarHeight() {
        int height = contentH();
        long total = (long) height + Math.max(0, maxScroll);
        return total <= 0 ? 0 : Math.min(height, Math.max(Math.min(20, height),
            (int) ((long) height * height / total)));
    }

    private int scrollbarTop() {
        int travel = contentH() - scrollbarHeight();
        return contentY() + (maxScroll <= 0 ? 0
            : (int) ((long) travel * Math.max(0, Math.min(maxScroll, scrollY)) / maxScroll));
    }

    private boolean overScrollbar(double mouseX, double mouseY) {
        if (maxScroll <= 0 || contentH() <= 0) return false;
        int bx = panelX() + panelW() - 6;
        return mouseX >= bx - 3 && mouseX < bx + 6
            && mouseY >= contentY() && mouseY < contentY() + contentH();
    }

    private void setScrollFromMouse(double mouseY) {
        int travel = contentH() - scrollbarHeight();
        if (maxScroll <= 0 || travel <= 0) return;
        double fraction = (mouseY - contentY() - this.scrollbarGrabY) / travel;
        setScrollTarget(Math.max(0.0, Math.min(1.0, fraction)) * maxScroll, true);
    }

    private int panelMx() { return Math.max(12, Math.min(PANEL_MX, this.width / 8)); }
    private int panelX() { return panelMx(); }
    private int panelY() { return this.height < 240 ? 18 : PANEL_TOP; }
    private int panelW() { return Math.max(120, this.width - panelMx() * 2); }
    private boolean stackedFooter() {
        if (!this.diaryMode || panelW() < 172) return false;
        int closeW = Math.max(84, Math.min(CLOSE_W, panelW() - 24));
        int closeX = panelX() + (panelW() - closeW) / 2;
        return panelX() + 10 + 76 + 6 + 68 + 8 >= closeX;
    }
    private int panelH() { return Math.max(0, this.height - panelY() - PANEL_BOT - (stackedFooter() ? 24 : 0)); }
    private int contentX() { return panelX() + PAD_X; }
    private int contentY() { return panelY() + (this.height < 240 ? 28 : PAD_Y + 10); }
    private int contentW() { return Math.max(40, panelW() - PAD_X * 2 - 8); }
    private int contentH() { return Math.max(0, panelH() - (this.height < 240 ? 52 : PAD_Y * 2 + 10)); }

    @Override
    public void tick() {
        super.tick();
        tickSmoothScroll();
        com.eternalcraft.gripeverde.client.render.QuarantineSceneRenderer.tick(1.0f / 20.0f);
    }

    /**
     * v0.24.0: si el gabinete se actualizo desde la ultima lectura, la cronica
     * se abre directamente en la entrada de la version instalada y esa entrada
     * lleva un sello de lacre "NUEVO" durante esta visita.
     */
    private void jumpToFreshVersion() {
        this.newVersionRow = null;
        this.arrivedFreshVersion = false;
        this.freshRows.clear();
        String current;
        try { current = com.eternalcraft.gripeverde.GripeVerdeMod.VERSION; }
        catch (Throwable t) { return; }
        if (current == null || current.isBlank()) return;
        String seen;
        try { seen = com.eternalcraft.gripeverde.client.lore.ChroniclerMemory.lastSeenVersion(); }
        catch (Throwable t) { return; }
        if (current.equals(seen)) return;
        // v0.28.0: todas las entradas posteriores a la ultima leida llevan
        // lacre esta visita (si se saltaron ediciones, no solo la vigente).
        int[] seenTriple = parseTriple(seen);
        if (seenTriple != null) {
            for (Row r : rows) {
                if (r.type != LT.H1) continue;
                int[] v = parseTriple(r.text);
                if (v != null && compareTriple(v, seenTriple) > 0) {
                    freshRows.add(r);
                }
            }
        }
        int idx = -1;
        for (int i = 0; i < rows.size(); i++) {
            Row r = rows.get(i);
            if (r.type == LT.H1 && r.text.startsWith("Version " + current)) { idx = i; break; }
        }
        if (idx < 0) return; // cronica aun no tiene la entrada; nada que sellar
        int cw = contentW();
        int off = 0;
        for (int i = 0; i < idx; i++) off += heightAt(i, cw);
        off = Math.max(0, off - 6);
        this.newVersionRow = rows.get(idx);
        this.arrivedFreshVersion = true;
        preparePen(idx);
        if (this.diaryMode) lastScrollY = off;
        else lastVersionsScrollY = off;
        setScrollTarget(off, true);
        try {
            com.eternalcraft.gripeverde.client.lore.ChroniclerMemory.setLastSeenVersion(current);
        } catch (Throwable ignored) {}
    }

    /**
     * v0.27.0: prepara la escritura a pluma de la entrada que empieza en la
     * cabecera h1Index (hasta la siguiente cabecera o el fin del documento).
     */
    private void preparePen(int h1Index) {
        penActive = false;
        penRowStart = -1;
        penRowEnd = -1;
        penTotalChars = 0;
        penWrittenChars = 0;
        penLastUpdateMs = 0L;
        penGraceRemainingMs = PEN_GRACE_MS;
        penRateRemainder = 0L;
        penScratchChars = 0;
        lastPenScratchMs = 0L;
        if (reducedMotion()) return; // la hoja llega entera, sin escritura
        if (h1Index < 0 || h1Index >= rows.size()) return;
        // v0.30.0: desde la entrada vigente HASTA EL FIN de la bitacora.
        int end = h1Index + 1;
        int total = rows.get(h1Index).text.length();
        while (end < rows.size()) {
            Row r = rows.get(end);
            if (r.type != LT.GAP && r.type != LT.SEPARATOR) total += r.text.length();
            end++;
        }
        if (total <= 0) return;
        penRowStart = h1Index;
        penRowEnd = end;
        penTotalChars = total;
        penActive = true;
    }

    private boolean isPenCursorVisible(int progress, int cx, int cy, int ch, int cw) {
        if (penRowStart < 0 || penRowEnd <= penRowStart) return false;
        int rowY = cy - scrollY;
        for (int i = 0; i < penRowStart; i++) rowY += heightAt(i, cw);

        int consumed = 0;
        for (int i = penRowStart; i < penRowEnd; i++) {
            Row row = rows.get(i);
            int height = heightAt(i, cw);
            int length = (row.type == LT.GAP || row.type == LT.SEPARATOR)
                ? 0 : row.text.length();
            if (length > 0 && progress < consumed + length) {
                return rowY + height >= cy && rowY <= cy + ch;
            }
            consumed += length;
            rowY += height;
        }
        return false;
    }

    private static boolean reducedMotion() {
        try {
            return com.eternalcraft.gripeverde.config.ClientConfig.REDUCED_MOTION.get()
                || com.eternalcraft.gripeverde.client.render.QuarantineSceneRenderer.hasActiveWorld();
        } catch (Throwable t) { return false; }
    }

    private static boolean reducedFlashes() {
        try {
            return com.eternalcraft.gripeverde.config.ClientConfig.REDUCE_FLASHES.get()
                || com.eternalcraft.gripeverde.client.render.QuarantineSceneRenderer.hasActiveWorld();
        } catch (Throwable t) { return false; }
    }

    // v0.28.0: triple de version. Acepta encabezados "Version X.Y.Z - ..."
    // y numeros desnudos ("X.Y.Z", como GripeVerdeMod.VERSION). null si no
    // se puede leer.
    private static int[] parseTriple(String text) {
        if (text == null) return null;
        try {
            java.util.regex.Matcher m = VERSION_HEAD.matcher(text.trim());
            if (!m.find()) return null;
            return new int[]{ Integer.parseInt(m.group(1)),
                Integer.parseInt(m.group(2)), Integer.parseInt(m.group(3)) };
        } catch (Throwable t) { return null; }
    }

    private static int compareTriple(int[] a, int[] b) {
        for (int i = 0; i < 3; i++) {
            if (a[i] != b[i]) return a[i] < b[i] ? -1 : 1;
        }
        return 0;
    }

    /**
     * v0.184.0: sello de lacre de la entrada recien llegada.
     *
     * Antes se dibujaba pegado al borde derecho y por encima del renglon; en
     * ventanas bajas el recorte de la hoja le comia la mitad de arriba y se
     * leia "NUEV". Ahora el sello se mide completo y se mete a la fuerza
     * dentro del area visible, asi siempre se lee entero.
     */
    private void drawFreshStamp(GuiGraphics g, int x, int y, int maxW, int clipTop, int clipBottom) {
        String txt = isEnglishSelected() ? "NEW" : "NUEVO";
        int tw = DiaryChrome.widthCached(this.font, txt);
        int w = tw + 9;
        int h = 12;
        int sx = x + maxW - w - 6;
        int sy = y - 3;
        if (sy + h > clipBottom - 1) sy = clipBottom - 1 - h;
        if (sy < clipTop + 1) sy = clipTop + 1;
        if (sy + h > clipBottom - 1) return;   // no cabe entero: mejor sin sello que cortado
        int wax = 0xFF7A2415;
        g.fill(sx, sy, sx + w, sy + h, wax);
        g.fill(sx + 1, sy + 1, sx + w - 1, sy + h - 1, 0xFF8B2A1C);
        g.fill(sx + 1, sy + 1, sx + 4, sy + 2, 0x60E8A080);
        g.drawString(this.font, txt, sx + (w - tw) / 2, sy + 2, 0xFFEAD9B0, false);
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        int px = panelX(), py = panelY(), pw = panelW(), ph = panelH();
        int cx = contentX(), cy = contentY(), cw = contentW(), ch = contentH();

        if (cw != lastContentW || this.rowHeightFont != this.font) {
            recalcMaxScroll();
        }

        g.fill(0, 0, this.width, this.height, 0xD0100D08);

        // v0.219.0: la cronica se apoya igual que las demas hojas: sombra por
        // detras y esquinas de tinta sobre el filete, en vez de flotar plana
        // sobre el fondo.
        DiaryChrome.drawPanelShadow(g, px, py, pw, ph);
        if (this.diaryMode) {
            // v0.221.0: el diario es una hoja rasgada, no un panel prolijo.
            com.eternalcraft.gripeverde.client.render.PaperTexture.drawTornSheet(
                g, px, py, pw, ph, com.eternalcraft.gripeverde.client.render.PaperTexture.PaperKind.CORRESPONDENCE);
        } else {
            // v0.232.0: el registro tecnico de versiones era la ultima hoja
            // lisa del mod: cuatro filetes rectos sobre un panel opaco. Ahora
            // se apoya rasgada, como el diario y el resto del gabinete.
            com.eternalcraft.gripeverde.client.render.PaperTexture.drawTornSheet(
                g, px, py, pw, ph, com.eternalcraft.gripeverde.client.render.PaperTexture.PaperKind.ARCHIVE);
        }
        // v0.232.0: fuera el filete recto: tapaba los mordiscos del papel.
        DiaryChrome.drawCornerOrnaments(g, px, py, pw, ph);

        String shownTitle = DiaryTypography.fitString(this.font, this.title.getString(), pw - 24);
        int tw = DiaryTypography.width(this.font, shownTitle);
        int tx = (this.width - tw) / 2;
        // v0.219.0: la chapa de registro, como en el resto de las hojas; solo si
        // el titulo deja hueco a la derecha.
        if (pw >= 400 && tx + tw < px + pw - 78) {
            DiaryChrome.drawRegistryTag(g, px, py, pw, ph, "REG. XV");
        }
        g.drawString(this.font, shownTitle, tx, py + 8, DiaryTheme.AMBER_FLAME, false);
        g.fill(tx - 4, py + 18, tx + tw + 4, py + 19, DiaryTheme.withAlpha(DiaryTheme.BRONZE, 150));

        g.flush();
        g.enableScissor(cx, cy, cx + cw, cy + ch);
        try {
        if (this.diaryMode && !loadError) {
            drawDiaryScraps(g, cx, cy, cw, ch);
            // v0.228.0: la lampara cae en el medio; los bordes de la hoja se
            // oscurecen un poco para que el renglon del centro mande.
            int shade = DiaryTheme.withAlpha(0x001A1108, 24);
            g.fillGradient(cx, cy, cx + cw, cy + 10, shade, 0x00000000);
            g.fillGradient(cx, cy + ch - 10, cx + cw, cy + ch, 0x00000000, shade);
        }

        if (loadError) {
            g.drawString(this.font,
                DiaryChrome.tr("gripeverde.changelog.error"),
                cx, cy + 4, DiaryTheme.BLOOD_FRESH, false);
        } else {
            // Progress only while the next letter is on the visible sheet. A delayed
            // frame is capped so the nib never jumps across unseen paragraphs.
            int penBudget = penActive ? penWrittenChars : Integer.MAX_VALUE;
            boolean penCursorVisible = false;
            if (penActive) {
                long nowPen = System.currentTimeMillis();
                if (penLastUpdateMs <= 0L) penLastUpdateMs = nowPen;
                long elapsed = Math.max(0L, Math.min(100L, nowPen - penLastUpdateMs));
                penLastUpdateMs = nowPen;
                penCursorVisible = isPenCursorVisible(
                    penWrittenChars, cx, cy, ch, cw);
                if (penCursorVisible) {
                    long graceUsed = Math.min(elapsed, penGraceRemainingMs);
                    penGraceRemainingMs -= graceUsed;
                    elapsed -= graceUsed;
                    if (elapsed > 0L) {
                        long rate = elapsed * PEN_CPS + penRateRemainder;
                        penWrittenChars += (int)(rate / 1000L);
                        penRateRemainder = rate % 1000L;
                    }
                }
                penBudget = Math.min(penTotalChars, penWrittenChars);

                // A quiet scratch only accompanies letters currently being written in view.
                int writtenNow = Math.min(penBudget, penTotalChars);
                if (penCursorVisible && writtenNow - penScratchChars >= 72
                        && nowPen - lastPenScratchMs > 220L) {
                    lastPenScratchMs = nowPen;
                    penScratchChars = writtenNow;
                    try {
                        com.eternalcraft.gripeverde.client.audio.UiSounds.playCustom(
                            com.eternalcraft.gripeverde.client.audio.ModSounds.UI_SCROLL.get(),
                            0.045f, 1.30f + (float) java.util.concurrent.ThreadLocalRandom
                                .current().nextDouble() * 0.25f);
                    } catch (Throwable ignored) {}
                }
            }
            int penConsumed = 0;
            int y = cy - scrollY;
            for (int ri = 0; ri < rows.size(); ri++) {
                Row row = rows.get(ri);
                int h = heightAt(ri, cw);
                boolean inPenEntry = penActive && ri >= penRowStart && ri < penRowEnd;
                if (y + h >= cy - 2 && y <= cy + ch + 2) {
                    if (inPenEntry) {
                        int len = (row.type == LT.GAP || row.type == LT.SEPARATOR)
                            ? 0 : row.text.length();
                        // v0.30.0: lo que quedo mas de media pantalla por
                        // encima de la vista ya anda impreso y no le gasta
                        // tinta al presente (bajar de golpe jamas deja huecos).
                        boolean longGone = (y + h < cy - ch / 2);
                        int vis = longGone ? len
                            : Math.max(0, Math.min(len, penBudget - penConsumed));
                        if (vis >= len) {
                            renderRow(g, row, cx, y, cw);
                            if (freshRows.contains(row)) {
                                drawFreshStamp(g, cx, y, cw, cy, cy + ch);
                            }
                        } else {
                            // La pluma aun no llego: se dibuja lo escrito y el
                            // plumín al final del ultimo trazo.
                            if (len == 0) {
                                renderRow(g, row, cx, y, cw);
                            } else if (vis > 0) {
                                Row partial = new Row(row.type, row.text.substring(0, vis));
                                renderRow(g, partial, cx, y, cw);
                                drawPenNib(g, row, cx, y, cw, vis);
                            }
                        }
                        // El pasado lejano no gasta tinta del presente.
                        penConsumed += longGone ? 0 : len;
                    } else {
                        // v0.29.0: la aparicion actual de la lupa se asienta
                        // sobre un fondo tenue; las demas llevan piquito.
                        if (!searchHits.isEmpty() && searchText.length() > 0
                                && row.type != LT.GAP && row.type != LT.SEPARATOR) {
                            boolean isHit = searchHits.contains(ri);
                            if (isHit) {
                                boolean isCurrent = searchHitPos >= 0
                                    && ri == searchHits.get(searchHitPos);
                                if (isCurrent) {
                                    g.fill(cx - 3, y - 1, cx + cw - 6, y + h - 1,
                                        DiaryTheme.withAlpha(DiaryTheme.BRONZE, 20));
                                }
                                g.fill(cx - 7, y + 1, cx - 4, y + Math.min(h - 2, 9),
                                    DiaryTheme.withAlpha(DiaryTheme.BRONZE,
                                        isCurrent ? 220 : 130));
                            }
                        }
                        renderRow(g, row, cx, y, cw);
                        if (freshRows.contains(row)) {
                            drawFreshStamp(g, cx, y, cw, cy, cy + ch);
                        }
                    }
                } else if (inPenEntry) {
                    // v0.30.0: misma regla de piso para filas fuera de vista —
                    // solo gasta tinta lo cercano a la hoja visible.
                    boolean longGone = (y + h < cy - ch / 2);
                    if (!longGone) {
                        penConsumed += (row.type == LT.GAP || row.type == LT.SEPARATOR)
                            ? 0 : row.text.length();
                    }
                }
                y += h;
            }
            if (penActive && penBudget >= penTotalChars) {
                penActive = false; // la tinta seco: escritura terminada
            }
        }

        } finally {
            try { g.flush(); } finally { g.disableScissor(); }
        }

        if (maxScroll > 0) {
            int bx2 = px + pw - 6;
            int bh  = ch;
            int th  = scrollbarHeight();
            int ty2 = scrollbarTop();
            g.fill(bx2, cy,  bx2 + 3, cy + bh, DiaryTheme.withAlpha(DiaryTheme.PAPER_STAINED, 110));
            g.fill(bx2, ty2, bx2 + 3, ty2 + th, DiaryTheme.withAlpha(DiaryTheme.BRONZE, 190));

        }

        // v0.28.0: el folio de la bitacora, centrado al pie del papel.
        // v0.29.0: comparte la franja con la lupa — si no hay sitio para
        // ambos, el folio se corre a la izquierda (nunca se pisan).
        if (!loadError && pw >= 360 && ch > 0) {
            int pages = Math.max(1, (int) Math.ceil((maxScroll + ch) / (double) ch));
            int cur = Math.max(1, Math.min(pages,
                (int) Math.floor(scrollY / (double) Math.max(1, ch)) + 1));
            // v0.328.0: el ancho de la hoja tambien manda; al angostar la
            // ventana el folio quedaba medido para el ancho viejo.
            if (!foliosReady || cachedFolioCur != cur || cachedFolioPages != pages
                    || cachedFolioFont != this.font || cachedFolioPanelW != pw) {
                cachedFolio = "folio " + cur + " \u00b7 " + pages;
                cachedFolioWidth = this.font.width(cachedFolio);
                cachedFolioCur = cur;
                cachedFolioPages = pages;
                cachedFolioFont = this.font;
                cachedFolioPanelW = pw;
                foliosReady = true;
            }
            String folio = cachedFolio;
            int fw = cachedFolioWidth;
            int fx = px + (pw - fw) / 2;
            int fy = py + ph - 16;
            int searchLeft = px + pw - 14 - SEARCH_W - 100; // lupa + contador
            if (fx + fw + 18 > searchLeft) fx = px + 14;
            int orn = DiaryTheme.withAlpha(DiaryTheme.BRONZE, 110);
            g.fill(fx - 14, fy + 4, fx - 6, fy + 5, orn);
            g.fill(fx + fw + 6, fy + 4, fx + fw + 14, fy + 5, orn);
            g.drawString(this.font, folio, fx, fy,
                DiaryTheme.withAlpha(DiaryTheme.SEPIA_LIGHT, 190), false);

            // v0.253.0: al pie, antes del folio, la fecha que se esta leyendo.
            // Asi el lector sabe en que dia esta sin abrir el indice.
            try {
                int section = currentDiarySection(scrollY + 24);
                if (section >= 0 && section < this.diarySectionLabels.length) {
                    String day = this.diarySectionLabels[section];
                    int dayW = this.font.width(day);
                    int dayX = fx - 18 - dayW;
                    if (dayX > px + 14) {
                        g.drawString(this.font, day, dayX, fy,
                            DiaryTheme.withAlpha(DiaryTheme.SEPIA_MID, 190), false);
                    }
                }
            } catch (Throwable ignored) {
            }
        }

        // v0.276.0: cuanto del cuaderno se lleva leido, en un filete al pie.
        try {
            if (!loadError && maxScroll > 0) {
                int pct = Math.max(0, Math.min(100, (int) Math.round(scrollY * 100.0 / maxScroll)));
                int lineY = py + ph - 4;
                g.fill(px + PAD_X, lineY, px + pw - PAD_X, lineY + 1,
                    DiaryTheme.withAlpha(DiaryTheme.PAPER_STAINED, 90));
                int done = (pw - PAD_X * 2) * pct / 100;
                if (done > 0) {
                    g.fill(px + PAD_X, lineY, px + PAD_X + done, lineY + 1,
                        DiaryTheme.withAlpha(DiaryTheme.BRONZE, 200));
                }
                // v0.276.0: el porcentaje, si la mano se acerca al filete.
                if (Math.abs(mouseY - lineY) <= 4
                        && mouseX >= px + PAD_X && mouseX <= px + pw - PAD_X) {
                    int words = wordCount();
                    boolean enNum = isEnglishSelected();
                    String txt = enNum
                        ? pct + "% read  ·  " + groupNumber(words, true) + " words"
                        : pct + "% leido  ·  " + groupNumber(words, false) + " palabras";
                    int pctW = DiaryChrome.widthCached(this.font, txt);
                    g.drawString(this.font, txt, px + pw - PAD_X - pctW, lineY - 11,
                        DiaryTheme.withAlpha(DiaryTheme.BRONZE, 210), false);
                }
            }
        } catch (Throwable ignored) {
        }

        // v0.276.0: la marca de donde se dejo la lectura, en la barra.
        try {
            if (!loadError && maxScroll > 0 && this.openedAtScrollY > 0) {
                int bh3 = ch;
                int markY = cy + Math.max(0, Math.min(bh3 - 2,
                    (int) Math.round(this.openedAtScrollY * (double) bh3 / maxScroll)));
                int bx3 = px + pw - 6;
                g.fill(bx3 - 1, markY, bx3 + 6, markY + 2,
                    DiaryTheme.withAlpha(DiaryTheme.REDCOAT_DARK, 170));
                if (mouseX >= bx3 - 4 && mouseX <= bx3 + 8
                        && mouseY >= markY - 4 && mouseY <= markY + 6) {
                    String back = isEnglishSelected() ? "left off here" : "aqui lo dejaste";
                    int bw2 = DiaryChrome.widthCached(this.font, back);
                    int markX = px + pw - 12 - bw2;
                    if (markX > px + 10) {
                        g.drawString(this.font, back, markX, markY - 4,
                            DiaryTheme.withAlpha(DiaryTheme.REDCOAT_DARK, 170), false);
                    }
                }
            }
        } catch (Throwable ignored) {
        }

        // v0.276.0: el final del cuaderno se anota, no se adivina.
        try {
            boolean atEnd = !loadError && (maxScroll == 0 || scrollY >= maxScroll - 2);
            if (atEnd && !this.endKnocked && maxScroll > 0) {
                this.endKnocked = true;
                com.eternalcraft.gripeverde.client.audio.UiSounds.close();
            } else if (!atEnd) {
                this.endKnocked = false;
            }
            if (atEnd) {
                String fin = isEnglishSelected() ? "~ end of the notebook ~" : "~ fin del cuaderno ~";
                int fw2 = DiaryChrome.widthCached(this.font, fin);
                int fx2 = px + (pw - fw2) / 2;
                int fy2 = cy + ch - 12;
                if (fy2 > cy + 6 && fy2 >= cy + this.contentTotalH - this.scrollY + 4) {
                    g.drawString(this.font, fin, fx2, fy2,
                        DiaryTheme.withAlpha(DiaryTheme.SEPIA_MID, 170), false);
                }
            }
        } catch (Throwable ignored) {
        }

        // v0.29.0: la lupa de la bitacora, al pie a la derecha.
        drawSearchBox(g, px, py, pw, ph);
        drawIndexOverlay(g, px, py, pw, ph, mouseX, mouseY);

        super.render(g, mouseX, mouseY, partialTick);

        try {
            com.eternalcraft.gripeverde.client.lore.Marginalia.poll();
            com.eternalcraft.gripeverde.client.lore.Marginalia.drawHorizontal(g, this.width / 2, py - 12);
            com.eternalcraft.gripeverde.client.lore.Discoveries.drawToast(g, this.width);
        } catch (Throwable ignored) {}
    }


    private static boolean isEnglishSelected() {
        return com.eternalcraft.gripeverde.client.lore.Discoveries.isEnglish();
    }

    /** v0.27.0: el plumín descansa al final del ultimo trazo escrito. */
    private void drawPenNib(GuiGraphics g, Row fullRow, int x, int y, int maxW, int vis) {
        String shown = fullRow.text.substring(0, Math.min(vis, fullRow.text.length()));
        int indent = (fullRow.type == LT.BULLET) ? 10 : 0;
        int lh = lineHeightFor(fullRow.type);
        int extraX = 0;
        int firstLineExtra = 0;
        int available;
        String body = shown;
        if (fullRow.type == LT.BULLET) {
            extraX = DiaryChrome.widthCached(this.font, "\u2022 ");
            available = Math.max(20, maxW - indent - extraX);
        } else if (fullRow.type == LT.H1) {
            if (shown.length() <= 1) {
                // Solo la capital grande: el plumín va pegado a ella.
                int capW = (int)(this.font.width(shown) * 1.6f) + 3;
                drawNibAt(g, x + indent + capW, y + 2);
                return;
            }
            int capW = (int)(this.font.width(shown.substring(0, 1)) * 1.6f) + 2;
            firstLineExtra = capW;
            available = Math.max(20, maxW - indent - capW);
            body = shown.substring(1);
        } else {
            available = Math.max(20, maxW - indent);
        }
        List<FormattedCharSequence> wrapped =
            this.font.split(Component.literal(body), available);
        if (wrapped.isEmpty()) {
            drawNibAt(g, x + indent, y);
            return;
        }
        String last = flatten(wrapped.get(wrapped.size() - 1));
        int lastW = this.font.width(last);
        int nx = x + indent + extraX + lastW
            + ((wrapped.size() == 1) ? firstLineExtra : 0) + 1;
        int ny = y + (wrapped.size() - 1) * lh;
        drawNibAt(g, nx, ny);
    }

    /**
     * v0.268.0: al abrir la lupa vuelve la ultima pregunta, ya buscada, para
     * seguir donde se dejo sin volver a teclearla.
     */
    private void openSearchWithLastQuery() {
        // v0.280.0: se apunta el punto de lectura antes de que la lupa lo mueva.
        if (!this.searchOpen) {
            this.scrollBeforeSearch = this.scrollY;
            this.searchWasOpen = true;
        }
        this.searchOpen = true;
        if (lastQuery.isEmpty()) return;
        try {
            this.searchText.setLength(0);
            this.searchText.append(lastQuery);
            searchRecalc();
        } catch (Throwable ignored) {
        }
    }

    private void closeSearch() {
        this.searchOpen = false;
        this.searchText.setLength(0);
        this.searchHits.clear();
        this.searchHitPos = -1;
        if (this.searchWasOpen && this.scrollBeforeSearch >= 0) {
            setScrollTarget(this.scrollBeforeSearch, true);
        }
        this.searchWasOpen = false;
        this.scrollBeforeSearch = -1;
    }

    /** v0.290.0: 1284 se lee mejor como 1.284 (o 1,284 en ingles). */
    private static String groupNumber(int value, boolean english) {
        try {
            String raw = String.format(java.util.Locale.ROOT, "%,d", value);
            return english ? raw : raw.replace(',', '.');
        } catch (Throwable ignored) {
            return Integer.toString(value);
        }
    }

    /** v0.290.0: las palabras del cuaderno, contadas una vez por apertura. */
    private int wordCount() {
        if (this.wordCount >= 0) return this.wordCount;
        int words = 0;
        try {
            for (Row row : this.rows) {
                if (row.type == LT.GAP || row.type == LT.SEPARATOR) continue;
                String text = row.text == null ? "" : row.text.trim();
                if (text.isEmpty()) continue;
                for (String piece : text.split("\\s+")) {
                    if (!piece.isEmpty()) words++;
                }
            }
        } catch (Throwable ignored) {
            words = 0;
        }
        this.wordCount = words;
        return words;
    }

    /** v0.29.0: la lupa, abierta o con su pista minima. */
    private void drawSearchBox(GuiGraphics g, int px, int py, int pw, int ph) {
        int sx = searchBoxX();
        int sy = py + ph - 19;
        boolean empty = searchText.toString().isBlank();
        boolean english = isEnglishSelected();
        // Contador de apariciones a la izquierda del cuadro.
        // v0.200.0: la frase del contador se armaba y se medida en cada cuadro.
        if (this.countSearchEmpty != empty || this.countSearchHits != searchHits.size()
                || this.countSearchPos != searchHitPos || this.countSearchFont != this.font
                || this.countSearchEnglish != english) {
            this.countSearchEmpty = empty;
            this.countSearchHits = searchHits.size();
            this.countSearchPos = searchHitPos;
            this.countSearchFont = this.font;
            this.countSearchEnglish = english;
            this.countSearchText = NotebookSearch.status(empty, searchHits.size(), searchHitPos, english);
            this.countSearchW = this.font.width(this.countSearchText);
        }
        String count = empty && pw < 360 ? "" : this.countSearchText;
        count = DiaryChrome.fitCached(this.font, count, Math.max(0, sx - px - 22));
        int cw2 = this.font.width(count);
        // v0.286.0: si no hay hallazgos, el contador se tiñe de rojo de aviso.
        int countInk = DiaryTheme.withAlpha(DiaryTheme.BRONZE, empty ? 90 : 190);
        if (!empty && searchHits.isEmpty()) countInk = 0xFF8E2A20;
        g.drawString(this.font, count, sx - 8 - cw2, sy + 3, countInk, false);
        // v0.30.0: etiqueta de PAPEL clara con letra de tinta — antes era
        // tinta sobre tinta y la letra no se veia (errata reconocida).
        g.fill(sx, sy, sx + SEARCH_W, sy + SEARCH_H,
            DiaryTheme.withAlpha(DiaryTheme.PAPER, 240));
        // v0.238.0: el buscador es un recorte con el canto gastado, no un
        // recuadro de un pixel. Va despues del papel para que el filete se
        // apoye encima y no lo tape el relleno.
        com.eternalcraft.gripeverde.client.render.PaperTexture.drawWornBorder(
            g, sx - 1, sy - 1, SEARCH_W + 2, SEARCH_H + 2,
            DiaryTheme.withAlpha(DiaryTheme.BRONZE, searchOpen ? 200 : 90),
            (sx - 1) * 31 + (sy - 1) * 17 + SEARCH_W);
        boolean en = isEnglishSelected();
        if (empty) {
            {
                String hint = searchOpen ? (en ? "Type a word" : "Escribe una palabra") : !lastQuery.isEmpty()
                    ? (en ? "search: " : "buscar: ") + lastQuery : (en ? "search" : "buscar");
                g.drawString(this.font, DiaryChrome.fitCached(this.font, hint, SEARCH_W - 8), sx + 4, sy + 3,
                    DiaryTheme.withAlpha(DiaryTheme.SEPIA_LIGHT, 110), false);
            }
        } else {
            String shown = NotebookSearch.tail(searchText.toString(), SEARCH_W - 10, this.font::width);
            g.drawString(this.font, shown, sx + 4, sy + 3, DiaryTheme.INK, false);
        }
        if (searchOpen) {
            String base = NotebookSearch.tail(searchText.toString(), SEARCH_W - 10, this.font::width);
            int cxp = sx + 4 + this.font.width(base);
            boolean caretOn = reducedFlashes()
                || (System.currentTimeMillis() / 530L) % 2 == 0;
            if (caretOn) {
                g.fill(cxp + 1, sy + 2, cxp + 2, sy + SEARCH_H - 2,
                    (200 << 24) | 0x8E6A35);
            }
        }
    }

    /**
     * v0.262.0: la franja del folio, al pie, es ademas el boton de volver al
     * principio. Se mide por banda, no por el texto, para que no falle cuando
     * el folio se corre a la izquierda por culpa de la lupa.
     */
    private boolean overFolio(double mouseX, double mouseY) {
        if (this.diaryMode && !this.loadError && panelW() >= 360 && this.maxScroll > 0) {
            int cy = panelY() + panelH() - 20;
            if (mouseY >= cy && mouseY <= cy + 18
                    && mouseX >= panelX() && mouseX <= panelX() + panelW() - 150) {
                return true;
            }
        }
        return false;
    }

    private int searchBoxX() {
        return panelX() + panelW() - 14 - SEARCH_W;
    }

    private boolean overSearchBox(double mouseX, double mouseY) {
        int sx = searchBoxX();
        int sy = panelY() + panelH() - 19;
        return mouseX >= sx - 1 && mouseX <= sx + SEARCH_W + 1
            && mouseY >= sy - 1 && mouseY <= sy + SEARCH_H + 1;
    }

    // Recuenta apariciones (texto simple, sin comodines) y salta a la primera.
    private void searchRecalc() {
        searchHits.clear();
        searchHitPos = -1;
        String needle = NotebookSearch.normalize(searchText.toString());
        if (needle.isEmpty()) return;
        for (int i = 0; i < rows.size(); i++) {
            Row r = rows.get(i);
            if (r.type == LT.GAP || r.type == LT.SEPARATOR) continue;
            if (NotebookSearch.normalize(r.text).contains(needle)) {
                searchHits.add(i);
            }
        }
        if (!searchHits.isEmpty()) {
            searchHitPos = 0;
            jumpToHit(0);
        }
    }

    private void jumpToHit(int dir) {
        if (searchHits.isEmpty()) return;
        if (dir != 0) {
            searchHitPos = Math.floorMod(searchHitPos + dir, searchHits.size());
            com.eternalcraft.gripeverde.client.audio.UiSounds.scroll();
        }
        int idx = searchHits.get(searchHitPos);
        int cw = contentW();
        int off = 0;
        for (int i = 0; i < idx; i++) off += heightAt(i, cw);
        setScrollTarget(Math.max(0, off - contentH() / 3), false);
    }

    private void drawNibAt(GuiGraphics g, int nx, int ny) {
        int a;
        if (reducedFlashes()) {
            a = 170; // destellos reducidos: tinta quieta
        } else {
            a = 150 + (int)(55 * Math.sin(System.currentTimeMillis() / 170.0));
        }
        a = Math.max(60, Math.min(230, a));
        g.fill(nx + 1, ny, nx + 3, ny + 9, (a << 24) | 0x1A1108);       // caña
        g.fill(nx + 1, ny + 7, nx + 3, ny + 9, (a << 24) | 0x8E6A35);   // punta cargada
    }

    private static String flatten(FormattedCharSequence fcs) {
        StringBuilder sb = new StringBuilder();
        fcs.accept((idx, style, cp) -> { sb.appendCodePoint(cp); return true; });
        return sb.toString();
    }

    /**
     * v0.226.0: cada entrada del diario es su propia hoja rasgada.
     *
     * El cuaderno tiene una hoja grande de fondo, pero lo que el lector queria
     * ver son fragmentos: cada fecha arranca un trozo de papel distinto, mas
     * oscuro y gastado, pegado encima. El recorte y la sombra se derivan del
     * indice de la seccion, asi que cada fragmento cae siempre igual.
     */
    /** v0.227.0: las fechas del diario, para el indice. */
    private void buildDiarySections() {
        java.util.List<Integer> rowIdx = new java.util.ArrayList<>();
        java.util.List<String> labels = new java.util.ArrayList<>();
        for (int i = 0; i < rows.size(); i++) {
            Row r = rows.get(i);
            if (r.type == LT.H1) {
                rowIdx.add(i);
                labels.add(r.text);
            }
        }
        this.diarySectionRows = new int[rowIdx.size()];
        for (int i = 0; i < rowIdx.size(); i++) this.diarySectionRows[i] = rowIdx.get(i);
        this.diarySectionLabels = labels.toArray(new String[0]);
        buildIndexRows();
    }

    /** v0.234.0: meses del calendario, como se escriben en cada idioma. */
    private static final String[][] MONTH_NAMES = {
        {"Enero", "January"}, {"Febrero", "February"}, {"Marzo", "March"}, {"Abril", "April"},
        {"Mayo", "May"}, {"Junio", "June"}, {"Julio", "July"}, {"Agosto", "August"},
        {"Septiembre", "September"}, {"Octubre", "October"}, {"Noviembre", "November"},
        {"Diciembre", "December"}
    };

    /** v0.234.0: mes de una fecha del diario (-1 si no se reconoce). */
    private static int monthOf(String label) {
        if (label == null) return -1;
        for (int i = 0; i < MONTH_NAMES.length; i++) {
            if (label.contains(MONTH_NAMES[i][0]) || label.contains(MONTH_NAMES[i][1])) return i;
        }
        return -1;
    }

    /**
     * v0.234.0: el indice deja de ser una lista suelta de fechas. Cada mes
     * aparece una vez, en mayuscula de diario, y sus dias cuelgan debajo con
     * sangria; asi se lee de un vistazo cuanto duro cada tramo del brote.
     */
    private void buildIndexRows() {
        boolean english = isEnglishSelected();
        int n = this.diarySectionLabels.length;
        java.util.List<Integer> sec = new java.util.ArrayList<>();
        java.util.List<String> lab = new java.util.ArrayList<>();
        java.util.List<Boolean> head = new java.util.ArrayList<>();
        int lastMonth = -2;
        for (int i = 0; i < n; i++) {
            int m = monthOf(this.diarySectionLabels[i]);
            if (m >= 0 && m != lastMonth) {
                sec.add(-1);
                lab.add(MONTH_NAMES[m][english ? 1 : 0]);
                head.add(Boolean.TRUE);
                lastMonth = m;
            }
            sec.add(i);
            lab.add(this.diarySectionLabels[i]);
            head.add(Boolean.FALSE);
        }
        this.indexRowSection = new int[sec.size()];
        for (int i = 0; i < sec.size(); i++) this.indexRowSection[i] = sec.get(i);
        this.indexRowLabel = lab.toArray(new String[0]);
        this.indexRowIsMonth = new boolean[head.size()];
        for (int i = 0; i < head.size(); i++) this.indexRowIsMonth[i] = head.get(i);
    }

    /**
     * v0.227.0: hoja de indice. Se abre desde el pie del diario y lista las
     * fechas; pulsar una lleva la pluma a esa entrada y cierra el indice.
     */
    /** v0.229.0: seccion que se esta leyendo (-1 si ninguna). */
    private int currentDiarySection(int probeY) {
        if (this.diarySectionRows.length == 0) return -1;
        int cw = contentW();
        int cur = -1;
        int off = 0;
        for (int s = 0; s < this.diarySectionRows.length; s++) {
            if (s > 0) {
                int from = this.diarySectionRows[s - 1];
                for (int i = from; i < this.diarySectionRows[s]; i++) off += heightAt(i, cw);
            }
            if (off <= probeY) cur = s; else break;
        }
        return cur;
    }

    /**
     * v0.231.0: geometria del indice en un solo sitio. Dibujo, puntero y rueda
     * tienen que medir la misma hoja, o el clic cae donde no toca.
     */
    private int indexWidth() {
        return Math.max(80, Math.min(240, panelW() - 40));
    }

    private int indexX() {
        return panelX() + (panelW() - indexWidth()) / 2;
    }

    private int indexY() {
        return panelY() + 40;
    }

    private int indexRowsTotal() {
        return this.indexRowLabel.length;
    }

    private int indexShownRows() {
        return Math.min(indexRowsTotal(), INDEX_MAX_ROWS);
    }

    /** v0.231.0: doce fechas como tope; si el panel es bajo, manda el panel. */
    private int indexHeight() {
        // 26 px de cabecera y filete + 6 de aire al pie: con 32 por fila la
        // duodécima fecha entra entera antes del desgarro inferior.
        int natural = indexShownRows() * INDEX_LINE_H + 32;
        int limit = panelH() - 60;
        return Math.max(INDEX_LINE_H + 30, Math.min(natural, limit));
    }

    private int indexVisibleRows() {
        return Math.max(1, Math.min(indexShownRows(), (indexHeight() - 30) / INDEX_LINE_H));
    }

    private int indexMaxScroll() {
        return Math.max(0, indexRowsTotal() - indexVisibleRows());
    }

    private int indexClampedScroll() {
        return Math.max(0, Math.min(this.indexScroll, indexMaxScroll()));
    }

    private boolean overIndex(double mx, double my) {
        if (!this.diaryMode || !this.indexOpen) return false;
        int x = indexX(), y = indexY(), w = indexWidth(), h = indexHeight();
        return mx >= x && mx <= x + w && my >= y && my <= y + h;
    }

    /** v0.231.0: al abrir el indice queda centrado en la entrada que se lee. */
    private void toggleIndex() {
        this.indexOpen = !this.indexOpen;
        // v0.258.0: el indice suena a hoja que se cae, como las lentes de la
        // portada; abrir y cerrar el mismo cuaderno no es mudo.
        try {
            com.eternalcraft.gripeverde.client.audio.UiSounds.playCustom(
                com.eternalcraft.gripeverde.client.audio.ModSounds.UI_PAPER_FALL.get(), 0.28f, 1.02f);
        } catch (Throwable ignored) {
        }
        if (!this.indexOpen) return;
        int current = currentDiarySection(scrollY + 24);
        int rowOf = -1;
        for (int i = 0; i < this.indexRowSection.length; i++) {
            if (!this.indexRowIsMonth[i] && this.indexRowSection[i] == current) { rowOf = i; break; }
        }
        if (rowOf < 0) {
            this.indexScroll = 0;
        } else {
            this.indexScroll = Math.max(0,
                Math.min(indexMaxScroll(), rowOf - indexVisibleRows() / 2));
        }
    }

    private void drawIndexOverlay(GuiGraphics g, int px, int py, int pw, int ph, int mouseX, int mouseY) {
        if (!this.diaryMode || !this.indexOpen || this.diarySectionLabels.length == 0) return;
        int rowsN = indexRowsTotal();
        int lineH = INDEX_LINE_H;
        int w = indexWidth();
        int h = indexHeight();
        int x = indexX();
        int y = indexY();
        this.indexScroll = indexClampedScroll();
        int visible = indexVisibleRows();
        com.eternalcraft.gripeverde.client.render.PaperTexture.drawTornSheet(
            g, x, y, w, h,
            com.eternalcraft.gripeverde.client.render.PaperTexture.PaperKind.LEDGER);
        boolean english = isEnglishSelected();
        // v0.262.0: el indice dice cuantos dias lleva el cuaderno.
        int days = this.diarySectionLabels.length;
        String head = (english ? "Index of days" : "Indice de dias")
            + (days > 0 ? "  ·  " + days : "");
        // v0.290.0: y cuantos de esos dias ya se leyeron en esta sesion.
        int seen = 0;
        for (int d : seenDays) if (d >= 0 && d < days) seen++;
        if (seen > 0) head += english ? "  ·  " + seen + " read" : "  ·  " + seen + " leidos";
        head = DiaryTypography.fitString(this.font, head, w - 24);
        g.drawString(this.font, head, x + (w - DiaryTypography.width(this.font, head)) / 2, y + 8,
            DiaryChrome.INK_TITLE, false);
        DiaryChrome.drawInkDivider(g, x + 12, y + 22, w - 24);
        int current = currentDiarySection(scrollY + 24);
        // v0.290.0: se anota el dia que se esta leyendo para marcarlo en el indice.
        if (current >= 0) seenDays.add(current);
        int hovered = indexRowAt(mouseX, mouseY, px, py, pw, ph);
        for (int i = 0; i < visible; i++) {
            int idx = i + this.indexScroll;
            if (idx >= rowsN) break;
            int lineY = y + 28 + i * lineH;
            boolean month = this.indexRowIsMonth[idx];
            int section = this.indexRowSection[idx];
            if (idx == hovered && !month) {
                g.fill(x + 8, lineY - 2, x + w - 8, lineY + lineH - 3,
                    DiaryTheme.withAlpha(0x008E6A35, 40));
            }
            String label = labelAt(idx);
            if (month) {
                // v0.234.0: cabecera de mes, con su raya a lapiz debajo.
                g.drawString(this.font, label, x + 12, lineY, DiaryChrome.INK_TITLE, false);
                DiaryChrome.drawPencilRule(g, x + 12, lineY + 10,
                    Math.min(w - 26, DiaryTypography.width(this.font, label) + 6),
                    x * 31 + idx);
                continue;
            }
            if (section == current) {
                // v0.229.0: la entrada que se esta leyendo lleva su raya al lado.
                g.fill(x + 6, lineY + 3, x + 10, lineY + 4,
                    DiaryTheme.withAlpha(0x005C0A08, 170));
            } else if (seenDays.contains(section)) {
                // v0.290.0: los dias ya leidos dejan su punto.
                g.fill(x + 7, lineY + 3, x + 10, lineY + 5,
                    DiaryTheme.withAlpha(0x006B5533, 130));
            }
            g.drawString(this.font, label, x + 18, lineY,
                section == current ? DiaryChrome.INK_TITLE : DiaryChrome.INK_FLAVOR, false);
        }
        // v0.231.0: las fechas que no caben dejan su marca al costado de la hoja.
        int maxS = indexMaxScroll();
        if (maxS > 0) {
            int trackTop = y + 26;
            int trackH = visible * lineH + 2;
            g.fill(x + w - 7, trackTop, x + w - 6, trackTop + trackH,
                DiaryTheme.withAlpha(0x006B5533, 70));
            int thumbH = Math.max(8, trackH * visible / rowsN);
            int thumbY = trackTop + (trackH - thumbH) * this.indexScroll / maxS;
            g.fill(x + w - 8, thumbY, x + w - 5, thumbY + thumbH,
                DiaryTheme.withAlpha(0x00704621, 180));
        }
    }

    /** v0.227.0: fila del indice bajo el puntero (-1 si ninguna). */
    private int indexRowAt(double mouseX, double mouseY, int px, int py, int pw, int ph) {
        if (!this.diaryMode || !this.indexOpen || this.diarySectionLabels.length == 0) return -1;
        int w = indexWidth();
        int h = indexHeight();
        int x = indexX();
        int y = indexY();
        int visible = indexVisibleRows();
        if (mouseX < x || mouseX >= x + w || mouseY < y + 28
                || mouseY >= y + 28 + visible * INDEX_LINE_H) return -1;
        int row = (int) ((mouseY - (y + 28)) / INDEX_LINE_H);
        if (row < 0 || row >= visible) return -1;
        int idx = row + indexClampedScroll();
        if (idx < 0 || idx >= indexRowsTotal()) return -1;
        if (this.indexRowIsMonth[idx]) return -1;
        return this.indexRowSection[idx];
    }

    /** v0.234.0: rotulo de una fila del indice, ya recortado al ancho de la hoja. */
    private String labelAt(int rowIdx) {
        int textW = indexWidth() - (indexMaxScroll() > 0 ? 34 : 30);
        return DiaryTypography.fitString(this.font, this.indexRowLabel[rowIdx], textW);
    }

    private void jumpToDiarySection(int section) {
        if (section < 0 || section >= this.diarySectionRows.length) return;
        int rowIdx = this.diarySectionRows[section];
        int cw = contentW();
        int off = 0;
        for (int i = 0; i < rowIdx; i++) off += heightAt(i, cw);
        setScrollTarget(Math.max(0, off - 6), false);
        this.indexOpen = false;
    }

    private void drawDiaryScraps(GuiGraphics g, int cx, int cy, int cw, int ch) {
        int n = rows.size();
        if (n == 0) return;
        ensureRowHeights(cw);
        int[] heights = this.rowHeightCache;
        if (heights.length != n) return;

        int top = cy - scrollY;
        int start = 0;
        for (int i = 0; i <= n; i++) {
            boolean boundary = (i == n) || (i > 0 && rows.get(i).type == LT.H1);
            if (!boundary) {
                continue;
            }
            if (i > start) {
                int sectionTop = top;
                int sectionH = 0;
                for (int k = start; k < i; k++) sectionH += heights[k];
                if (sectionTop + sectionH >= cy - 10 && sectionTop <= cy + ch + 10) {
                    int seed = start * 31 + i;
                    int inset = 1 + Math.floorMod(seed, 5);
                    int sx = cx - 4 + inset;
                    int sw = Math.max(24, cw + 8 - inset * 2);
                    int sy = sectionTop - 6;
                    int sh = Math.max(12, sectionH + 12);
                    // Sombra corta: el fragmento se apoya sobre la hoja grande.
                    g.fill(sx + 3, sy + sh - 2, sx + sw + 3, sy + sh + 1,
                        DiaryTheme.withAlpha(0x001A1108, 26));
                    com.eternalcraft.gripeverde.client.render.PaperTexture.drawTornSheet(
                        g, sx, sy, sw, sh,
                        com.eternalcraft.gripeverde.client.render.PaperTexture.PaperKind.LEDGER);
                }
                for (int k = start; k < i; k++) top += heights[k];
            }
            start = i;
        }
    }

    private void renderRow(GuiGraphics g, Row row, int x, int y, int maxW) {
        if (row.type == LT.GAP) return;

        if (row.type == LT.SEPARATOR) {
            if (this.diaryMode) {
                // v0.221.0: entre fragmento y fragmento, el papel esta roto.
                com.eternalcraft.gripeverde.client.render.PaperTexture.drawTornSeam(
                    g, x + 8, y + 6, Math.max(20, maxW - 16), row.hashCode());
                return;
            }
            int lineY = y + 5;
            int sepX1 = x + 20;
            int sepX2 = x + maxW - 20;
            int sepCx = (sepX1 + sepX2) / 2;
            int sepMid = (sepX1 + sepX2) / 2;
            int inkSep = DiaryTheme.withAlpha(DiaryTheme.BRONZE, 110);
            // Left line with fade
            g.fillGradient(sepX1, lineY, sepMid - 6, lineY + 1,
                DiaryTheme.withAlpha(DiaryTheme.BRONZE, 20), inkSep);
            // Right line with fade
            g.fillGradient(sepMid + 6, lineY, sepX2, lineY + 1,
                inkSep, DiaryTheme.withAlpha(DiaryTheme.BRONZE, 20));
            // Central lozenge (diamond 5x5)
            int lz = DiaryTheme.withAlpha(DiaryTheme.BRONZE, 160);
            g.fill(sepCx,     lineY - 2, sepCx + 1, lineY - 1, lz);
            g.fill(sepCx - 1, lineY - 1, sepCx + 2, lineY,     lz);
            g.fill(sepCx - 2, lineY,     sepCx + 3, lineY + 1, lz);
            g.fill(sepCx - 1, lineY + 1, sepCx + 2, lineY + 2, lz);
            g.fill(sepCx,     lineY + 2, sepCx + 1, lineY + 3, lz);
            return;
        }

        // v0.223.0: en el diario la fecha no lleva capitular: se escribe entera,
        // en tinta oscura, y debajo va el subrayado a lapiz con su mancha.
        if (this.diaryMode && row.type == LT.H1) {
            int dateLh = lineHeightFor(LT.H1);
            List<FormattedCharSequence> wrapped = row.whole.of(this.font, row.text, Math.max(20, maxW));
            int ly = y;
            for (FormattedCharSequence fcs : wrapped) {
                g.drawString(this.font, fcs, x, ly, DiaryChrome.INK_TITLE, false);
                ly += dateLh;
            }
            int ruleW = Math.min(maxW, Math.max(24, DiaryTypography.width(this.font, row.text) + 6));
            DiaryChrome.drawPencilRule(g, x, ly - 6, ruleW, row.hashCode());
            DiaryChrome.drawInkBlot(g, x + 1, ly - 9, 1, true);
            return;
        }

        int color = switch (row.type) {
            case H1     -> DiaryTheme.AMBER_FLAME;
            case H2     -> DiaryTheme.SEPIA_LIGHT;
            case BULLET -> DiaryTheme.INK_FADED;
            case BOLD   -> DiaryTheme.AMBER_WARM;
            default     -> DiaryTheme.INK;
        };

        int indent = (row.type == LT.BULLET) ? 10 : 0;
        int lh = lineHeightFor(row.type);

        if (row.type == LT.BULLET) {
            // v0.228.0: en el diario la vineta es una raya corta de pluma: la
            // nota al margen no es un punto de lista, es algo anotado al costado.
            if (this.diaryMode) {
                g.fill(x + indent, y + 4, x + indent + 5, y + 5,
                    DiaryTheme.withAlpha(0x006B5533, 170));
                g.fill(x + indent + 2, y + 5, x + indent + 6, y + 6,
                    DiaryTheme.withAlpha(0x006B5533, 90));
            } else {
                g.drawString(this.font, "\u2022 ", x + indent, y, color, false);
            }
            int prefixW = DiaryChrome.widthCached(this.font, "\u2022 ");
            int available = Math.max(20, maxW - indent - prefixW);
            List<FormattedCharSequence> wrapped = row.whole.of(this.font, row.text, available);
            int ly = y;
            for (FormattedCharSequence fcs : wrapped) {
                g.drawString(this.font, fcs, x + indent + prefixW, ly, color, false);
                ly += lh;
            }
        } else if (row.type == LT.H1 && row.text.length() > 1) {
            // Drop cap: first letter drawn larger in dark ink
            String firstLetter = row.text.substring(0, 1);
            String rest = row.text.substring(1);
            int capColor = DiaryTheme.INK;

            // Nota al margen: asterisco decorativo a la izquierda del H1
            int marginColor = DiaryTheme.withAlpha(DiaryTheme.BRONZE, 180);
            g.drawString(this.font, "*", x + indent - 10, y + 4, marginColor, false);

            g.pose().pushPose();
            float capScale = 1.6f;
            g.pose().translate(x + indent, y - 1, 0);
            g.pose().scale(capScale, capScale, 1f);
            g.drawString(this.font, firstLetter, 0, 0, capColor, false);
            g.pose().popPose();

            int capW = (int)(this.font.width(firstLetter) * capScale) + 2;
            int available = Math.max(20, maxW - indent - capW);
            List<FormattedCharSequence> wrapped = row.body.of(this.font, rest, available);
            int ly = y;
            for (int wi = 0; wi < wrapped.size(); wi++) {
                int lx = (wi == 0) ? x + indent + capW : x + indent;
                g.drawString(this.font, wrapped.get(wi), lx, ly, color, false);
                ly += lh;
            }
        } else {
            int available = Math.max(20, maxW - indent);
            List<FormattedCharSequence> wrapped = row.whole.of(this.font, row.text, available);
            int ly = y;
            for (FormattedCharSequence fcs : wrapped) {
                g.drawString(this.font, fcs, x + indent, ly, color, false);
                if (this.diaryMode && row.type == LT.STRIKE) {
                    // v0.221.0: lo tachado se cruza con dos trazos de pluma.
                    DiaryChrome.drawStrike(g, x + indent - 1, ly,
                        Math.min(available, DiaryTypography.width(this.font, fcs) + 2), LINE_H);
                }
                ly += lh;
            }
            if (this.diaryMode && row.type == LT.H1) {
                // v0.221.0: la fecha se subraya a lapiz y deja su mancha al margen.
                int ruleW = Math.min(maxW, DiaryTypography.width(this.font, row.text) + 6);
                DiaryChrome.drawPencilRule(g, x, y + H1_LINE_H - 4, ruleW, row.hashCode());
                DiaryChrome.drawInkBlot(g, x + 1, y + 5, 1, true);
            }
        }
    }

    private long lastScrollSoundMs = 0L;

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        if (button == 0) this.draggingScrollbar = false;
        // The index is a modal sheet: outside clicks close it, never activate
        // the footer, search field or scrollbar underneath.
        if (this.diaryMode && this.indexOpen) {
            if (button != 0) return true;
            if (overIndex(mouseX, mouseY)) {
                int row = indexRowAt(mouseX, mouseY, panelX(), panelY(), panelW(), panelH());
                if (row >= 0) jumpToDiarySection(row);
            } else this.indexOpen = false;
            return true;
        }
        if (button == 0 && overFolio(mouseX, mouseY)) {
            scrollToTopOrBottom(false);
            return true;
        }
        // v0.29.0: tocar la lupa le da la palabra (y no propaga el gesto).
        if (button == 0 && overSearchBox(mouseX, mouseY)) {
            openSearchWithLastQuery();
            return true;
        }
        if (button == 0 && overScrollbar(mouseX, mouseY)) {
            this.draggingScrollbar = true;
            int thumbTop = scrollbarTop();
            int thumbHeight = scrollbarHeight();
            this.scrollbarGrabY = mouseY >= thumbTop && mouseY < thumbTop + thumbHeight
                ? mouseY - thumbTop : thumbHeight / 2.0;
            if (mouseY < thumbTop || mouseY >= thumbTop + thumbHeight) setScrollFromMouse(mouseY);
            return true;
        }
        if (button == 0 && !DiaryChrome.overAnyWidget(this, mouseX, mouseY)) {
            // v0.27.0: un gesto del lector y la pluma termina de golpe.
            this.penActive = false;
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    @Override
    public boolean mouseDragged(double mouseX, double mouseY, int button, double dragX, double dragY) {
        if (this.draggingScrollbar && button == 0) {
            setScrollFromMouse(mouseY);
            return true;
        }
        return super.mouseDragged(mouseX, mouseY, button, dragX, dragY);
    }

    @Override
    public boolean mouseReleased(double mouseX, double mouseY, int button) {
        if (this.draggingScrollbar && button == 0) {
            this.draggingScrollbar = false;
            return true;
        }
        return super.mouseReleased(mouseX, mouseY, button);
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double delta) {
        if (!Double.isFinite(delta) || delta == 0 || !Double.isFinite(mouseX) || !Double.isFinite(mouseY)) return false;
        // v0.231.0: con la hoja de indice abierta, la rueda recorre las fechas.
        // El diario de detras no se mueve y el gesto no se filtra a la pantalla.
        if (this.diaryMode && this.indexOpen) {
            if (!overIndex(mouseX, mouseY)) return true;
            int max = indexMaxScroll();
            if (max > 0) {
                int before = this.indexScroll;
                this.indexScroll = Math.max(0,
                    Math.min(max, before - (int) Math.signum(delta) * 2));
                if (this.indexScroll != before) {
                    long now = net.minecraft.Util.getMillis();
                    if (now - lastScrollSoundMs > 200L) {
                        com.eternalcraft.gripeverde.client.audio.UiSounds.scroll();
                        lastScrollSoundMs = now;
                    }
                }
            }
            return true;
        }
        if (mouseX < contentX() || mouseX >= contentX() + contentW()
                || mouseY < contentY() || mouseY >= contentY() + contentH()) {
            return super.mouseScrolled(mouseX, mouseY, delta);
        }
        // v0.182.0: sin cronica que recorrer, la rueda no hace ruido ni se queda el gesto.
        if (this.maxScroll <= 0) {
            return super.mouseScrolled(mouseX, mouseY, delta);
        }
        double before = this.targetScrollY;
        scrollBy((int)(-Math.signum(delta) * SCROLL_SPD));
        if (Math.abs(before - this.targetScrollY) < 0.1D) {
            return true;
        }
        // Sonido de pagina: throttle 200ms entre scrolls consecutivos
        long now = net.minecraft.Util.getMillis();
        if (now - lastScrollSoundMs > 200L) {
            com.eternalcraft.gripeverde.client.audio.UiSounds.scroll();
            lastScrollSoundMs = now;
        }
        return true;
    }

    @Override
    public boolean charTyped(char codePoint, int modifiers) {
        if (this.diaryMode && this.indexOpen) return true;
        // v0.29.0: con la lupa abierta, toda letra es pregunta.
        if (searchOpen && searchText.length() < SEARCH_MAX
                && (Character.isLetterOrDigit(codePoint) || codePoint == ' '
                || codePoint == '-' || codePoint == '.' )) {
            searchText.append(codePoint);
            searchRecalc();
            lastQuery = searchText.toString();
            return true;
        }
        return super.charTyped(codePoint, modifiers);
    }

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (this.diaryMode && this.indexOpen) {
            if (keyCode == GLFW.GLFW_KEY_ESCAPE) {
                this.indexOpen = false;
                return true;
            }
            int step = switch (keyCode) {
                case GLFW.GLFW_KEY_UP -> -1;
                case GLFW.GLFW_KEY_DOWN -> 1;
                case GLFW.GLFW_KEY_PAGE_UP -> -indexVisibleRows();
                case GLFW.GLFW_KEY_PAGE_DOWN -> indexVisibleRows();
                case GLFW.GLFW_KEY_HOME -> -indexMaxScroll();
                case GLFW.GLFW_KEY_END -> indexMaxScroll();
                default -> 0;
            };
            if (step != 0) {
                this.indexScroll = Math.max(0, Math.min(indexMaxScroll(), this.indexScroll + step));
                return true;
            }
            return true;
        }
        // v0.29.0: la lupa manda mientras esta abierta.
        if (searchOpen) {
            if (keyCode == GLFW.GLFW_KEY_ESCAPE) {
                // La cruz la cierra y la bitacora olvida la pregunta.
                closeSearch();
                return true;
            }
            if (keyCode == GLFW.GLFW_KEY_ENTER || keyCode == GLFW.GLFW_KEY_KP_ENTER) {
                jumpToHit(hasShiftDown() ? -1 : 1);
                return true;
            }
            if (keyCode == GLFW.GLFW_KEY_BACKSPACE) {
                if (searchText.length() > 0) {
                    searchText.setLength(searchText.length() - 1);
                    searchRecalc();
                    lastQuery = searchText.toString();
                }
                return true;
            }
            if (keyCode == GLFW.GLFW_KEY_UP || keyCode == GLFW.GLFW_KEY_DOWN
                    || keyCode == GLFW.GLFW_KEY_PAGE_UP || keyCode == GLFW.GLFW_KEY_PAGE_DOWN
                    || keyCode == GLFW.GLFW_KEY_HOME || keyCode == GLFW.GLFW_KEY_END) return true;
        } else if (keyCode == GLFW.GLFW_KEY_SLASH && modifiers == 0) {
            openSearchWithLastQuery();
            return true;
        }
        switch (keyCode) {
            case GLFW.GLFW_KEY_UP        -> { scrollByWithSound(-SCROLL_SPD);     return true; }
            case GLFW.GLFW_KEY_DOWN      -> { scrollByWithSound( SCROLL_SPD);     return true; }
            case GLFW.GLFW_KEY_PAGE_UP   -> { scrollByWithSound(-contentH() / 2); return true; }
            case GLFW.GLFW_KEY_PAGE_DOWN -> { scrollByWithSound( contentH() / 2); return true; }
            case GLFW.GLFW_KEY_HOME      -> { scrollToTopOrBottom(false); return true; }
            case GLFW.GLFW_KEY_END       -> { scrollToTopOrBottom(true);  return true; }
            case GLFW.GLFW_KEY_ESCAPE    -> {
                // v0.262.0: con el indice abierto, Esc lo cierra a el y no la
                // hoja entera: antes se salia del cuaderno sin querer.
                if (this.diaryMode && this.indexOpen) {
                    this.indexOpen = false;
                    return true;
                }
                this.onClose();
                return true;
            }
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    @Override public boolean isPauseScreen()    { return false; }
    @Override public boolean shouldCloseOnEsc() { return false; }

    @Override
    public void onClose() {
        // v0.386.0: era la unica hoja que se cerraba en silencio; la casa suena
        // a puerta siempre.
        try {
            com.eternalcraft.gripeverde.client.audio.UiSounds.back();
        } catch (Throwable ignored) {
        }
        if (this.diaryMode) lastScrollY = (int) Math.round(this.targetScrollY);
        else lastVersionsScrollY = (int) Math.round(this.targetScrollY);
        if (this.minecraft != null) this.minecraft.setScreen(this.parent);
    }

    @Override
    public void removed() {
        this.draggingScrollbar = false;
        super.removed();
    }

    // Rotating titles for the changelog screen, localized so an English client
    // does not open a Spanish chronicle title.
    private static final String[] CHANGELOG_TITLES_ES = {
        "Historial de Cambios",
        "Cronicas del Cronista",
        "Bitacora de la Ciudad",
        "Diario del Superviviente",
        "Registro de Noches"
    };
    private static final String[] CHANGELOG_TITLES_EN = {
        "Change History",
        "The Chronicler's Notes",
        "City Ledger",
        "Survivor's Journal",
        "Register of Nights"
    };
    private static final java.util.Random CHANGELOG_RNG = new java.util.Random();

    private static String pickChangelogTitle() {
        boolean english = com.eternalcraft.gripeverde.client.lore.Discoveries.isEnglish();
        String[] pool = english ? CHANGELOG_TITLES_EN : CHANGELOG_TITLES_ES;
        return pool[CHANGELOG_RNG.nextInt(pool.length)];
    }
}
