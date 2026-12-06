package com.eternalcraft.gripeverde.client.render;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractSelectionList;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.multiplayer.resolver.ServerAddress;
import net.minecraft.network.chat.Component;
import com.eternalcraft.gripeverde.client.render.DiaryTypography;


/**
 * Helpers cosmeticos compartidos por todas las pantallas Diary.
 *
 * Centraliza:
 *  - paleta canonica de tinta / sombra / metales
 *  - sistema de paneles, tarjetas, separadores y capsulas de estado
 *  - scrollbars, sombras y pequenas piezas de interfaz reutilizables
 */
public final class DiaryChrome {

    private DiaryChrome() {}

    // ── Paleta canonica ─────────────────────────────────────────────────────
    public static final int INK_TITLE     = 0xFF241608;
    public static final int INK_SUBTITLE  = 0xFF654025;
    public static final int INK_FLAVOR    = 0xF0604028;
    public static final int INK_DIVIDER   = 0x7A422810;
    public static final int OVERLAY_COL   = 0x5E000000;

    public static final int STEEL_MID   = 0xFF9A9EA8;
    public static final int STEEL_NEAR  = 0xFFA6AAB4;
    public static final int STEEL_DEEP  = 0xFF5E626C;
    public static final int STEEL_EDGE  = 0xFF464A52;
    public static final int PLAGUE      = 0xFF6A8A48;


    // ── Interpolacion / reveal ──────────────────────────────────────────────
    public static float reveal(long openedAtMs, long durationMs) {
        if (openedAtMs <= 0L || durationMs <= 0L) return 1f;
        long elapsed = Math.max(0L, System.currentTimeMillis() - openedAtMs);
        if (elapsed >= durationMs) return 1f;
        float t = elapsed / (float) durationMs;
        return 1f - (float) Math.pow(1f - t, 3);
    }

    public static int fadeColor(int color, float factor) {
        factor = Math.max(0f, Math.min(1f, factor));
        int a = (int) (((color >>> 24) & 0xFF) * factor);
        return (a << 24) | (color & 0x00FFFFFF);
    }

    public static int lerpColor(int colorA, int colorB, float t) {
        t = Math.max(0f, Math.min(1f, t));
        int a = lerpChannel((colorA >>> 24) & 0xFF, (colorB >>> 24) & 0xFF, t);
        int r = lerpChannel((colorA >>> 16) & 0xFF, (colorB >>> 16) & 0xFF, t);
        int g = lerpChannel((colorA >>> 8) & 0xFF, (colorB >>> 8) & 0xFF, t);
        int b = lerpChannel(colorA & 0xFF, colorB & 0xFF, t);
        return (a << 24) | (r << 16) | (g << 8) | b;
    }

    private static int lerpChannel(int a, int b, float t) {
        return (int) (a + (b - a) * t);
    }

    // ── Divisor horizontal con fade + rombo central ─────────────────────────
    /**
     * v0.221.0: mancha de tinta. Un nucleo, dos brazos y una gota aparte: lo
     * justo para que parezca que la pluma se detuvo demasiado tiempo.
     */
    public static void drawInkBlot(GuiGraphics gfx, int cx, int cy, int size, boolean dark) {
        int core = dark ? DiaryTheme.withAlpha(0x001A1108, 150) : DiaryTheme.withAlpha(0x006B5533, 90);
        int soft = dark ? DiaryTheme.withAlpha(0x001A1108, 60) : DiaryTheme.withAlpha(0x006B5533, 40);
        gfx.fill(cx - size, cy, cx + size, cy + 1, core);
        gfx.fill(cx - size / 2, cy - 1, cx + size / 2, cy + 2, core);
        gfx.fill(cx - size - 1, cy + 1, cx - size / 2, cy + 2, soft);
        gfx.fill(cx + size / 2, cy + 1, cx + size + 1, cy + 2, soft);
        gfx.fill(cx + size + 1, cy + 2, cx + size + 2, cy + 3, soft);
    }

    /**
     * v0.221.0: subrayado de lapiz. Trazo con huecos y un segundo renglon
     * torcido debajo, como quien repasa sin levantar la mano.
     */
    public static void drawPencilRule(GuiGraphics gfx, int x, int y, int w, int seed) {
        int col = DiaryTheme.withAlpha(0x00422810, 120);
        int faint = DiaryTheme.withAlpha(0x00422810, 70);
        int offset = 0;
        int i = 0;
        while (offset < w) {
            int step = 4 + Math.floorMod(seed + i * 0x5BD1E995, 7);
            int len = Math.min(w - offset, step);
            int dy = Math.floorMod(seed + i * 40503, 3) == 0 ? 1 : 0;
            gfx.fill(x + offset, y + dy, x + offset + len, y + dy + 1, i % 3 == 2 ? faint : col);
            offset += len + 1;
            i++;
        }
        gfx.fill(x + 2, y + 3, x + Math.max(4, w - 3), y + 4, faint);
    }

    /** v0.221.0: tachadura: dos trazos que cruzan el renglon. */
    public static void drawStrike(GuiGraphics gfx, int x, int y, int w, int lineH) {
        int col = DiaryTheme.withAlpha(0x001A1108, 130);
        int mid = y + lineH / 2;
        gfx.fill(x, mid, x + w, mid + 1, col);
        gfx.fill(x + 1, mid - 1, x + w - 1, mid, DiaryTheme.withAlpha(0x001A1108, 70));
    }

    /**
     * v0.263.0: lee una direccion escrita a mano y la devuelve en dos partes,
     * "anfitrion: equis · puerto: 25565". Si no hay puerto escrito, se asume el
     * de siempre. Sirve para el pie de los campos de direccion.
     */
    public static String addressReadout(String raw, boolean english) {
        if (!looksLikeAddress(raw)) return "";
        ServerAddress address = ServerAddress.parseString(raw.trim());
        return (english ? "host: " : "anfitrion: ") + address.getHost()
            + "  ·  " + (english ? "port: " : "puerto: ") + address.getPort();
    }

