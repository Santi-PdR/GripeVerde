package com.eternalcraft.gripeverde.client.audio;

import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.io.RandomAccessFile;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.Properties;
import java.util.UUID;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicBoolean;

/** Local-only, opt-in imports. No shell, automatic executable downloads or credentials. */
public final class LocalMusicLibrary implements AutoCloseable {
    public static final int MAX_TRACKS = 40;
    public static final long MAX_TRACK_BYTES = 32L * 1024 * 1024;
    public static final long MAX_CACHE_BYTES = 512L * 1024 * 1024;
    private static final long MAX_WORK_BYTES = 128L * 1024 * 1024;
    private static final Duration IMPORT_TIMEOUT = Duration.ofMinutes(5);
    public record Track(String id, String title, boolean favorite) {
        public Track(String id, String title) { this(id, title, false); }
    }
    public enum Mode {
        MOD, LOCAL, MIXED;
        public Mode next() { return values()[(ordinal() + 1) % values().length]; }
    }
    public record Snapshot(List<Track> tracks, Mode mode, boolean busy, String status) {
        public Snapshot { tracks = List.copyOf(tracks); }
        public Snapshot(List<Track> tracks, boolean enabled, boolean busy, String status) {
            this(tracks, enabled ? Mode.LOCAL : Mode.MOD, busy, status);
        }
        public boolean enabled() { return mode != Mode.MOD; }
    }
    /** Percent is measured runtime-file bytes/downloader output, or -1 without a total. */
    public record ImportProgress(String stage, int percent) {
        public ImportProgress { percent = Math.max(-1, Math.min(100, percent)); }
    }

    private final Path root;
    private final ExecutorService worker = Executors.newSingleThreadExecutor(task -> {
        Thread thread = new Thread(task, "gripeverde-music-import");
        thread.setDaemon(true);
        return thread;
    });
    private final AtomicBoolean cancelled = new AtomicBoolean();
    private volatile Snapshot snapshot = new Snapshot(List.of(), false, true, "loading");
    private volatile ImportProgress progress = new ImportProgress("idle", -1);
    private volatile boolean shuffle;
    private volatile boolean repeatOne;
    private volatile long usedBytes;
    private volatile int recoverableTracks;
    private boolean indexDamaged;
    private String downloadFailure = "import_failed";
    private volatile Process process;
    private Thread preparationThread; // guarded by this; never points at later library tasks
    private volatile boolean closed;

    public LocalMusicLibrary(Path root) {
        this.root = root.toAbsolutePath().normalize();
        worker.execute(this::load);
    }

    public Snapshot snapshot() { return snapshot; }
    public ImportProgress progress() { return progress; }
    public boolean shuffle() { return shuffle; }
    public boolean repeatOne() { return repeatOne; }
    /** Cached by the IO worker: rendering never traverses the filesystem. */
    public long usedBytes() { return usedBytes; }
    public int recoverableTracks() { return recoverableTracks; }

    /** Explicit, non-destructive repair: only validated UUID Ogg files, never links. */
    public synchronized void recoverMissingTracks() {
        if (closed || snapshot.busy()) return;
        Snapshot before = snapshot;
        publish(before.tracks(), before.mode(), true, "recovering");
        worker.execute(() -> {
            try {
                List<Track> tracks = new ArrayList<>(before.tracks());
                for (Path file : recoveryCandidates(before.tracks())) {
                    if (tracks.size() >= MAX_TRACKS) break;
                    String id = file.getFileName().toString().substring(0, 36);
                    tracks.add(new Track(id, "Recovered audio " + id.substring(0, 8)));
                }
                if (tracks.size() == before.tracks().size()) {
                    refreshRecovery(before.tracks());
                    publish(before.tracks(), before.mode(), false, recoverableTracks > 0 ? "full" : "nothing_to_recover");
                    return;
                }
                save(tracks, before.mode());
                refreshUsage();
                refreshRecovery(tracks);
                publish(tracks, before.mode(), false, "recovered");
            } catch (IOException e) { publish(before.tracks(), before.mode(), false, "storage_error"); }
        });
    }

