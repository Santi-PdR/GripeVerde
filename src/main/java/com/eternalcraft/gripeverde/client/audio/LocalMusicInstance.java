package com.eternalcraft.gripeverde.client.audio;

import com.mojang.blaze3d.audio.OggAudioStream;
import net.minecraft.Util;
import net.minecraft.client.resources.sounds.Sound;
import net.minecraft.client.sounds.AudioStream;
import net.minecraft.client.sounds.SoundBufferLibrary;
import net.minecraft.client.sounds.SoundManager;
import net.minecraft.client.sounds.WeighedSoundEvents;
import net.minecraft.util.valueproviders.ConstantFloat;

import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;

/** Forge's stream hook keeps local audio on Minecraft's mixer, not a second OS player. */
public final class LocalMusicInstance extends FadingMusicInstance {
    private final Path file;
    private volatile boolean decodeFailed;

    public boolean decodeFailed() { return decodeFailed; }

    public LocalMusicInstance(Path file, float volume) {
        // Resolve a registered streaming sound; only its input stream is replaced.
        super(ModSounds.MENU_MUSIC_1.get(), volume, 1_202_000L);
        this.file = file;
    }

    @Override
    public WeighedSoundEvents resolve(SoundManager manager) {
        WeighedSoundEvents event = super.resolve(manager);
        if (event != null) {
            // A resource pack can turn the registered placeholder into a static
            // sound. Force streaming or the engine would bypass getStream().
            sound = new Sound(sound.getLocation().toString(), ConstantFloat.of(1), ConstantFloat.of(1),
                1, Sound.Type.FILE, true, false, 16);
        }
        return event;
    }

    @Override
    public CompletableFuture<AudioStream> getStream(SoundBufferLibrary buffers, Sound sound, boolean looping) {
        return CompletableFuture.supplyAsync(() -> {
            try {
                if (!Files.isRegularFile(file, LinkOption.NOFOLLOW_LINKS) || Files.size(file) > LocalMusicLibrary.MAX_TRACK_BYTES) {
                    throw new java.io.IOException("Missing or oversized local music");
                }
                InputStream input = Files.newInputStream(file, LinkOption.NOFOLLOW_LINKS);
                try { return new OggAudioStream(input); }
                catch (Throwable failure) { input.close(); throw failure; }
            } catch (Exception failure) {
                decodeFailed = true;
                throw new CompletionException(failure);
            }
        }, Util.backgroundExecutor());
    }
}