    /** Sintaxis vanilla (IPv4, DNS/IDN e IPv6); no consulta DNS ni abre sockets. */
    public static boolean looksLikeAddress(String raw) {
        if (raw == null) return false;
        String ip = raw.trim();
        if (ip.isEmpty()) return false;
        for (int i = 0; i < ip.length(); i++) {
            char c = ip.charAt(i);
            if (Character.isWhitespace(c) || Character.isSpaceChar(c) || Character.isISOControl(c)) {
                return false;
            }
        }
        return ServerAddress.isValidAddress(ip);
    }

    public static void drawRegistryTag(GuiGraphics gfx, int panelX, int panelY, int panelW,
                                       int panelH, String regCode) {
        if (panelW < 330) return; // paneles muy chicos: se omite para no chocar
        drawRegistryTagAt(gfx, panelX + panelW - 66, panelY + 6, regCode);
    }


    public static void drawRegistryTagLeft(GuiGraphics gfx, int panelX, int panelY, String regCode) {
        drawRegistryTagAt(gfx, panelX + 8, panelY + 6, regCode);
    }


    public static void drawRegistryTagAt(GuiGraphics gfx, int x, int y, String regCode) {
        int w = 58;
        int h = 13;

        // Base de acero cepillado.
        // v0.189.0: eran trece rellenos de una fila cada uno para simular el
        // cepillado; con la base y dos lineas de brillo se ve igual.
        gfx.fill(x + 1, y + 1, x + w - 1, y + h - 1, STEEL_MID);
        gfx.fill(x + 1, y + 2, x + w - 1, y + 3, STEEL_MID + 4);
        gfx.fill(x + 1, y + h - 4, x + w - 1, y + h - 3, STEEL_MID - 2);
        // borde
        gfx.fill(x, y, x + w, y + 1, STEEL_EDGE);
        gfx.fill(x, y + h - 1, x + w, y + h, STEEL_EDGE);
        gfx.fill(x, y, x + 1, y + h, STEEL_EDGE);
        gfx.fill(x + w - 1, y, x + w, y + h, STEEL_EDGE);
        // biseles interiores
        gfx.fill(x + 1, y + 1, x + w - 1, y + 2, STEEL_NEAR);
        gfx.fill(x + 1, y + h - 2, x + w - 1, y + h - 1, STEEL_DEEP);
        // marca de cuarentena (verde plaga) en el borde izquierdo
        gfx.fill(x + 1, y + 2, x + 2, y + h - 2, PLAGUE);
        // remaches
        gfx.fill(x + 4, y + 2, x + 6, y + 4, STEEL_DEEP);
        gfx.fill(x + w - 6, y + 2, x + w - 4, y + 4, STEEL_DEEP);
        // texto del registro
        int tw = gfx.drawString(Minecraft.getInstance().font, regCode, x + 2, y + 3,
                DiaryTheme.withAlpha(0x002A2620, 235), false);
        gfx.fill(x + 2 + tw + 2, y + 4, x + 2 + tw + 4, y + 5, STEEL_EDGE);
    }

    /**
     * v0.195.0: traducciones de pantalla memorizadas.
     *
     * Las cabeceras de las pantallas resolvian su `Component.translatable(...)
     * .getString()` en cada cuadro, y eso arma un componente y recorre la tabla
     * de la lengua sesenta veces por segundo para el mismo texto. Aca se guarda
     * el resultado y se tira entero cuando cambia la lengua elegida, asi que
     * nunca queda una traduccion vieja.
     */
    private static String cachedLangCode;
    private static final java.util.HashMap<String, String> TRANSLATION_CACHE = new java.util.HashMap<>();

    public static String tr(String key) {
        net.minecraft.client.Minecraft mc = net.minecraft.client.Minecraft.getInstance();
        String code = "";
        try {
            if (mc != null && mc.getLanguageManager() != null) {
                code = mc.getLanguageManager().getSelected();
            }
        } catch (Throwable ignored) {}
        if (!code.equals(cachedLangCode)) {
            cachedLangCode = code;
            TRANSLATION_CACHE.clear();
            FIT_CACHE.clear();
            WIDTH_CACHE.clear();
        }
        String value = TRANSLATION_CACHE.get(key);
        if (value == null) {
            value = Component.translatable(key).getString();
            if (TRANSLATION_CACHE.size() > 512) TRANSLATION_CACHE.clear();
            TRANSLATION_CACHE.put(key, value);
        }
        return value;
    }

    /** Igual que {@link #tr(String)} pero recortado al ancho pedido. */
    public static String trFit(String key, net.minecraft.client.gui.Font font, int maxWidth) {
        return fitCached(font, tr(key), maxWidth);
    }

    public static void drawInkDivider(GuiGraphics gfx, int x, int y, int w) {
        int fade = Math.max(8, w / 6);
        int cx   = x + w / 2;
        gfx.fillGradient(x,            y, x + fade,     y + 1, 0x00000000, INK_DIVIDER);
        gfx.fill        (x + fade,     y, cx - 6,       y + 1, INK_DIVIDER);
        gfx.fill        (cx + 6,       y, x + w - fade, y + 1, INK_DIVIDER);
        gfx.fillGradient(x + w - fade, y, x + w,        y + 1, INK_DIVIDER, 0x00000000);
        int cap = 0x60422810;
        gfx.fill(x + fade - 2, y - 1, x + fade, y + 2, cap);
        gfx.fill(x + w - fade, y - 1, x + w - fade + 2, y + 2, cap);
        gfx.fill(cx - w / 4, y - 1, cx - w / 4 + 1, y + 2, 0x48422810);
        gfx.fill(cx + w / 4, y - 1, cx + w / 4 + 1, y + 2, 0x48422810);
        drawDivisorLozenge(gfx, cx, y);
        // v0.225.0: debajo queda el repaso a lapiz, roto y desigual, como quien
        // trazo el filete dos veces sin levantar la mano.
        int pencil = DiaryTheme.withAlpha(0x00422810, 55);
        int seg = Math.max(4, w / 12);
        int start = x + fade + 2;
        int stop = x + w - fade - 2;
        int seed = x * 31 + w * 17;
        int at = start;
        int n = 1;
        while (at + seg < stop && n <= 5) {
            int len = seg + Math.floorMod(seed + n * 7919, seg);
            int end = Math.min(stop, at + len);
            gfx.fill(at, y + 3, end, y + 4, pencil);
            at = end + 3;
            n++;
        }
    }

