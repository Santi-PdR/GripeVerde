package com.eternalcraft.gripeverde.client.screens;

import com.eternalcraft.gripeverde.client.lore.Discoveries;
import com.eternalcraft.gripeverde.client.audio.UiSounds;
import com.eternalcraft.gripeverde.client.render.DiaryChrome;
import com.eternalcraft.gripeverde.client.render.PaperTexture;
import com.eternalcraft.gripeverde.client.render.QuarantineSceneRenderer;
import com.eternalcraft.gripeverde.client.widgets.DiaryButton;
import com.eternalcraft.gripeverde.client.widgets.DiaryTextField;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import org.lwjgl.glfw.GLFW;

import java.util.List;
import java.util.ArrayList;
import java.util.function.BooleanSupplier;
import java.util.function.Consumer;
import java.util.function.Supplier;

/** Small paginated action sheet; also provides a bounded, non-destructive rename editor. */
public final class DiaryMusicToolsScreen extends Screen {
    public record Action(Supplier<String> label, BooleanSupplier enabled, Runnable run,
                         Supplier<String> unavailable, Supplier<String> description) {
        public Action(Supplier<String> label, BooleanSupplier enabled, Runnable run) {
            this(label, enabled, run, () -> "", () -> "");
        }
        public Action(Supplier<String> label, BooleanSupplier enabled, Runnable run, Supplier<String> unavailable) {
            this(label, enabled, run, unavailable, () -> "");
        }
    }
    private static final int TITLE_LIMIT = 120;
    private final Screen parent;
    private final List<Action> actions;
    private final Consumer<String> rename;
    private String draft;
    private String original = "";
    private DiaryTextField toolSearch;
    private String toolQuery = "";
    private boolean availableOnly;
    private String availableHint = "";
    private List<Action> visibleActions = List.of();
    private DiaryButton clearSearchButton, availableButton, resetTitleButton, trimTitleButton;
    private int actionsTop = 30;
    private String renameNotice = "";
    private String noticeDraft = "";
    private boolean renameNoticeError;
    private boolean saveFailed;
    private String failedDraft = "";
    private DiaryTextField field;
    private DiaryButton save;
    private DiaryButton firstPageButton, previousPageButton, nextPageButton, lastPageButton;
    private boolean submitted;
    private boolean paperSoundDone;
    private int renameState = -1;
    private final List<DiaryButton> actionButtons = new ArrayList<>();
    private final List<String> actionLabels = new ArrayList<>();
    private final List<String> actionHints = new ArrayList<>();
    private int viewWidth, viewHeight;
    private int x, y, w, h, page, perPage;

