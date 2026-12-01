package com.eternalcraft.gripeverde.client.render;

import net.minecraft.client.gui.GuiGraphics;

/** Warm gaslight caught in damp air; drawn behind the existing iron fixture. */
final class GaslightBeam {
    private GaslightBeam() {}

    static void draw(GuiGraphics g, int cx, int headY, int groundY, int width, int height,
                     float flame, float hover, float time) {
        if (g == null || width <= 0 || height < 200 || groundY <= headY + 10) return;
        if (!Float.isFinite(flame) || !Float.isFinite(hover) || !Float.isFinite(time)) return;
        flame = Math.max(0.45f, Math.min(1.2f, flame));
        hover = Math.max(0f, Math.min(1f, hover));
        int top = Math.max(0, headY + 7), bottom = Math.min(height, groundY);
        int depth = bottom - top;
        if (depth <= 0) return;
        for (int band = 0; band < 16; band++) {
            int y = top + depth * band / 16;
            int end = top + depth * (band + 1) / 16;
            if (end <= y) continue;
            float t = (band + 0.5f) / 16f;
            int half = 3 + Math.round(t * Math.min(26f, height * 0.045f));
            int drift = Math.round((float) Math.sin(time * 0.65f + t * 2f) * t * 2f);
            int center = cx + drift;
            // Feather across the shaft as well as down it; no hard triangular edge.
            int alpha = Math.round((10f + hover * 9f) * flame * (1f - t * 0.65f));
            fill(g, center - half, y, center + half + 1, end, alpha / 3, width);
            fill(g, center - half * 2 / 3, y, center + half * 2 / 3 + 1, end, alpha / 3, width);
            fill(g, center - half / 3, y, center + half / 3 + 1, end, alpha / 2, width);
        }
    }

    private static void fill(GuiGraphics g, int left, int top, int right, int bottom, int alpha, int width) {
        left = Math.max(0, left);
        right = Math.min(width, right);
        if (right > left && alpha > 0) g.fill(left, top, right, bottom, (alpha << 24) | 0xEAAF58);
    }
}
