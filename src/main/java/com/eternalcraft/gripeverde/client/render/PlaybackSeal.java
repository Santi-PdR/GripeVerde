package com.eternalcraft.gripeverde.client.render;

import net.minecraft.client.gui.GuiGraphics;

/** Tiny engraved record: transport state, not a fabricated audio spectrum. */
public final class PlaybackSeal {
    private PlaybackSeal() {}

    /** Fixed 20 by 20 decoration; never draws outside its reserved player column. */
    public static void draw(GuiGraphics g, int x, int y, boolean playing, boolean paused, float turns) {
        if (g == null) return;
        int brass = playing || paused ? 0xFF96723D : 0xFF86775F;
        int groove = 0xFF4D4031;
        for (int row = -8; row <= 8; row++) {
            int half = (int) Math.sqrt(81 - row * row);
            g.fill(x + 10 - half, y + 10 + row, x + 11 + half, y + 11 + row, brass);
            if (Math.abs(row) < 7) {
                int inner = (int) Math.sqrt(49 - row * row);
                g.fill(x + 10 - inner, y + 10 + row, x + 11 + inner, y + 11 + row, groove);
            }
        }
        if (!Float.isFinite(turns)) turns = 0;
        double angle = turns * Math.PI * 2;
        int dx = (int) Math.round(Math.cos(angle) * 5);
        int dy = (int) Math.round(Math.sin(angle) * 5);
        g.fill(x + 10 + dx, y + 10 + dy, x + 11 + dx, y + 11 + dy, 0xFFD6B66F);
        g.fill(x + 8, y + 8, x + 13, y + 13, 0xFFBC8A46);
        g.fill(x + 10, y + 10, x + 11, y + 11, 0xFF281C12);
        if (paused) {
            g.fill(x + 7, y + 7, x + 9, y + 14, 0xFFF0DCAB);
            g.fill(x + 12, y + 7, x + 14, y + 14, 0xFFF0DCAB);
        } else if (!playing) {
            g.fill(x + 7, y + 7, x + 14, y + 14, 0xFFA4967C);
        }
    }
}