    public synchronized void setPlaybackOptions(boolean random, boolean repeat) {
        if (closed || snapshot.busy() || shuffle == random && repeatOne == repeat) return;
        Snapshot before = snapshot;
        publish(before.tracks(), before.mode(), true, "saving");
        worker.execute(() -> {
            try {
                save(before.tracks(), before.mode(), random, repeat);
                shuffle = random;
                repeatOne = repeat;
                publish(before.tracks(), before.mode(), false, "ready");
            } catch (IOException e) { publish(before.tracks(), before.mode(), false, "storage_error"); }
        });
    }

    public synchronized void rename(String id, String title) { editTrack(id, cleanTitle(title), false); }
    public synchronized void toggleFavorite(String id) { editTrack(id, null, true); }

    private void editTrack(String id, String title, boolean star) {
        if (closed || snapshot.busy() || snapshot.tracks().stream().noneMatch(t -> t.id().equals(id))) return;
        Snapshot before = snapshot;
        List<Track> updated = before.tracks().stream().map(t -> t.id().equals(id)
            ? new Track(t.id(), star ? t.title() : title, star ? !t.favorite() : t.favorite()) : t).toList();
        if (updated.equals(before.tracks())) return;
        publish(before.tracks(), before.mode(), true, "saving");
        worker.execute(() -> {
            try {
                save(updated, before.mode());
                publish(updated, before.mode(), false, star ? "favorite_changed" : "renamed");
            } catch (IOException e) { publish(before.tracks(), before.mode(), false, "storage_error"); }
        });
    }

    /** An allowlist, not a generic network fetcher. Spotify does not expose downloadable audio. */
    public static URI validateLink(String input) {
        if (input == null || input.length() > 2048) throw new IllegalArgumentException("invalid_link");
        URI uri;
        try { uri = URI.create(input.strip()); }
        catch (IllegalArgumentException e) { throw new IllegalArgumentException("invalid_link"); }
        String host = uri.getHost();
        if (!"https".equalsIgnoreCase(uri.getScheme()) || host == null
                || uri.getUserInfo() != null || uri.getPort() != -1 || uri.getFragment() != null) {
            throw new IllegalArgumentException("invalid_link");
        }
        host = host.toLowerCase(Locale.ROOT);
        if (host.equals("spotify.com") || host.endsWith(".spotify.com") || host.equals("spotify.link")) {
            throw new IllegalArgumentException("spotify");
        }
        if (!(host.equals("youtube.com") || host.equals("www.youtube.com")
                || host.equals("music.youtube.com") || host.equals("m.youtube.com") || host.equals("youtu.be")
                || host.equals("soundcloud.com") || host.equals("www.soundcloud.com")
                || host.equals("m.soundcloud.com") || host.equals("on.soundcloud.com")
                || host.equals("bandcamp.com") || host.endsWith(".bandcamp.com"))) {
            throw new IllegalArgumentException("unsupported");
        }
        return uri;
    }

    public synchronized void importLink(String input) {
        if (closed || snapshot.busy()) return;
        final URI link;
        try { link = validateLink(input); }
        catch (IllegalArgumentException e) { publish(snapshot.tracks(), snapshot.mode(), false, e.getMessage()); return; }
        if (snapshot.tracks().size() >= MAX_TRACKS) { status("full"); return; }
        cancelled.set(false);
        downloadFailure = "import_failed";
        progress = new ImportProgress("preparing", -1);
        publish(snapshot.tracks(), snapshot.mode(), true, "importing");
        worker.execute(() -> download(link));
    }

    public synchronized void cancelImport() {
        if (!closed && (!snapshot.busy() || !snapshot.status().equals("importing"))) return;
        cancelled.set(true);
        if (snapshot.busy() && snapshot.status().equals("importing")) progress = new ImportProgress("cancelling", -1);
        if (preparationThread != null) preparationThread.interrupt();
        terminate(process);
    }

    public void setEnabled(boolean enabled) { setMode(enabled ? Mode.LOCAL : Mode.MOD); }