    public static void drawInkDividerBetween(GuiGraphics gfx, int x1, int x2, int y) {
        drawInkDivider(gfx, x1, y, x2 - x1);
    }

    public static void drawDivisorLozenge(GuiGraphics gfx, int cx, int cy) {
        int col = 0xC0422810;
        gfx.fill(cx,     cy - 2, cx + 1, cy - 1, col);
        gfx.fill(cx - 1, cy - 1, cx + 2, cy,     col);
        gfx.fill(cx - 2, cy,     cx + 3, cy + 1, col);
        gfx.fill(cx - 1, cy + 1, cx + 2, cy + 2, col);
        gfx.fill(cx,     cy + 2, cx + 1, cy + 3, col);
        gfx.fill(cx,     cy,     cx + 1, cy + 1, 0x70F3E9CE);
    }

    /**
     * v0.183.0: true si el puntero esta sobre un widget visible de la pantalla.
     *
     * Los adornos con clic (marcas del encuadernador, folio escondido, titulos de
     * seccion) se consultaban antes que los botones y se quedaban con el gesto.
     * Ahora cada pantalla pregunta primero por sus widgets con este helper, que
     * usa children() y no el campo protegido.
     */
    public static boolean overAnyWidget(net.minecraft.client.gui.screens.Screen screen,
                                        double mouseX, double mouseY) {
        if (screen == null) return false;
        for (var child : screen.children()) {
            if (child instanceof net.minecraft.client.gui.components.AbstractWidget widget
                    && widget.visible && widget.isActive()) {
                if (mouseX >= widget.getX() && mouseX <= widget.getX() + widget.getWidth()
                        && mouseY >= widget.getY() && mouseY <= widget.getY() + widget.getHeight()) {
                    return true;
                }
            }
        }
        return false;
    }

    // ── Esquineros victorianos dobles ───────────────────────────────────────
    public static void drawCornerOrnaments(GuiGraphics gfx, int x, int y, int w, int h) {
        int colOut = 0xC0422810;
        int colIn  = 0x80422810;
        int sOut = 12, sIn = 5, off = 3;

        gfx.fill(x,             y,             x + sOut,    y + 1,    colOut);
        gfx.fill(x,             y,             x + 1,       y + sOut, colOut);
        gfx.fill(x + w - sOut,  y,             x + w,       y + 1,    colOut);
        gfx.fill(x + w - 1,     y,             x + w,       y + sOut, colOut);
        gfx.fill(x,             y + h - 1,     x + sOut,    y + h,    colOut);
        gfx.fill(x,             y + h - sOut,  x + 1,       y + h,    colOut);
        gfx.fill(x + w - sOut,  y + h - 1,     x + w,       y + h,    colOut);
        gfx.fill(x + w - 1,     y + h - sOut,  x + w,       y + h,    colOut);

        int ix = x + off, iy = y + off, iw = w - off * 2, ih = h - off * 2;
        gfx.fill(ix,             iy,             ix + sIn,   iy + 1,   colIn);
        gfx.fill(ix,             iy,             ix + 1,     iy + sIn, colIn);
        gfx.fill(ix + iw - sIn,  iy,             ix + iw,    iy + 1,   colIn);
        gfx.fill(ix + iw - 1,    iy,             ix + iw,    iy + sIn, colIn);
        gfx.fill(ix,             iy + ih - 1,    ix + sIn,   iy + ih,  colIn);
        gfx.fill(ix,             iy + ih - sIn,  ix + 1,     iy + ih,  colIn);
        gfx.fill(ix + iw - sIn,  iy + ih - 1,    ix + iw,    iy + ih,  colIn);
        gfx.fill(ix + iw - 1,    iy + ih - sIn,  ix + iw,    iy + ih,  colIn);

        int dot = 0x70422810;
        gfx.fill(x + 5, y + 5, x + 7, y + 7, dot);
        gfx.fill(x + w - 7, y + 5, x + w - 5, y + 7, dot);
        gfx.fill(x + 5, y + h - 7, x + 7, y + h - 5, dot);
        gfx.fill(x + w - 7, y + h - 7, x + w - 5, y + h - 5, dot);
    }

    // ── Capsulas y tarjetas de sistema ──────────────────────────────────────



    // v0.232.0: aqui vivian drawPanelScaffold y renderPanelBase, la base plana
    // de panel que ya no llamaba ninguna pantalla. Se fueron con el ultimo
    // rectangulo del mod; las hojas se pintan con PaperTexture.
    /** v0.21.9: texto centrado con la font del gabinete (consolidacion). */
    public static void drawCenteredString(GuiGraphics gfx, Font font, String s, int cx, int y, int color) {
        if (s == null) return;
        // v0.204.0: este centrado se usa en casi todas las pantallas, cada cuadro.
        int w = widthCached(font, s);
        DiaryTypography.draw(gfx, font, s, cx - w / 2, y, color);
    }

