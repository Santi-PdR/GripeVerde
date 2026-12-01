package com.eternalcraft.gripeverde.client.render;

import java.util.Arrays;

/** Pixel spans for the existing moon: eight phases and a clipped, scaled surface. */
final class ProceduralMoon {
    static final int MAX_RADIUS = 96;
    // x, y, horizontal radius, vertical radius; thousandths of lunar radius.
    private static final int[][] CRATERS = {
        {-350, -200, 200, 130}, {280, 260, 160, 110},
        {-80, 450, 100, 70}, {250, -450, 110, 70},
        {-500, 260, 90, 60}, {520, -80, 70, 50}
    };
    /** face: {y,left,rightExclusive}; surface: {y,left,rightExclusive,shade}. */
    record Geometry(int[] face, int[] surface) {}
    private static final Geometry EMPTY = new Geometry(new int[0], new int[0]);
    private final Geometry[] phases = new Geometry[8];
    private int cachedRadius = -1;

    /** Match normal aspect ratios, but do not let an ultrawide window inflate the moon. */
    static int radius(int width, int height) {
        if (width <= 0 || height <= 0) return 0;
        return Math.max(1, Math.min(MAX_RADIUS, Math.min(width / 40, height / 20)));
    }

    /** Borrowed read-only arrays; at most eight geometries for one bounded radius. */
    Geometry get(int radius, int phase) {
        if (radius <= 0) return EMPTY;
        radius = Math.min(MAX_RADIUS, radius);
        if (phase < 0 || phase > 7) phase = 4;
        if (radius != cachedRadius) {
            Arrays.fill(phases, null);
            cachedRadius = radius;
        }
        if (phases[phase] != null) return phases[phase];
        if (phase == 0) return phases[phase] = EMPTY;
        int[] face = new int[(radius * 2 + 1) * 6];
        int n = 0;
        int shadow = phase == 1 ? -radius / 2 : phase == 7 ? radius / 2
            : phase == 3 ? -radius - 1 : radius + 1;
        for (int y = -radius; y <= radius; y++) {
            int dx = (int) Math.sqrt(radius * radius - y * y);
            int left = -dx, right = dx + 1;
            if (phase == 2) left = 0;
            else if (phase == 6) right = 1; // Mirror the right quarter, including its center column.
            if (phase == 4 || phase == 2 || phase == 6) {
                n = span(face, n, y, left, right);
            } else {
                // Keep the established shifted-disc terminator, excluding shadow pixels.
                n = span(face, n, y, left, Math.min(right, shadow - dx));
                n = span(face, n, y, Math.max(left, shadow + dx + 1), right);
            }
        }
        face = Arrays.copyOf(face, n);
        int count = radius < 3 ? 0 : radius < 8 ? 2 : radius < 20 ? 4 : CRATERS.length;
        // Each crater can intersect both lit spans on every row, never more.
        int[] surface = new int[count * (face.length / 3) * 4];
        int used = 0;
        for (int c = 0; c < count; c++) {
            int[] crater = CRATERS[c];
            int cx = Math.round(radius * crater[0] / 1000f);
            int cy = Math.round(radius * crater[1] / 1000f);
            int rx = Math.max(1, Math.round(radius * crater[2] / 1000f));
            int ry = Math.max(1, Math.round(radius * crater[3] / 1000f));
            for (int i = 0; i < face.length; i += 3) {
                int dy = face[i] - cy;
                if (Math.abs(dy) > ry) continue;
                double q = dy / (ry + 0.5);
                int dx = (int) Math.floor(rx * Math.sqrt(Math.max(0, 1 - q * q)));
                int left = Math.max(face[i + 1], cx - dx);
                int right = Math.min(face[i + 2], cx + dx + 1);
                if (right <= left) continue;
                surface[used++] = face[i];
                surface[used++] = left;
                surface[used++] = right;
                surface[used++] = dy == ry ? 1 : 0;
            }
        }
        return phases[phase] = new Geometry(face, Arrays.copyOf(surface, used));
    }

    private static int span(int[] out, int n, int y, int left, int right) {
        if (right > left) {
            out[n++] = y; out[n++] = left; out[n++] = right;
        }
        return n;
    }
}