    public synchronized void setMode(Mode mode) {
        java.util.Objects.requireNonNull(mode);
        if (closed || snapshot.busy() || snapshot.mode() == mode) return;
        Snapshot before = snapshot;
        publish(before.tracks(), before.mode(), true, "saving");
        worker.execute(() -> {
            try {
                save(before.tracks(), mode);
                publish(before.tracks(), mode, false, "ready");
            } catch (IOException e) { publish(before.tracks(), before.mode(), false, "storage_error"); }
        });
    }

    public synchronized void remove(String id) {
        if (closed || snapshot.busy()) return;
        List<Track> remaining = snapshot.tracks().stream().filter(track -> !track.id().equals(id)).toList();
        if (remaining.size() == snapshot.tracks().size()) return;
        Snapshot before = snapshot;
        publish(before.tracks(), before.mode(), true, "saving");
        worker.execute(() -> {
            try {
                save(remaining, before.mode());
                // Commit the index first; a failed unlink never corrupts the library.
                String result = "removed";
                try { Files.deleteIfExists(trackPath(id)); }
                catch (IOException e) { result = "cleanup_error"; }
                refreshUsage();
                refreshRecovery(remaining);
                publish(remaining, before.mode(), false, result);
            } catch (IOException e) { publish(before.tracks(), before.mode(), false, "storage_error"); }
        });
    }

    public Path trackPath(String id) {
        if (id == null || !id.matches("[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")) {
            throw new IllegalArgumentException("invalid_track");
        }
        return root.resolve(id + ".ogg");
    }

    private void load() {
        try {
            requireRoot();
            Properties properties = new Properties();
            Path index = root.resolve("library.properties");
            if (Files.exists(index, LinkOption.NOFOLLOW_LINKS)) {
                if (!Files.isRegularFile(index, LinkOption.NOFOLLOW_LINKS)) throw new IOException("unsafe index");
                if (Files.size(index) > 64 * 1024) throw new IOException("index too large");
                try (InputStream input = Files.newInputStream(index, LinkOption.NOFOLLOW_LINKS)) { properties.load(input); }
            }
            Mode mode = Boolean.parseBoolean(properties.getProperty("enabled", "false")) ? Mode.LOCAL : Mode.MOD;
            String loadStatus = "ready";
            try { mode = Mode.valueOf(properties.getProperty("mode", mode.name())); }
            catch (IllegalArgumentException invalidMode) {
                // A damaged/newer preference must not discard valid songs or
                // turn them into orphans. Leave the index untouched until save.
                loadStatus = "storage_error";
                indexDamaged = true;
            }
            shuffle = Boolean.parseBoolean(properties.getProperty("shuffle", "false"));
            repeatOne = Boolean.parseBoolean(properties.getProperty("repeatOne", "false"));
            if (Files.exists(index, LinkOption.NOFOLLOW_LINKS) && !properties.containsKey("count")) throw new IOException("missing count");
            int count = Integer.parseInt(properties.getProperty("count", "0"));
            if (count < 0 || count > MAX_TRACKS) throw new IOException("invalid count");
            List<Track> tracks = new ArrayList<>();
            for (int i = 0; i < count; i++) {
                String id = properties.getProperty(i + ".id", "");
                try {
                    Path audio = trackPath(id);
                    if (validAudio(audio) && tracks.stream().noneMatch(track -> track.id().equals(id))) {
                        tracks.add(new Track(id, cleanTitle(properties.getProperty(i + ".title", "")),
                            Boolean.parseBoolean(properties.getProperty(i + ".favorite", "false"))));
                    } else {
                        indexDamaged = true;
                        if (loadStatus.equals("ready")) loadStatus = "library_warning";
                    }
                } catch (IllegalArgumentException ignored) {
                    indexDamaged = true;
                    if (loadStatus.equals("ready")) loadStatus = "library_warning";
                }
                catch (IOException unreadable) { indexDamaged = true; loadStatus = "storage_error"; }
            }
            // An unindexed UUID file may be the user's only surviving copy.
            // Preserve audio; only abandoned import work is disposable at boot.
            try (var files = Files.list(root)) {
                for (Path file : files.toList()) {
                    String name = file.getFileName().toString();
                    if (name.matches("[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\\.ogg")
                            && Files.isDirectory(file, LinkOption.NOFOLLOW_LINKS)) loadStatus = "cleanup_error";
                    else if (name.matches("import-[0-9]+") && Files.isDirectory(file, LinkOption.NOFOLLOW_LINKS)) cleanup(file);
                }
            }
            refreshRecovery(tracks);
            if (recoverableTracks > 0 && loadStatus.equals("ready")) loadStatus = "recoverable";
            refreshUsage();
            publish(tracks, mode, false, loadStatus);
        } catch (Exception e) {
            // Keep the damaged bytes for backup before an explicit repair/save.
            indexDamaged = true;
            if (Files.isDirectory(root, LinkOption.NOFOLLOW_LINKS)) {
                refreshUsage();
                refreshRecovery(List.of());
            }
            publish(List.of(), Mode.MOD, false, "storage_error");
        }
    }