    /**
     * Keeps localized single-line labels inside their panel while preserving
     * the start of the text and marking any clipped tail.
     */
    /**
     * v0.384.0: corta un texto al ancho dado, sin puntos suspensivos.
     *
     * La casa no remata con tres puntos lo que escribe. Si la frase no entra,
     * se queda en la ultima palabra completa que quepa; si el primer vocablo
     * ya es mas largo que el hueco -un nombre de puesto, una direccion-, se
     * corta ese vocablo sin adorno. Antes cada pantalla traia su copia de
     * `ellipsizeTo` y todas metian "...".
     */
    public static String shorten(Font font, String text, int maxWidth) {
        if (font == null || text == null) return "";
        String t = text.trim();
        if (t.isEmpty() || maxWidth <= 0) return "";
        if (font.width(t) <= maxWidth) return t;
        // A visible character may contain several UTF-16 units or code points
        // (accents, skin tones, flags, ZWJ emoji). Respect the client JDK grapheme boundaries.
        int cut = 0;
        java.util.regex.Matcher clusters = java.util.regex.Pattern.compile("\\X").matcher(t);
        while (clusters.find()) {
            if (font.width(t.substring(0, clusters.end())) > maxWidth) break;
            cut = clusters.end();
        }
        if (cut == 0) return "";
        // Keep complete words where possible, including non-ASCII spaces.
        int space = -1;
        for (int i = 0; i <= cut && i < t.length();) {
            int cp = t.codePointAt(i);
            if (Character.isWhitespace(cp) || Character.isSpaceChar(cp)) space = i;
            i += Character.charCount(cp);
        }
        String result = t.substring(0, space > 0 ? space : cut);
        // String.trim does not remove e.g. NBSP or em spaces at a fitted edge.
        int end = result.length();
        while (end > 0) {
            int cp = result.codePointBefore(end);
            if (!Character.isWhitespace(cp) && !Character.isSpaceChar(cp)) break;
            end -= Character.charCount(cp);
        }
        return result.substring(0, end);
    }

    public static String fitText(Font font, String text, int maxWidth){
        // v0.384.0: sin puntos suspensivos: se corta en la ultima palabra completa.
        return shorten(font, text, maxWidth);
    }

    // v0.203.0: casi todas las pantallas ajustan las mismas tres lineas de
    // cabecera -titulo, subtitulo y sentencia- en cada cuadro, y luego las
    // vuelven a medir para centrarlas. Ambas cosas se guardan aqui: por el
    // texto de entrada (que incluye el idioma ya resuelto), el ancho disponible
    // y la fuente. El cache se vacia cuando cambia el idioma.
    private static final java.util.HashMap<String, String> FIT_CACHE = new java.util.HashMap<>();
    private static final java.util.HashMap<String, Integer> WIDTH_CACHE = new java.util.HashMap<>();

    private static String textKey(Font font, int width, String text) {
        return System.identityHashCode(font) + "/" + width + "/" + text;
    }

    /** Igual que {@link #fitText} pero memorizado (seguro por cuadro). */
    public static String fitCached(Font font, String text, int maxWidth) {
        if (font == null || text == null || text.isEmpty()) return "";
        int limit = Math.max(0, maxWidth);
        String key = textKey(font, limit, text);
        String cached = FIT_CACHE.get(key);
        if (cached != null) return cached;
        String fitted = fitText(font, text, limit);
        if (FIT_CACHE.size() >= 256) FIT_CACHE.clear();
        FIT_CACHE.put(key, fitted);
        return fitted;
    }

    /** Ancho de un texto ya resuelto, medido una sola vez por fuente. */
    public static int widthCached(Font font, String text) {
        if (font == null || text == null || text.isEmpty()) return 0;
        String key = textKey(font, 0, text);
        Integer cached = WIDTH_CACHE.get(key);
        if (cached != null) return cached;
        int width = font.width(text);
        if (WIDTH_CACHE.size() >= 256) WIDTH_CACHE.clear();
        WIDTH_CACHE.put(key, width);
        return width;
    }

    /** Traduccion memorizada y ajustada de una clave. */
    public static String trFitCached(String key, Font font, int maxWidth) {
        return fitCached(font, tr(key), maxWidth);
    }


    // ── Scrollbars ───────────────────────────────────────────────────────────
    public static void drawScrollThumb(GuiGraphics gfx, int scrollLeft,
                                       int trackY1, int trackY2,
                                       double scrollAmount, int maxScroll) {
        if (maxScroll <= 0) return;

        int scrollRight = scrollLeft + 6;
        int trackH = trackY2 - trackY1;
        gfx.fill(scrollLeft, trackY1, scrollRight, trackY2, 0xFFF0E5C8);
        gfx.fill(scrollLeft + 2, trackY1, scrollRight - 2, trackY2, 0x30422810);
        gfx.fill(scrollLeft - 1, trackY1 - 1, scrollRight + 1, trackY1, DiaryTheme.withAlpha(DiaryTheme.BRONZE_DARK, 90));
        gfx.fill(scrollLeft - 1, trackY2, scrollRight + 1, trackY2 + 1, DiaryTheme.withAlpha(DiaryTheme.BRONZE_DARK, 90));

        double scrollFrac = scrollAmount / (double) maxScroll;
        int thumbH = Math.max(28, Math.min(trackH - 8, (int) (trackH * trackH / (double) (trackH + maxScroll * 1.2))));
        int thumbY = trackY1 + (int) ((trackH - thumbH) * scrollFrac);

        gfx.fill(scrollLeft, thumbY, scrollRight, thumbY + thumbH, 0xBB6B4A2E);
        gfx.fill(scrollLeft, thumbY, scrollLeft + 2, thumbY + thumbH, 0xD0A67A5A);
        gfx.fill(scrollRight - 2, thumbY, scrollRight, thumbY + thumbH, 0x702E1E12);
        gfx.fill(scrollLeft, thumbY, scrollRight, thumbY + 1, 0xD08E6A35);
        gfx.fill(scrollLeft, thumbY + thumbH - 1, scrollRight, thumbY + thumbH, 0x70200E05);
        gfx.fill(scrollLeft - 1, thumbY + 1, scrollLeft, thumbY + thumbH - 1, DiaryTheme.withAlpha(DiaryTheme.BRONZE_DARK, 70));
        gfx.fill(scrollRight, thumbY + 1, scrollRight + 1, thumbY + thumbH - 1, DiaryTheme.withAlpha(DiaryTheme.BRONZE_DARK, 40));

        int midY = thumbY + thumbH / 2;
        int midX = scrollLeft + 3;
        drawDivisorLozenge(gfx, midX, midY);
        gfx.fill(midX, thumbY + 3, midX + 1, thumbY + 4, DiaryTheme.withAlpha(0x00FFFFFF, 48));
        gfx.fill(midX, thumbY + thumbH - 4, midX + 1, thumbY + thumbH - 3, DiaryTheme.withAlpha(0x00000000, 60));
        for (int i = thumbY + 7; i < thumbY + thumbH - 6; i += 8) {
            gfx.fill(scrollLeft + 1, i, scrollRight - 1, i + 1, DiaryTheme.withAlpha(DiaryTheme.PAPER, 48));
        }
    }

