package com.eternalcraft.gripeverde.client.compat;

import com.eternalcraft.gripeverde.GripeVerdeMod;
import com.eternalcraft.gripeverde.client.screens.DiarySoundOptionsScreen;
import net.minecraft.client.gui.components.Button;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ScreenEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.fml.common.Mod;

import java.lang.reflect.Field;
import java.lang.reflect.Modifier;

/** Optional bridge: preserve the original button, callback and owner-drawn appearance. */
@Mod.EventBusSubscriber(modid = GripeVerdeMod.MOD_ID, value = Dist.CLIENT)
public final class DarkestHoursSoundCompat {
    private static final String OWNER = "com.eternalcraft.darkesthours.item.kinetics.guandao.EternalVolumeHooks";
    private static Field buttonField;
    private static boolean resolved;

    private DarkestHoursSoundCompat() {}

    public static Button findOriginalButton() {
        if (!ModList.get().isLoaded("darkesthours")) return null;
        try {
            if (!resolved) {
                resolved = true;
                // Do not initialize an optional class or pin an artifact/version.
                Class<?> hooks = Class.forName(OWNER, false, DarkestHoursSoundCompat.class.getClassLoader());
                Field candidate = hooks.getDeclaredField("button");
                if (Modifier.isStatic(candidate.getModifiers()) && Button.class.isAssignableFrom(candidate.getType())) {
                    candidate.setAccessible(true);
                    buttonField = candidate;
                }
            }
            return buttonField == null ? null : (Button) buttonField.get(null);
        } catch (ReflectiveOperationException | LinkageError | RuntimeException ignored) {
            // An incompatible future owner must not make the options screen crash.
            return null;
        }
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void afterInit(ScreenEvent.Init.Post event) {
        if (event.getScreen() instanceof DiarySoundOptionsScreen screen) screen.layoutOptionalVolumeButton();
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void beforeRender(ScreenEvent.Render.Pre event) {
        // Also catches late initialization. The owner still draws in Render.Post
        // and handles MouseButtonPressed.Pre using this exact button's bounds.
        if (event.getScreen() instanceof DiarySoundOptionsScreen screen) screen.layoutOptionalVolumeButton();
    }
}
