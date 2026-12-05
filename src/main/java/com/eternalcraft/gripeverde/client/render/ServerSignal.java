package com.eternalcraft.gripeverde.client.render;

import net.minecraft.client.gui.GuiGraphics;

/** Static transport indicators, using only the ping already supplied by Minecraft. */
public final class ServerSignal {
    public static final int PENDING = -3;
    public static final int OFFLINE = -2;
    public static final int INCOMPATIBLE = -1;

    private ServerSignal() {}

    public static int strength(boolean pinged, long ping, boolean compatible) {
        if (!pinged || ping == -2) return PENDING;
        if (ping < 0) return OFFLINE;
        if (!compatible) return INCOMPATIBLE;
        return ping < 150 ? 4 : ping < 300 ? 3 : ping < 600 ? 2 : 1;
    }

    /** Fixed 12 by 9 pixels. Text labels remain alongside these shapes. */
    public static void draw(GuiGraphics g, int x, int y, int state) {
        if (g == null) return;
        int error = 0xFF8C2A1E;
        if (state == PENDING) {
            for (int dot = 0; dot < 3; dot++) g.fill(x + dot * 4, y + 4, x + dot * 4 + 2, y + 6, 0xFF6B5533);
        } else if (state == OFFLINE) {
            for (int i = 0; i < 7; i++) {
                g.fill(x + 2 + i, y + 1 + i, x + 3 + i, y + 2 + i, error);
                g.fill(x + 8 - i, y + 1 + i, x + 9 - i, y + 2 + i, error);
            }
        } else if (state == INCOMPATIBLE) {
            g.fill(x + 5, y, x + 7, y + 5, error);
            g.fill(x + 5, y + 7, x + 7, y + 9, error);
        } else if (state >= 1 && state <= 4) {
            for (int bar = 0; bar < 4; bar++) {
                int height = 3 + bar * 2;
                int color = bar < state ? 0xFF355326 : 0x406B5533;
                g.fill(x + bar * 3, y + 9 - height, x + bar * 3 + 2, y + 9, color);
            }
        }
    }
}
