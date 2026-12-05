package com.eternalcraft.gripeverde.client.widgets;

import com.eternalcraft.gripeverde.client.render.DiaryChrome;

import com.eternalcraft.gripeverde.client.audio.UiSounds;
import com.eternalcraft.gripeverde.client.render.DiaryTheme;
import com.eternalcraft.gripeverde.client.render.PaperTexture;
import com.eternalcraft.gripeverde.client.render.DiaryTypography;
import com.eternalcraft.gripeverde.client.util.EasedValue;
import com.eternalcraft.gripeverde.client.util.MotionPolicy;
import net.minecraft.client.Minecraft;
import net.minecraft.client.OptionInstance;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.client.gui.narration.NarrationElementOutput;
import net.minecraft.client.sounds.SoundManager;
import net.minecraft.network.chat.Component;

import java.util.function.Consumer;
import java.util.function.Function;
import java.util.function.Supplier;

/**
 * Toggle booleano estilo diario. Admite opciones vanilla y valores externos
 * persistentes, y anuncia etiqueta + estado al narrador.
 *
 * Look:
 *  - Fondo pergamino con highlight/shadow como DiaryButton
 *  - Label izquierda + separador + valor derecha
 *  - Indicador circular relleno (ON) o vacio (OFF) a la derecha del valor
 *  - Hover ilumina y subraya
 *  - Click alterna y reproduce sonido UI
 */
public class DiaryToggle extends AbstractButton {

    private final Supplier<Boolean> valueGetter;
    private final Consumer<Boolean> valueSetter;
    private final Component baseLabel;
    // v0.194.0: el rotulo y el valor se traducen una vez, no en cada cuadro.
    private final String baseLabelStr;
    private Component cachedValLabel;
    private String cachedValStr;
    private final Function<Boolean, Component> valueFormatter;
    private final Runnable onChanged; // opcional, se invoca despues del set()

    private final EasedValue hoverAnim = new EasedValue(6f);
    private boolean wasHovered = false;

    public DiaryToggle(int x, int y, int w, int h,
                       OptionInstance<Boolean> option,
                       Component baseLabel,
                       Function<Boolean, Component> valueFormatter,
                       Runnable onChanged) {
        this(x, y, w, h,
            option::get,
            value -> {
                option.set(value);
                Minecraft.getInstance().options.save();
            },
            baseLabel, valueFormatter, onChanged);
    }

    /** Constructor para valores booleanos que no pertenecen a Options de Minecraft. */
    public DiaryToggle(int x, int y, int w, int h,
                       Supplier<Boolean> valueGetter,
                       Consumer<Boolean> valueSetter,
                       Component baseLabel,
                       Function<Boolean, Component> valueFormatter,
                       Runnable onChanged) {
        super(x, y, w, h, baseLabel == null ? Component.empty() : baseLabel);
        this.valueGetter = valueGetter;
        this.valueSetter = valueSetter;
        this.baseLabel = baseLabel == null ? Component.empty() : baseLabel;
        this.baseLabelStr = this.baseLabel.getString();
        this.valueFormatter = valueFormatter != null ? valueFormatter : DiaryToggle::defaultFormatter;
        this.onChanged = onChanged;
        updateNarrationMessage();
    }

    /** Constructor simple: usa el formatter por defecto (On/Off traducidos). */
    public DiaryToggle(int x, int y, int w, int h,
                       OptionInstance<Boolean> option,
                       Component baseLabel) {
        this(x, y, w, h, option, baseLabel, DiaryToggle::defaultFormatter, null);
    }

    private static Component defaultFormatter(Boolean v) {
        return Component.translatable(v ? "options.on" : "options.off");
    }

    private void updateNarrationMessage() {
        refreshValue(Boolean.TRUE.equals(this.valueGetter.get()));
    }

    private void refreshValue(boolean value) {
        Component label = this.valueFormatter.apply(value);
        if (label == null) label = defaultFormatter(value);
        String text = label.getString();
        if (label.equals(this.cachedValLabel) && text.equals(this.cachedValStr)) return;
        this.cachedValLabel = label;
        this.cachedValStr = text;
        this.setMessage(Component.empty().append(this.baseLabel).append(": ").append(label));
    }

    @Override
    public void onPress() {
        if (!this.active || !this.visible) return;
        boolean current = Boolean.TRUE.equals(this.valueGetter.get());
        this.valueSetter.accept(!current);
        updateNarrationMessage();
        if (this.onChanged != null) this.onChanged.run();
    }

