package com.eternalcraft.gripeverde.client.util;

/**
 * Interpolacion suave 0.0 -> 1.0 con easing.
 * Usar tick() cada frame con deltaSeconds.
 */
public class EasedValue {
    private float current = 0f;
    private float target = 0f;
    private final float speed;
    private boolean clockStarted;
    private long lastFrameNanos;

    public EasedValue(float speedPerSecond) {
        this.speed = Float.isFinite(speedPerSecond) && speedPerSecond > 0 ? speedPerSecond : 1f;
    }

    public void setTarget(boolean on) {
        this.target = on ? 1f : 0f;
    }

    /** Set both endpoints at once for reduced-motion or live-world UI. */
    public void snapTo(boolean on) {
        this.current = this.target = on ? 1f : 0f;
        this.clockStarted = false;
    }

    public void tick(float deltaSeconds) {
        if (!Float.isFinite(deltaSeconds) || deltaSeconds <= 0) return;
        float diff = target - current;
        float step = speed * deltaSeconds;
        if (Math.abs(diff) <= step) {
            current = target;
        } else {
            current += Math.signum(diff) * step;
        }
    }

    /** Render interpolation is not a frame duration. Drive hover from elapsed time. */
    public void animate(boolean on, boolean reduced) {
        animate(on, reduced, System.nanoTime());
    }

    /** Explicit monotonic time also makes the visual transition reproducible in tests. */
    public void animate(boolean on, boolean reduced, long nowNanos) {
        if (reduced) {
            snapTo(on);
            return;
        }
        setTarget(on);
        if (clockStarted) {
            long elapsed = nowNanos - lastFrameNanos;
            if (elapsed > 0) tick(Math.min(0.1f, elapsed / 1_000_000_000f));
        }
        lastFrameNanos = nowNanos;
        clockStarted = true;
    }

    public float get() {
        return current;
    }

    /** Easing cubic out para movimiento con peso. */
    public float getEased() {
        float t = current;
        return 1f - (float) Math.pow(1f - t, 3);
    }

    /** Lerp entre dos colores ARGB usando el valor actual. */
    public int lerpColor(int colorA, int colorB) {
        float t = getEased();
        int a = lerpChannel((colorA >> 24) & 0xFF, (colorB >> 24) & 0xFF, t);
        int r = lerpChannel((colorA >> 16) & 0xFF, (colorB >> 16) & 0xFF, t);
        int g = lerpChannel((colorA >> 8)  & 0xFF, (colorB >> 8)  & 0xFF, t);
        int b = lerpChannel(colorA & 0xFF, colorB & 0xFF, t);
        return (a << 24) | (r << 16) | (g << 8) | b;
    }

    private static int lerpChannel(int a, int b, float t) {
        return (int) (a + (b - a) * t);
    }
}
