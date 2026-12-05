package com.eternalcraft.gripeverde.client.audio;

import java.text.Normalizer;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;

/** Pure view transform. Sorting/filtering never changes the persisted playback order. */
public final class MusicLibraryView {
    public enum Sort {
        IMPORTED, TITLE, RECENT;
        public Sort next() { return values()[(ordinal() + 1) % values().length]; }
    }
    private MusicLibraryView() {}
    private static String fold(String text) {
        return Normalizer.normalize(text == null ? "" : text, Normalizer.Form.NFD)
            .replaceAll("\\p{M}+", "").toLowerCase(Locale.ROOT).strip();
    }
    public static List<LocalMusicLibrary.Track> select(List<LocalMusicLibrary.Track> tracks, String query, Sort sort, boolean favorites) {
        if (tracks == null || tracks.isEmpty()) return List.of();
        String key = fold(query);
        String[] words = key.isEmpty() ? new String[0] : key.split("[\\s\\p{Z}]+");
        List<LocalMusicLibrary.Track> result = new ArrayList<>();
        for (var track : tracks) {
            if (track == null) continue;
            if (favorites && !track.favorite()) continue;
            String title = fold(track.title());
            if (java.util.Arrays.stream(words).allMatch(title::contains)) result.add(track);
        }
        if (sort == Sort.TITLE) result.sort(Comparator.comparing(t -> fold(t.title())));
        else if (sort == Sort.RECENT) java.util.Collections.reverse(result);
        return List.copyOf(result);
    }
    public static String exportTitles(List<LocalMusicLibrary.Track> tracks) {
        if (tracks == null) return "";
        return String.join(System.lineSeparator(), tracks.stream().filter(java.util.Objects::nonNull)
            .map(track -> track.title() == null ? "" : track.title().replaceAll("[\\p{Cntrl}\\p{Zl}\\p{Zp}]+", " ").strip()).toList());
    }
    public static String clock(long seconds) {
        seconds = Math.max(0, seconds);
        return String.format(Locale.ROOT, "%d:%02d", seconds / 60, seconds % 60);
    }
}
