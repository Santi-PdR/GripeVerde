package com.eternalcraft.gripeverde.client.util;

/** Monotonic, frame-rate-independent press and wax-seal feedback. */
public final class ButtonPressFeedback {
    private static final long PRESS_NANOS = 110_000_000L;
    private static final long SEAL_NANOS = 180_000_000L;
    public record Frame(boolean pressed, float sealProgress) {}
    private static final Frame IDLE = new Frame(false, -1f);
    private long startedAt;
    private boolean active;

    public void start() { start(System.nanoTime()); }
    public void start(long nowNanos) { startedAt = nowNanos; active = true; }
    public void reset() { active = false; }
    public Frame sample() { return sample(System.nanoTime()); }
    public Frame sample(long nowNanos) {
        if (!active) return IDLE;
        long elapsed = nowNanos - startedAt;
        if (elapsed < 0 || elapsed >= SEAL_NANOS) {
            reset();
            return IDLE;
        }
        return new Frame(elapsed < PRESS_NANOS, elapsed / (float) SEAL_NANOS);
    }
}
