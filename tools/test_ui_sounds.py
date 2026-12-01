#!/usr/bin/env python3
"""Compile complete UiSounds against registry/config/sound-manager doubles.

No playback or GUI: verify cooldown arithmetic, callback survival and retries.
Deadlines are injected through reflection; no clock changes or timed sleeps.
"""
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_language_screen import method

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'com/eternalcraft/gripeverde/'
SOURCE = (ROOT / 'src/main/java/com/eternalcraft/gripeverde/client/audio/UiSounds.java').read_text()
STUBS = {
    'net/minecraft/resources/ResourceLocation.java': 'package net.minecraft.resources;public record ResourceLocation(String namespace,String path){}',
    'net/minecraft/sounds/SoundSource.java': 'package net.minecraft.sounds;public enum SoundSource{MASTER}',
    'net/minecraft/sounds/SoundEvent.java': 'package net.minecraft.sounds;public class SoundEvent{net.minecraft.resources.ResourceLocation id=new net.minecraft.resources.ResourceLocation("test","custom");public net.minecraft.resources.ResourceLocation getLocation(){return id;}public static SoundEvent createVariableRangeEvent(net.minecraft.resources.ResourceLocation id){SoundEvent event=new SoundEvent();event.id=id;return event;}}',

    'net/minecraftforge/registries/RegistryObject.java': '''package net.minecraftforge.registries;
public class RegistryObject<T> {
    public T value;
    public boolean fail;
    public RegistryObject(T value) { this.value=value; }
    public T get() { if (fail) throw new IllegalStateException("registry unavailable"); return value; }
}''',
    'net/minecraft/client/resources/sounds/SimpleSoundInstance.java': '''package net.minecraft.client.resources.sounds;
public class SimpleSoundInstance {
    public final net.minecraft.sounds.SoundEvent event;
    public final float volume,pitch;
    private SimpleSoundInstance(net.minecraft.sounds.SoundEvent event,float volume,float pitch) {
        this.event=event; this.volume=volume; this.pitch=pitch;
    }
    public static SimpleSoundInstance forUI(net.minecraft.sounds.SoundEvent event,float pitch,float volume) {
        return new SimpleSoundInstance(event,volume,pitch);
    }
}''',
    PREFIX+'config/ClientConfig.java': '''package com.eternalcraft.gripeverde.config;
public class ClientConfig {
    public static Value UI_VOLUME=new Value();
    public static class Value {
        public Double value=0.5;
        public boolean fail;
        public Double get() { if (fail) throw new IllegalStateException("config not ready"); return value; }
    }
}''',
    'net/minecraft/client/Minecraft.java': '''package net.minecraft.client;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
public class Minecraft {
    public static Minecraft instance=new Minecraft();
    public SoundManager sounds=new SoundManager();
    public Options options=new Options();
    public static class Options{public float master=1;public float getSoundSourceVolume(net.minecraft.sounds.SoundSource source){return master;}}
    public static Minecraft getInstance() { return instance; }
    public SoundManager getSoundManager() { return sounds; }
    public static class SoundManager {
        public java.util.List<SimpleSoundInstance> played=new java.util.ArrayList<>();
        public boolean failNext,missingCustom,missingAll;
        public Object getSoundEvent(net.minecraft.resources.ResourceLocation id){return missingAll||(missingCustom&&!id.namespace().equals("minecraft"))?null:new Object();}
        public void play(SimpleSoundInstance sound) {
            if (failNext) { failNext=false; throw new IllegalStateException("engine reloading"); }
            played.add(sound);
        }
    }
}''',
}
STUBS[PREFIX+'client/audio/ModSounds.java'] = '''package com.eternalcraft.gripeverde.client.audio;
import net.minecraft.sounds.SoundEvent;
import net.minecraftforge.registries.RegistryObject;
public class ModSounds {\n''' + '\n'.join(
    f'public static final RegistryObject<SoundEvent> {name}=new RegistryObject<>(new SoundEvent());'
    for name in sorted(set(re.findall(r'ModSounds\.(UI_\w+)', SOURCE)))
) + '\n}'

