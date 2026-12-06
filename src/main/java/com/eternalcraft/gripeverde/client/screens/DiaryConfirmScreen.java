package com.eternalcraft.gripeverde.client.screens;

import com.eternalcraft.gripeverde.client.audio.UiSounds;
import com.eternalcraft.gripeverde.client.render.DiaryChrome;
import com.eternalcraft.gripeverde.client.render.PaperTexture;
import com.eternalcraft.gripeverde.client.widgets.DiaryButton;

import it.unimi.dsi.fastutil.booleans.BooleanConsumer;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.screens.ConfirmScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;

import java.util.List;

/**
 * Confirmacion generica del cronista.
 * Reemplaza el fondo dirt vanilla + botones grises por pergamino + DiaryButtons.
 * Reutilizable para: Delete server, Delete pack, y cualquier futura confirmacion.
 */
public class DiaryConfirmScreen extends ConfirmScreen {

    private static final int PANEL_MAX_W = 340;
    private static final int PANEL_MAX_H = 180;

    private final Screen parent;
    // Guardamos el mensaje propio porque ConfirmScreen.message es private
    private final Component ownMessage;
    private List<FormattedCharSequence> ownMessageLines;
    private int messageScroll;
    private DiaryButton diaryYes;
    private DiaryButton diaryNo;
    private int decisionDelay;
    private int decisionDelayTotal;
    private final boolean destructive;
    private boolean decisionMade;
    private boolean informationOnly;

    public DiaryConfirmScreen(BooleanConsumer callback, Component title, Component message, Screen parent) {
        this(callback, title, message, parent, false);
    }

    /** Explicit intent: informational acknowledgements must not record destruction. */
    public DiaryConfirmScreen(BooleanConsumer callback, Component title, Component message, Screen parent,
                              boolean destructive) {
        super(callback, title, message);
        this.parent = parent;
        this.ownMessage = message;
        this.destructive = destructive;
    }

    public DiaryConfirmScreen(BooleanConsumer callback, Component title, Component message,
                              Component yesLabel, Component noLabel, Screen parent) {
        this(callback, title, message, yesLabel, noLabel, parent, false);
    }

    public DiaryConfirmScreen(BooleanConsumer callback, Component title, Component message,
                              Component yesLabel, Component noLabel, Screen parent, boolean destructive) {
        super(callback, title, message, yesLabel, noLabel);
        this.parent = parent;
        this.ownMessage = message;
        this.destructive = destructive;
    }

    /** Read-only information has one exit and never asks for a yes/no decision. */
    public static DiaryConfirmScreen information(Component title, Component message, Screen parent) {
        DiaryConfirmScreen sheet = new DiaryConfirmScreen(ignored -> {}, title, message,
            Component.translatable("gui.done"), Component.translatable("gui.cancel"), parent);
        sheet.informationOnly = true;
        return sheet;
    }

    // v0.272.0: la hoja solo suena la primera vez que se abre, no al redimensionar.
    private boolean paperSoundDone = false;

    @Override
    protected void init() {
        // v0.272.0: la hoja se abre con ruido de papel, una vez por apertura.
        if (!this.paperSoundDone) {
            this.paperSoundDone = true;
            try {
                com.eternalcraft.gripeverde.client.audio.UiSounds.open();
                if (!this.informationOnly) UiSounds.notification();
            } catch (Throwable ignored) {
            }
        }
        this.ownMessageLines = null;
        super.init();
    }

    private int panelWidth() {
        return Math.min(this.informationOnly ? 420 : PANEL_MAX_W, Math.max(1, this.width - 40));
    }

    private int panelHeight() {
        return Math.min(this.informationOnly ? 280 : PANEL_MAX_H, Math.max(1, this.height - 30));
    }

    private int titleTop() {
        return (this.height - panelHeight()) / 2 + (panelHeight() < 130 ? 8 : 22);
    }

    private int dividerTop() { return titleTop() + this.font.lineHeight + 5; }
    private int messageTop() { return dividerTop() + (panelHeight() < 130 ? 10 : 14); }
    private int buttonTop() { return (this.height + panelHeight()) / 2 - 36; }

