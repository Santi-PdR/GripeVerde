package com.eternalcraft.gripeverde.client.widgets;

import com.eternalcraft.gripeverde.client.audio.MenuAmbience;
import com.eternalcraft.gripeverde.client.render.DiaryChrome;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.narration.NarrationElementOutput;
import net.minecraft.network.chat.Component;

/**
 * Slider estilizado pergamino para el volumen de los sonidos ambientales.
 * Reemplaza al boton AMB del Title. Persiste via ClientConfig.AMBIENCE_VOLUME.
 */
public class DiaryAmbienceSlider extends DiaryPointerSlider {

    public DiaryAmbienceSlider(int x, int y, int w, int h) {
        super(x, y, w, h, buildLabel(MenuAmbience.getUserVolume()), MenuAmbience.getUserVolume());
    }

    private static Component buildLabel(double v) {
        int pct = (int) Math.round(v * 100.0);
        // v0.267.0: a cero no dice "0%", dice que no se oye.
        if (pct <= 0) {
            String silent = com.eternalcraft.gripeverde.client.lore.Discoveries.isEnglish()
                ? " (silent)" : " (en silencio)";
            String head = DiaryChrome.tr("gripeverde.options.sound.ambience_slider");
            return Component.literal(head + ":" + silent);
        }
        // v0.23.0: la etiqueta estaba hardcodeada en castellano; la clave
        // traducida ya existia en los 25 locales pero no se utilizaba.
        String txt = DiaryChrome.tr("gripeverde.options.sound.ambience_slider")
                + ": " + pct + "%";
        return Component.literal(txt);
    }

    @Override
    protected void updateMessage() {
        this.setMessage(buildLabel(this.value));
    }

    @Override
    protected void applyValue() {
        // v0.358.0: durante el arrastre solo se escucha; el guardado va al soltar.
        MenuAmbience.setUserVolumeLive((float) this.value);
    }

    /**
     * v0.267.0: el mando tambien se maneja con el teclado. Con el foco encima,
     * las flechas mueven dos puntos y RePag/AvPag diez, aplicando el volumen en
     * el acto para poder oirlo mientras se ajusta.
     */
    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (!this.active || !this.visible || !this.isFocused()) {
            this.cancelPointerGesture();
            return false;
        }
        if (this.active && this.isFocused()) {
            double step = 0.02D;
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
                // Salto discreto: se persiste al acto, como las flechas.
                MenuAmbience.setUserVolume((float) this.value);
                return true;
            }
            if (dir != 0) {
                if (!this.updateKeyboardValue(this.value + dir * step)) return true;
                this.applyValue();
                // v0.358.0: con el teclado el valor es discreto, se guarda al acto.
                MenuAmbience.setUserVolume((float) this.value);
                try {
                    com.eternalcraft.gripeverde.client.audio.UiSounds.playClick();
                } catch (Throwable ignored) {
                }
                return true;
            }
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    private boolean wasHovered = false;

    /** v0.267.0: el mando avisa al acercarse y golpea al soltarse. */
    @Override
    protected void commitPointerValue() {
        // Persistir solo al finalizar una pulsacion propia, no al recibir
        // una liberacion ajena o repetida del contenedor.
        MenuAmbience.setUserVolume((float) this.value);
        try {
            com.eternalcraft.gripeverde.client.audio.UiSounds.playClick();
        } catch (Throwable ignored) {
        }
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
            this.value, this.getMessage(), hovered, 0xFFC9B78A);
    }

    @Override
    public void updateWidgetNarration(NarrationElementOutput out) {
        out.add(net.minecraft.client.gui.narration.NarratedElementType.TITLE, this.createNarrationMessage());
    }
}