HARNESS = r'''import java.lang.reflect.*;
import java.util.*;
import com.eternalcraft.gripeverde.client.audio.*;
import com.eternalcraft.gripeverde.config.ClientConfig;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.sounds.SoundEvent;
public class UiSoundsHarness {
    @SuppressWarnings("unchecked")
    static Map<String,Long> timestamps() throws Exception {
        Field f=UiSounds.class.getDeclaredField("lastPlayed"); f.setAccessible(true);
        return (Map<String,Long>)f.get(null);
    }
    static boolean cooldown(String key,long now,long delay) throws Exception {
        Method m=UiSounds.class.getDeclaredMethod("isCoolingDown",String.class,long.class,long.class);
        m.setAccessible(true); return (Boolean)m.invoke(null,key,now,delay);
    }
    static void check(boolean ok,String why) { if (!ok) throw new AssertionError(why); }
    static void near(float a,float b) { check(Math.abs(a-b)<0.000001f,a+" != "+b); }
    static int actions;
    public static void main(String[] args) throws Exception {
        Minecraft mc=Minecraft.instance;
        Map<String,Long> map=timestamps();
        switch (args[0]) {
            case "success_identity" -> {
                UiSounds.buttonSection();UiSounds.success();
                check(mc.sounds.played.size()==2,"completion shares button cooldown");
                var sound=mc.sounds.played.get(1);
                check(sound.event==ModSounds.UI_SUCCESS.get(),"completion still sounds like button");
                near(sound.volume,0.15f);near(sound.pitch,1f);
                UiSounds.success();check(mc.sounds.played.size()==2,"completion burst not deduplicated");
            }
            case "first_negative_origin" -> {
                check(!cooldown("new",-1_000_000L,140L),"first sound suppressed at negative nanoTime origin");
                check(!cooldown("new",0L,140L),"first sound suppressed at zero origin");
            }
            case "cooldown_boundary" -> {
                map.put("test",-200L);
                check(cooldown("test",-61L,140L),"cooldown ended early");
                check(!cooldown("test",-60L,140L),"exact deadline not released");
                check(!cooldown("test",-59L,140L),"expired timestamp retained");
            }
            case "click_deduplicated" -> {
                UiSounds.buttonMain(); UiSounds.playClick(); UiSounds.click();
                check(mc.sounds.played.size()==1,"same click family stacked");
            }
            case "family_independence" -> {
                UiSounds.buttonMain(); UiSounds.buttonSection();
                check(mc.sounds.played.size()==2,"independent sound families suppressed");
            }
            case "expired_click" -> {
                UiSounds.playClick(); map.put("button_main",System.nanoTime()/1_000_000L-10_000L);
                UiSounds.playClick(); check(mc.sounds.played.size()==2,"expired click did not play");
            }
            case "back_deduplicated" -> {
                UiSounds.back(); UiSounds.back(); UiSounds.clickDestroy();
                check(mc.sounds.played.size()==1,"button and close back feedback stacked");
            }
            case "expired_back" -> {
                UiSounds.back(); map.put("back",System.nanoTime()/1_000_000L-10_000L);
                UiSounds.back(); check(mc.sounds.played.size()==2,"back retained a second wall-clock gate");
            }
            case "hover_deduplicated" -> {
                UiSounds.playHover(); UiSounds.playHover();
                check(mc.sounds.played.size()==2,"hover lost its paper layer or duplicated feedback");
            }
            case "hover_dispatch_gate" -> {
                map.put("hover_dispatch",System.nanoTime()/1_000_000L+100_000L);
                UiSounds.playHover(); check(mc.sounds.played.isEmpty(),"hover dispatch bypassed global gate");
            }
            case "hover_dispatch_expires" -> {
                map.put("hover_dispatch",System.nanoTime()/1_000_000L-10_000L);
                UiSounds.playHover(); check(mc.sounds.played.size()==2,"expired hover gate suppressed feedback");
            }
            case "no_client_retry" -> {
                Minecraft.instance=null; UiSounds.playClick();
                check(!map.containsKey("button_main"),"missing client consumed cooldown");
                Minecraft.instance=mc; UiSounds.playClick();
                check(mc.sounds.played.size()==1,"missing client blocked immediate retry");
            }
            case "no_manager_retry" -> {
                Minecraft.SoundManager engine=mc.sounds; mc.sounds=null; UiSounds.playClick();
                check(!map.containsKey("button_main"),"missing engine consumed cooldown");
                mc.sounds=engine; UiSounds.playClick();
                check(mc.sounds.played.size()==1,"missing engine blocked immediate retry");
            }
            case "engine_failure_action_retry" -> {
                mc.sounds.failNext=true;
                Runnable action=()->{ UiSounds.playClick(); actions++; };
                action.run(); check(actions==1,"sound failure aborted action");
                check(!map.containsKey("button_main"),"failed playback consumed cooldown");
                action.run(); check(actions==2 && mc.sounds.played.size()==1,"sound failure prevented retry/action");
            }
            case "registry_failure_retry" -> {
                ModSounds.UI_BUTTON_MAIN.fail=true; UiSounds.playClick();
                check(mc.sounds.played.size()==1&&mc.sounds.played.get(0).event.getLocation().namespace().equals("minecraft"),"registry failure lacked vanilla fallback");
                ModSounds.UI_BUTTON_MAIN.fail=false;map.clear();UiSounds.playClick();
                check(mc.sounds.played.size()==2&&mc.sounds.played.get(1).event==ModSounds.UI_BUTTON_MAIN.value,"custom event did not recover");
            }
            case "empty_registry" -> {
                ModSounds.UI_BUTTON_MAIN.value=null; UiSounds.playClick();
                check(mc.sounds.played.size()==1&&mc.sounds.played.get(0).event.getLocation().namespace().equals("minecraft"),"empty event had no fallback");
            }
            case "volume_scaled" -> {
                UiSounds.playClick(); near(mc.sounds.played.get(0).volume,0.18f);
            }
            case "config_fallback" -> {
                ClientConfig.UI_VOLUME.fail=true; UiSounds.playClick();
                near(mc.sounds.played.get(0).volume,0.36f);
            }
            case "raw_volume_no_cooldown" -> {
                SoundEvent event=new SoundEvent();
                UiSounds.playRaw(event,0.8f,1.2f); UiSounds.playCustom(event,0.4f,0.9f);
                check(mc.sounds.played.size()==2 && map.isEmpty(),"raw/custom API gained unintended cooldown");
                SimpleSoundInstance first=mc.sounds.played.get(0);
                check(first.event==event,"raw event changed"); near(first.volume,0.4f); near(first.pitch,1.2f);
            }
            case "raw_null_event" -> {
                UiSounds.playRaw(null,1,1); check(mc.sounds.played.isEmpty(),"null raw event played");
            }
            case "raw_no_client" -> {
                Minecraft.instance=null; UiSounds.playRaw(new SoundEvent(),1,1);
                check(mc.sounds.played.isEmpty(),"raw sound played without client");
            }
            case "master_muted_retry" -> {
                mc.options.master=0;UiSounds.playClick();UiSounds.playHover();
                check(map.isEmpty()&&mc.sounds.played.isEmpty(),"master mute consumed cooldown/played");
                check(UiSounds.diagnostic(true).contains("Master muted"),"master mute not diagnosed");
                mc.options.master=1;UiSounds.playClick();check(mc.sounds.played.size()==1,"unmute blocked click");
            }
            case "master_nonfinite" -> {
                for(float gain:new float[]{-1,Float.NaN,Float.POSITIVE_INFINITY}){mc.options.master=gain;UiSounds.playClick();}
                check(map.isEmpty()&&mc.sounds.played.isEmpty(),"invalid master reached engine");
            }
            case "missing_custom_fallback" -> {
                mc.sounds.missingCustom=true;UiSounds.playClick();
                check(mc.sounds.played.size()==1&&mc.sounds.played.get(0).event.getLocation().namespace().equals("minecraft"),"missing resource was silent");
                near(mc.sounds.played.get(0).volume,0.18f);
                check(UiSounds.diagnostic(true).contains("vanilla fallback"),"fallback not diagnosed");
            }
            case "missing_all_retry" -> {
                mc.sounds.missingAll=true;UiSounds.playClick();check(map.isEmpty(),"missing resources consumed cooldown");
                check(UiSounds.diagnostic(false).contains("F3+T"),"resource failure lacks repair hint");
                mc.sounds.missingAll=false;UiSounds.playClick();check(mc.sounds.played.size()==1,"reload did not recover immediately");
            }
            case "hover_failed_retry" -> {
                Minecraft.SoundManager engine=mc.sounds;mc.sounds=null;UiSounds.playHover();
                check(!map.containsKey("hover_dispatch"),"failed hover consumed global cooldown");
                mc.sounds=engine;UiSounds.playHover();check(mc.sounds.played.size()==2,"hover failed immediate retry");
            }
            case "family_isolation" -> {
                UiSounds.buttonSection();UiSounds.toggle();UiSounds.type();UiSounds.scroll();
                check(mc.sounds.played.size()==4,"typing/scroll or toggle/section suppressed each other");
            }
            case "diagnostic_muted_spanish" -> {
                ClientConfig.UI_VOLUME.value=0.0;check(UiSounds.diagnostic(false).contains("Interfaz silenciada"),"UI mute not diagnosed");
                check(ClientConfig.UI_VOLUME.value==0.0&&map.isEmpty(),"diagnosis changed mute state");
            }
            case "diagnostic_engine" -> {
                mc.sounds.failNext=true;UiSounds.playClick();check(UiSounds.diagnostic(true).contains("engine unavailable"),"engine failure hidden");
                UiSounds.playClick();check(UiSounds.diagnostic(true).contains("sent to Minecraft"),"diagnostic did not recover after playback");
            }
            case "null_options" -> {mc.options=null;UiSounds.playClick();check(mc.sounds.played.size()==1,"options unavailable silenced loading UI");}
            case "null_client_diagnostic" -> {Minecraft.instance=null;check(UiSounds.diagnostic(false).contains("Cliente"),"null client diagnostic crashed");}
            case "preview_volume" -> {UiSounds.testSound();near(mc.sounds.played.get(0).volume,0.29f);}
            case "muted_retry" -> {
                ClientConfig.UI_VOLUME.value=0.0;UiSounds.playClick();UiSounds.playHover();
                check(mc.sounds.played.isEmpty()&&map.isEmpty(),"muted effects allocated sounds or consumed cooldowns");
                ClientConfig.UI_VOLUME.value=0.5;UiSounds.playClick();
                check(mc.sounds.played.size()==1,"unmute consumed first click");
            }
            case "invalid_gain" -> {
                for(double v:new double[]{-1,Double.NaN,Double.POSITIVE_INFINITY}) {
                    ClientConfig.UI_VOLUME.value=v;UiSounds.playClick();UiSounds.playRaw(new SoundEvent(),1,1);
                }
                check(mc.sounds.played.isEmpty()&&map.isEmpty(),"invalid config reached sound engine");
                ClientConfig.UI_VOLUME.value=10.0;UiSounds.playRaw(new SoundEvent(),2,1);
                check(mc.sounds.played.size()==1&&mc.sounds.played.get(0).volume==1,"gain not clamped");
            }
            case "invalid_raw" -> {
                for(float v:new float[]{0,-1,Float.NaN,Float.POSITIVE_INFINITY}) UiSounds.playRaw(new SoundEvent(),v,1);
                for(float p:new float[]{0,-1,Float.NaN,Float.POSITIVE_INFINITY}) UiSounds.playRaw(new SoundEvent(),1,p);
                check(mc.sounds.played.isEmpty(),"invalid raw arguments reached engine");
            }
            case "raw_no_manager" -> {
                mc.sounds=null; UiSounds.playRaw(new SoundEvent(),1,1);
            }
            case "raw_failure_action_retry" -> {
                mc.sounds.failNext=true;
                Runnable action=()->{ UiSounds.playCustom(new SoundEvent(),1,1); actions++; };
                action.run(); action.run();
                check(actions==2 && mc.sounds.played.size()==1,"raw sound failure aborted actions/retry");
            }
            default -> throw new AssertionError(args[0]);
        }
    }
}
'''
CASES = ('success_identity', 'first_negative_origin', 'cooldown_boundary', 'click_deduplicated', 'family_independence',
         'expired_click', 'back_deduplicated', 'expired_back', 'hover_deduplicated', 'hover_dispatch_gate',
         'hover_dispatch_expires', 'no_client_retry', 'no_manager_retry', 'engine_failure_action_retry',
         'registry_failure_retry', 'empty_registry', 'volume_scaled', 'config_fallback',
         'raw_volume_no_cooldown', 'raw_null_event', 'raw_no_client', 'raw_no_manager', 'raw_failure_action_retry', 'muted_retry', 'invalid_gain', 'invalid_raw', 'master_muted_retry', 'master_nonfinite', 'missing_custom_fallback', 'missing_all_retry',
         'hover_failed_retry', 'family_isolation', 'diagnostic_muted_spanish', 'diagnostic_engine',
         'null_options', 'null_client_diagnostic', 'preview_volume')