    private boolean showDestructionNote() {
        return this.destructive && com.eternalcraft.gripeverde.client.lore.ChroniclerMemory.counter("destroys") >= 3
            && buttonTop() - this.font.lineHeight - 14 >= messageTop() + this.font.lineHeight + 2;
    }

    private int messageBottom() {
        return buttonTop() - (showDestructionNote() ? this.font.lineHeight + 14 : panelHeight() < 130 ? 4 : 8);
    }

    private int visibleMessageLines() {
        return Math.max(0, (messageBottom() - messageTop()) / (this.font.lineHeight + 2));
    }

    private void prepareMessage() {
        if (this.ownMessageLines == null) {
            // Vanilla MultiLineLabel.renderCentered adds a dark shadow. On paper
            // that looks like broken bold. Strip styles and draw every glyph once.
            this.ownMessageLines = this.font.split(Component.literal(
                this.ownMessage == null ? "" : this.ownMessage.getString()), Math.max(1, panelWidth() - 40));
        }
        this.messageScroll = Math.min(this.messageScroll, Math.max(0, this.ownMessageLines.size() - visibleMessageLines()));
    }

    private void drawMessage(GuiGraphics gfx, int panelX, int panelW) {
        prepareMessage();
        int rows = visibleMessageLines();
        if (rows == 0) return;
        gfx.flush();
        gfx.enableScissor(panelX + 20, messageTop(), panelX + panelW - 20, messageBottom());
        try {
            for (int row = 0; row < rows && row + this.messageScroll < this.ownMessageLines.size(); row++) {
                var line = this.ownMessageLines.get(row + this.messageScroll);
                gfx.drawString(this.font, line, (this.width - this.font.width(line)) / 2,
                    messageTop() + row * (this.font.lineHeight + 2), DiaryChrome.INK_SUBTITLE, false);
            }
        } finally {
            try { gfx.flush(); } finally { gfx.disableScissor(); }
        }
        if (this.ownMessageLines.size() > rows) {
            int bodyH = messageBottom() - messageTop();
            int thumbH = Math.min(bodyH, Math.max(4, bodyH * rows / this.ownMessageLines.size()));
            int thumbY = messageTop() + (bodyH - thumbH) * this.messageScroll / (this.ownMessageLines.size() - rows);
            gfx.fill(panelX + panelW - 14, messageTop(), panelX + panelW - 12, messageBottom(), 0x306B5533);
            gfx.fill(panelX + panelW - 14, thumbY, panelX + panelW - 12, thumbY + thumbH, 0xA06B5533);
        }
    }

    private void scrollMessage(int lines) {
        prepareMessage();
        this.messageScroll = (int) Math.max(0L, Math.min((long) this.messageScroll + lines,
            Math.max(0, this.ownMessageLines.size() - visibleMessageLines())));
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double delta) {
        int left = (this.width - panelWidth()) / 2;
        if (mouseX >= left + 16 && mouseX < left + panelWidth() - 16
                && mouseY >= messageTop() && mouseY < messageBottom() && Double.isFinite(delta) && delta != 0) {
            scrollMessage(delta > 0 ? -3 : 3);
            return true;
        }
        return super.mouseScrolled(mouseX, mouseY, delta);
    }

    /** Use the parent's supported hook: no hidden duplicate buttons/reflection. */
    @Override
    protected void addButtons(int ignoredY) {
        if (this.informationOnly) {
            int width = Math.max(1, Math.min(160, this.panelWidth() - 32));
            this.diaryYes = new DiaryButton((this.width - width) / 2, buttonTop(), width, 20,
                this.yesButton, DiaryButton.Icon.DOOR, DiaryButton.Variant.PRIMARY, this::onClose);
            this.diaryNo = null;
            this.addRenderableWidget(this.diaryYes);
            this.updateDecisionButtons();
            return;
        }
        // Botones Diary propios
        int gap = 12;
        int btnW = Math.max(1, Math.min(100, (this.panelWidth() - 32 - gap) / 2));
        int btnH = 20;
        int btnY = buttonTop();
        int totalW = btnW * 2 + gap;
        int startX = (this.width - totalW) / 2;

        this.diaryYes = new DiaryButton(startX, btnY, btnW, btnH,
                this.yesButton, DiaryButton.Icon.NONE,
                this.destructive ? DiaryButton.Variant.DANGER : DiaryButton.Variant.PRIMARY,
                () -> this.finishDecision(true));
        this.diaryNo = new DiaryButton(startX + btnW + gap, btnY, btnW, btnH,
                this.noButton, DiaryButton.Icon.DOOR, DiaryButton.Variant.SECONDARY,
                () -> this.finishDecision(false));
        this.addRenderableWidget(this.diaryYes);
        this.addRenderableWidget(this.diaryNo);
        this.updateDecisionButtons();
    }

