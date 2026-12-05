package com.eternalcraft.gripeverde.client.render;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;

/**
 * Centralized scene renderer - Single source of truth for Title and all Diary screens.
 * Professional overhaul:
 *  - LOD aware: reduces effects on small heights / high GUI scale
 *  - Eliminates duplicated pipeline code across 14 screens
 *  - Provides consistent overlay darkness and film grain
 */
@OnlyIn(Dist.CLIENT)
public final class QuarantineSceneRenderer {

    private QuarantineSceneRenderer() {}

    public static boolean hasActiveWorld() {
        Minecraft mc = Minecraft.getInstance();
        return mc != null && mc.level != null;
    }

    private static boolean reducedMotion() {
        try {
            return com.eternalcraft.gripeverde.config.ClientConfig.REDUCED_MOTION.get();
        } catch (IllegalStateException ignored) {
            return false;
        }
    }

    // ── Tick ──
    public static void tick(float delta) {
        if (hasActiveWorld() || !Float.isFinite(delta) || delta <= 0f) return;
        // A resumed/minimized client must not fast-forward every particle/event.
        delta = Math.min(delta, 0.1f);
        AtmosphereRenderer.tick(delta);
        VictorianSkyline.tick(delta);
        LivingAtmosphere.tick(delta);
        tickDust(delta);
        try {
            com.eternalcraft.gripeverde.client.audio.MenuMusic.tick();
            com.eternalcraft.gripeverde.client.audio.MenuAmbience.tick();
        } catch (Throwable ignored) {}
    }

    // ── Full scene for Title ──
    public static void renderTitleScene(GuiGraphics g, int w, int h) {
        if (g == null || w <= 0 || h <= 0) return;
        com.eternalcraft.gripeverde.client.audio.MenuAmbience.setPocketWatchVisible(h >= 290);

        AtmosphereRenderer.renderSky(g, w, h);
        // Horizon illumination belongs behind the city, not over foreground/UI.
        renderDistantFactoryGlow(g, w, h);
        renderInfectedHorizon(g, w, h);
        VictorianSkyline.renderBackground(g, w, h);
        AtmosphereRenderer.renderSearchlights(g, w, h);
        VictorianSkyline.renderGhoulWatcher(g, w, h);
        // v0.364.0: calima entre la ciudad y la niebla, para que la silueta no
        // corte el cielo de golpe.
        LivingAtmosphere.renderHorizonHaze(g, w, h);
        LivingAtmosphere.renderFogLow(g, w, h);
        // v0.358.0: segunda niebla, mas alta y en sentido contrario: paralaje.
        LivingAtmosphere.renderFogDrift(g, w, h);
        VictorianSkyline.renderForeground(g, w, h);
        LivingAtmosphere.renderStreetLevel(g, w, h);
        LivingAtmosphere.renderAir(g, w, h);
        LivingAtmosphere.renderFlash(g, w, h);
        LivingAtmosphere.renderVignette(g, w, h);
        renderFilmGrain(g, w, h);
        renderAtmosphericDust(g, w, h);
    }

    // ── Light scene for Diary screens (parchment overlay, street only, no fog/air heavy) ──
    public static void renderDiaryBackground(GuiGraphics g, int w, int h) {
        if (g == null || w <= 0 || h <= 0) return;
        if (hasActiveWorld()) {
            // Mientras la partida sigue viva, el diario solo aplica un velo fijo.
            // No dibuja cielo, tormenta, grano ni partículas sobre el mundo.
            g.fill(0, 0, w, h, 0x99060401);
            return;
        }
        g.fill(0, 0, w, h, 0xFF060401);
        // v0.364.0: cielo abreviado (sin estrellas ni pajaros) detras del velo.
        AtmosphereRenderer.renderSkyLight(g, w, h);
        VictorianSkyline.renderBackground(g, w, h);
        VictorianSkyline.renderForeground(g, w, h);
        LivingAtmosphere.renderStreet(g, w, h);
        LivingAtmosphere.renderStormVeil(g, w, h);
        LivingAtmosphere.renderVignette(g, w, h);
        // Overlay oscuro del gabinete
        g.fill(0, 0, w, h, DiaryChrome.OVERLAY_COL);
        // v0.358.0: y encima el charco de luz de la lampara, para que la hoja
        // no se lea contra un velo plano.
        LivingAtmosphere.renderDeskGlow(g, w, h);
    }