class Wiring(unittest.TestCase):
    def test_all_cooldowns_are_monotonic(self):
        self.assertNotIn('System.currentTimeMillis()', SOURCE)
        self.assertIn('System.nanoTime()', method(SOURCE, 'public static void playHover('))

    def test_failure_does_not_consume_family_cooldown(self):
        body = method(SOURCE, 'private static void play(')
        self.assertLess(body.index('tryPlay('), body.index('lastPlayed.put('))
        self.assertIn('catch (RuntimeException unavailable)', method(SOURCE, 'private static boolean tryPlay('))
        self.assertNotIn('getOrDefault(key, 0L)', SOURCE)

    def test_ci_requires_execution(self):
        for path in ('.github/workflows/build.yml', 'tools/ci/build.yml'):
            self.assertIn('python3 tools/test_ui_sounds.py --require-java', (ROOT / path).read_text())


class Executable(unittest.TestCase):
    def test_complete_ui_sound_class(self):
        if not shutil.which('javac') or not shutil.which('java'):
            if '--require-java' in sys.argv:
                self.fail('JDK 17 required')
            self.skipTest('JDK unavailable; CI requires executable checks')
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            sources = dict(STUBS)
            sources[PREFIX+'client/audio/UiSounds.java'] = SOURCE
            sources['UiSoundsHarness.java'] = HARNESS
            paths = []
            for name, text in sources.items():
                path = work / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                paths.append(str(path))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', tmp, *paths], check=True, timeout=60)
            for case in CASES:
                with self.subTest(case=case):
                    subprocess.run(['java', '-cp', tmp, 'UiSoundsHarness', case], check=True, timeout=15)
            print(f'UI sounds: {len(CASES)} executable scenarios passed')


if __name__ == '__main__':
    unittest.main(argv=[arg for arg in sys.argv if arg != '--require-java'])