    private void updateDecisionButtons() {
        if (this.diaryYes != null) this.diaryYes.active = !this.decisionMade && this.decisionDelay == 0;
        // Waiting protects acceptance, never the user's way out.
        if (this.diaryNo != null) this.diaryNo.active = !this.decisionMade;
    }

    @Override
    public void setDelay(int ticks) {
        this.decisionDelay = this.informationOnly ? 0 : Math.max(0, ticks);
        this.decisionDelayTotal = this.decisionDelay;
        this.updateDecisionButtons();
    }

    private void finishDecision(boolean accepted) {
        if (this.decisionMade || (accepted && this.decisionDelay > 0)) return;
        // Latch before lore/audio/callbacks: reentry cannot repeat destruction.
        this.decisionMade = true;
        this.updateDecisionButtons();
        if (this.informationOnly) {
            if (this.minecraft != null) this.minecraft.setScreen(this.parent);
            return;
        }
        if (accepted && this.destructive) {
            try {
                int n = com.eternalcraft.gripeverde.client.lore.ChroniclerMemory.bump("destroys");
                com.eternalcraft.gripeverde.client.audio.UiSounds.playCustom(
                    com.eternalcraft.gripeverde.client.audio.ModSounds.UI_CLICK_DESTROY.get(), 0.26f, 0.72f);
                if (n >= 3) {
                    com.eternalcraft.gripeverde.client.lore.Discoveries.discover(
                        com.eternalcraft.gripeverde.client.lore.Discoveries.DESTROYER);
                    com.eternalcraft.gripeverde.client.lore.Marginalia.queueOnce(
                        com.eternalcraft.gripeverde.client.lore.Marginalia.N_DESTROY);
                }
            } catch (Throwable ignored) {}
        }
        this.callback.accept(accepted);
    }

