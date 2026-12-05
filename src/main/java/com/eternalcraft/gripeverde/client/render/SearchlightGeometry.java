package com.eternalcraft.gripeverde.client.render;

/** Fixed-size four-way cache, with exact keys and reusable segment buffers. */
final class SearchlightGeometry {
    private static final int SETS = 64;
    private static final int WAYS = 4;
    private final int[] angles = new int[SETS * WAYS];
    private final int[] lengths = new int[SETS * WAYS];
    private final int[] widths = new int[SETS * WAYS];
    private final int[] alphas = new int[SETS * WAYS];
    private final int[] victims = new int[SETS];
    private final int[][] segments = new int[SETS * WAYS][];

    /** Format: exclusive end index, then {left, top, right, bottom, alpha} tuples.
     * Returned storage is borrowed until another lookup evicts that slot; render
     * it immediately, never retain it as an immutable scene snapshot.
     */
    int[] get(int angle, int length, int halfWidth, int alpha) {
        int hash = ((angle * 31 + length) * 31 + halfWidth) * 31 + alpha;
        hash ^= hash >>> 16;
        int set = hash & (SETS - 1);
        int base = set * WAYS;
        int empty = -1;
        for (int way = 0; way < WAYS; way++) {
            int slot = base + way;
            if (segments[slot] == null) { if (empty < 0) empty = slot; continue; }
            if (angles[slot] == angle && lengths[slot] == length
                    && widths[slot] == halfWidth && alphas[slot] == alpha) return segments[slot];
        }
        int slot = empty >= 0 ? empty : base + (victims[set]++ & (WAYS - 1));
        int[] out = segments[slot];
        if (out == null) out = segments[slot] = new int[1 + 22 * 5];
        angles[slot] = angle; lengths[slot] = length; widths[slot] = halfWidth; alphas[slot] = alpha;
        double dx = Math.cos(angle / 1024f), dy = Math.sin(angle / 1024f);
        int previousX = 0, previousY = 0, previousHalf = 1;
        int n = 1;
        for (int i = 1; i <= 22; i++) {
            float p = i / 22f;
            int x = (int)(dx * length * p), y = (int)(dy * length * p);
            int half = 1 + (int)(halfWidth * p);
            int opacity = (int)(alpha * (1f - p * 0.8f));
            int span = Math.max(previousHalf, half);
            if (opacity > 1) {
                out[n++] = Math.min(previousX, x);
                // Cover BOTH endpoints in Y as well as X. The old beam joined
                // X endpoints but only covered the current Y, leaving vertical gaps.
                out[n++] = Math.min(previousY, y) - span;
                out[n++] = Math.max(previousX, x) + 1;
                out[n++] = Math.max(previousY, y) + span;
                out[n++] = opacity;
            }
            previousX = x; previousY = y; previousHalf = half;
        }
        out[0] = n;
        return out;
    }
}
