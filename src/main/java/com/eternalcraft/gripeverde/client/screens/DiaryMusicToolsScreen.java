package com.eternalcraft.gripeverde.client.screens;

import com.eternalcraft.gripeverde.client.lore.Discoveries;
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
    public record Action(Supplier<String> label, BooleanSupplier enabled, Runnable run) {}
    private static final int TITLE_LIMIT = 120;
    private final Screen parent;
    private final List<Action> actions;
    private final Consumer<String> rename;
    private String draft;
    private DiaryTextField field;
    private DiaryButton save;
    private boolean submitted;
    private int renameState = -1;
    private final List<DiaryButton> actionButtons = new ArrayList<>();
    private final List<String> actionLabels = new ArrayList<>();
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
        this.draft = initial;
        this.rename = rename;
        this.actions = List.of();
    }
    private static String text(String es, String en) { return Discoveries.isEnglish() ? en : es; }
    @Override protected void init() {
        int anchor = rename == null && perPage > 0 && (width != viewWidth || height != viewHeight)
            ? page * perPage : -1;
        viewWidth = width;
        viewHeight = height;
        actionButtons.clear();
        actionLabels.clear();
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
            save = button(x + 10, y + 64, w - 20, text("Guardar nombre", "Save title"), this::saveRename);
            renameState = -1;
        } else {
            perPage = Math.max(1, (h - 66) / 24);
            if (anchor >= 0) page = anchor / perPage;
            int last = Math.max(0, (actions.size() - 1) / perPage);
            page = Math.max(0, Math.min(page, last));
            for (int row = 0; row < perPage && page * perPage + row < actions.size(); row++) {
                Action action = actions.get(page * perPage + row);
                DiaryButton button = button(x + 10, y + 30 + row * 24, w - 20, "", () -> {
                        // State can change after the last tick or while another
                        // screen owns an asynchronous import. Recheck at click.
                        if (action.enabled().getAsBoolean()) action.run().run();
                    });
                actionButtons.add(button);
                actionLabels.add(null);
            }
            var previous = button(x + w - 66, y + h - 28, 26, "<", () -> changePage(-1));
            var next = button(x + w - 36, y + h - 28, 26, ">", () -> changePage(1));
            previous.active = page > 0;
            next.active = page < last;
            String pages = (page + 1) + "/" + (last + 1);
            previous.setTooltip(Tooltip.create(Component.literal(text("Página anterior · ", "Previous page · ") + pages)));
            next.setTooltip(Tooltip.create(Component.literal(text("Página siguiente · ", "Next page · ") + pages)));
        }
        button(x + 10, y + h - 28, rename == null ? w - 84 : w - 20, text("Volver", "Back"), this::onClose);
        updateControls();
    }
    private void updateControls() {
        if (rename != null) {
            int state = field.getValue().isBlank() ? 0 : renameLength() > TITLE_LIMIT ? 1 : 2;
            save.active = !submitted && state == 2;
            if (state != renameState) {
                renameState = state;
                save.setTooltip(Tooltip.create(Component.literal(switch (state) {
                    case 0 -> text("Escribe un nombre antes de guardar", "Enter a title before saving");
                    case 1 -> text("Máximo 120 caracteres. Acorta el nombre para guardar.", "Maximum 120 characters. Shorten the title to save.");
                    default -> text("Guardar el nombre local de la canción", "Save the track's local title");
                })));
            }
            return;
        }
        for (int row = 0; row < actionButtons.size(); row++) {
            Action action = actions.get(page * perPage + row);
            String fullLabel = action.label().get();
            DiaryButton button = actionButtons.get(row);
            if (!java.util.Objects.equals(fullLabel, actionLabels.get(row))) {
                actionLabels.set(row, fullLabel);
                button.setMessage(Component.literal(DiaryChrome.fitText(font, fullLabel, w - 32)));
                button.setTooltip(Tooltip.create(Component.literal(fullLabel)));
            }
            button.active = action.enabled().getAsBoolean();
        }
    }
    private DiaryButton button(int bx, int by, int bw, String label, Runnable action) {
        return addRenderableWidget(new DiaryButton(bx, by, bw, 20, Component.literal(label),
            DiaryButton.Icon.NONE, DiaryButton.Variant.SECONDARY, action));
    }
    private void changePage(int direction) {
        int next = (int) Math.max(0L, Math.min((long) page + direction, Math.max(0, (actions.size() - 1) / perPage)));
        if (next != page) { page = next; rebuildWidgets(); }
    }
    private int renameLength() {
        String value = field.getValue();
        return value.codePointCount(0, value.length());
    }
    private void saveRename() {
        if (submitted || field == null || field.getValue().isBlank() || renameLength() > TITLE_LIMIT) return;
        submitted = true;
        rename.accept(field.getValue());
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
                && mouseY >= y + 30 && mouseY < y + h - 32 && Double.isFinite(delta) && delta != 0) {
            changePage(delta > 0 ? -1 : 1);
            return true;
        }
        return super.mouseScrolled(mouseX, mouseY, delta);
    }
    @Override public void tick() {
        super.tick();
        QuarantineSceneRenderer.tick(1f / 20f);
        if (field != null) field.tick();
        updateControls();
    }
    @Override public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        QuarantineSceneRenderer.renderDiaryBackground(graphics, width, height);
        DiaryChrome.drawPanelShadow(graphics, x, y, w, h);
        PaperTexture.drawTornSheet(graphics, x, y, w, h, PaperTexture.PaperKind.OFFICIAL);
        super.render(graphics, mouseX, mouseY, partialTick);
        String badge = rename == null
            ? (page + 1) + "/" + Math.max(1, (actions.size() + perPage - 1) / perPage)
            : renameLength() + "/" + TITLE_LIMIT;
        int badgeWidth = font.width(badge);
        graphics.drawString(font, DiaryChrome.fitText(font, getTitle().getString(), Math.max(0, w - 28 - badgeWidth)),
            x + 10, y + 10, DiaryChrome.INK_TITLE, false);
        graphics.drawString(font, badge, x + w - 10 - badgeWidth, y + 10,
            rename != null && renameLength() > TITLE_LIMIT ? 0xFF8B1F0F : DiaryChrome.INK_SUBTITLE, false);
        if (rename == null && actions.isEmpty()) {
            graphics.drawString(font, DiaryChrome.fitText(font, text("Sin herramientas disponibles", "No tools available"), w - 20),
                x + 10, y + 34, DiaryChrome.INK_SUBTITLE, false);
        }
    }
    @Override public void onClose() { if (minecraft != null) minecraft.setScreen(parent); }
}
