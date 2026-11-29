package com.eternalcraft.gripeverde.client.hud;

import com.eternalcraft.gripeverde.client.render.DiaryChrome;
import com.eternalcraft.gripeverde.client.render.PaperTexture;
import com.eternalcraft.gripeverde.config.ClientConfig;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;

/**
 * v0.295.0: el reloj de bolsillo, en partida.
 *
 * Una tira de papel rasgada en la esquina con lo que el cuaderno no puede
 * callar mientras se juega: la hora de verdad, el dia de la semana, el dia y
 * la hora del mundo, el clima, las coordenadas y el rato que se lleva dentro.
 *
 * No dibuja nada en menus, ni con F3 abierto, ni antes de que el mundo exista.
 */
public final class WatchHud {

    // v0.312.0: la tira crece para que quepan la fecha y el clima enteros.
    private static final int SLIP_W = 116;
    // v0.351.0: ancho maximo real de la tira (se mide linea por linea).
    private static final int SLIP_W_MAX = 200;
    private static final int SLIP_H = 42;
    private static final int MARGIN = 6;

    private static long worldSinceMs = 0L;
    private static java.lang.ref.WeakReference<Object> lastWorld = new java.lang.ref.WeakReference<>(null);
    private static String cachedLine1 = "";
    private static String cachedLine2 = "";
    private static String cachedLine3 = "";
    private static long cachedAtMs;
    private static boolean cacheValid;
    private static boolean cachedEnglish;

    public static void resetSession() {
        lastWorld.clear();
        worldSinceMs = 0L;
        cacheValid = false;
        cachedLine1 = cachedLine2 = cachedLine3 = "";
    }

    private WatchHud() {
    }

    /** Enganche desde RegisterGuiOverlaysEvent. */
    public static void render(GuiGraphics g, int screenW, int screenH) {
        if (!enabled()) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc == null || mc.font == null) return;
        if (mc.level == null || mc.player == null) {
            resetSession();
            return;
        }
        if (mc.screen != null) return;                 // en un menu no hay reloj
        if (mc.options != null && (mc.options.renderDebug || mc.options.hideGui)) return; // F3 manda
        if (screenW < 200 || screenH < 120) return;

        long now = Util.getMillis();
        if (lastWorld.get() != mc.level) {
            lastWorld = new java.lang.ref.WeakReference<>(mc.level);
            cacheValid = false;
            worldSinceMs = now;
        }
        refresh(now, mc);

        // v0.351.0: la tira se mide con lo que de verdad lleva escrito. Antes
        // tenia ancho fijo y el clima salia recortado ("despe...").
        int slipW = slipWidth(mc.font, screenW);
        int x = MARGIN;
        int y = MARGIN;
        int corner = corner();
        if (corner == 1 || corner == 3) x = screenW - slipW - MARGIN;
        else if (corner == 2) x = MARGIN;

        if (corner == 2) {
            y = screenH - SLIP_H - MARGIN;
        } else if (corner == 3) {
            // v0.320.0: con mapa en la esquina, el reloj se cuelga en la columna
            // derecha. Antes se iba abajo a la izquierda, que es la esquina del
            // chat.
            // v0.363.0: ya no se reserva hueco para un parte de coordenadas:
            // esas las escribe el mapa, y la casa no las repite.
            y = screenH - SLIP_H - MARGIN;
        }

        int alpha = fadeIn(now);
        if (alpha <= 4) return;

        PaperTexture.drawTornSlip(g, x, y, slipW, SLIP_H, 0xE6D2A6, 0x422810, alpha);
        Font font = mc.font;
        int ink = (Math.min(255, alpha + 20) << 24) | 0x241608;
        int soft = (Math.min(200, alpha) << 24) | 0x654025;

        g.drawString(font, DiaryChrome.fitCached(font, cachedLine1, slipW - 24), x + 7, y + 6, ink, false);
        g.drawString(font, DiaryChrome.fitCached(font, cachedLine2, slipW - 14), x + 7, y + 17, soft, false);
        g.drawString(font, DiaryChrome.fitCached(font, cachedLine3, slipW - 14), x + 7, y + 28, soft, false);

