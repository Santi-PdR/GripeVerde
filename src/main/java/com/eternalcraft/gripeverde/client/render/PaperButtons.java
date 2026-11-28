package com.eternalcraft.gripeverde.client.render;

import com.eternalcraft.gripeverde.client.widgets.DiaryButton;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;

import java.util.ArrayList;
import java.util.List;

/**
 * v0.242.0: vestir de papel los botones de una pantalla que no es nuestra.
 *
 * El boton del juego se oculta y en su lugar se pone uno de la casa que
 * dispara su misma accion. Nada de duplicar la logica: si el alta del sustituto
 * fallara, el original se queda visible y la pantalla sigue funcionando.
 */
public final class PaperButtons {

    /**
     * v0.253.0: de quien es cada boton vestido.
     *
     * El sustituto dispara la accion del original, asi que necesita saber si el
     * original esta habilitado: en la lista de mundos, "Jugar" esta apagado
     * hasta que hay una seleccion, y un vestido siempre encendido mandaba la
     * accion igual. Con este mapa se copia el estado en cada cuadro.
     */
    // Both sides must be weak here: a native action can capture its Screen,
    // whose child list owns the replacement. A strong value would therefore
    // keep even a weak key (and the entire abandoned screen) reachable.
    private static final java.util.Map<DiaryButton, java.lang.ref.WeakReference<Button>> ORIGINALS = new java.util.WeakHashMap<>();

    private PaperButtons() {
    }

    /** Copy live native state and label before the replacements are rendered. */
    public static void syncStates() {
        try {
            ORIGINALS.forEach((dressed, reference) -> {
                try {
                    Button origin = reference.get();
                    if (origin == null) return;
                    dressed.active = origin.active;
                    if (!dressed.getMessage().equals(origin.getMessage())) dressed.setMessage(origin.getMessage());
                } catch (Throwable ignored) {
                }
            });
        } catch (Throwable ignored) {
        }
    }

    /**
     * v0.256.0: vestir solo los botones lisos del juego.
     *
     * En pantallas ajenas hay botones que dibujan iconos o que cambian su
     * rotulo al apretarlos -las pestanas de crear mundo, los selectores de
     * modo-. Copiarles el texto en el momento del alta los dejaria mudos: se
     * visten solo los que son exactamente Button y conservan el resto.
     */
    public static List<DiaryButton> dressPlain(Screen screen) {
        List<DiaryButton> dressed = new ArrayList<>();
        if (screen == null) return dressed;
        List<Button> originals = new ArrayList<>();
        try {
            for (var child : screen.children()) {
                if (child.getClass() == Button.class && ((Button) child).visible) {
                    originals.add((Button) child);
                }
            }
        } catch (Throwable ignored) {
        }
        for (Button origin : originals) {
            try {
                DiaryButton dressedButton = new DiaryButton(
                    origin.getX(), origin.getY(), origin.getWidth(), origin.getHeight(),
                    origin.getMessage(), DiaryButton.Icon.NONE, DiaryButton.Variant.SECONDARY,
                    () -> {
                        if (origin.active) origin.onPress();
                    });
                if (register(screen, dressedButton)) {
                    origin.visible = false;
                    dressedButton.active = origin.active;
                    ORIGINALS.put(dressedButton, new java.lang.ref.WeakReference<>(origin));
                    transferFocus(screen, origin, dressedButton);
                    dressed.add(dressedButton);
                }
            } catch (Throwable ignored) {
            }
        }
        return dressed;
    }