    public DiaryMusicToolsScreen(Screen parent, Component title, List<Action> actions) {
        super(title);
        this.parent = parent;
        this.actions = List.copyOf(actions);
        this.rename = null;
    }
    public DiaryMusicToolsScreen(Screen parent, Component title, String initial, Consumer<String> rename) {
        super(title);
        this.parent = parent;
        this.draft = initial == null ? "" : initial;
        this.original = this.draft;
        this.rename = rename;
        this.actions = List.of();
    }
    private static String text(String es, String en) { return Discoveries.isEnglish() ? en : es; }
    @Override protected void init() {
        if (!paperSoundDone) {
            paperSoundDone = true;
            try { UiSounds.open(); } catch (RuntimeException unavailable) { /* Keep the sheet usable. */ }
        }
        int focusedRow = rename == null ? actionButtons.indexOf(getFocused()) : -1;
        int focusedIndex = focusedRow < 0 ? -1 : page * perPage + focusedRow;
        int anchor = rename == null && perPage > 0 && (width != viewWidth || height != viewHeight)
            ? (focusedIndex >= 0 ? focusedIndex : page * perPage) : -1;
        var searchEditing = toolSearch == null ? null : toolSearch.snapshotEditingState();
        boolean searchFocused = toolSearch != null && toolSearch.isFocused();
        if (toolSearch != null) toolQuery = toolSearch.getValue();
        visibleActions = filterActions();
        toolSearch = null;
        clearSearchButton = availableButton = null;
        availableHint = "";
        viewWidth = width;
        viewHeight = height;
        actionButtons.clear();
        actionLabels.clear();
        actionHints.clear();
        w = Math.min(440, Math.max(160, width - 24));
        h = Math.min(310, Math.max(140, height - 16));
        x = (width - w) / 2;
        y = (height - h) / 2;
        if (rename != null) {
            var editing = field == null ? null : field.snapshotEditingState();
            if (field != null) draft = field.getValue();
            field = new DiaryTextField(font, x + 10, y + 36, w - 20, 20, getTitle());
            // EditBox bounds UTF-16 units; library titles are bounded in code
            // points. Leave room for 120 supplementary characters, then check
            // the actual code-point limit before enabling/submitting Save.
            field.setMaxLength(TITLE_LIMIT * 2);
            field.setValue(draft);
            field.restoreEditingState(editing);
            field.setHint(Component.literal(text("Nombre de la canción", "Track title")));
            addRenderableWidget(field);
            setInitialFocus(field);
            save = addRenderableWidget(new DiaryButton(x + 10, y + 64, w - 20, 20,
                Component.literal(text("Guardar nombre", "Save title")), DiaryButton.Icon.NONE,
                DiaryButton.Variant.PRIMARY, this::saveRename));
            renameState = -1;
            resetTitleButton = trimTitleButton = null;
            if (h >= 196) {
                int half = (w - 24) / 2;
                resetTitleButton = button(x + 10, y + 132, half, text("Restaurar original", "Restore original"), this::restoreTitle);
                resetTitleButton.setTooltip(Tooltip.create(Component.literal(original)));
                trimTitleButton = button(x + 14 + half, y + 132, w - 24 - half,
                    text("Quitar espacios", "Trim spaces"), this::trimTitle);
                trimTitleButton.setTooltip(Tooltip.create(Component.literal(text(
                    "Quita espacios de los extremos, no entre palabras", "Removes outer whitespace, not spaces between words"))));
            }
            if (h >= 248) {
                int cell = (w - 28) / 3;
                var select = button(x + 10, y + 180, cell, text("Seleccionar", "Select all"), this::selectTitle);
                select.setTooltip(Tooltip.create(Component.literal(text("Seleccionar todo el título", "Select the entire title"))));
                var paste = button(x + 14 + cell, y + 180, cell, text("Pegar", "Paste"), this::pasteTitle);
                paste.setTooltip(Tooltip.create(Component.literal(text("Pega un título; no inicia descargas", "Pastes a title; never starts downloads"))));
                var copy = button(x + 18 + cell * 2, y + 180, w - 28 - cell * 2, text("Copiar", "Copy"), this::copyOriginal);
                copy.setTooltip(Tooltip.create(Component.literal(text("Copiar el título original completo", "Copy the complete original title"))));
            }
        } else {
            actionsTop = actions.size() > 8 ? 54 : 30;
            if (actionsTop > 30) {
                toolSearch = new DiaryTextField(font, x + 10, y + 30, w - 80, 20,
                    Component.literal(text("Buscar herramientas", "Search tools")));
                toolSearch.setMaxLength(120);
                toolSearch.setValue(toolQuery);
                toolSearch.restoreEditingState(searchEditing);
                toolSearch.setHint(Component.literal(text("Buscar herramienta…", "Find a tool…")));
                toolSearch.setTooltip(Tooltip.create(Component.literal(text(
                    "Busca por nombre, descripción o motivo de bloqueo", "Search names, descriptions or unavailable reasons"))));
                addRenderableWidget(toolSearch);
                clearSearchButton = button(x + w - 66, y + 30, 24, "X", this::clearToolFilters);
                clearSearchButton.setTooltip(Tooltip.create(Component.literal(text("Limpiar filtros", "Clear filters"))));
                availableButton = button(x + w - 38, y + 30, 28, availableOnly ? "✓" : "—", () -> {
                    availableOnly = !availableOnly; refreshTools();
                });
            }
            perPage = Math.max(1, (h - actionsTop - 50) / 24);
            if (anchor >= 0) page = anchor / perPage;
            int last = Math.max(0, (visibleActions.size() - 1) / perPage);
            page = Math.max(0, Math.min(page, last));
            for (int row = 0; row < perPage && page * perPage + row < visibleActions.size(); row++) {
                Action action = visibleActions.get(page * perPage + row);
                DiaryButton button = button(x + 10, y + actionsTop + row * 24, w - 20, "", () -> {
                        // State can change after the last tick or while another
                        // screen owns an asynchronous import. Recheck at click.
                        if (action.enabled().getAsBoolean()) action.run().run();
                    });
                actionButtons.add(button);
                actionLabels.add(null);
                actionHints.add(null);
            }
            firstPageButton = button(x + w - 96, y + h - 28, 20, "|<", () -> changePage(Integer.MIN_VALUE));
            previousPageButton = button(x + w - 74, y + h - 28, 20, "<", () -> changePage(-1));
            nextPageButton = button(x + w - 52, y + h - 28, 20, ">", () -> changePage(1));
            lastPageButton = button(x + w - 30, y + h - 28, 20, ">|", () -> changePage(Integer.MAX_VALUE));
            firstPageButton.active = previousPageButton.active = page > 0;
            lastPageButton.active = nextPageButton.active = page < last;
            String pages = (page + 1) + "/" + (last + 1);
            firstPageButton.setTooltip(Tooltip.create(Component.literal(text("Primera página · ", "First page · ") + pages)));
            previousPageButton.setTooltip(Tooltip.create(Component.literal(text("Página anterior · ", "Previous page · ") + pages)));
            nextPageButton.setTooltip(Tooltip.create(Component.literal(text("Página siguiente · ", "Next page · ") + pages)));
            lastPageButton.setTooltip(Tooltip.create(Component.literal(text("Última página · ", "Last page · ") + pages)));
        }
        button(x + 10, y + h - 28, rename == null ? w - 116 : w - 20, rename == null ? text("Volver", "Back") : text("Cancelar", "Cancel"), this::onClose);
        updateControls();
        if (searchFocused && toolSearch != null) setInitialFocus(toolSearch);
        else if (rename == null && focusedIndex >= page * perPage
                && focusedIndex < page * perPage + actionButtons.size()) {
            setFocused(actionButtons.get(focusedIndex - page * perPage));
        }
    }
    private List<Action> filterActions() {
        if (rename != null) return List.of();
        String key = com.eternalcraft.gripeverde.client.render.NotebookSearch.normalize(toolQuery);
        String[] words = key.isEmpty() ? new String[0] : key.split("[\\s\\p{Z}]+");
        return actions.stream().filter(action -> !availableOnly || action.enabled().getAsBoolean())
            .filter(action -> {
                String content = com.eternalcraft.gripeverde.client.render.NotebookSearch.normalize(
                    action.label().get() + " " + action.description().get() + " " + unavailableReason(action));
                return java.util.Arrays.stream(words).allMatch(content::contains);
            }).toList();
    }
    private void refreshTools() {
        if (toolSearch != null) toolQuery = toolSearch.getValue();
        page = 0;
        rebuildWidgets();
    }
    private void clearToolFilters() {
        availableOnly = false;
        if (toolSearch != null) toolSearch.setValue("");
        toolQuery = "";
        refreshTools();
        if (toolSearch != null) setInitialFocus(toolSearch);
    }
    private String trimmedTitle() {
        // Include Unicode space characters, including non-breaking spaces.
        return field.getValue().replaceAll("^[\\s\\p{Z}]+|[\\s\\p{Z}]+$", "");
    }
    private void restoreTitle() {
        if (submitted) return;
        field.setValue(original);
        saveFailed = false;
        renameNotice = "";
        setInitialFocus(field);
        updateControls();
    }
    private void trimTitle() {
        if (submitted) return;
        field.setValue(trimmedTitle());
        setInitialFocus(field);
        updateControls();
    }
    private void selectTitle() {
        field.setCursorPosition(field.getValue().length());
        field.setHighlightPos(0);
        setInitialFocus(field);
    }
    private void pasteTitle() {
        if (submitted || minecraft == null) return;
        try {
            String value = minecraft.keyboardHandler.getClipboard();
            if (value == null || value.isEmpty()) {
                renameNotice = text("Portapapeles vacío", "Clipboard is empty");
                renameNoticeError = true;
            } else if (value.codePointCount(0, value.length()) > TITLE_LIMIT) {
                renameNotice = text("Máximo 120 caracteres; no se ha pegado", "Maximum 120 characters; nothing pasted");
                renameNoticeError = true;
            } else {
                field.setValue(value);
                renameNotice = "";
                setInitialFocus(field);
            }
        } catch (RuntimeException failure) {
            renameNotice = text("Portapapeles no disponible", "Clipboard unavailable");
            renameNoticeError = true;
        }
        noticeDraft = field.getValue();
        updateControls();
    }
    private void copyOriginal() {
        if (minecraft == null) return;
        noticeDraft = field.getValue();
        try {
            minecraft.keyboardHandler.setClipboard(original);
            renameNotice = text("Original copiado", "Original copied");
            renameNoticeError = false;
        } catch (RuntimeException failure) {
            renameNotice = text("Portapapeles no disponible", "Clipboard unavailable");
            renameNoticeError = true;
        }
    }
    private void updateControls() {
        if (rename != null) {
            if (!renameNotice.isEmpty() && !field.getValue().equals(noticeDraft)) renameNotice = "";
            int state = renameValidationState();
            if (saveFailed && !field.getValue().equals(failedDraft)) saveFailed = false;
            save.active = !submitted && state == 2;
            if (resetTitleButton != null) resetTitleButton.active = !submitted && !field.getValue().equals(original);
            if (trimTitleButton != null) trimTitleButton.active = !submitted && !field.getValue().equals(trimmedTitle());
            if (state != renameState) {
                renameState = state;
                save.setTooltip(Tooltip.create(Component.literal(switch (state) {
                    case 0 -> text("Escribe un nombre antes de guardar", "Enter a title before saving");
                    case 3 -> text("Usa un nombre de una sola línea, sin controles invisibles", "Use a single-line title without invisible controls");
                    case 1 -> text("Máximo 120 caracteres. Acorta el nombre para guardar.", "Maximum 120 characters. Shorten the title to save.");
                    default -> text("Guardar el nombre local de la canción", "Save the track's local title");
                })));
            }
            return;
        }
        if (clearSearchButton != null) clearSearchButton.active = !toolQuery.isEmpty() || availableOnly;
        if (availableButton != null) {
            long ready = actions.stream().filter(action -> action.enabled().getAsBoolean()).count();
            String hint = text("Solo disponibles: ", "Available only: ") + (availableOnly ? text("Sí", "On") : text("No", "Off"))
                + " · " + ready + "/" + actions.size() + text(" disponibles", " available");
            if (!hint.equals(availableHint)) {
                availableHint = hint;
                availableButton.setTooltip(Tooltip.create(Component.literal(hint)));
            }
        }
        for (int row = 0; row < actionButtons.size(); row++) {
            Action action = visibleActions.get(page * perPage + row);
            String fullLabel = action.label().get();
            DiaryButton button = actionButtons.get(row);
            if (!java.util.Objects.equals(fullLabel, actionLabels.get(row))) {
                actionLabels.set(row, fullLabel);
                button.setMessage(Component.literal(DiaryChrome.fitText(font, fullLabel, w - 32)));
            }
            button.active = action.enabled().getAsBoolean();
            String reason = button.active ? action.description().get() : unavailableReason(action);
            if (reason == null) reason = "";
            String hint = reason.isEmpty() ? fullLabel : fullLabel + " · " + reason;
            if (!java.util.Objects.equals(hint, actionHints.get(row))) {
                actionHints.set(row, hint);
                button.setTooltip(Tooltip.create(Component.literal(hint)));
            }
        }
    }
    private String unavailableReason(Action action) {
        String reason = action.unavailable().get();
        return reason == null ? "" : reason;
    }
    private void drawActionFeedback(GuiGraphics graphics, int mouseX, int mouseY) {
        if (actionButtons.isEmpty()) return;
        int chosen = -1;
        // Pointer takes precedence over keyboard focus; disabled rows still explain themselves.
        for (int row = 0; row < actionButtons.size(); row++) {
            int top = y + actionsTop + row * 24;
            if (mouseX >= x + 10 && mouseX < x + w - 10 && mouseY >= top && mouseY < top + 20) {
                chosen = row;
                break;
            }
        }
        if (chosen < 0) for (int row = 0; row < actionButtons.size(); row++) {
            if (getFocused() == actionButtons.get(row)) { chosen = row; break; }
        }
        if (chosen < 0) for (int row = 0; row < actionButtons.size(); row++) {
            if (!actionButtons.get(row).active) { chosen = row; break; }
        }
        String help = text("Elige una herramienta", "Choose a tool");
        int ink = DiaryChrome.INK_SUBTITLE;
        if (chosen >= 0) {
            Action action = visibleActions.get(page * perPage + chosen);
            String reason = actionButtons.get(chosen).active ? action.description().get() : unavailableReason(action);
            if (reason == null) reason = "";
            help = reason.isEmpty() ? action.label().get() : reason;
            if (!actionButtons.get(chosen).active) ink = 0xFF8B1F0F;
        }
        graphics.drawString(font, DiaryChrome.fitText(font, help, w - 20),
            x + 10, y + h - 43, ink, false);
    }
    private DiaryButton button(int bx, int by, int bw, String label, Runnable action) {
        return addRenderableWidget(new DiaryButton(bx, by, bw, 20, Component.literal(label),
            DiaryButton.Icon.NONE, DiaryButton.Variant.SECONDARY, action));
    }
    private void changePage(int direction) {
        int next = (int) Math.max(0L, Math.min((long) page + direction, Math.max(0, (visibleActions.size() - 1) / perPage)));
        if (next != page) {
            int focus = getFocused() == firstPageButton ? 0 : getFocused() == previousPageButton ? 1
                : getFocused() == nextPageButton ? 2 : getFocused() == lastPageButton ? 3 : -1;
            page = next;
            rebuildWidgets();
            if (focus >= 0) setFocused(new DiaryButton[]{firstPageButton, previousPageButton, nextPageButton, lastPageButton}[focus]);
            try { UiSounds.tab(); } catch (RuntimeException unavailable) { /* Paging still works. */ }
        }
    }
    private int renameValidationState() {
        String value = field.getValue();
        return trimmedTitle().isEmpty() ? 0 : renameLength() > TITLE_LIMIT ? 1
            : value.codePoints().anyMatch(cp -> Character.isISOControl(cp) || cp == 0x2028 || cp == 0x2029) ? 3 : 2;
    }
    private void drawRenameFeedback(GuiGraphics graphics) {
        int state = renameValidationState();
        String feedback = switch (state) {
            case 0 -> text("Escribe un nombre", "Enter a title");
            case 3 -> text("Usa una sola línea", "Use a single line");
            case 1 -> text("Sobran ", "Remove ") + (renameLength() - TITLE_LIMIT)
                + text(" caracteres", " characters");
            default -> saveFailed ? text("No se pudo guardar. Reintenta.", "Could not save. Retry.")
                : field.getValue().equals(original) ? text("Sin cambios", "No changes")
                : text("Listo para guardar", "Ready to save");
        };
        graphics.drawString(font, DiaryChrome.fitText(font, feedback, w - 20), x + 10, y + 88,
            state == 2 && !saveFailed ? 0xFF355326 : 0xFF8B1F0F, false);
        // This is a local display name, not a file rename or a new download.
        graphics.drawString(font, DiaryChrome.fitText(font,
            renameNotice.isEmpty() ? text("Solo cambia el título local", "Only changes the local title") : renameNotice, w - 20),
            x + 10, y + 101, !renameNotice.isEmpty() && renameNoticeError ? 0xFF8B1F0F : DiaryChrome.INK_SUBTITLE, false);
        if (h >= 196) {
            String remaining = text("Disponibles: ", "Remaining: ") + Math.max(0, TITLE_LIMIT - renameLength());
            if (!field.getValue().equals(trimmedTitle())) remaining += text(" · Espacios en extremos", " · Outer whitespace");
            graphics.drawString(font, DiaryChrome.fitText(font, remaining, w - 20), x + 10, y + 116,
                DiaryChrome.INK_SUBTITLE, false);
        }
        if (h >= 236) graphics.drawString(font, DiaryChrome.fitText(font,
            text("Original: ", "Original: ") + original, w - 20), x + 10, y + 162, DiaryChrome.INK_SUBTITLE, false);
    }
    private int renameLength() {
        String value = field.getValue();
        return value.codePointCount(0, value.length());
    }
    private void saveRename() {
        if (submitted || field == null || renameValidationState() != 2) return;
        submitted = true;
        try {
            rename.accept(field.getValue());
        } catch (RuntimeException failure) {
            submitted = false;
            saveFailed = true;
            failedDraft = field.getValue();
            updateControls();
            try { UiSounds.error(); } catch (RuntimeException unavailable) { /* The error remains visible. */ }
            return;
        }
        onClose();
    }
    @Override public boolean keyPressed(int key, int scan, int modifiers) {
        if (rename != null && (key == GLFW.GLFW_KEY_ENTER || key == GLFW.GLFW_KEY_KP_ENTER) && field.isFocused()) {
            saveRename();
            return true;
        }
        return super.keyPressed(key, scan, modifiers);
    }
    @Override public boolean mouseScrolled(double mouseX, double mouseY, double delta) {
        if (rename == null && mouseX >= x + 10 && mouseX < x + w - 10
                && mouseY >= y + actionsTop && mouseY < y + h - 48 && Double.isFinite(delta) && delta != 0) {
            changePage(delta > 0 ? -1 : 1);
            return true;
        }
        return super.mouseScrolled(mouseX, mouseY, delta);
    }
    @Override public void tick() {
        super.tick();
        QuarantineSceneRenderer.tick(1f / 20f);
        if (field != null) field.tick();
        if (toolSearch != null) {
            toolSearch.tick();
            if (!toolSearch.getValue().equals(toolQuery) || !filterActions().equals(visibleActions)) {
                refreshTools();
                return;
            }
        }
        updateControls();
    }
    @Override public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        QuarantineSceneRenderer.renderDiaryBackground(graphics, width, height);
        DiaryChrome.drawPanelShadow(graphics, x, y, w, h);
        PaperTexture.drawTornSheet(graphics, x, y, w, h, PaperTexture.PaperKind.OFFICIAL);
        super.render(graphics, mouseX, mouseY, partialTick);
        String badge = rename == null
            ? (page + 1) + "/" + Math.max(1, (visibleActions.size() + perPage - 1) / perPage)
                + " · " + (visibleActions.isEmpty() ? 0 : page * perPage + 1) + "-"
                + Math.min(visibleActions.size(), (page + 1) * perPage) + "/" + visibleActions.size()
                + (visibleActions.size() == actions.size() ? "" : " (" + actions.size() + ")")
            : renameLength() + "/" + TITLE_LIMIT;
        int badgeWidth = font.width(badge);
        graphics.drawString(font, DiaryChrome.fitText(font, getTitle().getString(), Math.max(0, w - 28 - badgeWidth)),
            x + 10, y + 10, DiaryChrome.INK_TITLE, false);
        graphics.drawString(font, badge, x + w - 10 - badgeWidth, y + 10,
            rename != null && renameLength() > TITLE_LIMIT ? 0xFF8B1F0F : DiaryChrome.INK_SUBTITLE, false);
        if (rename != null) drawRenameFeedback(graphics);
        else drawActionFeedback(graphics, mouseX, mouseY);
        if (rename == null && visibleActions.isEmpty()) {
            graphics.drawString(font, DiaryChrome.fitText(font, actions.isEmpty() ? text("Sin herramientas disponibles", "No tools available")
                    : text("Sin coincidencias. Limpia los filtros.", "No matches. Clear filters."), w - 20),
                x + 10, y + actionsTop + 4, DiaryChrome.INK_SUBTITLE, false);
        }
    }
    @Override public void onClose() { if (minecraft != null) minecraft.setScreen(parent); }
}
