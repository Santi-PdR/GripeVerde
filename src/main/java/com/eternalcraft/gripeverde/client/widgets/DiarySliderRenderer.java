package com.eternalcraft.gripeverde.client.widgets;

import com.eternalcraft.gripeverde.client.render.DiaryChrome;
import com.eternalcraft.gripeverde.client.render.DiaryTheme;
import com.eternalcraft.gripeverde.client.render.DiaryTypography;
import com.eternalcraft.gripeverde.client.render.PaperTexture;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;

/** Shared geometry for all diary sliders; label and moving parts never share a row. */
public final class DiarySliderRenderer {
    private DiarySliderRenderer() {}

    /** Keep an explicit percentage intact when only the name needs shortening.
     * Generic labels without a numeric percent suffix keep the usual fitting.
     * This is paint-only: the full widget message/narration is not modified.
     */
    private static String fitLabel(Font font, String text, int maxWidth) {
        if (text == null || text.isEmpty()) return "";
        if (DiaryChrome.widthCached(font, text) <= maxWidth) return text;
        int start = text.lastIndexOf(' ') + 1;
        int end = text.length() - 1;
        boolean percent = text.charAt(end) == '%' && start < end;
        for (int i = start; percent && i < end; i++) {
            char c = text.charAt(i);
            if (c < '0' || c > '9') percent = false;
        }
        if (!percent) return DiaryTypography.fitString(font, text, maxWidth);
        String value = text.substring(start);
        int valueWidth = DiaryChrome.widthCached(font, value);
        // A partial numeric value would misrepresent the setting.
        if (valueWidth > maxWidth) return "";
        int gap = DiaryChrome.widthCached(font, " ");
        String name = DiaryTypography.fitString(font, text.substring(0, start).stripTrailing(),
            Math.max(0, maxWidth - valueWidth - gap));
        return name.isEmpty() ? value : name + " " + value;
    }

    public static void draw(GuiGraphics g, Font font, int x, int y, int w, int h,
                            double value, Component message, boolean hovered, int paper) {
        if (g == null || w <= 0 || h <= 0) return;
        g.fill(x, y, x + w, y + h, paper);
        if (w < 12 || h < 5) return;
        PaperTexture.drawWornBorder(g, x, y, w, h, 0x60422810, x * 31 + y * 17 + w);

        // A font/resource pack can change lineHeight. Reserve its real height,
        // not a hard-coded 9px, before placing any track, ticks or thumb.
        String label = "";
        int labelY = y + (h >= 20 ? 2 : 1);
        int labelBottom = y + 1;
        if (font != null && font.lineHeight > 0 && message != null
                && h >= font.lineHeight + 2) {
            label = fitLabel(font, message.getString(), Math.max(0, w - 8));
            if (!label.isEmpty()) labelBottom = labelY + font.lineHeight;
        }

        int trackX1 = x + 4;
        int trackX2 = x + w - 4;
        int bottom = y + h - 1;
        int trackY = Math.max(y + h - 3, labelBottom);
        int trackBottom = Math.min(bottom, trackY + 2);
        if (trackBottom > trackY) {
            g.fill(trackX1, trackY, trackX2, trackBottom, 0x70422810);
            int tickTop = Math.max(labelBottom, trackY - 2);
            if (tickTop < trackY) {
                for (int i = 0; i <= 4; i++) {
                    int tx = trackX1 + (trackX2 - trackX1) * i / 4;
                    g.fill(tx, tickTop, tx + 1, trackY, 0x50422810);
                }
            }

            double position = Double.isFinite(value) ? Math.max(0, Math.min(1, value)) : 0;
            int center = trackX1 + (int) Math.round(position * (trackX2 - trackX1));
            g.fill(trackX1, trackY, center, trackBottom, hovered ? 0xC08A6A2D : 0xA06B4A2E);
            int thumbTop = Math.max(labelBottom, trackY - 3);
            g.fill(center - 3, thumbTop, center + 3, bottom, hovered ? 0xFF6B3A18 : 0xFF4A2810);
            g.fill(center - 3, thumbTop, center - 2, bottom, 0xA0804A22);
            g.fill(center + 2, thumbTop, center + 3, bottom, 0x80200E05);
        }

        // Never split a label around the needle: the suffix/percentage could
        // disappear altogether when the second half no longer fitted.
        if (!label.isEmpty()) {
            int textX = x + (w - DiaryChrome.widthCached(font, label)) / 2;
            DiaryTypography.draw(g, font, label, textX, labelY,
                hovered ? DiaryTheme.INK_BLACK : DiaryTheme.INK);
        }
    }
}
