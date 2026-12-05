package com.eternalcraft.gripeverde.client.render;

import net.minecraft.client.gui.GuiGraphics;

/** Ink brackets for an actual selection, never for mere pointer hover. */
public final class LedgerRowAccent {
    private LedgerRowAccent() {}

    public static void draw(GuiGraphics g, int left, int top, int right, int bottom,
                            int clipTop, int clipBottom) {
        if (g == null || right - left < 14 || bottom - top < 12 || clipBottom <= clipTop) return;
        fill(g, left, top, right, bottom, clipTop, clipBottom, 0x145C3C20);
        int ink = 0xFF78452D;
        // Corners belong to the logical row: scrolling does not pin them to the viewport.
        fill(g, left + 1, top + 1, left + 7, top + 2, clipTop, clipBottom, ink);
        fill(g, left + 1, top + 1, left + 2, top + 6, clipTop, clipBottom, ink);
        fill(g, right - 7, top + 1, right - 1, top + 2, clipTop, clipBottom, ink);
        fill(g, right - 2, top + 1, right - 1, top + 6, clipTop, clipBottom, ink);
        fill(g, left + 1, bottom - 2, left + 7, bottom - 1, clipTop, clipBottom, ink);
        fill(g, left + 1, bottom - 6, left + 2, bottom - 1, clipTop, clipBottom, ink);
        fill(g, right - 7, bottom - 2, right - 1, bottom - 1, clipTop, clipBottom, ink);
        fill(g, right - 2, bottom - 6, right - 1, bottom - 1, clipTop, clipBottom, ink);
    }

    private static void fill(GuiGraphics g, int left, int top, int right, int bottom,
                             int clipTop, int clipBottom, int color) {
        top = Math.max(top, clipTop);
        bottom = Math.min(bottom, clipBottom);
        if (bottom > top) g.fill(left, top, right, bottom, color);
    }
}
