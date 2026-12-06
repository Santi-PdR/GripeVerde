package com.eternalcraft.gripeverde.client.render;

import com.eternalcraft.gripeverde.client.lore.Discoveries;
import com.eternalcraft.gripeverde.client.render.DiaryChrome;
import com.eternalcraft.gripeverde.client.widgets.DiaryButton;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.DeathScreen;
import net.minecraft.client.gui.screens.Screen;

/**
 * v0.240.0: el telegrama de defuncion.
 *
 * Antes la pantalla de muerte se forraba con dos franjas de papel de borde a
 * borde: quedaba aparatoso y tapaba el mundo. Ahora es un solo papel con el
 * aviso de condolencias tal como lo recibian los familiares: membrete, los
 * renglones del parte y el sello.
 *
 * v0.357.0: el papel se planta en el centro, sobre el rotulo del juego
 * ("Estas muerto"), la causa y el puntaje, que dejan de verse: el parte es lo
 * unico que se lee. Las fichas del pie (reaparecer, menu) quedan debajo, con
 * su aire. Nada mas se toca: ni velo, ni oscurecido, ni animacion.
 *
 * Los botones del juego se visten de papel sin duplicar su logica: el original
 * se oculta y en su lugar se pone un boton de la casa que dispara su misma
 * accion (reaparecer, menu principal, espectador en modo extremo).
 */
public final class DeathPaper {

    // v0.357.0: el aviso pasa al centro, en el sitio del rotulo del juego.
    // Es el unico parte de la pantalla: el juego ya no escribe nada arriba.
    private static final int PAPER_W_MAX = 320;
    // v0.279.0: el aviso crece un poco para dar cabida al parte del deceso.
    private static final int PAPER_H = 104;
    // Aire entre el papel y la primera ficha del pie.
    private static final int PAPER_GAP = 8;

    private DeathPaper() {
    }

    /** Enganche desde ScreenEvent.Init.Post: solo para la pantalla de muerte. */
    public static void onInit(Screen screen) {
        restoreNativeText(screen);
        // Do not rewrite another mod's custom death screen, or blank a screen
        // on which our document cannot fit. Native text remains the fallback.
        if (screen == null || screen.getClass() != DeathScreen.class) return;
        try {
            skinButtons(screen);
        } catch (Throwable ignored) {
        }
        if (paperBounds(screen) == null) return;
        // v0.345.0: el juego escribe la causa debajo del rotulo y nuestro parte
        // la repite. Se guarda una vez y se calla la del juego, sin tocar el
        // rotulo grande ni el puntaje.
        captureCause(screen);
        // v0.358.0: el lugar y el momento se leen una vez, al abrirse la hoja.
        // Antes se armaban en cada cuadro, con un Calendar y un monton de
        // cadenas nuevas por segundo.
        try {
            boolean english = Discoveries.isEnglish();
            cachedWhere = deathWhere(english);
            cachedWhen = deathWhen(english);
            cachedDated = buildDated(english);
        } catch (Throwable ignored) {
            cachedWhere = "";
            cachedWhen = "";
            cachedDated = "";
        }
    }

    private static String cachedWhere = "";
    private static String cachedWhen = "";
    private static String cachedDated = "";

    /** v0.345.0: la causa que traia el juego, guardada antes de callarla. */
    private static String capturedCause = "";
    private static java.lang.ref.WeakReference<Screen> causeScreen = new java.lang.ref.WeakReference<>(null);
    private static final java.util.Map<java.lang.reflect.Field, net.minecraft.network.chat.Component> nativeText
        = new java.util.HashMap<>();

    private static void restoreNativeText(Screen screen) {
        if (causeScreen.get() != screen) return;
        nativeText.forEach((field, text) -> {
            try {
                field.setAccessible(true);
                Object current = field.get(screen);
                if (current instanceof net.minecraft.network.chat.Component component
                        && component.getString().isEmpty()) field.set(screen, text);
            } catch (ReflectiveOperationException ignored) { }
        });
    }

    /**
     * v0.366.0: se guarda la causa del juego y se apagan TODOS sus rotulos.
     *
     * Antes se buscaba el campo por nombre ("causeOfDeath" / "f_95858_") y en el
     * juego real ese nombre no coincide, asi que no se apagaba nada: el rotulo
     * grande, la causa y el puntaje seguian ahi y se dibujaban por encima del
     * papel. Ahora los campos se reconocen por su tipo -Component-, que el
     * compilador reescribe solo y no depende de la ofuscacion.
     */
    private static void captureCause(Screen screen) {
        restoreNativeText(screen);
        if (causeScreen.get() != screen) nativeText.clear();
        causeScreen = new java.lang.ref.WeakReference<>(screen);
        capturedCause = "";
        for (java.lang.reflect.Field field : componentFields(screen)) {
            try {
                field.setAccessible(true);
                Object value = field.get(screen);
                if (!(value instanceof net.minecraft.network.chat.Component component)) continue;
                nativeText.put(field, component);
                // In 1.20.1 the cause is the sole final Component declared by
                // DeathScreen; score is mutable and Screen owns the title.
                // No language-dependent guesses or scanning mod subclasses.
                if (field.getDeclaringClass() == DeathScreen.class
                        && java.lang.reflect.Modifier.isFinal(field.getModifiers())) {
                    capturedCause = component.getString();
                }
                field.set(screen, net.minecraft.network.chat.Component.empty());
            } catch (ReflectiveOperationException ignored) { }
        }
    }

