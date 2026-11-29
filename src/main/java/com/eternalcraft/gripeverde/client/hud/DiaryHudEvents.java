package com.eternalcraft.gripeverde.client.hud;

import com.eternalcraft.gripeverde.GripeVerdeMod;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RegisterGuiOverlaysEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Independent client layers for discovery notices and optional minimap decoration. */
@Mod.EventBusSubscriber(modid = GripeVerdeMod.MOD_ID, value = Dist.CLIENT,
    bus = Mod.EventBusSubscriber.Bus.MOD)
public final class DiaryHudEvents {

    private DiaryHudEvents() {
    }

    @SubscribeEvent
    public static void onRegisterOverlays(RegisterGuiOverlaysEvent event) {
        try {
            // v0.298.0: la ficha nueva tambien avisa dentro de la partida.
            event.registerAboveAll("gripeverde_ficha",
                (gui, graphics, partialTick, screenWidth, screenHeight) ->
                    com.eternalcraft.gripeverde.client.lore.Discoveries
                        .drawGameToast(graphics, screenWidth, screenHeight));
        } catch (RuntimeException ignored) {
            // An optional layer must not prevent unrelated layers registering.
        }
        try {
            // v0.367.0: el minimapa de JourneyMap, con canto de hoja y letra de
            // la casa. Si el mod no esta, la capa no dibuja nada.
            event.registerAboveAll("gripeverde_journeymap",
                (gui, graphics, partialTick, screenWidth, screenHeight) ->
                    com.eternalcraft.gripeverde.client.compat.JourneyMapPaper.render(graphics));
        } catch (RuntimeException ignored) {
        }
    }
}
