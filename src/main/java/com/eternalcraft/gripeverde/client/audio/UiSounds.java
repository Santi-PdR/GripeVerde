package com.eternalcraft.gripeverde.client.audio;

import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.sounds.SoundEvent;

import java.util.HashMap;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundSource;
import java.util.Map;

/**
 * UiSounds v2.0 - Professional acoustic identity
 * Each button family has distinct material:
 *  - MAIN (primary actions): brass latch, metal closure
 *  - SECTION (open sub-screen): wooden drawer, paper modal
 *  - BACK (return): soft parchment close
 *  - HOVER: paper rustle, very subtle
 *  - SCROLL: paper slide
 * Volumes tuned for victorian gabinete: not aggressive, tactile.
 */
public class UiSounds {

    // Tuned volumes (base before user settings)
    // Audible at default game settings while remaining below notification/music volume.
    private static final float VOL_HOVER_MAIN    = 0.11f;
    private static final float VOL_HOVER_SECTION = 0.09f;
    private static final float VOL_CLICK_MAIN    = 0.36f;
    private static final float VOL_CLICK_SECTION = 0.30f;
    private static final float VOL_BACK          = 0.28f;
    private static final float VOL_SCROLL        = 0.14f;
    private static final float VOL_NOTIF         = 0.30f;

    private static final Map<String, Long> lastPlayed = new java.util.concurrent.ConcurrentHashMap<>();
    private static final SoundEvent FALLBACK_CLICK = SoundEvent.createVariableRangeEvent(
        new ResourceLocation("minecraft", "ui.button.click"));
    private static volatile String lastResult = "ready";

    /** Read-only diagnostics: never unmute Minecraft or overwrite a user's preference. */
    public static String diagnostic(boolean english) {
        Minecraft mc = Minecraft.getInstance();
        if (mc == null) return english ? "Client unavailable" : "Cliente no disponible";
        if (scaledVolume(1) <= 0) return english ? "Interface muted: raise Interface volume" : "Interfaz silenciada: sube el volumen Interfaz";
        if (masterGain(mc) <= 0) return english ? "Minecraft Master muted: raise Master volume" : "Volumen maestro de Minecraft silenciado: sube Maestro";
        return (english ? "UI sound: " : "Sonido de interfaz: ") + switch (lastResult) {
            case "fallback" -> english ? "vanilla fallback (custom resource missing)" : "respaldo vanilla (falta recurso personalizado)";
            case "resources" -> english ? "resources unavailable; reload with F3+T" : "recursos no disponibles; recarga con F3+T";
            case "engine" -> english ? "engine unavailable; check output device" : "motor no disponible; revisa el dispositivo de salida";
            case "played" -> english ? "sent to Minecraft; check output device if inaudible" : "enviado a Minecraft; revisa la salida si no se oye";
            default -> english ? "ready; use Test to check" : "listo; usa Probar para comprobar";
        };
    }

    private static float masterGain(Minecraft mc) {
        try {
            float value = mc.options == null ? 1 : mc.options.getSoundSourceVolume(SoundSource.MASTER);
            return Float.isFinite(value) ? Math.max(0, Math.min(1, value)) : 0;
        } catch (RuntimeException unavailable) { return 1; }
    }
    private static final Map<String, Long> COOLDOWNS  = new HashMap<>();

    static {
        COOLDOWNS.put("toggle", 90L);
        COOLDOWNS.put("type", 75L);
        COOLDOWNS.put("hover_main", 180L);
        COOLDOWNS.put("hover_paper", 200L);
        COOLDOWNS.put("press_soft", 90L);
        COOLDOWNS.put("hover_section", 220L);
        COOLDOWNS.put("button_main", 90L);
        COOLDOWNS.put("button_section", 120L);
        COOLDOWNS.put("back", 140L);
        COOLDOWNS.put("scroll", 60L);
        COOLDOWNS.put("notif", 400L);
        // Legacy keys for compat
        COOLDOWNS.put("hover", 180L);
        COOLDOWNS.put("click", 100L);
        COOLDOWNS.put("heavy", 150L);
        COOLDOWNS.put("open", 300L);
        COOLDOWNS.put("close", 300L);
        COOLDOWNS.put("modal", 500L);
        COOLDOWNS.put("tab", 80L);
        COOLDOWNS.put("success", 300L);
        COOLDOWNS.put("test", 350L);
        // v0.26.0: llaves propias para los legacy recableados a sus eventos
        COOLDOWNS.put("clean", 90L);
        COOLDOWNS.put("click_create", 150L);
        COOLDOWNS.put("respawn", 300L);
        COOLDOWNS.put("error", 400L);
        // v0.29.0: la llave "knock" se retiro junto con silenceKnock.
    }