    /** Only vanilla death text and the inherited title, never mod fields. */
    private static java.util.List<java.lang.reflect.Field> componentFields(Screen screen) {
        java.util.List<java.lang.reflect.Field> out = new java.util.ArrayList<>(3);
        for (Class<?> owner : new Class<?>[] {DeathScreen.class, Screen.class}) {
            for (java.lang.reflect.Field field : owner.getDeclaredFields()) {
                if (java.lang.reflect.Modifier.isStatic(field.getModifiers())
                        || field.getType() != net.minecraft.network.chat.Component.class) continue;
                try {
                    field.setAccessible(true);
                    if (owner == DeathScreen.class || field.get(screen) == screen.getTitle()) out.add(field);
                } catch (ReflectiveOperationException ignored) { }
            }
        }
        return out;
    }

    private static void skinButtons(Screen screen) {
        PaperButtons.dressAll(screen);
    }

    /** v0.279.0: lo que el libro de la aduana escribe como causa. */
    private static String deathCause(Screen screen, boolean english) {
        if (causeScreen.get() == screen && capturedCause != null && !capturedCause.isBlank()) {
            return capturedCause;
        }
        return english ? "cause not noted" : "causa sin anotar";
    }

    /** v0.279.0: donde quedo el cuerpo, en la avenida o donde sea. */
    private static String deathWhere(boolean english) {
        try {
            Minecraft mc = Minecraft.getInstance();
            if (mc == null || mc.player == null || mc.level == null) return "";
            String dim = mc.level.dimension().location().getPath();
            String place;
            switch (dim) {
                case "the_nether" -> place = english ? "the lower ward" : "la sala baja";
                case "the_end" -> place = english ? "the far shore" : "la orilla lejana";
                default -> place = english ? "the avenue" : "la avenida";
            }
            String coords = mc.player.getBlockX() + ", " + mc.player.getBlockY()
                + ", " + mc.player.getBlockZ();
            return (english ? "at " : "en ") + place + "  ·  " + coords;
        } catch (Throwable ignored) {
            return "";
        }
    }

    /** v0.279.0: el dia de la partida y la hora del reloj, que no perdonan. */
    private static String deathWhen(boolean english) {
        try {
            Minecraft mc = Minecraft.getInstance();
            if (mc == null || mc.level == null || mc.player == null) return "";
            long day = mc.level.getDayTime() / 24000L + 1L;
            java.util.Calendar cal = java.util.Calendar.getInstance();
            String clock = String.format(java.util.Locale.ROOT, "%02d:%02d",
                cal.get(java.util.Calendar.HOUR_OF_DAY), cal.get(java.util.Calendar.MINUTE));
            int level = mc.player.experienceLevel;
            return (english ? "day " : "dia ") + day + "  ·  " + clock
                + "  ·  " + (english ? "level " : "nivel ") + level;
        } catch (Throwable ignored) {
            return "";
        }
    }

    private static int[] paperBounds(Screen screen) {
        if (screen == null || screen.getClass() != DeathScreen.class
                || screen.width < 220 || screen.height < 200) return null;
        int top = 8;
        int limit = screen.height - 40;
        for (var child : screen.children()) {
            if (child instanceof net.minecraft.client.gui.components.AbstractWidget widget && widget.visible) {
                limit = Math.min(limit, widget.getY() - PAPER_GAP);
            }
        }
        int room = limit - top;
        if (room < 56) return null;
        int pw = Math.min(PAPER_W_MAX, Math.max(180, screen.width - 48));
        int ph = Math.min(PAPER_H, room);
        int px = (screen.width - pw) / 2;
        int py = top + (room - ph) / 2;
        return new int[] {px, py, pw, ph};
    }

