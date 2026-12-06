package com.eternalcraft.gripeverde.client.render;

import java.text.Normalizer;
import java.util.Locale;
import java.util.function.ToIntFunction;

/** Plain-text search presentation; no regular-expression queries or extra shortcuts. */
public final class NotebookSearch {
    private NotebookSearch() {}

    public static String normalize(String text) {
        return Normalizer.normalize(text == null ? "" : text, Normalizer.Form.NFD)
            .replaceAll("\\p{M}+", "").toLowerCase(Locale.ROOT).trim();
    }

    public static String status(boolean empty, int hits, int position, boolean english) {
        if (empty) return english ? "Search" : "Buscar";
        if (hits <= 0) return english ? "No results" : "Sin resultados";
        return (Math.max(0, Math.min(hits - 1, position)) + 1) + "/" + hits;
    }

    /** The last typed code points stay visible, leaving one pixel for the caret. */
    public static String tail(String text, int width, ToIntFunction<String> measure) {
        int start = 0;
        while (start < text.length() && measure.applyAsInt(text.substring(start)) > Math.max(0, width)) {
            start += Character.charCount(text.codePointAt(start));
        }
        return text.substring(start);
    }
}