        // El lacre: un cuadradito rojo que late una vez por minuto, sin destellos.
        // v0.296.0: con movimiento reducido el lacre se queda quieto.
        int pulse = reducedMotion()
            ? 200
            : (int) (255 * (0.55 + 0.45 * Math.sin(now % 60_000L / 60_000.0 * Math.PI * 2)));
        int red = (Math.min(255, Math.max(90, pulse * alpha / 255)) << 24) | 0x6E1F16;
        g.fill(x + slipW - 12, y + 6, x + slipW - 7, y + 11, red);
    }

    /** Keep the 24px discovery slip above the watch when a minimap moves it here. */
    public static int gameToastTop(int screenH) {
        int bottom = screenH - 22;
        if (enabled() && corner() == 3) {
            bottom = Math.min(bottom, screenH - SLIP_H - MARGIN - 6);
        }
        return bottom - 24;
    }

    private static boolean enabled() {
        try {
            return ClientConfig.HUD_WATCH_ENABLED.get();
        } catch (Throwable ignored) {
            return true;
        }
    }

    private static boolean reducedMotion() {
        try {
            return com.eternalcraft.gripeverde.client.util.MotionPolicy.isReduced();
        } catch (Throwable ignored) {
            return false;
        }
    }

    private static int corner() {
        int corner;
        try {
            corner = Math.max(0, Math.min(2, ClientConfig.HUD_WATCH_CORNER.get()));
        } catch (Throwable ignored) {
            corner = 0;
        }
        // v0.301.0: si hay mapa en la esquina (JourneyMap y compania), el reloj
        // se aparta en vez de taparlo.
        // v0.320.0: se aparta a la columna derecha, no a la izquierda: abajo a
        // la izquierda vive el chat y el reloj se le sentaba encima.
        if (corner != 2 && minimapPresent()) return 3;
        return corner;
    }

    /** v0.351.0: ancho de la tira, medido con lo que lleva escrito. */
    private static int slipWidth(Font font, int screenW) {
        // v0.361.0: medir con la cache de anchos; Font.width recorre glifos y
        // esto se pedia en cada cuadro del HUD.
        int widest = 0;
        widest = Math.max(widest, DiaryChrome.widthCached(font, cachedLine1));
        widest = Math.max(widest, DiaryChrome.widthCached(font, cachedLine2));
        widest = Math.max(widest, DiaryChrome.widthCached(font, cachedLine3));
        int want = Math.min(SLIP_W_MAX, Math.max(SLIP_W, widest + 24));
        return Math.min(want, Math.max(60, screenW - MARGIN * 2));
    }

    /** v0.301.0: hay un mapa ocupando las esquinas de arriba. */
    private static boolean minimapPresent() {
        try {
            return net.minecraftforge.fml.ModList.get().isLoaded("journeymap")
                || net.minecraftforge.fml.ModList.get().isLoaded("xaerominimap")
                || net.minecraftforge.fml.ModList.get().isLoaded("xaeroworldmap");
        } catch (Throwable ignored) {
            return false;
        }
    }

    /** Entrada suave de medio segundo; con movimiento reducido aparece de golpe. */
    private static int fadeIn(long now) {
        boolean reduced;
        try {
            reduced = com.eternalcraft.gripeverde.client.util.MotionPolicy.isReduced();
        } catch (Throwable ignored) {
            reduced = false;
        }
        if (reduced) return 232;
        long age = now - worldSinceMs;
        if (age >= 500L) return 232;
        return (int) Math.max(0, Math.min(232, 232 * age / 500L));
    }

    /** Las tres lineas se rehacen dos veces por segundo, no en cada cuadro. */
    private static void refresh(long now, Minecraft mc) {
        boolean en = com.eternalcraft.gripeverde.client.lore.Discoveries.isEnglish();
        if (cacheValid && en == cachedEnglish && now - cachedAtMs >= 0 && now - cachedAtMs < 500L) return;
        cachedAtMs = now;
        cachedEnglish = en;
        cacheValid = true;
        java.util.Calendar cal = java.util.Calendar.getInstance();

        String[] daysEs = {"dom", "lun", "mar", "mie", "jue", "vie", "sab"};
        String[] daysEn = {"sun", "mon", "tue", "wed", "thu", "fri", "sat"};
        int dow = Math.max(0, Math.min(6, cal.get(java.util.Calendar.DAY_OF_WEEK) - 1));
        String clock = String.format(java.util.Locale.ROOT, "%02d:%02d",
            cal.get(java.util.Calendar.HOUR_OF_DAY), cal.get(java.util.Calendar.MINUTE));
        // v0.312.0: la fecha de verdad, en numeral romano, detras del dia.
        String[] roman = {"I","II","III","IV","V","VI","VII","VIII","IX","X","XI","XII"};
        String date = cal.get(java.util.Calendar.DAY_OF_MONTH) + "\u00b7"
            + roman[Math.max(0, Math.min(11, cal.get(java.util.Calendar.MONTH)))];
        cachedLine1 = clock + "  " + (en ? daysEn : daysEs)[dow] + "  " + date;

        long day = 1L;
        long worldClock = 0L;
        boolean rain = false;
        boolean storm = false;
        try {
            long dayTime = mc.level.getDayTime();
            day = Math.floorDiv(dayTime, 24000L) + 1L;
            worldClock = Math.floorMod(dayTime, 24000L);
            rain = mc.level.isRaining();
            storm = mc.level.isThundering();
        } catch (Throwable ignored) {
        }
        int hours = (int) ((worldClock / 1000L + 6L) % 24L);
        int minutes = (int) ((worldClock % 1000L) * 60L / 1000L);
        String weather = storm ? (en ? "storm" : "tormenta")
            : (rain ? (en ? "rain" : "lluvia") : (en ? "clear" : "despejado"));
        cachedLine2 = (en ? "day " : "dia ") + day + "  "
            + String.format(java.util.Locale.ROOT, "%02d:%02d", hours, minutes)
            + "  " + weather;

        // v0.363.0: el reloj ya no lleva coordenadas. Las escribe el mapa —el
        // JourneyMap bajo su minimapa, con su letra y su formato— y la casa no
        // repite ese parte. Se quito la opcion entera: ni ajuste, ni papelito.
        long mins = Math.max(0L, (now - worldSinceMs) / 60_000L);
        cachedLine3 = mins + (en ? " min in" : " min aqui");
        // v0.351.0: el recorte se mide contra el ancho maximo de la tira, no
        // contra un ancho fijo que dejaba el clima a medias.
        cachedLine1 = DiaryChrome.fitText(mc.font, cachedLine1, SLIP_W_MAX - 22);
        cachedLine2 = DiaryChrome.fitText(mc.font, cachedLine2, SLIP_W_MAX - 14);
        cachedLine3 = DiaryChrome.fitText(mc.font, cachedLine3, SLIP_W_MAX - 14);
    }
}