    public static void render(GuiGraphics g, Screen screen) {
        if (g == null) return;
        int[] bounds = paperBounds(screen);
        if (bounds == null) {
            restoreNativeText(screen);
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        Font font = mc != null ? mc.font : null;
        if (font == null) {
            restoreNativeText(screen);
            return;
        }
        boolean english = Discoveries.isEnglish();
        int px = bounds[0], py = bounds[1], pw = bounds[2], ph = bounds[3];
        // v0.364.0: el papel es translucido (243 de alfa) y el rotulo blanco del
        // juego se transparentaba debajo como un fantasma. Ademas la letra del
        // juego se dibuja en el mismo cuadro y el lienzo la tenia en cola: sin
        // vaciar esa cola, el papel salia por debajo del texto. Se vuelca lo
        // pendiente, se asienta un fondo opaco y encima va la hoja.
        try {
            g.flush();
        } catch (Throwable ignored) {
        }
        g.fill(px, py + 1, px + pw, py + ph - 1, 0xFFE4D6AC);
        PaperTexture.drawTornSheet(g, px, py, pw, ph, PaperTexture.PaperKind.OFFICIAL);

        String head = english ? "CEDA - BUREAU OF PORTS" : "CEDA - SANIDAD DE PUERTOS";
        String line1 = english
            ? "Deepest regrets: the bearer is deceased."
            : "Lamento informar el deceso del portador.";

        int hy = py + 6;
        g.drawString(font, DiaryChrome.fitCached(font, head, pw - 16), px + 8, hy,
            DiaryChrome.INK_TITLE, false);
        DiaryChrome.drawPencilRule(g, px + 8, hy + 10, pw - 16, px * 31 + py * 17 + 5);

        // Pie: filete, registro a la izquierda y sello a la derecha, cada uno
        // con su sitio. Antes compartian renglon con la fecha y se pisaban.
        int footY = py + ph - 15;
        int bodyLimit = footY - 12;
        DiaryChrome.drawPencilRule(g, px + 8, footY - 5, pw - 16, px * 17 + py * 13 + 3);

        int ledger = py + 21;
        ledger = writeRow(g, font, line1, px, pw, ledger, bodyLimit, DiaryChrome.INK_SUBTITLE);
        String cause = deathCause(screen, english);
        ledger = writeRow(g, font, cause, px, pw, ledger, bodyLimit, DiaryChrome.INK_TITLE);
        String where = cachedWhere != null && !cachedWhere.isEmpty()
            ? cachedWhere : deathWhere(english);
        ledger = writeRow(g, font, where, px, pw, ledger, bodyLimit, DiaryChrome.INK_SUBTITLE);
        String when = cachedWhen != null && !cachedWhen.isEmpty()
            ? cachedWhen : deathWhen(english);
        ledger = writeRow(g, font, when, px, pw, ledger, bodyLimit, DiaryChrome.INK_FLAVOR);
        String courtesy = english ? "The port notes it in its ledger."
            : "La aduana lo anota en su libro.";
        ledger = writeRow(g, font, courtesy, px, pw, ledger, bodyLimit, DiaryChrome.INK_FLAVOR);

        // v0.360.0: la fecha se arma una vez, al abrirse la hoja.
        String dated = cachedDated != null && !cachedDated.isEmpty()
            ? cachedDated : buildDated(english);
        writeRow(g, font, dated, px, pw, ledger, bodyLimit, DiaryChrome.INK_FLAVOR);

        String reg = "EC-QV/1897";
        String word = english ? "DECEASED" : "DECESO";
        int ww = DiaryChrome.widthCached(font, word);
        int rw = DiaryChrome.widthCached(font, reg);
        int sx = px + pw - 8 - ww;
        if (sx > px + 10) {
            int stamp = DiaryTheme.withAlpha(0x005C0A08, 190);
            int stampInk = DiaryTheme.withAlpha(0x005C0A08, 215);
            g.fill(sx - 3, footY - 2, sx + ww + 3, footY - 1, stamp);
            g.fill(sx - 3, footY + 9, sx + ww + 3, footY + 10, stamp);
            g.fill(sx - 3, footY - 2, sx - 2, footY + 10, stamp);
            g.fill(sx + ww + 2, footY - 2, sx + ww + 3, footY + 10, stamp);
            g.drawString(font, word, sx, footY, stampInk, false);
            // El registro solo si de verdad queda hueco a la izquierda del sello.
            if (px + 10 + rw + 8 <= sx - 4) {
                g.drawString(font, reg, px + 8, footY, DiaryChrome.INK_FLAVOR, false);
            }
        } else {
            g.drawString(font, DiaryChrome.fitCached(font, reg, pw - 16), px + 8, footY,
                DiaryChrome.INK_FLAVOR, false);
        }
    }

    /** v0.360.0: la fecha del parte, en numeros romanos como el sello. */
    private static String buildDated(boolean english) {
        try {
            java.util.Calendar cal = java.util.Calendar.getInstance();
            String[] romanMonths = { "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII" };
            return (english ? "dated " : "fechado ")
                + cal.get(java.util.Calendar.DAY_OF_MONTH) + " \u00b7 "
                + romanMonths[cal.get(java.util.Calendar.MONTH)] + " \u00b7 1897";
        } catch (Throwable ignored) {
            return "";
        }
    }

    /** v0.340.0: escribe un renglon si cabe; devuelve el siguiente cursor. */
    private static int writeRow(GuiGraphics g, Font font, String text, int px, int pw,
                                int y, int limit, int color) {
        if (text == null || text.isEmpty()) return y;
        if (y + 9 > limit) return y;
        g.drawString(font, DiaryChrome.fitCached(font, text, pw - 16), px + 8, y, color, false);
        return y + 10;
    }
}
