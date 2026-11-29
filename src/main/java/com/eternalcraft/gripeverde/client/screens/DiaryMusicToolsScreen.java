package com.eternalcraft.gripeverde.client.screens;

import com.eternalcraft.gripeverde.client.lore.Discoveries;
import com.eternalcraft.gripeverde.client.render.DiaryChrome;
import com.eternalcraft.gripeverde.client.render.PaperTexture;
import com.eternalcraft.gripeverde.client.render.QuarantineSceneRenderer;
import com.eternalcraft.gripeverde.client.widgets.DiaryButton;
import com.eternalcraft.gripeverde.client.widgets.DiaryTextField;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import org.lwjgl.glfw.GLFW;

import java.util.List;
import java.util.function.BooleanSupplier;
import java.util.function.Consumer;
import java.util.function.Supplier;

/** Small paginated action sheet; also provides a bounded, non-destructive rename editor. */
public final class DiaryMusicToolsScreen extends Screen {
    public record Action(Supplier<String> label, BooleanSupplier enabled, Runnable run) {}
    private final Screen parent;
    private final List<Action> actions;
    private final Consumer<String> rename;
    private String draft;
    private DiaryTextField field;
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
        w = Math.min(440, Math.max(160, width - 24));
        h = Math.min(310, Math.max(140, height - 16));
        x = (width - w) / 2;
        y = (height - h) / 2;
        if (rename != null) {
            if (field != null) draft = field.getValue();
            field = new DiaryTextField(font, x + 10, y + 36, w - 20, 20, getTitle());
            field.setMaxLength(120);
            field.setValue(draft);
            addRenderableWidget(field);
            setInitialFocus(field);
            button(x + 10, y + 64, w - 20, text("Guardar nombre", "Save title"), this::saveRename);
        } else {
            perPage = Math.max(1, (h - 66) / 24);
            int last = Math.max(0, (actions.size() - 1) / perPage);
            page = Math.max(0, Math.min(page, last));
            for (int row = 0; row < perPage && page * perPage + row < actions.size(); row++) {
                Action action = actions.get(page * perPage + row);
                DiaryButton button = button(x + 10, y + 30 + row * 24, w - 20,
                    DiaryChrome.fitText(font, action.label().get(), w - 32), action.run());
                button.active = action.enabled().getAsBoolean();
            }
            var previous = button(x + w - 66, y + h - 28, 26, "<", () -> changePage(-1));
            var next = button(x + w - 36, y + h - 28, 26, ">", () -> changePage(1));
            previous.active = page > 0;
            next.active = page < last;
        }
        button(x + 10, y + h - 28, rename == null ? w - 84 : w - 20, text("Volver", "Back"), this::onClose);
    }
    private DiaryButton button(int bx, int by, int bw, String label, Runnable action) {
        return addRenderableWidget(new DiaryButton(bx, by, bw, 20, Component.literal(label),
            DiaryButton.Icon.NONE, DiaryButton.Variant.SECONDARY, action));
    }
    private void changePage(int direction) {
        int next = Math.max(0, Math.min(page + direction, Math.max(0, (actions.size() - 1) / perPage)));
        if (next != page) { page = next; rebuildWidgets(); }
    }
    private void saveRename() {
        if (field == null || field.getValue().isBlank()) return;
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
    @Override public void tick() { super.tick(); if (field != null) field.tick(); }
    @Override public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        QuarantineSceneRenderer.renderDiaryBackground(graphics, width, height);
        DiaryChrome.drawPanelShadow(graphics, x, y, w, h);
        PaperTexture.drawTornSheet(graphics, x, y, w, h, PaperTexture.PaperKind.OFFICIAL);
        super.render(graphics, mouseX, mouseY, partialTick);
        String caption = getTitle().getString();
        if (rename == null) caption += " " + (page + 1) + "/" + Math.max(1, (actions.size() + perPage - 1) / perPage);
        graphics.drawString(font, DiaryChrome.fitText(font, caption, w - 20), x + 10, y + 10, DiaryChrome.INK_TITLE, false);
    }
    @Override public void onClose() { if (minecraft != null) minecraft.setScreen(parent); }
}
