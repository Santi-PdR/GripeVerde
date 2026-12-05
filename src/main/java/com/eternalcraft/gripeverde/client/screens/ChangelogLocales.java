package com.eternalcraft.gripeverde.client.screens;

import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;

/** Regional resource-pack overrides first, shared family document second. */
// widgets-ok: pure resource-name helper, not a Screen or widget owner.
final class ChangelogLocales {
    private ChangelogLocales() {}

    static List<String> candidates(String selected) {
        LinkedHashSet<String> order = new LinkedHashSet<>();
        if (selected != null && !selected.isBlank()) {
            order.add(selected);
            String lower = selected.toLowerCase(Locale.ROOT);
            if (lower.equals("es") || lower.startsWith("es_") || lower.startsWith("es-")) {
                order.add("es_es");
            }
        }
        order.add("en_us");
        return List.copyOf(order);
    }
}
