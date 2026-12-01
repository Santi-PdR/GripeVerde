package com.eternalcraft.gripeverde.client.audio;

import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HexFormat;
import java.util.List;
import java.util.Properties;
import java.util.UUID;
import java.util.zip.ZipInputStream;

/** Offline extraction of the executables shipped INSIDE the JAR, on the import worker only. */
public final class BundledMusicTools {
    private static final String RESOURCE = "/gripeverde/music-runtime/";
    private static final long MAX_FILE = 256L * 1024 * 1024;
    public record Tools(Path extractor, Path ffmpegDirectory, Path deno) {}
    /** Percent counts native-file bytes, never a timer or a guessed download percentage. */
    public record PreparationProgress(String stage, int percent) {}
    private record NativeFile(int archive, String name, String entry, long size, String sha256) {}

    private BundledMusicTools() {}

    public static Tools prepare(Path musicRoot) throws IOException {
        return prepare(musicRoot, null);
    }

    public static Tools prepare(Path musicRoot, java.util.function.Consumer<PreparationProgress> observer) throws IOException {
        String os = System.getProperty("os.name", "").toLowerCase(java.util.Locale.ROOT);
        String arch = System.getProperty("os.arch", "").toLowerCase(java.util.Locale.ROOT);
        if (!os.startsWith("windows") || !(arch.equals("amd64") || arch.equals("x86_64"))) {
            throw new IOException("unsupported_platform");
        }
        Properties manifest = new Properties();
        try (InputStream input = resource("bundle.properties")) { manifest.load(input); }
        String id = manifest.getProperty("id", "");
        if (!id.matches("[0-9a-f]{20}") || !"windows-x86_64".equals(manifest.getProperty("platform"))) {
            throw new IOException("runtime_error");
        }
        List<NativeFile> files = new ArrayList<>();
        java.util.Set<String> names = new java.util.HashSet<>();
        int archiveCount = integer(manifest, "archive.count", 10);
        if (archiveCount < 1) throw new IOException("runtime_error");
        for (int i = 0; i < archiveCount; i++) {
            String kind = manifest.getProperty("archive." + i + ".kind", "");
            if (!kind.equals("raw") && !kind.equals("zip") && !kind.equals("zip.xz")) throw new IOException("runtime_error");
        }
        int count = integer(manifest, "file.count", 100);
        for (int i = 0; i < count; i++) {
            String prefix = "file." + i + ".";
            String name = manifest.getProperty(prefix + "name", "");
            String windowsName = name.toLowerCase(java.util.Locale.ROOT);
            if (!name.matches("[A-Za-z0-9_.-]+") || name.endsWith(".")
                    || windowsName.matches("(?:con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\\..*)?")
                    || !names.add(windowsName)) throw new IOException("runtime_error");
            int archive = integer(manifest, prefix + "archive", 10);
            if (archive >= archiveCount) throw new IOException("runtime_error");
            files.add(new NativeFile(archive, name,
                manifest.getProperty(prefix + "entry", ""), number(manifest, prefix + "size"),
                manifest.getProperty(prefix + "sha256", "")));
        }
        Path parent = musicRoot.resolve("runtime");
        Path destination = parent.resolve(id);
        Files.createDirectories(parent);
        if (!Files.isDirectory(parent, LinkOption.NOFOLLOW_LINKS)) throw new IOException("runtime_error");
        if (!valid(destination, files, new Progress("checking_runtime", files, observer))) {
            install(manifest, files, parent, destination, observer);
        }
        return new Tools(destination.resolve("yt-dlp.exe"), destination, destination.resolve("deno.exe"));
    }