    /** Viste todos los botones visibles de la pantalla. Devuelve los puestos. */
    public static List<DiaryButton> dressAll(Screen screen) {
        List<DiaryButton> dressed = new ArrayList<>();
        if (screen == null) return dressed;
        List<Button> originals = new ArrayList<>();
        try {
            for (var child : screen.children()) {
                if (child instanceof Button button && button.visible
                        && !(child instanceof DiaryButton)) {
                    originals.add(button);
                }
            }
        } catch (Throwable ignored) {
        }
        for (Button origin : originals) {
            try {
                DiaryButton dressedButton = new DiaryButton(
                    origin.getX(), origin.getY(), origin.getWidth(), origin.getHeight(),
                    origin.getMessage(), DiaryButton.Icon.NONE, DiaryButton.Variant.SECONDARY,
                    () -> {
                        // v0.253.0: nada de disparar una accion apagada.
                        if (origin.active) origin.onPress();
                    });
                if (register(screen, dressedButton)) {
                    origin.visible = false;
                    dressedButton.active = origin.active;
                    ORIGINALS.put(dressedButton, new java.lang.ref.WeakReference<>(origin));
                    transferFocus(screen, origin, dressedButton);
                    dressed.add(dressedButton);
                }
            } catch (Throwable ignored) {
            }
        }
        return dressed;
    }

    private static void transferFocus(Screen screen, Button origin, DiaryButton replacement) {
        if (screen.getFocused() != origin) return;
        screen.setFocused(replacement);
        origin.setFocused(false);
        replacement.setFocused(true);
    }

    /** Oculta los widgets que no son botones (cajas de texto vanidas, etc.). */
    public static void hideNonButtons(Screen screen) {
        if (screen == null) return;
        try {
            for (AbstractWidget widget : collectNonButtonWidgets(screen)) {
                widget.visible = false;
                widget.active = false;
            }
        } catch (Throwable ignored) {
        }
    }

    private static List<AbstractWidget> collectNonButtonWidgets(Screen screen) {
        List<AbstractWidget> out = new ArrayList<>();
        try {
            for (var child : screen.children()) {
                if (child instanceof AbstractWidget widget
                        && !(child instanceof net.minecraft.client.gui.components.AbstractButton)) {
                    out.add(widget);
                }
            }
        } catch (Throwable ignored) {
        }
        return out;
    }

    /** Alta del widget sin pasar por Screen#addRenderableWidget (protegido). */
    public static boolean register(Screen screen, AbstractWidget widget) {
        if (screen == null || widget == null) return false;
        List<Object> renderables = listField(screen, net.minecraft.client.gui.components.Renderable.class);
        List<Object> narratables = listField(screen, net.minecraft.client.gui.narration.NarratableEntry.class);
        if (renderables == null || narratables == null) return false;
        @SuppressWarnings("unchecked")
        List<Object> children = (List<Object>) (List<?>) screen.children();
        if (children == null) return false;
        // Registration is one transaction. Never hide the native control if
        // only the drawing list accepted its replacement (dead mouse/keyboard).
        boolean rendered = false, listening = false, narrated = false;
        try {
            renderables.add(widget);
            rendered = true;
            children.add(widget);
            listening = true;
            narratables.add(widget);
            narrated = true;
            return true;
        } catch (RuntimeException ignored) {
            if (narrated) removeIdentity(narratables, widget);
            if (listening) removeIdentity(children, widget);
            if (rendered) removeIdentity(renderables, widget);
            return false;
        }
    }

    private static void removeIdentity(List<Object> list, Object widget) {
        try {
            for (int i = list.size() - 1; i >= 0; i--) {
                if (list.get(i) == widget) list.remove(i);
            }
        } catch (RuntimeException ignored) { }
    }

    private static List<Object> listField(Object owner, Class<?> elementType) {
        for (java.lang.reflect.Field field : Screen.class.getDeclaredFields()) {
            if (!List.class.isAssignableFrom(field.getType())) continue;
            if (!(field.getGenericType() instanceof java.lang.reflect.ParameterizedType pt)) continue;
            if (pt.getActualTypeArguments().length != 1) continue;
            if (pt.getActualTypeArguments()[0] != elementType) continue;
            try {
                field.setAccessible(true);
                @SuppressWarnings("unchecked")
                List<Object> list = (List<Object>) field.get(owner);
                return list;
            } catch (Throwable ignored) {
                return null;
            }
        }
        return null;
    }
}
