package com.eternalcraft.gripeverde.client.audio;

import net.minecraft.client.Minecraft;
import net.minecraft.sounds.SoundSource;
import net.minecraftforge.fml.loading.FMLPaths;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Client-thread playback owner. Downloads/index IO live exclusively in LocalMusicLibrary. */
public final class LocalMenuMusic {
    private static LocalMusicLibrary library;
    private static FadingMusicInstance current;
    private static boolean observedActive;
    private static String currentId;
    private static String requestedId;
    private static String playbackStatus = "";
    private static boolean paused;
    private static long orderSeed = System.nanoTime();
    private static int orderRotation;
    private static List<LocalMusicLibrary.Track> queuedTracks;
    private static LocalMusicLibrary.Mode queuedMode;
    private static boolean queuedShuffle;
    private static long queuedSeed;
    private static int queuedRotation;
    private static List<Entry> cachedQueue = List.of();
    private static final Set<String> failed = new HashSet<>();

    private LocalMenuMusic() {}

    public static LocalMusicLibrary library() {
        if (library == null) {
            library = new LocalMusicLibrary(FMLPaths.GAMEDIR.get().resolve("config/gripeverde/music"));
            try { Runtime.getRuntime().addShutdownHook(new Thread(library::close, "gripeverde-music-shutdown")); }
            catch (IllegalStateException | SecurityException ignored) {}
        }
        return library;
    }

    public static boolean selected() {
        var snapshot = library().snapshot();
        // Mixed owns its bundled-only queue too. Falling back to MenuMusic's
        // independent player would disconnect Pause/Next/Retry in the library.
        return snapshot.mode() == LocalMusicLibrary.Mode.LOCAL
            || snapshot.mode() == LocalMusicLibrary.Mode.MIXED;
    }

    private record Entry(String id, int bundledIndex) {
        boolean local() { return bundledIndex < 0; }
    }

    /** Each song appears once per cycle. Distribute the mod's four tracks evenly. */
    private static List<Entry> playlist() {
        var snapshot = library().snapshot();
        if (snapshot.mode() == LocalMusicLibrary.Mode.MOD) return List.of();
        boolean shuffle = library().shuffle();
        if (queuedTracks == snapshot.tracks() && queuedMode == snapshot.mode() && queuedShuffle == shuffle
                && queuedSeed == orderSeed && queuedRotation == orderRotation) return cachedQueue;
        List<Entry> queue = new ArrayList<>();
        int locals = snapshot.tracks().size();
        int bundled = snapshot.mode() == LocalMusicLibrary.Mode.MIXED ? MenuMusic.bundledTrackCount() : 0;
        int total = locals + bundled;
        int localIndex = 0, modIndex = 0;
        for (int i = 0; i < total; i++) {
            if ((i + 1) * bundled / total > i * bundled / total) {
                queue.add(new Entry("mod:" + modIndex, modIndex++));
            } else queue.add(new Entry(snapshot.tracks().get(localIndex++).id(), -1));
        }
        if (shuffle) {
            java.util.Collections.shuffle(queue, new java.util.Random(orderSeed));
            java.util.Collections.rotate(queue, orderRotation);
        }
        queuedTracks = snapshot.tracks();
        queuedMode = snapshot.mode();
        queuedShuffle = shuffle;
        queuedSeed = orderSeed;
        queuedRotation = orderRotation;
        cachedQueue = List.copyOf(queue);
        return cachedQueue;
    }

    private static boolean decodeFailed() {
        return current instanceof LocalMusicInstance local && local.decodeFailed();
    }

    public static boolean isPlaying() { return current != null && !current.isStopped(); }
    public static boolean isPaused() { return paused; }
    public static String currentId() { return currentId; }
    public static String playbackStatus() { return playbackStatus; }
    public static long elapsedSeconds() { return isPlaying() ? Math.max(0, current.getElapsedMs() / 1000) : 0; }
    public static String currentTitle() {
        if (currentId == null) return "";
        for (var track : library().snapshot().tracks()) if (track.id().equals(currentId)) return track.title();
        return currentId.startsWith("mod:") ? "Mod #" + (Integer.parseInt(currentId.substring(4)) + 1) : "";
    }
    public static boolean currentIsBundled() { return currentId != null && currentId.startsWith("mod:"); }
    public static void retryPlayback() {
        failed.clear();
        playbackStatus = "";
        paused = false;
    }
    public static int trackCount() { return playlist().size(); }
    public static int trackNumber() {
        if (!isPlaying()) return 0;
        var tracks = playlist();
        for (int i = 0; i < tracks.size(); i++) if (tracks.get(i).id().equals(currentId)) return i + 1;
        return 0;
    }