    private void download(URI link) {
        Path staging = null;
        Path committed = null;
        Snapshot before = snapshot;
        String result = "import_failed";
        try {
            checkCancelled();
            requireRoot();
            if (cacheSize() + MAX_TRACK_BYTES > MAX_CACHE_BYTES) throw new ImportFailure("cache_full");
            staging = Files.createTempDirectory(root, "import-");
            Path titleFile = staging.resolve("title.txt");
            Path log = staging.resolve("download.log");
            BundledMusicTools.Tools tools;
            try {
                tools = prepareTools();
            }
            catch (IOException failure) {
                checkCancelled(); // Shutdown/interruption during extraction is not a broken runtime.
                String reason = failure.getMessage();
                throw new ImportFailure(reason != null && List.of("unsupported_platform", "runtime_missing", "runtime_error").contains(reason)
                    ? reason : "runtime_error");
            }
            checkCancelled();
            progress = new ImportProgress("connecting", -1);
            List<String> args = new ArrayList<>(List.of(tools.extractor().toString(),
                "--ffmpeg-location", tools.ffmpegDirectory().toString(),
                "--js-runtimes", "deno:" + tools.deno(), "--ignore-config", "--no-playlist", "--no-plugin-dirs",
                "--playlist-items", "1", "--no-cache-dir", "--newline", "--progress", "--progress-delta", "0.5",
                "--progress-template", "download:GV_DOWNLOAD:%(progress._percent_str)s",
                "--progress-template", "postprocess:GV_CONVERT", "--no-colors", "--no-warnings", "--no-simulate",
                "--socket-timeout", "15", "--retries", "1", "--fragment-retries", "1",
                "--match-filters", "!is_live & duration > 0 & duration <= 1200", "--max-filesize", "64M",
                "--format", "bestaudio/best", "--extract-audio", "--audio-format", "vorbis", "--audio-quality", "5",
                "--postprocessor-args", "ExtractAudio+ffmpeg_o:-t 1200",
                "--output", staging.toString().replace("%", "%%") + "/audio.%(ext)s",
                "--print-to-file", "after_move:%(title).160s", titleFile.toString().replace("%", "%%"), "--", link.toASCIIString()));
            Process child;
            ProcessBuilder builder = new ProcessBuilder(args).directory(staging.toFile())
                .redirectErrorStream(true).redirectOutput(log.toFile());
            builder.environment().put("DENO_NO_UPDATE_CHECK", "1");
            builder.environment().put("NO_COLOR", "1");
            try { child = builder.start(); }
            catch (IOException e) { throw new ImportFailure("missing_tools"); }
            process = child;
            long deadline = System.nanoTime() + IMPORT_TIMEOUT.toNanos();
            try (ProgressTail tail = new ProgressTail(log)) {
                child.getOutputStream().close(); // No interactive prompts, cookies or credential input.
                while (!child.waitFor(200, java.util.concurrent.TimeUnit.MILLISECONDS)) {
                    checkCancelled();
                    tail.read();
                    if (System.nanoTime() >= deadline) throw new ImportFailure("timeout");
                    if (directorySize(staging) > MAX_WORK_BYTES || Files.size(log) > 256 * 1024) {
                        throw new ImportFailure("too_large");
                    }
                }
                checkCancelled();
                if (directorySize(staging) > MAX_WORK_BYTES || Files.size(log) > 256 * 1024) {
                    throw new ImportFailure("too_large");
                }
                tail.finish();
                if (child.exitValue() != 0) throw new ImportFailure(downloadFailure);
            } finally { terminate(child); process = null; }
            progress = new ImportProgress("saving", -1);
            Path audio = staging.resolve("audio.ogg");
            if (!Files.isRegularFile(audio, LinkOption.NOFOLLOW_LINKS)) throw new ImportFailure(downloadFailure);
            if (Files.size(audio) > MAX_TRACK_BYTES) throw new ImportFailure("too_large");
            if (!validAudio(audio)) throw new ImportFailure("import_failed");
            if (!Files.isRegularFile(titleFile, LinkOption.NOFOLLOW_LINKS) || Files.size(titleFile) > 4096) throw new ImportFailure("import_failed");
            String title;
            try (InputStream input = Files.newInputStream(titleFile, LinkOption.NOFOLLOW_LINKS)) {
                byte[] bytes = input.readNBytes(4097);
                if (bytes.length > 4096) throw new ImportFailure("import_failed");
                title = cleanTitle(new String(bytes, StandardCharsets.UTF_8));
            }
            checkCancelled();
            String id = UUID.randomUUID().toString();
            committed = trackPath(id);
            Files.move(audio, committed);
            List<Track> tracks = new ArrayList<>(before.tracks());
            tracks.add(new Track(id, title));
            save(tracks, before.mode());
            committed = null;
            refreshUsage();
            refreshRecovery(tracks);
            publish(tracks, before.mode(), false, "imported");
            return;
        } catch (ImportFailure e) { result = e.getMessage(); }
        catch (InterruptedException e) { Thread.currentThread().interrupt(); result = "cancelled"; }
        catch (IOException | RuntimeException e) { result = "storage_error"; }
        finally {
            if (committed != null) try { Files.deleteIfExists(committed); } catch (IOException ignored) {}
            cleanup(staging);
        }
        publish(before.tracks(), before.mode(), false, result);
    }

