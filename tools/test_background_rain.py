#!/usr/bin/env python3
"""Execute rain geometry, picking and impact lifetimes, using GUI doubles, not a GPU."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_language_screen import method
from test_procedural_background import between

ROOT = Path(__file__).resolve().parents[1]
RENDER = ROOT / 'src/main/java/com/eternalcraft/gripeverde/client/render'
PKG = 'com/eternalcraft/gripeverde/client/render/'
LIVING = (RENDER / 'LivingAtmosphere.java').read_text()
ATM = (RENDER / 'AtmosphereRenderer.java').read_text()


class Rain(unittest.TestCase):
    def test_wiring(self):
        tick = method(LIVING, 'public static void tick(')
        self.assertLess(tick.index('if (reduced)'), tick.index('tickRain(deltaTime)'))
        self.assertLess(tick.index('return;'), tick.index('tickRain(deltaTime)'))
        self.assertNotIn('new ', method(LIVING, 'private static void tickRain('))
        self.assertNotIn('new ', method(LIVING, 'private static void renderRain('))
        self.assertIn('ProceduralRain.x(', method(LIVING, 'public static int rainDropAt('))
        self.assertIn('ProceduralRain.x(', method(LIVING, 'private static void renderRain('))
        self.assertIn('splashes[i][2] = 1f;', method(LIVING, 'private static void initAll('))

    @unittest.skipUnless(shutil.which('java') and shutil.which('javac'), 'Java 17 required')
    def test_actual_rain(self):
        fields = between(LIVING, '    private static final int RAIN_COUNT', '    private static final int MOTH_COUNT')
        fields += between(LIVING, '    private static final int RIPPLE_COUNT', '    private static final int PAPER_SCRAP_COUNT')
        methods = [method(LIVING, name) for name in (
            'private static void tickRain(', 'private static void renderRain(',
            'private static void renderRainSplashes(', 'private static void rainSplashFill(',
            'private static void renderPuddleRipples(', 'public static int rainDropAt(',
            'public static void scareDrop(')]
        harness = '''package com.eternalcraft.gripeverde.client.render;
import net.minecraft.client.gui.GuiGraphics;
import com.eternalcraft.gripeverde.client.audio.MenuAmbience;
public class RainHarness {
 static final java.util.Random RND=new java.util.Random(0xC10E5EL);static float windGustIntensity;
''' + fields + '\n'.join(methods) + r'''
 static void check(boolean b,String msg){if(!b)throw new AssertionError(msg);}
 static void blank(){
  rainInit=true;nextSplash=0;
  for(float[] p:rain){p[0]=0.2f;p[1]=-100;p[2]=0.01f;}
  for(float[] p:splashes){p[0]=p[1]=0;p[2]=1;}
 }
 static void impacts(){
  for(boolean storm:new boolean[]{false,true}){
   MenuAmbience.storm=storm;blank();
   rain[5][0]=0.23f;rain[5][1]=ProceduralRain.impactY(5)-0.001f;
   tickRain(0.05f);check(rain[5][1]==-0.05f,"drop did not stop at street");
   check(splashes[0][0]==0.23f&&splashes[0][1]==ProceduralRain.impactY(5)&&splashes[0][2]==0,"impact detached from drop");
   check(nextSplash==(storm?2:1),"wrong number of storm impacts");
   if(storm)check(Math.abs(splashes[1][0]-0.60f)<0.00001f,"storm impact missing offset");
   float x=splashes[0][0],y=splashes[0][1];
   for(int i=0;i<10;i++)tickRain(0.1f);
   check(splashes[0][2]==1&&splashes[0][0]==x&&splashes[0][1]==y,"spent splash respawned randomly");
  }
  blank();float y=rain[0][1];tickRain(Float.NaN);tickRain(0);tickRain(-1);
  check(rain[0][1]==y,"invalid delta changed rain");
  rain[0][1]=0;tickRain(5);check(Math.abs(rain[0][1]-0.06f)<0.00001f,"resume delta not clamped");
  MenuAmbience.storm=true;blank();
  for(int t=0;t<1200;t++){
   for(int i=0;i<RAIN_COUNT;i++)if(rain[i][1]<-1)rain[i][1]=0;
   tickRain(0.05f);check(nextSplash>=0&&nextSplash<SPLASH_COUNT,"impact pool overflow");
   for(int i=0;i<RAIN_COUNT;i++)check(rain[i][1]<ProceduralRain.impactY(i),"drop below its impact plane");
   for(float[] p:splashes)check(p[2]>=0&&p[2]<=1,"splash age unbounded");
  }
  System.out.println("Rain impacts: exact primary/storm positions, fixed 14-slot pool, expiry and 1200 ticks passed");
 }
 static void drawing(){
  int cases=0;
  for(int w:new int[]{180,320,854,1920,3440})for(int h:new int[]{160,260,480,1080})
   for(boolean storm:new boolean[]{false,true})for(float gust:new float[]{0,0.5f,1}){
    blank();MenuAmbience.storm=storm;windGustIntensity=gust;
    for(int i=0;i<RAIN_COUNT;i++){rain[i][0]=i/40f;rain[i][1]=-0.1f+i/40f;}
    GuiGraphics g=new GuiGraphics();renderRain(g,w,h);
    check(g.rects.size()<=(storm?160:80),"rain streak budget exceeded");
    for(var r:g.rects)check(r.x()>=0&&r.right()<=w&&r.y()>=0&&r.bottom()<=h,"rain escaped clipping");
    cases++;
   }
  for(int i=0;i<RAIN_COUNT;i++){
   GuiGraphics g=new GuiGraphics();ProceduralRain.draw(g,100,100,i,1,0x00B8A88C,40,854,400);
   check(g.rects.size()==2,"streak needs more than two rectangles");
   var a=g.rects.get(0);var b=g.rects.get(1);
   check(a.bottom()==b.y()&&a.right()>b.x(),"wind breaks streak in half");
   check(b.bottom()-a.y()==ProceduralRain.length(i),"depth length wrong");
   check(b.right()==101,"slanted drop misses its landing x");
  }
  GuiGraphics offscreen=new GuiGraphics();ProceduralRain.draw(offscreen,100,-50,0,0,1,30,854,400);
  ProceduralRain.draw(offscreen,100,450,0,0,1,30,854,400);
  renderRain(null,854,480);renderRain(offscreen,0,480);
  check(offscreen.rects.isEmpty(),"invisible rain emitted geometry");
  System.out.println("Rain drawing: "+cases+" viewport/storm/wind cases, connected streaks and <=80/160 fills passed");
 }
 static void picking(){
  for(boolean storm:new boolean[]{false,true}){
   MenuAmbience.storm=storm;blank();rain[2][0]=0.99f;rain[2][1]=0.3f;
   int primary=ProceduralRain.x(0.99f,0,854),secondary=ProceduralRain.x(0.99f,1,854);
   check(rainDropAt(primary,145,854,480)==2,"primary rain not clickable");
   check(rainDropAt(secondary,145,854,480)==(storm?2:-1),"storm draw/picking disagreement");
   rain[2][1]=0.99f;check(rainDropAt(primary,475,854,480)==-1,"invisible below-ground rain captured input");
   rain[2][1]=0.3f;scareDrop(2);check(rain[2][1]<0,"capture did not reset drop");
   check(rainDropAt(primary,145,854,480)==-1,"old drop remained clickable");
  }
  check(rainDropAt(Double.NaN,145,854,480)==-1,"nonfinite pointer accepted");
  check(rainDropAt(10,10,0,480)==-1&&rainDropAt(-1,10,854,480)==-1,"invalid viewport/pointer accepted");
  scareDrop(-1);scareDrop(40);
  System.out.println("Rain picking: wrapped storm pass, primary, clipped drops and invalid input passed");
 }
 static void surface(){
  for(int w:new int[]{180,854,3440})for(int h:new int[]{260,480,1080})for(float age:new float[]{0,0.01f,0.2f,0.5f,0.99f,1}){
   blank();
   for(int i=0;i<SPLASH_COUNT;i++){splashes[i][0]=(i%2==0?0:0.999f);splashes[i][1]=0.9f;splashes[i][2]=age;}
   for(int i=0;i<RIPPLE_COUNT;i++){ripples[i][0]=(i%2==0?0:0.999f);ripples[i][1]=0.9f;ripples[i][2]=age;}
   GuiGraphics g=new GuiGraphics();renderRainSplashes(g,w,h);renderPuddleRipples(g,w,h);
   check(g.rects.size()<=SPLASH_COUNT*3+RIPPLE_COUNT*4,"surface budget exceeded");
   if(age==0||age==1)check(g.rects.isEmpty(),"water pops at lifecycle endpoint");
   for(var r:g.rects)check(r.x()>=0&&r.right()<=w&&r.y()>=0&&r.bottom()<=h,"surface escaped viewport");
  }
  for(float[] r:ripples)r[2]=1;
  ripples[0][0]=0.5f;ripples[0][1]=0.84f;ripples[0][2]=0.5f;
  GuiGraphics far=new GuiGraphics();renderPuddleRipples(far,854,480);
  ripples[0][1]=0.96f;GuiGraphics near=new GuiGraphics();renderPuddleRipples(near,854,480);
  check(near.rects.get(0).right()-near.rects.get(0).x()>far.rects.get(0).right()-far.rects.get(0).x(),"ripple perspective missing");
  System.out.println("Water surface: 54 size/age cases, endpoint fades, clipped ellipses and perspective passed");
 }
 public static void main(String[] args){impacts();drawing();picking();surface();}
}
'''
        stubs = {
            PKG + 'RainHarness.java': harness,
            PKG + 'ProceduralRain.java': (RENDER / 'ProceduralRain.java').read_text(),
            PKG + 'AtmosphereRenderer.java': 'package com.eternalcraft.gripeverde.client.render;public class AtmosphereRenderer {' + method(ATM, 'public static int withAlpha(') + '}',
            PKG + 'DiaryTheme.java': 'package com.eternalcraft.gripeverde.client.render;public class DiaryTheme{public static int RAIN_LINE=0x22B8A88C;}',
            'com/eternalcraft/gripeverde/client/audio/MenuAmbience.java': 'package com.eternalcraft.gripeverde.client.audio;public class MenuAmbience{public static boolean storm;public static boolean isStormNight(){return storm;}}',
            'net/minecraft/client/gui/GuiGraphics.java': '''package net.minecraft.client.gui;public class GuiGraphics{
 public record Rect(int x,int y,int right,int bottom,int color){}
 public java.util.List<Rect> rects=new java.util.ArrayList<>();
 public void fill(int x,int y,int r,int b,int c){if(r<=x||b<=y)throw new AssertionError("invalid rectangle");rects.add(new Rect(x,y,r,b,c));}
}''',
        }
        with tempfile.TemporaryDirectory() as temp:
            paths = []
            for name, text in stubs.items():
                file = Path(temp) / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(text)
                paths.append(str(file))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', temp, *paths], check=True, timeout=60)
            subprocess.run(['java', '-cp', temp, 'com.eternalcraft.gripeverde.client.render.RainHarness'], check=True, timeout=30)


if __name__ == '__main__':
    if '--require-java' in sys.argv:
        sys.argv.remove('--require-java')
        if not (shutil.which('java') and shutil.which('javac')):
            raise SystemExit('Java 17 required')
    unittest.main()
