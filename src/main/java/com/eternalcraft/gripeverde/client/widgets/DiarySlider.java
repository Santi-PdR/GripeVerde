package com.eternalcraft.gripeverde.client.widgets;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.narration.NarrationElementOutput;
import net.minecraft.client.gui.narration.NarratedElementType;
import net.minecraft.network.chat.Component;

import java.util.function.DoubleConsumer;
import java.util.function.DoubleFunction;

/**
 * DiarySlider generico: etiqueta y carril separados sobre pergamino.
 * Callback y label formateable via constructor.
 *
 * Ejemplo:
 *   new DiarySlider(x, y, w, h, initialValue,
 *       v -> String.format("Volumen: %d%%", (int)(v * 100)),
 *       v -> myConfig.setVolume(v)
 *   );
 */
public class DiarySlider extends DiaryPointerSlider {

    private final DoubleFunction<String> labelFormatter;
    private final DoubleConsumer onValueChanged;
    private final boolean applyOnDrag;
    // v0.358.0: el aviso final (guardar config) va al soltar, no en cada cuadro.
    private final Runnable onRelease;
    // v0.246.0: el mando tambien avisa cuando la mano se le acerca.
    private boolean wasHovered = false;

    public DiarySlider(int x, int y, int w, int h,
                       double initialValue,
                       DoubleFunction<String> labelFormatter,
                       DoubleConsumer onValueChanged) {
        this(x, y, w, h, initialValue, labelFormatter, onValueChanged, true);
    }

    public DiarySlider(int x, int y, int w, int h,
                       double initialValue,
                       DoubleFunction<String> labelFormatter,
                       DoubleConsumer onValueChanged,
                       boolean applyOnDrag) {
        this(x, y, w, h, initialValue, labelFormatter, onValueChanged, applyOnDrag, null);
    }

    public DiarySlider(int x, int y, int w, int h,
                       double initialValue,
                       DoubleFunction<String> labelFormatter,
                       DoubleConsumer onValueChanged,
                       boolean applyOnDrag,
                       Runnable onRelease) {
        super(x, y, w, h,
              Component.literal(labelText(labelFormatter, normalized(initialValue))),
              normalized(initialValue));
        this.labelFormatter = labelFormatter;
        this.onValueChanged = onValueChanged;
        this.applyOnDrag = applyOnDrag;
        this.onRelease = onRelease;
    }

    private static double normalized(double value) {
        return Double.isFinite(value) ? Math.max(0, Math.min(1, value)) : 0;
    }

    private static String labelText(DoubleFunction<String> formatter, double value) {
        String text = formatter == null ? null : formatter.apply(value);
        return text == null ? Math.round(normalized(value) * 100) + "%" : text;
    }

    @Override
    protected void updateMessage() {
        this.setMessage(Component.literal(labelText(this.labelFormatter, this.value)));
    }

    /**
     * v0.253.0: el mando suena al soltarlo, como los botones. Antes solo
     * avisaba al acercarse y quedaba mudo al elegir el valor.
     */
    @Override
    protected void commitPointerValue() {
        // Al soltar una pulsacion propia se avisa una vez con el valor final.
        this.fireValueChanged();
        this.fireRelease();
        try {
            com.eternalcraft.gripeverde.client.audio.UiSounds.playClick();
        } catch (Throwable ignored) {
        }
    }

    private void fireValueChanged() {
        if (this.onValueChanged != null) this.onValueChanged.accept(this.value);
    }

    private void fireRelease() {
        if (this.onRelease != null) {
            try {
                this.onRelease.run();
            } catch (Throwable ignored) {
            }
        }
    }

    /**
     * v0.264.0: con el foco encima, las flechas mueven el mando y RePag/AvPag
     * lo mueven el doble. Antes habia que arrastrarlo con el raton y el
     * teclado no servia para nada.
     */
    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (!this.active || !this.visible || !this.isFocused()) {
            this.cancelPointerGesture();
            return false;
        }
        if (this.active && this.isFocused()) {
            double step = 0.05D;
            int dir = 0;
            if (keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_LEFT) {
                dir = -1;
            } else if (keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_RIGHT) {
                dir = 1;
            } else if (keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_PAGE_DOWN) {
                dir = -1;
                step = 0.10D;
            } else if (keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_PAGE_UP) {
                dir = 1;
                step = 0.10D;
            } else if (keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_HOME
                    || keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_END) {
                // v0.359.0: Inicio y Fin llevan el mando a tope de un golpe.
                if (!this.updateKeyboardValue(
                        keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_HOME ? 0.0D : 1.0D)) return true;
                this.applyValue();
                this.fireRelease();
                try {
                    com.eternalcraft.gripeverde.client.audio.UiSounds.playClick();
                } catch (Throwable ignored) {
                }
                return true;
            }
            if (dir != 0) {
                // v0.264.0: AbstractSliderButton no expone setValue en 1.20.1;
                // el campo value es protegido y se remienda a mano.
                if (!this.updateKeyboardValue(this.value + dir * step)) return true;
                this.applyValue();
                this.fireRelease();
                try {
                    com.eternalcraft.gripeverde.client.audio.UiSounds.playClick();
                } catch (Throwable ignored) {
                }
                return true;
            }
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    @Override
    protected void applyValue() {
        // Con applyOnDrag en falso el valor solo se avisa al soltar.
        if (this.isPointerPressed() && !this.applyOnDrag) return;
        this.fireValueChanged();
    }

    @Override
    public void renderWidget(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        if (g == null || !this.visible || this.getWidth() <= 0 || this.getHeight() <= 0) {
            this.wasHovered = false;
            return;
        }
        boolean hovered = this.isHoveredOrFocused() && this.active;
        if (hovered && !this.wasHovered) {
            com.eternalcraft.gripeverde.client.audio.UiSounds.playHover();
        }
        this.wasHovered = hovered;
        Minecraft mc = Minecraft.getInstance();
        DiarySliderRenderer.draw(g, mc == null ? null : mc.font,
            this.getX(), this.getY(), this.getWidth(), this.getHeight(),
            this.value, this.getMessage(), hovered, 0xFFCDBA90);
    }

    @Override
    public void updateWidgetNarration(NarrationElementOutput out) {
        out.add(NarratedElementType.TITLE, this.createNarrationMessage());
    }
}