    public static int getOptionsListScrollbarX(int screenWidth) {
        return screenWidth / 2 + 156;
    }

    public static void drawStyledScrollThumbForOptionsList(GuiGraphics gfx,
                                                           AbstractSelectionList<?> list,
                                                           int screenWidth) {
        if (list == null) return;
        int maxScroll = list.getMaxScroll();
        if (maxScroll <= 0) return;

        int scrollLeft = getOptionsListScrollbarX(screenWidth);
        int trackY1 = list.getTop();
        int trackY2 = list.getBottom();
        drawScrollThumb(gfx, scrollLeft, trackY1, trackY2, list.getScrollAmount(), maxScroll);
    }

    // ── Sombra proyectada profesional ───────────────────────────────────────
    /**
     * v0.353.0: la sombra se dibuja SOLO por fuera del rectangulo del panel, en
     * dos bandas con caida suave. Antes era una copia del panel desplazada siete
     * pixeles: como el papel de la casa deja pasar la luz, esa copia se veia a
     * traves de la hoja como un manchon oscuro mal puesto.
     */
    public static void drawPanelShadow(GuiGraphics gfx, int x, int y, int w, int h) {
        if (gfx == null || w < 8 || h < 8) return;
        int offset = 5;
        for (int i = 0; i < offset; i++) {
            int alpha = 0x30 - i * 0x08;
            if (alpha <= 0) continue;
            int col = DiaryTheme.withAlpha(0x000A0500, alpha);
            // Banda inferior, de esquina redondeada a la derecha.
            gfx.fill(x + 6 + i, y + h + i, x + w + offset, y + h + i + 1, col);
            // Banda lateral derecha.
            gfx.fill(x + w + i, y + 6 + i, x + w + i + 1, y + h + offset, col);
        }
    }

    /**
     * v0.343.0: las listas que el juego pinta en gris quedan como cajas de otro
     * papel dentro de la hoja. Esta pasada tibia las acompana al sepia de la
     * casa sin tocar su letra ni sus mandos: solo un velo y dos filetes.
     */
    public static void washVanillaRows(GuiGraphics gfx, AbstractSelectionList<?> list) {
        if (gfx == null || list == null) return;
        int top = list.getTop();
        int bottom = list.getBottom();
        int left = list.getRowLeft();
        int right = left + list.getRowWidth();
        if (bottom - top < 8 || right - left < 40) return;
        // v0.391.0: el alto del renglon se mide en la propia lista. El campo
        // `itemHeight` viene renombrado y, si falla, todas las bandas quedan
        // corridas respecto de sus mandos.
        int step = rowStepOf(list);
        if (step <= 0) step = readInt(list, "itemHeight", "f_93387_");
        if (step <= 0) step = 25;
        double scroll = 0.0;
        try {
            scroll = list.getScrollAmount();
        } catch (Throwable ignored) {
        }
        int headerHeight = readInt(list, "headerHeight", "f_93395_");
        if (headerHeight < 0) headerHeight = 0;
        int count = 0;
        try {
            count = list.children().size();
        } catch (Throwable ignored) {
        }
        if (count <= 0) return;
        int first = firstVisibleRow(list, count, top, step, scroll);
        gfx.enableScissor(left - 2, top, right + 2, bottom);
        try {
            for (int i = first; i < count; i++) {
                int measured = rowTopOf(list, i);
                int rowTop = measured != Integer.MIN_VALUE
                    ? measured
                    : top + 4 - (int) scroll + i * step + headerHeight;
                if (rowTop > bottom) break;
                int rowBottom = rowTop + step - 3;
                if (rowBottom < top) continue;
                int drawTop = Math.max(rowTop, top);
                int drawBottom = Math.min(rowBottom, bottom);
                if (drawBottom <= drawTop) continue;
                // Velo calido: el gris del juego se vuelve sepia de registro.
                gfx.fill(left, drawTop, right, drawBottom, 0x3CE8DCB4);
                gfx.fill(left, drawTop, right, drawTop + 1, 0x336B5533);
                gfx.fill(left, drawBottom - 1, right, drawBottom, 0x556B5533);
            }
        } finally {
            gfx.disableScissor();
        }
    }

    /**
     * v0.356.0: el buscador del juego, vestido de papel.
     *
     * Mundos guardados era la unica hoja con una caja negra vanilla encima:
     * el campo de busqueda. Se le quita el borde y el fondo del juego y se le
     * pone debajo un papelito de la casa; la letra pasa a tinta. La insercion
     * y el cursor siguen siendo los del juego.
     */
    public static void dressEditBox(EditBox box) {
        if (box == null) return;
        try {
            box.setBordered(false);
        } catch (Throwable ignored) {
        }
        try {
            box.setTextColor(0xFF241608);
        } catch (Throwable ignored) {
        }
    }