    public static void play(String id) {
        var snapshot = library().snapshot();
        if (snapshot.busy() || snapshot.tracks().stream().noneMatch(track -> track.id().equals(id))) return;
        requestedId = id;
        paused = false;
        failed.clear();
        playbackStatus = "";
        stop();
        if (!library().snapshot().enabled()) library().setEnabled(true);
    }

    public static void togglePause() {
        paused = !paused;
        if (paused) {
            if (requestedId == null) requestedId = currentId;
            stop();
        } else {
            // An explicit retry must also recover after every track failed.
            failed.clear();
            playbackStatus = "";
        }
    }

    public static void skip(int direction) {
        var tracks = playlist();
        if (tracks.isEmpty() || direction == 0) return;
        String anchor = requestedId != null ? requestedId : currentId;
        int index = -1;
        for (int i = 0; i < tracks.size(); i++) if (tracks.get(i).id().equals(anchor)) index = i;
        // Previous from an unstarted/removed selection means the last track.
        if (index < 0) index = direction > 0 ? -1 : 0;
        requestedId = tracks.get(Math.floorMod(index + Integer.signum(direction), tracks.size())).id();
        paused = false;
        failed.clear();
        playbackStatus = "";
        stop();
    }

    public static void stop() {
        if (current != null) {
            current.markDone();
            Minecraft mc = Minecraft.getInstance();
            try { if (mc != null) mc.getSoundManager().stop(current); } catch (RuntimeException ignored) {}
            current = null;
        }
    }

    public static void tick(boolean enabled, float volume) {
        volume = Float.isFinite(volume) ? Math.max(0, Math.min(1, volume)) : 0;
        Minecraft mc = Minecraft.getInstance();
        if (mc == null || mc.level != null || !enabled || paused) { stop(); return; }
        List<Entry> tracks = playlist();
        if (current != null && tracks.stream().noneMatch(track -> track.id().equals(currentId))) stop();
        float master = mc.options.getSoundSourceVolume(SoundSource.MASTER);
        if (volume <= 0 || !Float.isFinite(master) || master <= 0) {
            if (current != null) current.setDynamicVolume(0);
            return;
        }
        if (current != null) {
            current.setDynamicVolume(volume);
            boolean active = mc.getSoundManager().isActive(current);
            observedActive |= active;
            if (active && !decodeFailed()) playbackStatus = "";
            // Forge may retain an active channel while its asynchronous stream
            // has already failed. Do not let that channel block the queue forever.
            if (!decodeFailed() && current.getElapsedMs() < 1500) return;
            if (!decodeFailed() && !current.isStopped() && active) return;
            // A decoder/device failure must not spin forever through broken files.
            if (decodeFailed() || !observedActive) {
                failed.add(currentId);
                playbackStatus = "playback_error";
            }
            boolean broken = decodeFailed() || !observedActive;
            if (!broken && library().repeatOne()) requestedId = currentId;
            if (!broken && requestedId == null && library().shuffle()
                    && !tracks.isEmpty() && tracks.get(tracks.size() - 1).id().equals(currentId)) {
                orderSeed++;
                orderRotation = 0;
                tracks = playlist();
                if (tracks.size() > 1 && tracks.get(0).id().equals(currentId)) {
                    orderRotation = 1;
                    tracks = playlist();
                }
                currentId = null;
            }
            stop();
        }
        if (tracks.isEmpty()) return;
        int index = -1;
        for (int i = 0; i < tracks.size(); i++) if (tracks.get(i).id().equals(currentId)) index = i;
        if (requestedId != null) {
            for (int i = 0; i < tracks.size(); i++) if (tracks.get(i).id().equals(requestedId)) index = i - 1;
            requestedId = null;
        }
        for (int attempt = 0; attempt < tracks.size(); attempt++) {
            index = Math.floorMod(index + 1, tracks.size());
            var track = tracks.get(index);
            if (failed.contains(track.id())) continue;
            currentId = track.id();
            try {
                current = track.local() ? new LocalMusicInstance(library().trackPath(track.id()), volume)
                    : MenuMusic.mixedTrack(track.bundledIndex(), volume);
                observedActive = false;
                mc.getSoundManager().play(current);
                return;
            } catch (RuntimeException failure) { failed.add(track.id()); stop(); playbackStatus = "playback_error"; }
        }
    }
}
