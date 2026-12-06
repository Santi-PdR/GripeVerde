package com.eternalcraft.gripeverde.client.render;

import net.minecraft.client.gui.GuiGraphics;

/** Bounded, shared ellipse profiles. No square roots or allocations while drawing. */
final class ProceduralClouds {
    private ProceduralClouds() {}
    private static final float[][] SHAPE = new float[9][];
    private static final float[][] DENSITY = new float[9][];
    static {
        for (int bands = 3; bands <= 8; bands++) {
            SHAPE[bands] = new float[bands];
            DENSITY[bands] = new float[bands];
            for (int b = 0; b < bands; b++) {
                float edge = Math.abs((b + 0.5f) / bands * 2f - 1f);
                SHAPE[bands][b] = (float)Math.sqrt(Math.max(0f, 1f - edge * edge));
                DENSITY[bands][b] = 0.45f + 0.55f * (1f - edge);
            }
        }
    }

    /** Wrap only once the entire cloud has crossed an edge, at any GUI width. */
    static int origin(int viewportW, int cloudW, float base, float travel) {
        float phase = base + travel;
        phase -= (float)Math.floor(phase);
        return (int)(phase * (viewportW + cloudW + 8f)) - cloudW - 4;
    }

    static void drawMass(GuiGraphics g, int cx, int cy, int halfW, int halfH,
                         int alpha, int rgb, int viewportW, int viewportH) {
        if (g == null || viewportW <= 0 || viewportH <= 0 || halfW < 2 || halfH < 1 || alpha < 3) return;
        if (cx + halfW <= 0 || cx - halfW >= viewportW || cy + halfH <= 0 || cy - halfH >= viewportH) return;
        int bands = Math.max(3, Math.min(8, halfH));
        for (int b = 0; b < bands; b++) {
            int hw = (int)(halfW * SHAPE[bands][b]);
            int y0 = cy - halfH + 2 * halfH * b / bands;
            int y1 = cy - halfH + 2 * halfH * (b + 1) / bands;
            int a = (int)(alpha * DENSITY[bands][b]);
            int left = Math.max(0, cx - hw), right = Math.min(viewportW, cx + hw);
            int top = Math.max(0, y0), bottom = Math.min(viewportH, Math.max(y0 + 1, y1));
            if (hw < 2 || a < 3 || right <= left || bottom <= top) continue;
            g.fill(left, top, right, bottom, AtmosphereRenderer.withAlpha(rgb, a));
        }
    }
}
