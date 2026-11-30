package com.eternalcraft.gripeverde.client.render;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.resources.ResourceLocation;

/** Illustrated, menu-only street. Cover-crops instead of stretching ultrawide/4:3 views. */
public final class TitleBackdrop {
    private TitleBackdrop() {}
    public static final int IMAGE_WIDTH = 1024;
    public static final int IMAGE_HEIGHT = 572;
    private static final ResourceLocation IMAGE = new ResourceLocation(
        "gripeverde", "textures/gui/title/quarantine_street.png");

    public static boolean draw(GuiGraphics g, int w, int h) {
        if (g == null || w <= 0 || h <= 0) return false;
        Minecraft mc = Minecraft.getInstance();
        if (mc == null) return false;
        try {
            // Resolve against the current packs, including immediately after a
            // reload. No image decoding, files opened or textures loaded by us.
            if (mc.getResourceManager().getResource(IMAGE).isEmpty()) return false;
            float scale = Math.max(w / (float) IMAGE_WIDTH, h / (float) IMAGE_HEIGHT);
            int cropW = Math.max(1, Math.min(IMAGE_WIDTH, Math.round(w / scale)));
            int cropH = Math.max(1, Math.min(IMAGE_HEIGHT, Math.round(h / scale)));
            g.blit(IMAGE, 0, 0, w, h, (IMAGE_WIDTH - cropW) / 2f,
                (IMAGE_HEIGHT - cropH) / 2f, cropW, cropH, IMAGE_WIDTH, IMAGE_HEIGHT);
            // Keep the existing crest and controls readable without flattening
            // the lanterns/architecture on the right into another dark veil.
            g.fillGradient(0, 0, w, Math.max(1, h / 3), 0x65060403, 0x00060403);
            g.fillGradient(0, h * 2 / 3, w, h, 0x00060403, 0x80060403);
            return true;
        } catch (RuntimeException unavailable) {
            return false; // The procedural scene remains a usable fallback.
        }
    }
}