    private BundledMusicTools.Tools prepareTools() throws IOException, ImportFailure {
        synchronized (this) {
            checkCancelled();
            preparationThread = Thread.currentThread();
        }
        try {
            return BundledMusicTools.prepare(root, value -> {
                synchronized (this) {
                    if (!cancelled.get() && !closed) progress = new ImportProgress(value.stage(), value.percent());
                }
            });
        } finally {
            synchronized (this) {
                preparationThread = null;
                // Consume only our cancellation interrupt, before cleanup and future tasks.
                if (cancelled.get() || closed) Thread.interrupted();
            }
        }
    }

    private void readProgressLine(String line) {
        if (cancelled.get() || closed) return;
        String lower = line.toLowerCase(Locale.ROOT);
        if (lower.contains("http error 429") || lower.contains("too many requests")) downloadFailure = "rate_limited";
        else if (lower.contains("not available in your country") || lower.contains("geo restriction")) downloadFailure = "region_blocked";
        else if (lower.contains("private video") || lower.contains("video unavailable") || lower.contains("has been removed")) downloadFailure = "unavailable";
        else if (lower.contains("does not pass filter")) downloadFailure = "duration_limit";
        if (line.equals("GV_CONVERT") || line.startsWith("[ExtractAudio]")) {
            progress = new ImportProgress("converting", -1);
        } else if (line.startsWith("GV_DOWNLOAD:")) {
            String value = line.substring("GV_DOWNLOAD:".length()).strip();
            if (value.equals("NA%") || value.equals("Unknown") || value.equals("N/A")) {
                progress = new ImportProgress("downloading", -1);
                return;
            }
            if (!value.matches("[0-9]{1,3}(?:\\.[0-9]{1,3})?%")) return;
            double percent = Double.parseDouble(value.substring(0, value.length() - 1));
            if (percent <= 100) progress = new ImportProgress("downloading", (int) percent);
        }
    }