    // ── Primary API ──
    public static void buttonMain() {
        safePlay("button_main", ModSounds.UI_BUTTON_MAIN, VOL_CLICK_MAIN, 0.98f + rand(0.04f));
    }

    public static void buttonSection() {
        safePlay("button_section", ModSounds.UI_BUTTON_SECTION, VOL_CLICK_SECTION, 0.99f + rand(0.03f));
    }

    public static void back() {
        // The shared monotonic "back" cooldown already deduplicates button
        // and screen-close feedback. A wall-clock guard could silence it after NTP.
        safePlay("back", ModSounds.UI_BACK, VOL_BACK, 0.97f + rand(0.05f));
    }

    public static void toggle() {
        // Toggle feels like small brass switch
        safePlay("toggle", ModSounds.UI_BUTTON_SECTION, VOL_CLICK_SECTION*0.92f, 1.08f + rand(0.06f));
    }

    public static void type() {
        // Typing is paper tap
        safePlay("type", ModSounds.UI_SCROLL, 0.065f, 0.92f + rand(0.12f));
    }

    public static void hoverMain() {
        safePlay("hover_main", ModSounds.UI_HOVER, VOL_HOVER_MAIN, 0.95f + rand(0.10f));
        // v0.249.0: debajo del tic, una hoja que roza. Da cuerpo al pasar la mano
        // sin tapar el tic y sin sonar dos veces si el puntero barre la botonera.
        safePlay("hover_paper", ModSounds.UI_SCROLL, 0.030f, 1.12f + rand(0.08f));
    }

    /** v0.249.0: el golpe de sello que sigue al clic, un pelo mas grave. */
    public static void pressSeal() {
        safePlay("press_soft", ModSounds.UI_CLICK_HEAVY, 0.16f, 0.86f + rand(0.05f));
    }

    public static void hoverSection() {
        safePlay("hover_section", ModSounds.UI_HOVER, VOL_HOVER_SECTION, 0.88f + rand(0.08f));
    }

    public static void scroll() {
        safePlay("scroll", ModSounds.UI_SCROLL, VOL_SCROLL, 0.96f + rand(0.08f));
    }

    public static void notification() {
        safePlay("notif", ModSounds.UI_NOTIFICATION, VOL_NOTIF, 0.98f + rand(0.04f));
    }

    /** Plays a short preview through the user's UI sound setting and Minecraft controls. */
    public static void testSound() {
        safePlay("test", ModSounds.UI_SUCCESS, 0.58f, 1.0f);
    }

    // ── Legacy compat ──
    // v0.26.0 (V2 de REVISION_MOD, resto): cada ayudante suena con el evento
    // que se grabo para el. Estaban registrados y con pieza en disco desde el
    // principio; solo faltaba el cable. Los alias puros (click, heavy,
    // success, destroy) se quedan: sus eventos ya suenan por otros caminos
    // (UI_CLICK_HEAVY y UI_CLICK_DESTROY se tocan directo desde las pantallas,
    // UI_SUCCESS es el diapason de la sala de sonido).
    public static void click() { buttonMain(); }
    public static void clickHeavy() { buttonSection(); }
    public static void open() {
        safePlay("open", ModSounds.UI_OPEN, VOL_CLICK_SECTION, 0.97f + rand(0.05f));
    }
    public static void close() {
        safePlay("close", ModSounds.UI_CLOSE, VOL_BACK, 0.96f + rand(0.06f));
    }
    public static void modal() {
        safePlay("modal", ModSounds.UI_MODAL, VOL_CLICK_SECTION, 0.96f + rand(0.04f));
    }
    public static void error() {
        safePlay("error", ModSounds.UI_ERROR, 0.16f, 0.88f + rand(0.06f));
    }
    public static void tab() {
        safePlay("tab", ModSounds.UI_TAB, VOL_CLICK_MAIN, 0.99f + rand(0.04f));
    }
    /** Completion is a soft resolved tone, distinct from the action's button click. */
    public static void success() {
        safePlay("success", ModSounds.UI_SUCCESS, 0.30f, 1.0f);
    }
    public static void clickCreate() {
        safePlay("click_create", ModSounds.UI_CLICK_CREATE, VOL_CLICK_MAIN, 1.00f + rand(0.04f));
    }
    public static void clickDestroy() { back(); }
    public static void respawn() {
        safePlay("respawn", ModSounds.UI_RESPAWN, VOL_BACK, 0.92f + rand(0.06f));
    }
    public static void cleanClick() {
        safePlay("clean", ModSounds.UI_BUTTON_CLEAN, VOL_CLICK_MAIN, 1.00f + rand(0.03f));
    }
    public static void optionOpen() {
        // Las opciones que abren otra mesa son "open" un pelo mas agudo.
        safePlay("open", ModSounds.UI_OPEN, VOL_CLICK_SECTION, 1.02f + rand(0.04f));
    }