    private static void install(Properties manifest, List<NativeFile> files, Path parent, Path destination,
                                java.util.function.Consumer<PreparationProgress> observer) throws IOException {
        Progress extraction = new Progress("extracting_runtime", files, observer);
        Path stage = Files.createTempDirectory(parent, "extract-");
        try {
            int archives = integer(manifest, "archive.count", 10);
            boolean compressed = false;
            for (int i = 0; i < archives; i++) {
                compressed |= "zip.xz".equals(manifest.getProperty("archive." + i + ".kind"));
            }
            try (Decoder decoder = compressed ? decoder(manifest, stage) : null) {
                for (int i = 0; i < archives; i++) {
                    String prefix = "archive." + i + ".";
                    String name = manifest.getProperty(prefix + "name", "");
                    if (!name.matches("[A-Za-z0-9_.-]+")) throw new IOException("runtime_error");
                    Path archive = stage.resolve("payload-" + i);
                    try (InputStream input = resource(name)) {
                        copyVerified(input, archive, number(manifest, prefix + "size"), manifest.getProperty(prefix + "sha256", ""));
                    }
                    if ("raw".equals(manifest.getProperty(prefix + "kind"))) {
                        final int source = i;
                        var matching = files.stream().filter(file -> file.archive() == source).toList();
                        if (matching.size() != 1) throw new IOException("runtime_error");
                        NativeFile file = matching.get(0);
                        try (InputStream input = Files.newInputStream(archive)) { copyVerified(input, stage.resolve(file.name()), file.size(), file.sha256(), extraction); }
                    } else {
                        try (InputStream input = Files.newInputStream(archive);
                             ZipInputStream zip = new ZipInputStream("zip.xz".equals(manifest.getProperty(prefix + "kind"))
                                 ? bounded(decoder.open(input)) : input)) {
                            java.util.zip.ZipEntry entry;
                            while ((entry = zip.getNextEntry()) != null) {
                                for (NativeFile file : files) {
                                    if (file.archive() == i && file.entry().equals(entry.getName())) {
                                        // Destination comes from a validated flat name, never the ZIP path.
                                        copyVerified(zip, stage.resolve(file.name()), file.size(), file.sha256(), extraction);
                                    }
                                }
                                zip.closeEntry();
                            }
                        }
                    }
                    Files.delete(archive);
                }
            }
            Files.deleteIfExists(stage.resolve("xz-decoder.jar"));
            extraction.complete();
            if (!valid(stage, files, new Progress("verifying_runtime", files, observer))) throw new IOException("runtime_error");
            try (InputStream input = resource("THIRD_PARTY_MUSIC.md")) {
                Files.copy(input, stage.resolve("THIRD_PARTY_MUSIC.md"));
            }
            if (Files.exists(destination, LinkOption.NOFOLLOW_LINKS)) {
                // Never execute a cache entry whose hash changed. Preserve it
                // for diagnostics instead of overwriting a possibly running EXE.
                Files.move(destination, parent.resolve("invalid-" + UUID.randomUUID()));
            }
            try { Files.move(stage, destination, StandardCopyOption.ATOMIC_MOVE); }
            catch (java.nio.file.AtomicMoveNotSupportedException e) { Files.move(stage, destination); }
        } finally { cleanup(stage); }
    }

    /** Isolated loader prevents collisions with another mod's compression library. */
    private record Decoder(java.net.URLClassLoader loader,
                           java.lang.reflect.Constructor<? extends InputStream> factory) implements AutoCloseable {
        InputStream open(InputStream input) throws IOException {
            try { return factory.newInstance(input, 64 * 1024); } // KiB: hard decoder memory limit.
            catch (ReflectiveOperationException e) { throw new IOException("runtime_error", e); }
        }
        @Override public void close() throws IOException { loader.close(); }
    }

    private static Decoder decoder(Properties manifest, Path stage) throws IOException {
        Path jar = stage.resolve("xz-decoder.jar");
        try (InputStream input = resource("xz-decoder.jar")) {
            copyVerified(input, jar, number(manifest, "decoder.size"), manifest.getProperty("decoder.sha256", ""));
        }
        java.net.URLClassLoader loader = new java.net.URLClassLoader(
            new java.net.URL[]{jar.toUri().toURL()}, ClassLoader.getPlatformClassLoader());
        try {
            var factory = Class.forName("org.tukaani.xz.XZInputStream", true, loader)
                .asSubclass(InputStream.class).getConstructor(InputStream.class, int.class);
            return new Decoder(loader, factory);
        } catch (ReflectiveOperationException | LinkageError e) {
            loader.close();
            throw new IOException("runtime_error", e);
        }
    }

    /** Bound even unselected ZIP entries while scanning a decompressed distribution. */
    private static InputStream bounded(InputStream source) {
        return new java.io.FilterInputStream(source) {
            private long total;
            private void account(int count) throws IOException {
                if (count > 0) total += count;
                if (total > 1024L * 1024 * 1024 || Thread.currentThread().isInterrupted()) {
                    throw new IOException("runtime_error");
                }
            }
            @Override public int read() throws IOException {
                int value = in.read(); account(value < 0 ? 0 : 1); return value;
            }
            @Override public int read(byte[] bytes, int offset, int length) throws IOException {
                int count = in.read(bytes, offset, length); account(count); return count;
            }
        };
    }

    private static InputStream resource(String name) throws IOException {
        InputStream input = BundledMusicTools.class.getResourceAsStream(RESOURCE + name);
        if (input == null) throw new IOException("runtime_missing");
        return input;
    }