    /** Papel detrás de un campo del juego ya vestido con {@link #dressEditBox}. */
    public static void paperBehindEditBox(GuiGraphics g, EditBox box) {
        if (g == null || box == null || !box.isVisible()) return;
        int x = box.getX();
        int y = box.getY();
        int w = box.getWidth();
        int h = box.getHeight();
        if (w < 24 || h < 8) return;
        PaperTexture.drawTornSlip(g, x - 3, y - 1, w + 6, h + 2, 0xE6D2A6, 0x422810, 242);
        // v0.369.0: la caja seguia escribiendo en blanco, que sobre el papel no
        // se lee. Aqui se le cambia la tinta de una vez para todas las
        // pantallas que la visten (Mundos, Multijugador, Packs, Arsenal).
        try {
            box.setTextColor(0xFF1A1108);
        } catch (Throwable ignored) {
        }
        // v0.372.0: la caja del juego pinta su propio marco negro y su fondo
        // negro encima del papel, y debajo del texto quedaba una barra gris.
        // Sin borde, la caja es solo texto sobre la hojita.
        try {
            box.setBordered(false);
        } catch (Throwable ignored) {
        }
        if (box.isFocused()) {
            g.fill(x - 3, y + h + 1, x + w + 3, y + h + 2, 0x662A1C12);
        }
    }

    /**
     * v0.354.0: el cajon de una lista del juego, vestido de papel.
     *
     * Se llama despues de que el juego pinte la lista: un velo tibio sobre todo
     * el cajon y un marco de papel de dos pixeles por dentro del borde, con un
     * filete de tinta por fuera. La letra y los mandos del juego quedan encima
     * y no se tocan; solo cambia el fondo, que deja de leerse como una caja
     * gris suelta sobre la hoja (el caso de la columna «Elegidos» de Packs).
     */
    public static void washVanillaListBox(GuiGraphics gfx, AbstractSelectionList<?> list) {
        if (gfx == null || list == null) return;
        int left = list.getLeft();
        int top = list.getTop();
        int w = list.getWidth();
        int h = list.getHeight();
        if (w < 60 || h < 40) return;
        int right = left + w;
        int bottom = top + h;
        gfx.fill(left, top, right, bottom, 0x22E8DCB4);
        gfx.fill(left, top, right, top + 2, 0xCCE4D7AE);
        gfx.fill(left, bottom - 2, right, bottom, 0xCCE4D7AE);
        gfx.fill(left, top, left + 2, bottom, 0xCCE4D7AE);
        gfx.fill(right - 2, top, right, bottom, 0xCCE4D7AE);
        gfx.fill(left, top, right, top + 1, 0x552A1C12);
        gfx.fill(left, bottom - 1, right, bottom, 0x552A1C12);
        gfx.fill(left, top, left + 1, bottom, 0x552A1C12);
        gfx.fill(right - 1, top, right, bottom, 0x552A1C12);
    }

    /**
     * v0.344.0: la ficha de registro, tambien para las listas del juego.
     *
     * Cada renglon de Sonido, Chat y Accesibilidad se repinta como las fichas
     * de Mundos guardados: banda oscura, filete de tinta abajo y la etiqueta en
     * nuestra letra clara. Si el renglon es un deslizador, se le devuelve su
     * carril con la aguja en el valor real, para no perder el mando.
     *
     * Si de un renglon no se puede leer la etiqueta, se deja tal cual lo pinto
     * el juego: nunca se borra un texto sin reponerlo.
     */
    public static void paintOptionRowsInk(GuiGraphics gfx, Font font, AbstractSelectionList<?> list) {
        // v0.385.0: sin puntero no hay brillo; las pantallas que lo saben pasan
        // las coordenadas por la otra sobrecarga.
        paintOptionRowsInk(gfx, font, list, Integer.MIN_VALUE, Integer.MIN_VALUE);
    }

    /**
     * v0.385.0: la banda oscura del registro tapaba el resaltado del juego, asi
     * que no se sabia que ajuste estaba bajo la mano. Ahora la fila bajo el
     * puntero se pinta en un sepia mas claro, despues de la banda.
     */
    public static void paintOptionRowsInk(GuiGraphics gfx, Font font, AbstractSelectionList<?> list,
                                         int mouseX, int mouseY) {
        if (gfx == null || font == null || list == null) return;
        int top = list.getTop();
        int bottom = list.getBottom();
        int left = list.getRowLeft();
        int right = left + list.getRowWidth();
        if (bottom - top < 8 || right - left < 40) return;
        // v0.391.0: el alto del renglon se mide en la propia lista. El campo
        // `itemHeight` viene renombrado y, si falla, todas las bandas quedan
        // corridas respecto de sus mandos.
        int step = rowStepOf(list);
        if (step <= 0) step = readInt(list, "itemHeight", "f_93387_");
        if (step <= 0) step = 25;
        double scroll = 0.0;
        try {
            scroll = list.getScrollAmount();
        } catch (Throwable ignored) {
        }
        java.util.List<?> entries;
        try {
            entries = list.children();
        } catch (Throwable ignored) {
            return;
        }
        if (entries == null || entries.isEmpty()) return;
        int bandH = Math.min(step - 5, 20);
        gfx.enableScissor(left - 2, top, right + 2, bottom);
        try {
            for (int i = 0; i < entries.size() && i < 64; i++) {
                Object widget = findWidget(entries.get(i));
                if (!(widget instanceof net.minecraft.client.gui.components.AbstractWidget w)) continue;
                String label;
                try {
                    Component msg = w.getMessage();
                    label = msg == null ? "" : msg.getString();
                } catch (Throwable ignored) {
                    label = "";
                }
                if (label == null || label.isBlank()) continue;
                int measured = rowTopOf(list, i);
                int rowTop = measured != Integer.MIN_VALUE
                    ? measured
                    : top + 4 - (int) scroll + i * step;
                if (rowTop + bandH < top || rowTop > bottom) continue;
                int drawTop = Math.max(rowTop, top);
                int drawBottom = Math.min(rowTop + bandH, bottom);
                if (drawBottom - drawTop < 6) continue;
                boolean slider = w instanceof net.minecraft.client.gui.components.AbstractSliderButton;
                // Banda y filete, como en el registro de la casa. Si el puntero
                // esta encima, la banda se aclara: es el unico aviso que queda.
                boolean over = mouseX >= left - 2 && mouseX <= right + 2
                    && mouseY >= Math.max(rowTop, top) && mouseY < Math.min(rowTop + step, bottom);
                gfx.fill(left, drawTop, right, drawBottom, over ? 0xE2554632 : 0xC82A1C12);
                gfx.fill(left, drawBottom - 1, right, drawBottom, 0x55E8DCB4);
                int ink = 0xFFE8DCB4;
                int fitted = Math.max(8, right - left - 16);
                String shown = DiaryTypography.fitString(font, label, fitted);
                int tw = DiaryTypography.width(font, shown);
                int tx = left + (right - left - tw) / 2;
                int ty = slider ? drawTop + 2 : drawTop + (drawBottom - drawTop - font.lineHeight) / 2;
                gfx.drawString(font, shown, tx, ty, ink, false);
                if (slider) {
                    double value = sliderValue(
                        (net.minecraft.client.gui.components.AbstractSliderButton) w);
                    int trackX1 = left + 8;
                    int trackX2 = right - 8;
                    int trackY = drawBottom - 4;
                    gfx.fill(trackX1, trackY, trackX2, trackY + 1, 0x886B5533);
                    int knob = trackX1 + (int) (Math.max(0.0, Math.min(1.0, value))
                        * Math.max(1, trackX2 - trackX1));
                    gfx.fill(knob - 1, trackY - 3, knob + 2, trackY + 4, 0xFFE8DCB4);
                }
            }
        } finally {
            gfx.disableScissor();
        }
    }