    // v0.29.0: silenceKnock retirado (pedido expreso del owner: nada de
    // sonido al tocar en cualquier lado). UI_ERROR sigue cableado en error().

    public static void playRaw(SoundEvent sound, float volume, float pitch) {
        if (sound != null) tryPlay(sound, volume, pitch);
    }

    public static void playCustom(SoundEvent s, float v, float p) { playRaw(s, v, p); }

    // ── Hover dispatcher used by buttons ──
    // DiaryButton = main, GreenFlu = main, other subtle = section
    public static void playHover() {
        // v0.262.0: al barrer el puntero por una rejilla de botones el aviso
        // sonaba como una ametralladora. Se limita a uno cada 55 ms.
        if (scaledVolume(VOL_HOVER_MAIN) <= 0) return;
        long now = System.nanoTime() / 1_000_000L;
        if (isCoolingDown("hover_dispatch", now, 55L)) return;
        Long before = lastPlayed.get("hover_main");
        hoverMain();
        if (!java.util.Objects.equals(before, lastPlayed.get("hover_main"))) lastPlayed.put("hover_dispatch", now);
    }

    public static void playClick() {
        buttonMain();
    }

    // ── Internal helpers ──
    private static boolean isCoolingDown(String key, long now, long cooldown) {
        Long last = lastPlayed.get(key);
        // nanoTime has an arbitrary origin, which may be negative. Absence of
        // a timestamp is not timestamp zero: the first request must be allowed.
        return last != null && now - last < cooldown;
    }

    private static void play(String key, SoundEvent sound, float volume, float pitch) {
        long now = System.nanoTime() / 1_000_000L;
        long cd = COOLDOWNS.getOrDefault(key, 100L);
        if (isCoolingDown(key, now, cd)) return;
        if (tryPlay(sound, volume, pitch)) lastPlayed.put(key, now);
    }

    /** The engine may accept play() while resources are missing: resolve before consuming cooldown. */
    private static boolean tryPlay(SoundEvent sound, float volume, float pitch) {
        float gain = scaledVolume(volume);
        if (gain <= 0 || !Float.isFinite(pitch) || pitch <= 0) return false;
        Minecraft mc = Minecraft.getInstance();
        if (mc == null || masterGain(mc) <= 0) return false;
        if (mc.getSoundManager() == null) { lastResult = "engine"; return false; }
        try {
            boolean fallback = sound == null || mc.getSoundManager().getSoundEvent(sound.getLocation()) == null;
            SoundEvent selected = fallback ? FALLBACK_CLICK : sound;
            if (mc.getSoundManager().getSoundEvent(selected.getLocation()) == null) {
                lastResult = "resources";
                return false;
            }
            mc.getSoundManager().play(SimpleSoundInstance.forUI(selected, pitch, gain));
            lastResult = fallback ? "fallback" : "played";
            return true;
        } catch (RuntimeException unavailable) {
            lastResult = "engine";
            return false;
        }
    }

    private static void safePlay(String key, net.minecraftforge.registries.RegistryObject<SoundEvent> ro,
                                 float volume, float pitch) {
        SoundEvent sound = null;
        try { if (ro != null) sound = ro.get(); } catch (RuntimeException unavailable) { /* Fallback remains audible. */ }
        play(key, sound, volume, pitch);
    }

    private static float scaledVolume(float volume) {
        if (!Float.isFinite(volume)) return 0;
        float setting = 1f;
        try { setting = com.eternalcraft.gripeverde.config.ClientConfig.UI_VOLUME.get().floatValue(); }
        catch (Throwable ignored) { /* Preserve feedback while config is loading. */ }
        if (!Float.isFinite(setting)) return 0;
        return Math.max(0, Math.min(1, volume)) * Math.max(0, Math.min(1, setting));
    }

    private static float rand(float range) {
        return (float)(java.util.concurrent.ThreadLocalRandom.current().nextDouble() * range);
    }
}
