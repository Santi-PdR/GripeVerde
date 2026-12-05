package com.eternalcraft.gripeverde.client.render;

import net.minecraft.client.gui.GuiGraphics;

/** Shared rain geometry for rendering and mouse picking. No per-drop objects. */
final class ProceduralRain {
    private ProceduralRain() {}

    static int length(int index) { return 4 + (index % 3) * 2; }

    static float impactY(int index) {
        return 0.85f + 0.11f * ((index * 13) % 40) / 39f;
    }

    static float position(float normalized, int pass) {
        float position = normalized + (pass == 0 ? 0f : 0.37f);
        return position - (float)Math.floor(position);
    }

    static int x(float normalized, int pass, int width) {
        return Math.min(width - 1, (int)(position(normalized, pass) * width));
    }

    static int slant(int index, float gust) {
        return Math.round(Math.max(0f, Math.min(1f, gust)) * length(index) / 2f);
    }

    static void draw(GuiGraphics g, int x, int y, int index, float gust,
                     int rgb, int alpha, int width, int floor) {
        int length = length(index), lean = slant(index, gust);
        // x is the landing anchor. The sloping head trails upwind so the tip
        // reaches the same x used by the impact pool, regardless of wind.
        x -= lean;
        int middle = x + lean / 2;
        // The two halves share their middle column, even in strong wind.
        fill(g, x, y, middle + 1, y + length / 2, rgb, alpha, width, floor);
        fill(g, middle, y + length / 2, x + lean + 1, y + length, rgb, alpha, width, floor);
    }

    private static void fill(GuiGraphics g, int x, int y, int right, int bottom,
                             int rgb, int alpha, int width, int floor) {
        x = Math.max(0, x); y = Math.max(0, y);
        right = Math.min(width, right); bottom = Math.min(floor, bottom);
        if (right <= x || bottom <= y || alpha < 2) return;
        g.fill(x, y, right, bottom, AtmosphereRenderer.withAlpha(rgb, alpha));
    }

    static double hitDistance(double mx, double my, int x, int y, int index,
                              float gust, int width, int floor) {
        int length = length(index), lean = slant(index, gust);
        int top = Math.max(0, y), bottom = Math.min(floor, y + length);
        int right = Math.min(width, x + 1);
        x = Math.max(0, x - lean);
        if (bottom <= top || right <= x) return Double.POSITIVE_INFINITY;
        if (mx < x - 2 || mx > right + 2 || my < top - 2 || my > bottom + 2)
            return Double.POSITIVE_INFINITY;
        double dx = mx - (x + right) / 2.0, dy = my - (top + bottom) / 2.0;
        return dx * dx + dy * dy;
    }
}