    private static int integer(Properties properties, String key, int maximum) throws IOException {
        try {
            int value = Integer.parseInt(properties.getProperty(key, ""));
            if (value < 0 || value > maximum) throw new NumberFormatException();
            return value;
        } catch (NumberFormatException e) { throw new IOException("runtime_error", e); }
    }

    private static long number(Properties properties, String key) throws IOException {
        try {
            long value = Long.parseLong(properties.getProperty(key, ""));
            if (value < 1 || value > MAX_FILE) throw new NumberFormatException();
            return value;
        } catch (NumberFormatException e) { throw new IOException("runtime_error", e); }
    }

    private static MessageDigest digest() {
        try { return MessageDigest.getInstance("SHA-256"); }
        catch (NoSuchAlgorithmException impossible) { throw new AssertionError(impossible); }
    }

    private static boolean valid(Path directory, List<NativeFile> files, Progress progress) throws IOException {
        if (files.size() < 4 || !Files.isDirectory(directory, LinkOption.NOFOLLOW_LINKS)) return false;
        // Windows loads adjacent DLLs: an unlisted file is not a verified cache.
        java.util.Set<String> expected = new java.util.HashSet<>();
        for (NativeFile file : files) expected.add(file.name());
        expected.add("THIRD_PARTY_MUSIC.md");
        try (var children = Files.list(directory)) {
            for (Path child : children.toList()) {
                if (!expected.contains(child.getFileName().toString())
                        || !Files.isRegularFile(child, LinkOption.NOFOLLOW_LINKS)) return false;
            }
        }
        for (NativeFile file : files) {
            if (Thread.currentThread().isInterrupted()) throw new IOException("runtime_error");
            Path target = directory.resolve(file.name());
            if (!Files.isRegularFile(target, LinkOption.NOFOLLOW_LINKS) || Files.size(target) != file.size()) return false;
            MessageDigest hash = digest();
            try (InputStream input = Files.newInputStream(target)) {
                byte[] bytes = new byte[65536];
                int read;
                while ((read = input.read(bytes)) != -1) {
                    if (Thread.currentThread().isInterrupted()) throw new IOException("runtime_error");
                    hash.update(bytes, 0, read);
                    progress.advance(read);
                }
            }
            if (!HexFormat.of().formatHex(hash.digest()).equals(file.sha256())) return false;
        }
        progress.complete();
        return true;
    }

    private static void copyVerified(InputStream input, Path target, long expectedSize, String expectedHash) throws IOException {
        copyVerified(input, target, expectedSize, expectedHash, null);
    }

    private static void copyVerified(InputStream input, Path target, long expectedSize, String expectedHash, Progress progress) throws IOException {
        if (expectedSize < 1 || expectedSize > MAX_FILE) throw new IOException("runtime_error");
        MessageDigest hash = digest();
        long total = 0;
        try (OutputStream output = Files.newOutputStream(target)) {
            byte[] bytes = new byte[65536];
            int read;
            while ((read = input.read(bytes)) != -1) {
                total += read;
                if (Thread.currentThread().isInterrupted() || total > expectedSize) throw new IOException("runtime_error");
                hash.update(bytes, 0, read);
                output.write(bytes, 0, read);
                if (progress != null) progress.advance(read);
            }
        }
        if (total != expectedSize || !HexFormat.of().formatHex(hash.digest()).equals(expectedHash)) throw new IOException("runtime_error");
    }

    /** At most 101 notifications per stage, regardless of native binary sizes. */
    private static final class Progress {
        private final String stage;
        private final long total;
        private final java.util.function.Consumer<PreparationProgress> observer;
        private long bytes;
        private int last = -1;

        Progress(String stage, List<NativeFile> files, java.util.function.Consumer<PreparationProgress> observer) {
            this.stage = stage;
            this.total = files.stream().mapToLong(NativeFile::size).sum();
            this.observer = observer;
            publish(0);
        }
        void advance(int count) {
            if (count > 0) bytes += count;
            if (total > 0) publish((int) Math.min(99, bytes * 100 / total));
        }
        void complete() {
            if (total > 0 && bytes >= total) publish(100);
        }
        private void publish(int percent) {
            if (percent == last) return;
            last = percent;
            if (observer == null) return;
            try { observer.accept(new PreparationProgress(stage, percent)); }
            catch (RuntimeException ignored) { /* UI observers cannot corrupt the extracted cache. */ }
        }
    }

    private static void cleanup(Path directory) {
        try (var files = Files.walk(directory)) {
            for (Path file : files.sorted(Comparator.reverseOrder()).toList()) Files.deleteIfExists(file);
        } catch (IOException ignored) {}
    }
}
