#!/usr/bin/env python3
"""Run real audio instances/easing with tiny Minecraft base-class doubles. No native audio."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
P = 'com/eternalcraft/gripeverde/client/'
STUBS = {
    'net/minecraft/resources/ResourceLocation.java': 'package net.minecraft.resources;public class ResourceLocation{}',
    'net/minecraft/sounds/SoundSource.java': 'package net.minecraft.sounds;public enum SoundSource{MASTER}',
    'net/minecraft/sounds/SoundEvent.java': 'package net.minecraft.sounds;public class SoundEvent{public net.minecraft.resources.ResourceLocation getLocation(){return new net.minecraft.resources.ResourceLocation();}}',
    'net/minecraft/util/RandomSource.java': 'package net.minecraft.util;public class RandomSource{public static RandomSource create(){return new RandomSource();}}',
    'net/minecraft/client/resources/sounds/TickableSoundInstance.java': 'package net.minecraft.client.resources.sounds;public interface TickableSoundInstance{boolean isStopped();void tick();}',
    'net/minecraft/client/resources/sounds/AbstractSoundInstance.java': '''package net.minecraft.client.resources.sounds;
public class AbstractSoundInstance{protected float volume,pitch;protected boolean looping,relative;protected int delay;protected double x,y,z;public enum Attenuation{NONE}protected Attenuation attenuation;
public AbstractSoundInstance(net.minecraft.resources.ResourceLocation r,net.minecraft.sounds.SoundSource s,net.minecraft.util.RandomSource random){}public float getVolume(){return volume;}}''',
}
HARNESS = '''import com.eternalcraft.gripeverde.client.audio.*;import com.eternalcraft.gripeverde.client.util.EasedValue;
public class PrimitiveHarness{
 static void check(boolean ok,String why){if(!ok)throw new AssertionError(why);}
 public static void main(String[] args){
  for(float value:new float[]{Float.NaN,Float.POSITIVE_INFINITY,Float.NEGATIVE_INFINITY,-5,0,0.5f,2}){
   float expected=Float.isFinite(value)?Math.max(0,Math.min(1,value)):0;
   var music=new FadingMusicInstance(new net.minecraft.sounds.SoundEvent(),value,1000);
   var loop=new LoopingAmbienceInstance(new net.minecraft.resources.ResourceLocation(),value);
   check(music.getVolume()==expected&&loop.getVolume()==expected,"unsafe constructor gain");
   music.setDynamicVolume(0.7f);loop.setDynamicVolume(0.7f);music.setDynamicVolume(value);loop.setDynamicVolume(value);
   check(music.getVolume()==expected&&loop.getVolume()==expected,"unsafe dynamic gain");
  }
  for(int fps:new int[]{30,60,120,240}){
   var hover=new EasedValue(4.5f);long origin=-1_000_000_000L;
   hover.animate(true,false,origin);
   for(int frame=1;frame<=fps/10;frame++)hover.animate(true,false,origin+Math.round(frame*1_000_000_000.0/fps));
   check(Math.abs(hover.get()-0.45f)<0.00001f,"hover duration depends on frame rate: "+fps);
   float old=hover.get();hover.animate(true,false,origin+100_000_000L);
   check(hover.get()==old,"duplicate render advanced hover");
   hover.animate(false,true,origin+110_000_000L);check(hover.get()==0,"reduced motion did not settle immediately");
   hover.animate(true,false,origin+10_000_000_000L);check(hover.get()==0,"reduced motion reset retained old clock");
   hover.animate(true,false,origin+20_000_000_000L);check(hover.get()<=0.451f,"resumed hover jumped to endpoint");
  }
  for(float speed:new float[]{Float.NaN,Float.POSITIVE_INFINITY,-2,0,1}){
   var value=new EasedValue(speed);value.setTarget(true);value.tick(0.5f);
   check(Float.isFinite(value.get())&&value.get()>0&&value.get()<=1,"invalid speed broke animation");
   float old=value.get();for(float dt:new float[]{Float.NaN,Float.POSITIVE_INFINITY,-2,0})value.tick(dt);
   check(value.get()==old,"invalid delta changed animation");value.tick(Float.MAX_VALUE);
   check(value.get()==1&&value.getEased()==1,"large finite delta did not settle");
   check(value.lerpColor(0x00000000,0xffffffff)==0xffffffff,"color interpolation corrupted");
  }
 }
}'''


class AudioPrimitives(unittest.TestCase):
    def test_real_instances_and_easing(self):
        if not shutil.which('javac') or not shutil.which('java'):
            if '--require-java' in sys.argv:
                self.fail('JDK 17 required')
            self.skipTest('JDK unavailable; CI executes these cases')
        with tempfile.TemporaryDirectory() as temp:
            files = {**STUBS, 'PrimitiveHarness.java': HARNESS}
            for name in ('audio/FadingMusicInstance.java', 'audio/LoopingAmbienceInstance.java', 'util/EasedValue.java'):
                files[P + name] = (ROOT / 'src/main/java' / P / name).read_text()
            paths = []
            for name, content in files.items():
                path = Path(temp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
                paths.append(str(path))
            subprocess.run(['javac', '--release', '17', '-d', temp, *paths], check=True, timeout=60)
            subprocess.run(['java', '-cp', temp, 'PrimitiveHarness'], check=True, timeout=20)


if __name__ == '__main__':
    unittest.main(argv=[arg for arg in sys.argv if arg != '--require-java'])