    @Override
    public void playDownSound(SoundManager sm) {
        try { UiSounds.toggle(); } catch (RuntimeException unavailable) { /* Keep the setting operable. */ }
    }

    @Override
    protected void renderWidget(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        int x = this.getX();
        int y = this.getY();
        int w = this.width;
        int h = this.height;
        if (g == null || !this.visible || w <= 0 || h <= 0) {
            wasHovered = false;
            hoverAnim.snapTo(false);
            return;
        }

        boolean hovered = this.isHoveredOrFocused() && this.active;
        if (hovered && !wasHovered) {
            try { UiSounds.playHover(); } catch (RuntimeException unavailable) { /* Text and focus stay visible. */ }
        }
        wasHovered = hovered;

        Minecraft mc = Minecraft.getInstance();
        boolean motionDisabled = (mc != null && mc.level != null) || MotionPolicy.isReduced();
        hoverAnim.animate(hovered, motionDisabled || !this.active);
        float t = hoverAnim.getEased();
        boolean value = Boolean.TRUE.equals(this.valueGetter.get());
        refreshValue(value);

        if (w < 5 || h < 5) {
            g.fill(x, y, x + w, y + h, DiaryTheme.PAPER_STAINED);
            return;
        }

        int outerShadow = DiaryTheme.withAlpha(DiaryTheme.INK_BLACK, 96);
        g.fill(x + 2, y + h, x + w + 1, y + h + 2, outerShadow);
        g.fill(x + 3, y + h + 1, x + w + 2, y + h + 3, DiaryTheme.withAlpha(DiaryTheme.INK_BLACK, 42));

        int bgBase = DiaryTheme.PAPER_STAINED;
        int bgHover = 0xFFB09668;
        int bg = hoverAnim.lerpColor(bgBase, bgHover);
        g.fill(x, y, x + w, y + h, bg);
        g.fill(x + 1, y + 1, x + w - 1, y + 2, DiaryTheme.withAlpha(0x00FFEECC, 90));
        g.fill(x, y, x + w, y + 1, DiaryTheme.withAlpha(DiaryTheme.SEPIA_DARK, 70));
        g.fill(x, y + h - 2, x + w, y + h - 1, DiaryTheme.withAlpha(DiaryTheme.SEPIA_DARK, 100));

        int accent = value ? DiaryTheme.REDCOAT : DiaryTheme.SEPIA_MID;
        int borderColor = hoverAnim.lerpColor(DiaryTheme.SEPIA_DARK, this.active ? accent : DiaryTheme.SEPIA_MID);
        // v0.235.0: mismo filete a mano que los botones.
        PaperTexture.drawWornBorder(g, x, y, w, h, borderColor, x * 31 + y * 17 + w);

        // Static focus stays inside the hitbox, including compact controls.
        if (this.active && this.isFocused() && !this.isMouseOver(mouseX, mouseY)) {
            int focus = 0xFFD0A04A;
            g.fill(x, y, x + w, y + 1, focus);
            g.fill(x, y + h - 1, x + w, y + h, focus);
            g.fill(x, y, x + 1, y + h, focus);
            g.fill(x + w - 1, y, x + w, y + h, focus);
        }

        if (mc == null || mc.font == null) return;
        Font font = mc.font;
        String labelStr = this.baseLabelStr;
        String valStr = this.cachedValStr;
        if (h < font.lineHeight || w <= 0) return;
        if (w < 150 || h < Math.max(18, font.lineHeight + 8)) {
            int contentY = y + (h - font.lineHeight) / 2;
            int labelColor = this.active ? DiaryTheme.INK : DiaryTheme.withAlpha(DiaryTheme.SEPIA_MID, 120);
            int valueColor = this.active && value ? DiaryTheme.REDCOAT : labelColor;
            renderCompactText(g, font, x, contentY, w, labelStr, valStr, labelColor, valueColor);
            return;
        }
        // Localized states need more than a fixed 42 px text slot; keep at
        // least half the control available for the option label and margins.
        int plateW = Math.min(Math.max(48, DiaryChrome.widthCached(font, valStr) + 24), w / 2);
        int paddingH = 10;
        int maxLabelW = Math.max(24, w - plateW - paddingH * 2 - 8);
        if (DiaryChrome.widthCached(font, labelStr) > maxLabelW) {
            labelStr = DiaryTypography.fitString(font, labelStr, maxLabelW);
        }   // el recorte ya queda memorizado en DiaryTypography

        int contentY = y + (h - font.lineHeight) / 2;
        int labelColor = hoverAnim.lerpColor(DiaryTheme.INK, DiaryTheme.INK_BLACK);
        if (!this.active) labelColor = DiaryTheme.withAlpha(DiaryTheme.SEPIA_MID, 120);
        DiaryTypography.draw(g, font, labelStr, x + paddingH, contentY, labelColor);

        // placa mecanica a la derecha
        int plateX = x + w - plateW - 8;
        int plateH = Math.min(h - 4, Math.max(font.lineHeight + 2, h - 8));
        int plateY = y + (h - plateH) / 2;
        g.fill(plateX, plateY, plateX + plateW, plateY + plateH, 0xFFE3D5B2);
        g.fill(plateX, plateY, plateX + plateW, plateY + 1, DiaryTheme.withAlpha(DiaryTheme.BRONZE, 130));
        g.fill(plateX, plateY + plateH - 1, plateX + plateW, plateY + plateH, DiaryTheme.withAlpha(DiaryTheme.BRONZE_DARK, 150));
        g.fill(plateX, plateY, plateX + 1, plateY + plateH, DiaryTheme.withAlpha(DiaryTheme.BRONZE_DARK, 120));
        g.fill(plateX + plateW - 1, plateY, plateX + plateW, plateY + plateH, DiaryTheme.withAlpha(DiaryTheme.BRONZE_DARK, 120));
        g.fill(plateX + 5, plateY + 4, plateX + plateW - 18, plateY + 5, DiaryTheme.withAlpha(DiaryTheme.SEPIA_DARK, 40));
        g.fill(plateX + 5, plateY + plateH - 5, plateX + plateW - 18, plateY + plateH - 4, DiaryTheme.withAlpha(DiaryTheme.SEPIA_DARK, 30));

        int slotX = plateX + plateW - 16;
        int slotY = plateY + 3;
        int slotH = plateH - 6;
        g.fill(slotX, slotY, slotX + 8, slotY + slotH, DiaryTheme.withAlpha(DiaryTheme.SEPIA_DARK, 120));
        if (value) {
            g.fill(slotX + 1, slotY + 1, slotX + 7, slotY + slotH / 2 + 1, DiaryTheme.REDCOAT);
            g.fill(slotX + 2, slotY + 2, slotX + 6, slotY + slotH / 2, DiaryTheme.withAlpha(0x00FFCCB0, 80));
        } else {
            g.fill(slotX + 1, slotY + slotH / 2, slotX + 7, slotY + slotH - 1, DiaryTheme.SEPIA_MID);
        }

        int valColor = !this.active
            ? DiaryTheme.withAlpha(DiaryTheme.SEPIA_MID, 120)
            : (value ? hoverAnim.lerpColor(DiaryTheme.REDCOAT_DARK, DiaryTheme.REDCOAT) : DiaryTheme.SEPIA_MID);
        valStr = DiaryTypography.fitString(font, valStr, plateW - 24);
        int valW = DiaryChrome.widthCached(font, valStr);
        DiaryTypography.draw(g, font, valStr, plateX + Math.max(5, (plateW - 16 - valW) / 2), contentY, valColor);

        if (t > 0.1f && this.active) {
            int underlineY = contentY + font.lineHeight;
            int underlineAlpha = (int) (t * 180);
            g.fill(x + paddingH, underlineY, x + paddingH + Math.min(maxLabelW, DiaryChrome.widthCached(font, labelStr)), underlineY + 1,
                DiaryTheme.withAlpha(accent, underlineAlpha));
        }
    }

    /** Keep the state readable first; the full label remains in narration. */
    private static void renderCompactText(GuiGraphics g, Font font, int x, int y, int width,
                                          String label, String value, int labelColor, int valueColor) {
        int padding = Math.min(6, Math.max(0, width / 4));
        int available = Math.max(0, width - padding * 2);
        String shownValue = DiaryTypography.fitString(font, value, available);
        int valueWidth = DiaryChrome.widthCached(font, shownValue);
        int labelRoom = Math.max(0, available - valueWidth - 6);
        String shownLabel = DiaryTypography.fitString(font, label, labelRoom);
        if (!shownLabel.isEmpty()) DiaryTypography.draw(g, font, shownLabel, x + padding, y, labelColor);
        if (!shownValue.isEmpty()) DiaryTypography.draw(g, font, shownValue,
            x + width - padding - valueWidth, y, valueColor);
    }

    @Override
    protected void updateWidgetNarration(NarrationElementOutput out) {
        updateNarrationMessage();
        this.defaultButtonNarrationText(out);
    }
}