    // ── Film grain subtle to add depth without texture ──
    private static final java.util.Random GRAIN_RNG = new java.util.Random(0x46494C4C);
    private static long lastGrainMs = 0L;
    private static int[] grainX = new int[48];
    private static int[] grainY = new int[48];
    private static int[] grainCol = new int[48];
    private static int grainW = -1;
    private static int grainH = -1;

    private static void renderFilmGrain(GuiGraphics g, int w, int h) {
        long now = System.currentTimeMillis();
        if (lastGrainMs == 0L || w != grainW || h != grainH
                || (!reducedMotion() && now - lastGrainMs > 90L)) {
            lastGrainMs = now;
            grainW = w;
            grainH = h;
            for (int i = 0; i < grainX.length; i++) {
                grainX[i] = GRAIN_RNG.nextInt(Math.max(1, w));
                grainY[i] = GRAIN_RNG.nextInt(Math.max(1, h));
                int v = GRAIN_RNG.nextInt(18) + 8;
                int alpha = GRAIN_RNG.nextInt(10) + 3;
                grainCol[i] = (alpha << 24) | (v << 16) | (v << 8) | v;
            }
        }
        for (int i = 0; i < grainX.length; i++) {
            int x = grainX[i];
            int y = grainY[i];
            if (x < w && y < h) {
                g.fill(x, y, x + 1, y + 1, grainCol[i]);
            }
        }
    }

    // ── Microdust floating in amber light (title only) ──
    private static final int DUST_COUNT = 18;
    // v0.21.3: RNG compartido con seed fija (sin Math.random en el loop caliente).
    private static final java.util.Random RND = new java.util.Random(0xD05E);
    private static final float[][] dust = new float[DUST_COUNT][4];

    static {
        for (int i = 0; i < DUST_COUNT; i++) {
            dust[i][0] = RND.nextFloat();
            dust[i][1] = RND.nextFloat();
            dust[i][2] = 0.0006f + RND.nextFloat() * 0.0012f;
            dust[i][3] = RND.nextFloat() * 6.28f;
        }
    }

    private static void tickDust(float delta) {
        if (reducedMotion()) return;

        for (int i = 0; i < DUST_COUNT; i++) {
            dust[i][1] -= dust[i][2] * delta * 60f;
            dust[i][3] += delta * 0.7f;
            if (dust[i][1] < -0.05f) {
                dust[i][0] = RND.nextFloat();
                dust[i][1] = 1.05f;
            }
        }
    }

    private static void renderAtmosphericDust(GuiGraphics g, int w, int h){
        if (h<320) return;
        for(int i=0;i<DUST_COUNT;i++){
            int dx = (int)(dust[i][0]*w);
            int dy = (int)(dust[i][1]*h*0.55f);
            int alpha = 18 + (int)(Math.sin(dust[i][3])*10+10);
            int col = (alpha<<24) | 0xC9B78A;
            int sz = (i%3==0)?2:1;
            g.fill(dx,dy,dx+sz,dy+sz,col);
        }
    }

    /** Static, menu-only toxic haze behind the skyline; no gameplay or per-frame allocations. */
    private static void renderInfectedHorizon(GuiGraphics g, int w, int h) {
        if (h < 320 || w < 500) return;
        int horizon = (int)(h * 0.67f);
        int center = (int)(w * 0.77f);
        int spread = Math.max(24, w / 12);
        g.fill(center - spread * 2, horizon, center + spread * 2, horizon + Math.max(5, h / 32),
            AtmosphereRenderer.withAlpha(0x003A5028, 7));
        g.fill(center - spread, horizon + 2, center + spread, horizon + Math.max(7, h / 22),
            AtmosphereRenderer.withAlpha(0x003A5028, 11));
        g.fill(center - spread / 2, horizon + 4, center + spread / 2, horizon + Math.max(9, h / 18),
            AtmosphereRenderer.withAlpha(0x004B6230, 13));
    }

    private static void renderDistantFactoryGlow(GuiGraphics g, int w, int h){
        // Subtle amber glow on horizon, breathing 0.22Hz
        float breath = reducedMotion()
            ? 0.85f
            : (float)(Math.sin(System.currentTimeMillis()/1000.0*0.22*6.28)*0.15+0.85);
        int alpha = (int)(16*breath);
        int top = (int)(h*0.60f);
        int bot = top + Math.max(10, h/18);
        g.fill(0, top, w, bot, AtmosphereRenderer.withAlpha(0x004A2E18, alpha));
        // Second lower band faint
        g.fill(0, bot, w, bot+Math.max(4,h/40), AtmosphereRenderer.withAlpha(0x002A1810, alpha/2));
    }
}