    @Override
    public void resize(net.minecraft.client.Minecraft mc, int width, int height) {
        boolean focusedYes = this.diaryYes != null && this.getFocused() == this.diaryYes;
        boolean focusedNo = this.diaryNo != null && this.getFocused() == this.diaryNo;
        super.resize(mc, width, height);
        if (focusedNo) this.setFocused(this.diaryNo);
        else if (focusedYes) this.setFocused(this.diaryYes);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.decisionDelay > 0 && --this.decisionDelay == 0) this.updateDecisionButtons();
        // Mantener escena, musica y ambiente en un unico tick fijo.
        com.eternalcraft.gripeverde.client.render.QuarantineSceneRenderer.tick(1.0f / 20.0f);
    }

    @Override
    public void render(GuiGraphics gfx, int mouseX, int mouseY, float partial) {
        // v0.250.0: por partes. Si un adorno falla, la hoja y los botones ya
        // estan puestos: nunca se ve la confirmacion cruda del juego.
        try {
            com.eternalcraft.gripeverde.client.render.QuarantineSceneRenderer
                .renderDiaryBackground(gfx, this.width, this.height);
        } catch (Throwable ignored) {
        }

        int panelW = this.panelWidth();
        int panelH = this.panelHeight();
        int panelX = (this.width - panelW) / 2;
        int panelY = (this.height - panelH) / 2;

        try {
            DiaryChrome.drawPanelShadow(gfx, panelX, panelY, panelW, panelH);
        } catch (Throwable ignored) {
        }
        try {
            PaperTexture.drawTornSheet(gfx, panelX, panelY, panelW, panelH, PaperTexture.PaperKind.OFFICIAL);
        } catch (Throwable ignored) {
        }

        try {
            DiaryChrome.drawCornerOrnaments(gfx, panelX, panelY, panelW, panelH);
            if (panelH >= 130) DiaryChrome.drawRegistryTag(gfx, panelX, panelY, panelW, panelH, "REG. XIV");

            int titleY = titleTop();
            String titleStr = DiaryChrome.fitCached(this.font, this.title.getString(), Math.max(0, panelW - 48));
            int titleW = DiaryChrome.widthCached(this.font, titleStr);
            gfx.drawString(this.font, titleStr, (this.width - titleW) / 2, titleY, DiaryChrome.INK_TITLE, false);
            DiaryChrome.drawInkDivider(gfx, panelX + 24, dividerTop(), panelW - 48);
            DiaryChrome.drawDivisorLozenge(gfx, this.width / 2, dividerTop());

            drawMessage(gfx, panelX, panelW);
            if (showDestructionNote()) {
                String line = com.eternalcraft.gripeverde.client.lore.Discoveries.isEnglish()
                    ? "The cabinet remembers what you destroy."
                    : "El gabinete recuerda lo que destruyes.";
                line = DiaryChrome.fitCached(this.font, line, Math.max(0, panelW - 32));
                int lw = DiaryChrome.widthCached(this.font, line);
                gfx.drawString(this.font, line, (this.width - lw) / 2, buttonTop() - this.font.lineHeight - 8,
                    com.eternalcraft.gripeverde.client.render.DiaryTheme.withAlpha(0xFF6E1F16, 150), false);
            }
            com.eternalcraft.gripeverde.client.lore.Discoveries.drawToast(gfx, this.width);
        } catch (Throwable ignored) {
        }

        try {
            for (var w : this.renderables) {
                if (w instanceof AbstractWidget aw && aw.visible) {
                    w.render(gfx, mouseX, mouseY, partial);
                }
            }
        } catch (Throwable ignored) {
        }
        drawDecisionWait(gfx);
    }

    /** Quiet ink progress inside the disabled acceptance button; never covers its label. */
    private void drawDecisionWait(GuiGraphics gfx) {
        if (this.decisionMade || this.decisionDelay <= 0 || this.decisionDelayTotal <= 0
                || this.diaryYes == null || !this.diaryYes.visible) return;
        int left = this.diaryYes.getX() + 3;
        int right = this.diaryYes.getX() + this.diaryYes.getWidth() - 3;
        int y = this.diaryYes.getY() + this.diaryYes.getHeight() - 3;
        if (right <= left) return;
        int filled = (int) ((long) (right - left) * (this.decisionDelayTotal - this.decisionDelay)
            / this.decisionDelayTotal);
        gfx.fill(left, y, right, y + 1, 0x406B5533);
        if (filled > 0) gfx.fill(left, y, left + filled, y + 1,
            this.destructive ? 0xFF8C2A1E : 0xFF6B5533);
    }

    /**
     * Enter activates the focused decision (Yes only as the no-focus default).
     * Escape always cancels, including during the activation delay.
     */
    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (this.decisionMade) return true;
        if (modifiers == 0) {
            if (keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_PAGE_UP || keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_PAGE_DOWN) {
                scrollMessage((keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_PAGE_UP ? -1 : 1) * Math.max(1, visibleMessageLines()));
                return true;
            }
            if (keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_HOME || keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_END) {
                scrollMessage(keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_HOME ? Integer.MIN_VALUE : Integer.MAX_VALUE);
                return true;
            }
        }
        if (keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_ENTER || keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_KP_ENTER) {
            // Enter follows the focused decision, not a translated label match.
            DiaryButton target = this.diaryNo != null && this.getFocused() == this.diaryNo ? this.diaryNo : this.diaryYes;
            if (target != null && target.active && target.visible) target.onPress();
            return true;
        }
        if (keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_ESCAPE) {
            this.onClose();
            return true;
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    @Override
    public void renderBackground(GuiGraphics gfx) {
        // Bypass total del dirt vanilla
    }

    @Override
    public void onClose() {
        if (this.decisionMade) return;
        try {
            com.eternalcraft.gripeverde.client.audio.UiSounds.back();
        } catch (Throwable ignored) {
        }
        this.finishDecision(false);
        // A callback may navigate elsewhere. Only supply the old parent fallback
        // when it left this confirmation on screen.
        if (this.minecraft != null && this.minecraft.screen == this) this.minecraft.setScreen(this.parent);
    }
}