    /**
     * v0.352.0: rotulo de un deslizador, medido contra su propio ancho y, si el
     * mando cae encima, escrito en dos mitades. Antes los mandos de la casa
     * escribian la etiqueta centrada sin medirla y "Ambiente del cronista: (en
     * silencio)" se salia por los dos lados de la barra.
     */
    public static void drawSliderLabel(GuiGraphics g, Font font, String raw, int x, int y,
                                       int w, int h, int color, int thumbLeft, int thumbRight) {
        if (g == null || font == null || raw == null || w < 12) return;
        String msg = DiaryTypography.fitString(font, raw, Math.max(8, w - 16));
        int textW = DiaryTypography.width(font, msg);
        int textX = Math.max(x + 3, x + (w - textW) / 2);
        int textY = y + (h - 8) / 2;
        boolean crosses = thumbRight > textX - 2 && thumbLeft < textX + textW + 2;
        if (!crosses) {
            g.drawString(font, msg, textX, textY, color, false);
            return;
        }
        int pad = 4;
        String left = font.plainSubstrByWidth(msg, Math.max(0, thumbLeft - pad - textX));
        if (!left.isEmpty()) {
            g.drawString(font, left, textX, textY, color, false);
        }
        String right = msg.substring(left.length());
        if (!right.isEmpty()) {
            int rx = Math.max(thumbRight + pad, textX + font.width(left) + 2);
            if (rx + font.width(right) <= x + w - 3) {
                g.drawString(font, right, rx, textY, color, false);
            }
        }
    }

    /** Primer widget que viva dentro de una ficha de la lista, si lo hay. */
    private static Object findWidget(Object entry) {
        if (entry == null) return null;
        if (entry instanceof net.minecraft.client.gui.components.AbstractWidget) return entry;
        try {
            for (Class<?> c = entry.getClass(); c != null && c != Object.class; c = c.getSuperclass()) {
                for (java.lang.reflect.Field f : c.getDeclaredFields()) {
                    if (!net.minecraft.client.gui.components.AbstractWidget.class
                            .isAssignableFrom(f.getType())) continue;
                    f.setAccessible(true);
                    Object v = f.get(entry);
                    if (v != null) return v;
                }
            }
        } catch (Throwable ignored) {
        }
        return null;
    }

    /** El valor de un deslizador del juego, entre 0 y 1. */
    private static double sliderValue(net.minecraft.client.gui.components.AbstractSliderButton slider) {
        try {
            for (Class<?> c = slider.getClass(); c != null && c != Object.class; c = c.getSuperclass()) {
                for (java.lang.reflect.Field f : c.getDeclaredFields()) {
                    if (f.getType() != double.class) continue;
                    String n = f.getName();
                    if (!"value".equals(n) && !"f_93576_".equals(n)) continue;
                    f.setAccessible(true);
                    return f.getDouble(slider);
                }
            }
        } catch (Throwable ignored) {
        }
        // v0.391.0: si el campo no se llama como esperamos, se busca por forma:
        // debe haber un unico valor double distinto entre 0 y 1.
        double candidate = Double.NaN;
        boolean ambiguous = false;
        for (Class<?> c = slider.getClass(); c != null && c != Object.class;
             c = c.getSuperclass()) {
            for (java.lang.reflect.Field f : c.getDeclaredFields()) {
                if (f.getType() != double.class) continue;
                try {
                    f.setAccessible(true);
                    double v = f.getDouble(slider);
                    if (v < 0.0 || v > 1.0) continue;
                    if (Double.isNaN(candidate)) candidate = v;
                    else if (Double.compare(candidate, v) != 0) ambiguous = true;
                } catch (Throwable ignored) {
                }
            }
        }
        return !ambiguous && !Double.isNaN(candidate) ? candidate : 0.0;
    }

    // ── Geometria de las listas, preguntada a la lista ───────────────────────
    //
    // v0.391.0: `itemHeight`, `y0` y `headerHeight` vienen renombrados y, si uno
    // solo no se deja leer, todas las bandas se corren una fila entera. La lista
    // sabe donde empieza cada renglon: hay un metodo que recibe el indice y
    // devuelve la coordenada. Se busca por forma -int -> int, con f(1) - f(0)
    // igual al alto de renglon- y se guarda por clase, que no cambia.