    /** Bounded incremental tail; never parses a partially written progress record. */
    private final class ProgressTail implements AutoCloseable {
        private final RandomAccessFile input;
        private final StringBuilder line = new StringBuilder();
        private boolean oversized;
        ProgressTail(Path log) throws IOException { input = new RandomAccessFile(log.toFile(), "r"); }
        void read() throws IOException {
            for (int n = 0; n < 16384 && input.getFilePointer() < input.length(); n++) {
                int c = input.read();
                if (c < 0) break;
                if (c == '\n' || c == '\r') {
                    if (!oversized) readProgressLine(line.toString());
                    line.setLength(0);
                    oversized = false;
                } else if (line.length() < 256) line.append((char) c);
                else oversized = true;
            }
        }
        void finish() throws IOException {
            while (input.getFilePointer() < input.length()) read();
            if (!oversized && !line.isEmpty()) readProgressLine(line.toString());
            line.setLength(0);
        }
        @Override public void close() throws IOException { input.close(); }
    }

    private void checkCancelled() throws ImportFailure {
        if (cancelled.get() || closed) throw new ImportFailure("cancelled");
    }

    private void requireRoot() throws IOException {
        Files.createDirectories(root);
        if (!Files.isDirectory(root, LinkOption.NOFOLLOW_LINKS)) throw new IOException("unsafe music directory");
    }

    private static boolean validAudio(Path audio) throws IOException {
        if (!Files.isRegularFile(audio, LinkOption.NOFOLLOW_LINKS)) return false;
        long size = Files.size(audio);
        if (size < 5 || size > MAX_TRACK_BYTES) return false;
        try (InputStream input = Files.newInputStream(audio, LinkOption.NOFOLLOW_LINKS)) {
            return java.util.Arrays.equals(input.readNBytes(4), new byte[] {'O', 'g', 'g', 'S'});
        }
    }

    private List<Path> recoveryCandidates(List<Track> tracks) throws IOException {
        requireRoot();
        List<Path> result = new ArrayList<>();
        try (var files = Files.list(root)) {
            for (Path file : files.sorted().toList()) {
                String name = file.getFileName().toString();
                if (!name.matches("[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\\.ogg")
                        || tracks.stream().anyMatch(t -> name.equals(t.id() + ".ogg"))) continue;
                try { if (validAudio(file)) result.add(file); }
                catch (IOException unreadable) { /* Keep it on disk; another file can still recover. */ }
            }
        }
        return result;
    }

    private void refreshRecovery(List<Track> tracks) {
        try { recoverableTracks = recoveryCandidates(tracks).size(); }
        catch (IOException ignored) { recoverableTracks = 0; }
    }

    private void refreshUsage() {
        try { usedBytes = cacheSize(); } catch (IOException ignored) { /* Keep the last known total. */ }
    }

    private long cacheSize() throws IOException {
        try (var files = Files.list(root)) {
            long size = 0;
            for (Path path : files.filter(file -> file.toString().endsWith(".ogg")
                    && Files.isRegularFile(file, LinkOption.NOFOLLOW_LINKS)).toList()) size += Files.size(path);
            return size;
        }
    }

    private static long directorySize(Path directory) throws IOException {
        try (var files = Files.walk(directory)) {
            long size = 0;
            for (Path file : files.filter(path -> Files.isRegularFile(path, LinkOption.NOFOLLOW_LINKS)).toList()) {
                try { size += Files.size(file); } catch (java.nio.file.NoSuchFileException ignored) { /* ffmpeg retired a temporary input. */ }
            }
            return size;
        }
    }

    private void save(List<Track> tracks, Mode mode) throws IOException {
        save(tracks, mode, shuffle, repeatOne);
    }

