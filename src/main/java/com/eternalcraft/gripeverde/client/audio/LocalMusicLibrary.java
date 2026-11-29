package com.eternalcraft.gripeverde.client.audio;

import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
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
    public record Track(String id, String title) {}
    public record Snapshot(List<Track> tracks, boolean enabled, boolean busy, String status) {
        public Snapshot { tracks = List.copyOf(tracks); }
    }

    private final Path root;
    private final ExecutorService worker = Executors.newSingleThreadExecutor(task -> {
        Thread thread = new Thread(task, "gripeverde-music-import");
        thread.setDaemon(true);
        return thread;
    });
    private final AtomicBoolean cancelled = new AtomicBoolean();
    private volatile Snapshot snapshot = new Snapshot(List.of(), false, true, "loading");
    private volatile Process process;
    private volatile boolean closed;

    public LocalMusicLibrary(Path root) {
        this.root = root.toAbsolutePath().normalize();
        worker.execute(this::load);
    }

    public Snapshot snapshot() { return snapshot; }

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
        catch (IllegalArgumentException e) { publish(snapshot.tracks(), snapshot.enabled(), false, e.getMessage()); return; }
        if (snapshot.tracks().size() >= MAX_TRACKS) { status("full"); return; }
        cancelled.set(false);
        publish(snapshot.tracks(), snapshot.enabled(), true, "importing");
        worker.execute(() -> download(link));
    }

    public void cancelImport() {
        cancelled.set(true);
        terminate(process);
    }

    public synchronized void setEnabled(boolean enabled) {
        if (closed || snapshot.busy()) return;
        publish(snapshot.tracks(), snapshot.enabled(), true, "saving");
        worker.execute(() -> {
            Snapshot before = snapshot;
            try {
                save(before.tracks(), enabled);
                publish(before.tracks(), enabled, false, "ready");
            } catch (IOException e) { publish(before.tracks(), before.enabled(), false, "storage_error"); }
        });
    }

    public synchronized void remove(String id) {
        if (closed || snapshot.busy()) return;
        List<Track> remaining = snapshot.tracks().stream().filter(track -> !track.id().equals(id)).toList();
        if (remaining.size() == snapshot.tracks().size()) return;
        Snapshot before = snapshot;
        publish(before.tracks(), before.enabled(), true, "saving");
        worker.execute(() -> {
            try {
                save(remaining, before.enabled());
                // Commit the index first; a failed unlink never corrupts the library.
                String result = "removed";
                try { Files.deleteIfExists(trackPath(id)); }
                catch (IOException e) { result = "cleanup_error"; }
                publish(remaining, before.enabled(), false, result);
            } catch (IOException e) { publish(before.tracks(), before.enabled(), false, "storage_error"); }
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
            Files.createDirectories(root);
            Properties properties = new Properties();
            Path index = root.resolve("library.properties");
            if (Files.exists(index)) {
                if (Files.size(index) > 64 * 1024) throw new IOException("index too large");
                try (InputStream input = Files.newInputStream(index)) { properties.load(input); }
            }
            int count = Integer.parseInt(properties.getProperty("count", "0"));
            if (count < 0 || count > MAX_TRACKS) throw new IOException("invalid count");
            List<Track> tracks = new ArrayList<>();
            for (int i = 0; i < count; i++) {
                String id = properties.getProperty(i + ".id", "");
                try {
                    Path audio = trackPath(id);
                    if (Files.isRegularFile(audio, LinkOption.NOFOLLOW_LINKS) && Files.size(audio) <= MAX_TRACK_BYTES
                            && tracks.stream().noneMatch(track -> track.id().equals(id))) {
                        tracks.add(new Track(id, cleanTitle(properties.getProperty(i + ".title", ""))));
                    }
                } catch (IllegalArgumentException ignored) { /* Ignore unsafe local index entries. */ }
            }
            // Clean only our own orphan files, never arbitrary user files or tools.
            try (var files = Files.list(root)) {
                for (Path file : files.toList()) {
                    String name = file.getFileName().toString();
                    if (name.matches("[0-9a-f-]{36}\\.ogg")
                            && tracks.stream().noneMatch(track -> name.equals(track.id() + ".ogg"))) {
                        Files.deleteIfExists(file);
                    } else if (name.matches("import-[0-9]+") && Files.isDirectory(file, LinkOption.NOFOLLOW_LINKS)) {
                        cleanup(file);
                    }
                }
            }
            publish(tracks, Boolean.parseBoolean(properties.getProperty("enabled", "false")), false, "ready");
        } catch (Exception e) {
            // Never overwrite a damaged index implicitly. Explicit user actions can create a new one.
            publish(List.of(), false, false, "storage_error");
        }
    }

    private void download(URI link) {
        Path staging = null;
        Path committed = null;
        Snapshot before = snapshot;
        String result = "import_failed";
        try {
            checkCancelled();
            if (cacheSize() + MAX_TRACK_BYTES > MAX_CACHE_BYTES) throw new ImportFailure("cache_full");
            staging = Files.createTempDirectory(root, "import-");
            Path titleFile = staging.resolve("title.txt");
            Path log = staging.resolve("download.log");
            BundledMusicTools.Tools tools;
            try { tools = BundledMusicTools.prepare(root); }
            catch (IOException failure) {
                checkCancelled(); // Shutdown/interruption during extraction is not a broken runtime.
                String reason = failure.getMessage();
                throw new ImportFailure(reason != null && List.of("unsupported_platform", "runtime_missing", "runtime_error").contains(reason)
                    ? reason : "runtime_error");
            }
            checkCancelled();
            List<String> args = new ArrayList<>(List.of(tools.extractor().toString(),
                "--ffmpeg-location", tools.ffmpegDirectory().toString(),
                "--js-runtimes", "deno:" + tools.deno(), "--ignore-config", "--no-playlist", "--no-plugin-dirs",
                "--playlist-items", "1", "--no-cache-dir", "--no-progress", "--no-warnings", "--no-simulate",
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
            try {
                child.getOutputStream().close(); // No interactive prompts, cookies or credential input.
                while (!child.waitFor(200, java.util.concurrent.TimeUnit.MILLISECONDS)) {
                    checkCancelled();
                    if (System.nanoTime() >= deadline) throw new ImportFailure("timeout");
                    if (directorySize(staging) > MAX_WORK_BYTES || Files.size(log) > 256 * 1024) {
                        throw new ImportFailure("too_large");
                    }
                }
                checkCancelled();
                if (directorySize(staging) > MAX_WORK_BYTES || Files.size(log) > 256 * 1024) {
                    throw new ImportFailure("too_large");
                }
                if (child.exitValue() != 0) throw new ImportFailure("import_failed");
            } finally { terminate(child); process = null; }
            Path audio = staging.resolve("audio.ogg");
            if (!Files.isRegularFile(audio, LinkOption.NOFOLLOW_LINKS)) throw new ImportFailure("import_failed");
            if (Files.size(audio) > MAX_TRACK_BYTES) throw new ImportFailure("too_large");
            try (InputStream input = Files.newInputStream(audio)) {
                if (!java.util.Arrays.equals(input.readNBytes(4), new byte[] {'O', 'g', 'g', 'S'})) {
                    throw new ImportFailure("import_failed");
                }
            }
            if (!Files.isRegularFile(titleFile) || Files.size(titleFile) > 4096) throw new ImportFailure("import_failed");
            String title = cleanTitle(Files.readString(titleFile, StandardCharsets.UTF_8));
            checkCancelled();
            String id = UUID.randomUUID().toString();
            committed = trackPath(id);
            Files.move(audio, committed);
            List<Track> tracks = new ArrayList<>(before.tracks());
            tracks.add(new Track(id, title));
            save(tracks, before.enabled());
            committed = null;
            publish(tracks, before.enabled(), false, "imported");
            return;
        } catch (ImportFailure e) { result = e.getMessage(); }
        catch (InterruptedException e) { Thread.currentThread().interrupt(); result = "cancelled"; }
        catch (IOException | RuntimeException e) { result = "storage_error"; }
        finally {
            if (committed != null) try { Files.deleteIfExists(committed); } catch (IOException ignored) {}
            cleanup(staging);
        }
        publish(before.tracks(), before.enabled(), false, result);
    }

    private void checkCancelled() throws ImportFailure {
        if (cancelled.get() || closed) throw new ImportFailure("cancelled");
    }

    private long cacheSize() throws IOException {
        try (var files = Files.list(root)) {
            long size = 0;
            for (Path path : files.filter(file -> file.toString().endsWith(".ogg")).toList()) size += Files.size(path);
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

    private void save(List<Track> tracks, boolean enabled) throws IOException {
        Properties properties = new Properties();
        properties.setProperty("count", Integer.toString(tracks.size()));
        properties.setProperty("enabled", Boolean.toString(enabled));
        for (int i = 0; i < tracks.size(); i++) {
            properties.setProperty(i + ".id", tracks.get(i).id());
            properties.setProperty(i + ".title", tracks.get(i).title());
        }
        Path temporary = Files.createTempFile(root, "index-", ".tmp");
        try {
            try (OutputStream output = Files.newOutputStream(temporary)) { properties.store(output, "GripeVerde local music (no account data)"); }
            try { Files.move(temporary, root.resolve("library.properties"), StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING); }
            catch (java.nio.file.AtomicMoveNotSupportedException e) {
                Files.move(temporary, root.resolve("library.properties"), StandardCopyOption.REPLACE_EXISTING);
            }
        } finally { Files.deleteIfExists(temporary); }
    }

    public static String cleanTitle(String title) {
        String clean = title.replaceAll("[\\p{Cntrl}\\p{Cf}§]", " ").strip().replaceAll("(?U)\\s+", " ");
        if (clean.codePointCount(0, clean.length()) > 120) clean = clean.substring(0, clean.offsetByCodePoints(0, 120));
        return clean.isEmpty() ? "Local audio" : clean;
    }

    private void status(String status) { publish(snapshot.tracks(), snapshot.enabled(), false, status); }
    private void publish(List<Track> tracks, boolean enabled, boolean busy, String status) {
        snapshot = new Snapshot(tracks, enabled, busy, status);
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
        worker.shutdownNow();
    }

    private static final class ImportFailure extends Exception {
        ImportFailure(String reason) { super(reason); }
    }
}