    private static final java.util.HashMap<Class<?>, java.lang.reflect.Method> ROW_TOP_CACHE =
        new java.util.HashMap<>();

    /** El metodo de la lista que dice donde empieza cada fila, o null. */
    public static java.lang.reflect.Method rowTopMethodOf(Object list) {
        if (list == null) return null;
        Class<?> key = list.getClass();
        if (ROW_TOP_CACHE.containsKey(key)) return ROW_TOP_CACHE.get(key);
        java.lang.reflect.Method best = null;
        int bestValue = Integer.MAX_VALUE;
        for (Class<?> c = key; c != null && c != Object.class; c = c.getSuperclass()) {
            for (java.lang.reflect.Method m : c.getDeclaredMethods()) {
                if (m.getParameterCount() != 1) continue;
                if (m.getParameterTypes()[0] != int.class || m.getReturnType() != int.class) continue;
                if (java.lang.reflect.Modifier.isStatic(m.getModifiers())) continue;
                try {
                    m.setAccessible(true);
                    int a = (Integer) m.invoke(list, 0);
                    int b = (Integer) m.invoke(list, 1);
                    int step = b - a;
                    if (step < 8 || step > 80) continue;
                    if (a < bestValue) {
                        bestValue = a;
                        best = m;
                    }
                } catch (Throwable ignored) {
                }
            }
        }
        ROW_TOP_CACHE.put(key, best);
        return best;
    }

    /** Donde empieza la fila `i`; Integer.MIN_VALUE si la lista no lo dice. */
    public static int rowTopOf(Object list, int i) {
        java.lang.reflect.Method m = rowTopMethodOf(list);
        if (m == null) return Integer.MIN_VALUE;
        try {
            return (Integer) m.invoke(list, i);
        } catch (Throwable ignored) {
            return Integer.MIN_VALUE;
        }
    }

    /**
     * Primer indice que podria tocar el viewport, con una fila de margen.
     * Evita recorrer y repintar cientos de entradas que están muy lejos del
     * scroll actual, sin perder filas posteriores a una lista larga.
     */
    public static int firstVisibleRow(AbstractSelectionList<?> list, int count,
                                      int top, int rowStep, double scrollAmount) {
        if (list == null || count <= 0 || rowStep <= 0) return 0;
        int firstTop = rowTopOf(list, 0);
        if (firstTop == Integer.MIN_VALUE) {
            int headerHeight = readInt(list, "headerHeight", "f_93395_");
            if (headerHeight >= 0) {
                firstTop = top + 4 - (int) scrollAmount + headerHeight;
            }
        }
        int first = firstTop != Integer.MIN_VALUE
            ? Math.floorDiv(top - firstTop, rowStep) - 1
            : (int) Math.floor(scrollAmount / rowStep) - 2;
        return Math.max(0, Math.min(count, first));
    }

    /** Alto de renglon medido en la lista; -1 si no se deja medir. */
    public static int rowStepOf(Object list) {
        java.lang.reflect.Method m = rowTopMethodOf(list);
        if (m == null) return -1;
        try {
            int a = (Integer) m.invoke(list, 0);
            int b = (Integer) m.invoke(list, 1);
            int step = b - a;
            return step >= 8 && step <= 80 ? step : -1;
        } catch (Throwable ignored) {
            return -1;
        }
    }

    /** Lectura defensiva de un entero de la lista del juego (dev o SRG). */
    private static int readInt(Object target, String officialName, String srgName) {
        try {
            for (Class<?> c = target.getClass(); c != null && c != Object.class; c = c.getSuperclass()) {
                try {
                    java.lang.reflect.Field f = c.getDeclaredField(officialName);
                    f.setAccessible(true);
                    return f.getInt(target);
                } catch (NoSuchFieldException ignored) {
                }
                try {
                    java.lang.reflect.Field f = c.getDeclaredField(srgName);
                    f.setAccessible(true);
                    return f.getInt(target);
                } catch (NoSuchFieldException ignored) {
                }
            }
        } catch (Throwable ignored) {
        }
        return -1;
    }

    public static void drawStyledScrollThumbInPanel(GuiGraphics gfx,
                                                    AbstractSelectionList<?> list,
                                                    int panelRightEdge) {
        if (list == null) return;

        int trackY1 = list.getTop();
        int trackY2 = list.getBottom();
        int vanillaBarX = (Minecraft.getInstance().getWindow().getGuiScaledWidth() / 2) + 156;
        int scrollLeft = panelRightEdge - 18;
        if (vanillaBarX < panelRightEdge - 4) {
            gfx.fill(vanillaBarX - 2, trackY1, vanillaBarX + 8, trackY2, 0xFFE8DCB4);
        }

        int maxScroll = list.getMaxScroll();
        if (maxScroll <= 0) return;
        drawScrollThumb(gfx, scrollLeft, trackY1, trackY2, list.getScrollAmount(), maxScroll);
    }


    /**
     * v0.383.0: vuelve a pintar las fichas de una pantalla despues de haber
     * pintado el papel encima.
     *
     * El orden seguro en una pantalla que hereda del juego es: primero dejar que
     * el juego dibuje lo suyo -fondo, rotulos, campos-, despues pintar nuestra
     * hoja, que tapa todo eso, y por ultimo repetir las fichas y los campos de
     * la casa sobre el papel. Asi no queda ni un texto blanco debajo ni encima.
     */
    public static void renderWidgets(net.minecraft.client.gui.screens.Screen screen,
                                     GuiGraphics gfx, int mouseX, int mouseY, float partial) {
        if (screen == null || gfx == null) return;
        for (var renderable : screen.renderables) {
            try {
                renderable.render(gfx, mouseX, mouseY, partial);
            } catch (Throwable ignored) {
            }
        }
    }

}
