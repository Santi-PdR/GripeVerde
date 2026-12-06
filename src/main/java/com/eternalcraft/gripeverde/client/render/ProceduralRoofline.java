package com.eternalcraft.gripeverde.client.render;

import net.minecraft.client.gui.GuiGraphics;

/** Small deterministic roof silhouettes, built on resize, never randomly per frame. */
final class ProceduralRoofline {
    private ProceduralRoofline() {}

    static int[] build(int[] left, int[] right, int[] top, boolean foreground) {
        // At most five rectangles per facade, including its cornice.
        int[] rects = new int[left.length * 5 * 4];
        int count = 0;
        for (int i = 0; i < left.length; i++) {
            int x = left[i], end = right[i], y = top[i];
            int width = end - x;
            if (width <= 0) continue;
            int rise = Math.max(1, Math.min(foreground ? 8 : 5, width / 9));
            int style = (i * 7 + (foreground ? 1 : 0)) % 3;
            int tiers = width < 12 ? 1 : style == 0 ? 1 : style == 1 ? 3 : 4;
            for (int tier = 0; tier < tiers; tier++) {
                // Flat parapet, mansard or stepped gable. Existing windows,
                // chimneys and interactive landmarks keep their coordinates.
                int inset = tiers == 1 ? 0 : tier * Math.max(1, width / (tiers * 3));
                int roofY = y - Math.max(1, rise * (tier + 1) / tiers);
                rects[count++] = x + inset;
                rects[count++] = roofY;
                rects[count++] = end - inset;
                rects[count++] = y;
            }
            rects[count++] = x;
            rects[count++] = y;
            rects[count++] = end;
            rects[count++] = y + 1;
        }
        return java.util.Arrays.copyOf(rects, count);
    }

    static void draw(GuiGraphics g, int[] rects, int color) {
        for (int i = 0; i < rects.length; i += 4) {
            g.fill(rects[i], rects[i + 1], rects[i + 2], rects[i + 3], color);
        }
    }
}
