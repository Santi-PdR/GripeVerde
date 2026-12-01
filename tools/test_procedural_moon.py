#!/usr/bin/env python3
"""Real lunar generator and complete atmosphere renderer, with GUI/audio doubles."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
P = 'com/eternalcraft/gripeverde/'
RENDER = ROOT / 'src/main/java' / P / 'client/render'
STUBS = {
 'net/minecraft/client/gui/GuiGraphics.java': '''package net.minecraft.client.gui;public class GuiGraphics{public record Fill(int x,int y,int r,int b,int color){}public java.util.List<Fill> fills=new java.util.ArrayList<>();public void fill(int x,int y,int r,int b,int c){if(r>x&&b>y)fills.add(new Fill(x,y,r,b,c));}public void fillGradient(int x,int y,int r,int b,int a,int c){fill(x,y,r,b,a);}}''',
 'net/minecraftforge/api/distmarker/Dist.java': 'package net.minecraftforge.api.distmarker;public enum Dist{CLIENT}',
 'net/minecraftforge/api/distmarker/OnlyIn.java': 'package net.minecraftforge.api.distmarker;public @interface OnlyIn{Dist value();}',
 'net/minecraft/client/Minecraft.java': '''package net.minecraft.client;public class Minecraft{public static Minecraft getInstance(){return new Minecraft();}public SoundManager getSoundManager(){return new SoundManager();}public static class SoundManager{public void play(Object s){}}}''',
 'net/minecraft/client/resources/sounds/SimpleSoundInstance.java': '''package net.minecraft.client.resources.sounds;public class SimpleSoundInstance{public static Object forUI(Object s,float p,float v){return s;}}''',
 P+'client/audio/ModSounds.java': '''package com.eternalcraft.gripeverde.client.audio;public class ModSounds{public static final Sound UI_SCROLL=new Sound();public static class Sound{public Object get(){return this;}}}''',
 P+'client/lore/Discoveries.java': '''package com.eternalcraft.gripeverde.client.lore;public class Discoveries{public static boolean isEnglish(){return true;}}''',
 P+'client/render/PocketWatchRenderer.java': '''package com.eternalcraft.gripeverde.client.render;public class PocketWatchRenderer{public static boolean isNearNoon(){return false;}}''',
 P+'config/ClientConfig.java': '''package com.eternalcraft.gripeverde.config;public class ClientConfig{public static boolean reduced;public static final Bool REDUCED_MOTION=new Bool();public static class Bool{public boolean get(){return reduced;}}}''',
}
HARNESS = r'''package com.eternalcraft.gripeverde.client.render;
import net.minecraft.client.gui.GuiGraphics;
public class MoonHarness{
 static int checks;
 static void check(boolean b,String message){checks++;if(!b)throw new AssertionError(message);}
 static boolean oracle(int r,int phase,int x,int y){
  if(x*x+y*y>r*r||phase==0)return false;
  if(phase==4)return true;if(phase==2)return x>=0;if(phase==6)return x<=0;
  int shadow=phase==1?-r/2:phase==7?r/2:phase==3?-r-1:r+1;
  return (x-shadow)*(x-shadow)+y*y>r*r;
 }
 static boolean[][] mask(int r,int[] face){
  boolean[][] out=new boolean[2*r+1][2*r+1];
  for(int i=0;i<face.length;i+=3){int y=face[i],left=face[i+1],right=face[i+2];
   check(y>=-r&&y<=r&&left>=-r&&right<=r+1&&right>left,"bad face span");
   for(int x=left;x<right;x++){check(!out[y+r][x+r],"face spans overlap");out[y+r][x+r]=true;}
  }return out;
 }
 static void geometry(){
  var cache=new ProceduralMoon();int cases=0,maxSurface=0;
  for(int r=1;r<=ProceduralMoon.MAX_RADIUS;r++){
   var phases=new ProceduralMoon.Geometry[8];
   for(int p=0;p<8;p++){
    var g=phases[p]=cache.get(r,p);var lit=mask(r,g.face());
    check(g==cache.get(r,p),"identical key did not reuse geometry");
    for(int y=-r;y<=r;y++)for(int x=-r;x<=r;x++)check(lit[y+r][x+r]==oracle(r,p,x,y),"phase differs from disc/shadow pixel oracle");
    check(g.surface().length%4==0,"bad surface tuple");
    check(g.surface().length/4<=128,"surface detail exceeds fixed draw budget");
    for(int i=0;i<g.surface().length;i+=4){int[] a=g.surface();
     check(a[i]>=-r&&a[i]<=r&&a[i+1]>=-r&&a[i+2]<=r+1&&a[i+2]>a[i+1],"bad crater span");
     check(a[i+3]==0||a[i+3]==1,"bad crater shade");
     for(int x=a[i+1];x<a[i+2];x++)check(lit[a[i]+r][x+r],"crater leaks into shadow/outside lunar disc");
    }
    maxSurface=Math.max(maxSurface,g.surface().length/4);cases++;
   }
   for(int p=0;p<8;p++)check(cache.get(r,p)==phases[p],"cycling phases invalidates unchanged radius cache");
   for(int p:new int[]{1,2,3}){var a=mask(r,phases[p].face());var b=mask(r,phases[8-p].face());
    for(int y=0;y<=r*2;y++)for(int x=0;x<=r*2;x++)check(a[y][x]==b[y][r*2-x],"opposite phases are not mirrored");}
   if(r>=20)check(phases[4].surface().length>phases[4].face().length/10,"large moon lacks scaled surface detail");
  }
  check(cache.get(0,4).face().length==0&&cache.get(-1,4).surface().length==0,"invalid radius generated geometry");
  check(cache.get(Integer.MAX_VALUE,4)==cache.get(ProceduralMoon.MAX_RADIUS,4),"oversized radius not bounded");
  check(cache.get(20,-1)==cache.get(20,4)&&cache.get(20,9)==cache.get(20,4),"invalid phase has no full-moon fallback");
  for(int w:new int[]{0,1,40,180,320,854,1920,3440,7680,Integer.MAX_VALUE})for(int h:new int[]{0,1,20,160,480,1080,4320}){
   int r=ProceduralMoon.radius(w,h);check(r>=0&&r<=ProceduralMoon.MAX_RADIUS,"radius out of bounds");
   if(w<=0||h<=0)check(r==0,"empty viewport generated moon");else if(h>=20)check(r<=h/20,"ultrawide moon exceeds height budget");
  }
  System.out.println("Moon: "+cases+" radius/phase keys, mirrored quarters/crescents, clipped craters, stable eight-slot cache; maximum "+maxSurface+" surface spans");
 }
 static void renderer()throws Exception{
  var phase=AtmosphereRenderer.class.getDeclaredField("moonPhaseIndex");phase.setAccessible(true);
  var draw=AtmosphereRenderer.class.getDeclaredMethod("renderMoonPhase",GuiGraphics.class,int.class,int.class,int.class,int.class);draw.setAccessible(true);
  var moon=AtmosphereRenderer.class.getDeclaredMethod("renderMoon",GuiGraphics.class,int.class,int.class);moon.setAccessible(true);
  var cache=new ProceduralMoon();int cases=0;
  for(int[] size:new int[][]{{180,160},{320,180},{854,480},{1920,480},{3440,480},{1920,1080},{7680,4320}})for(int p=0;p<8;p++){
   int w=size[0],h=size[1],r=ProceduralMoon.radius(w,h),cx=AtmosphereRenderer.moonCenterX(w),cy=(int)(h*0.18f);
   var lit=mask(r,cache.get(r,p).face());var g=new GuiGraphics();draw.invoke(null,g,cx,cy,r,p);
   for(var fill:g.fills)for(int y=fill.y();y<fill.b();y++)for(int x=fill.x();x<fill.r();x++){
    check(x>=cx-r&&x<=cx+r&&y>=cy-r&&y<=cy+r&&lit[y-cy+r][x-cx+r],"renderer paints unlit/outside pixels");
   }
   phase.setInt(null,p);var complete=new GuiGraphics();moon.invoke(null,complete,w,h);
   long faceRows=complete.fills.stream().filter(f->f.color()==DiaryTheme.MOON_WHITE).count();
   check(faceRows==(p==0?0:cache.get(r,p).face().length/3),"renderer bypasses responsive radius");
   if(p==0)check(complete.fills.stream().noneMatch(f->f.color()==0xFFC3B58F||f.color()==0xFFF0E5C0),"new moon shows illuminated craters");
   if(p==4)System.out.println("Moon "+w+"x"+h+": r="+r+", face="+faceRows+", surface="+cache.get(r,p).surface().length/4);
   cases++;
  }
  phase.setInt(null,4);com.eternalcraft.gripeverde.config.ClientConfig.reduced=true;AtmosphereRenderer.tick(0.05f);
  var a=new GuiGraphics();AtmosphereRenderer.renderSky(a,854,480);AtmosphereRenderer.tick(0.05f);var b=new GuiGraphics();AtmosphereRenderer.renderSky(b,854,480);
  check(a.fills.equals(b.fills),"sky or moon surface animates under reduced motion");
  System.out.println("Complete atmosphere renderer: "+cases+" viewport/phase states and reduced-motion sky passed");
 }
 static void blobs()throws Exception{
  for(int radius=1;radius<=128;radius++)for(int alpha:new int[]{4,20,100,255}){
   var actual=new GuiGraphics();AtmosphereRenderer.drawSoftBlob(actual,100,100,radius,alpha,0x123456);
   var expected=new GuiGraphics();int steps=radius>=14?3:2,rowStep=radius>=24?4:radius>=12?3:2;
   for(int s=steps;s>=1;s--){int r=Math.max(1,radius*s/steps);float t=(steps-s)/(float)Math.max(1,steps-1);
    int opacity=(int)(alpha*(0.22f+0.55f*t));if(opacity<=0)continue;
    for(int low=-r;low<=r;low+=rowStep){int high=Math.min(low+rowStep-1,r);
     int dx=(int)Math.max(Math.sqrt(Math.max(0,(double)r*r-(double)low*low)),Math.sqrt(Math.max(0,(double)r*r-(double)high*high)));
     expected.fill(100-dx,100+low,100+dx+1,100+low+rowStep,(opacity<<24)|0x123456);
    }
   }
   check(actual.fills.equals(expected.fills),"soft-blob profile changes established bands");
  }
  var cache=AtmosphereRenderer.class.getDeclaredField("BLOB_WIDTHS");cache.setAccessible(true);int[][] warmed=(int[][])cache.get(null);
  var identities=warmed.clone();for(int r=128;r>0;r--)AtmosphereRenderer.drawSoftBlob(new GuiGraphics(),0,0,r,50,0x123456);
  check(warmed.length==129,"unbounded blob profile slots");for(int r=1;r<=128;r++)check(warmed[r]==identities[r],"visiting all radii clears or rebuilds blob profiles");
  var bounded=new GuiGraphics();AtmosphereRenderer.drawSoftBlob(bounded,0,0,Integer.MAX_VALUE,40,0);check(bounded.fills.size()<300,"unbounded oversized soft blob");
  AtmosphereRenderer.drawSoftBlob(null,0,0,20,50,0);var empty=new GuiGraphics();AtmosphereRenderer.drawSoftBlob(empty,0,0,0,50,0);AtmosphereRenderer.drawSoftBlob(empty,0,0,20,3,0);check(empty.fills.isEmpty(),"invalid blob emitted paint");
  System.out.println("Soft blobs: 512 radius/alpha cases exactly match previous bands; 128 stable profiles and guards passed");
 }
 public static void main(String[] args)throws Exception{if(args[0].equals("geometry"))geometry();else if(args[0].equals("blobs"))blobs();else renderer();System.out.println("Moon "+args[0]+": "+checks+" assertions passed");}
}'''

class Moon(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('java') or not shutil.which('javac'):
            if '--require-java' in sys.argv:
                raise AssertionError('JDK 17 required')
            raise unittest.SkipTest('JDK unavailable')
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.work = Path(cls.temp.name)
        files = dict(STUBS)
        for name in ('ProceduralMoon', 'AtmosphereRenderer', 'SearchlightGeometry', 'ProceduralClouds', 'DiaryTheme'):
            files[P+f'client/render/{name}.java'] = (RENDER / f'{name}.java').read_text()
        files[P+'client/render/MoonHarness.java'] = HARNESS
        paths = []
        for name, text in files.items():
            path = cls.work / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
            paths.append(str(path))
        subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', str(cls.work), *paths], check=True, timeout=60)

    def test_pixel_geometry_cache_and_limits(self):
        self.run_case('geometry')

    def test_complete_atmosphere_renderer(self):
        self.run_case('renderer')

    def test_soft_blob_profiles_preserve_paint(self):
        self.run_case('blobs')

    def run_case(self, case):
        subprocess.run(['java', '-cp', str(self.work), P.replace('/', '.')+'client.render.MoonHarness', case], check=True, timeout=45)

if __name__ == '__main__':
    unittest.main(argv=[arg for arg in sys.argv if arg != '--require-java'])