    private void save(List<Track> tracks, Mode mode, boolean random, boolean repeat) throws IOException {
        requireRoot();
        Properties properties = new Properties();
        properties.setProperty("shuffle", Boolean.toString(random));
        properties.setProperty("repeatOne", Boolean.toString(repeat));
        properties.setProperty("count", Integer.toString(tracks.size()));
        properties.setProperty("enabled", Boolean.toString(mode != Mode.MOD));
        properties.setProperty("mode", mode.name());
        for (int i = 0; i < tracks.size(); i++) {
            properties.setProperty(i + ".id", tracks.get(i).id());
            properties.setProperty(i + ".title", tracks.get(i).title());
            properties.setProperty(i + ".favorite", Boolean.toString(tracks.get(i).favorite()));
        }
        Path temporary = Files.createTempFile(root, "index-", ".tmp");
        try {
            try (OutputStream output = Files.newOutputStream(temporary)) { properties.store(output, "GripeVerde local music (no account data)"); }
            backupIndex();
            replace(temporary, root.resolve("library.properties"));
            indexDamaged = false;
        } finally { Files.deleteIfExists(temporary); }
    }

    private void backupIndex() throws IOException {
        Path index = root.resolve("library.properties");
        if (!Files.exists(index, LinkOption.NOFOLLOW_LINKS)) return;
        if (!Files.isRegularFile(index, LinkOption.NOFOLLOW_LINKS)) throw new IOException("unsafe index");
        byte[] bytes;
        try (InputStream input = Files.newInputStream(index, LinkOption.NOFOLLOW_LINKS)) {
            bytes = input.readNBytes(65537);
        }
        // Never silently truncate the original or archive an unbounded file.
        if (bytes.length > 65536) throw new IOException("index too large to back up");
        Path temporary = Files.createTempFile(root, "backup-", ".tmp");
        try {
            Files.write(temporary, bytes);
            replace(temporary, root.resolve(indexDamaged ? "library.damaged.properties" : "library.previous.properties"));
        } finally { Files.deleteIfExists(temporary); }
    }

    private static void replace(Path source, Path target) throws IOException {
        try { Files.move(source, target, StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING); }
        catch (java.nio.file.AtomicMoveNotSupportedException e) {
            Files.move(source, target, StandardCopyOption.REPLACE_EXISTING);
        }
    }

    public static String cleanTitle(String title) {
        if (title == null) return "Local audio";
        // Repair unpaired UTF-16 before it reaches fonts, narration or properties.
        title = new String(title.getBytes(StandardCharsets.UTF_8), StandardCharsets.UTF_8);
        String clean = title.replaceAll("[\\p{Cntrl}\\p{Cf}§]", " ").strip().replaceAll("(?U)\\s+", " ");
        if (clean.codePointCount(0, clean.length()) > 120) clean = clean.substring(0, clean.offsetByCodePoints(0, 120));
        return clean.isEmpty() ? "Local audio" : clean;
    }

    private void status(String status) { publish(snapshot.tracks(), snapshot.mode(), false, status); }
    private void publish(List<Track> tracks, Mode mode, boolean busy, String status) {
        if (!busy) progress = new ImportProgress("idle", -1);
        snapshot = new Snapshot(tracks, mode, busy, status);
    }

    private static void terminate(Process child) {
        if (child == null) return;
        child.descendants().forEach(handle -> { if (handle.isAlive()) handle.destroyForcibly(); });
        if (child.isAlive()) child.destroyForcibly();
    }

    private static void cleanup(Path directory) {
        if (directory == null) return;
        try (var files = Files.walk(directory)) {
            for (Path file : files.sorted(Comparator.reverseOrder()).toList()) Files.deleteIfExists(file);
        } catch (IOException ignored) { /* Stale imports are retried at next launch. */ }
    }

    @Override
    public synchronized void close() {
        closed = true;
        cancelImport();
        if (!worker.shutdownNow().isEmpty()) {
            // A queued operation will never get its finally/publish callback.
            publish(snapshot.tracks(), snapshot.mode(), false, "cancelled");
        }
    }

    private static final class ImportFailure extends Exception {
        ImportFailure(String reason) { super(reason); }
    }
}
