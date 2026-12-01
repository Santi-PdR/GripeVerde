#!/usr/bin/env python3
"""Production smoke/cloud/lantern methods with recorded GUI operations, not a GPU test."""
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
ATM = (RENDER / 'AtmosphereRenderer.java').read_text()
SKY = (RENDER / 'VictorianSkyline.java').read_text()
LIVING = (RENDER / 'LivingAtmosphere.java').read_text()


class Motion(unittest.TestCase):
    def test_accessibility_and_wiring(self):
        sky_tick = method(SKY, 'public static void tick(')
        self.assertLess(sky_tick.index('if (reducedMotion()) return;'), sky_tick.index('tickSmoke('))
        atm_tick = method(ATM, 'public static void tick(')
        self.assertLess(atm_tick.index('if (reducedMotion())'), atm_tick.index('tickClouds('))
        self.assertLess(atm_tick.index('return;'), atm_tick.index('tickClouds('))
        self.assertIn('ProceduralClouds.drawMass(', ATM)
        self.assertIn('* moonIllumination()', method(ATM, 'private static void renderClouds('))
        self.assertNotIn('Math.sqrt', method((RENDER / 'ProceduralClouds.java').read_text(), 'static void drawMass('))
        self.assertNotIn('new ', method(SKY, 'private static void tickSmoke('))
        self.assertNotIn('Math.random(', ATM + SKY + LIVING)

    @unittest.skipUnless(shutil.which('java') and shutil.which('javac'), 'Java 17 required')
    def test_motion_and_light(self):
        smoke_fields = between(SKY, '    private static final int TOTAL_CHIMNEYS', '    // Animated windows:')
        chimneys = between(SKY, '    private static final float[][] CHIMNEYS_BG', '    private static final long WINDOW_SEED_FG')
        clouds = between(ATM, '    private static final float[] CLOUD_OFFSETS', '    private static float moonGlowPulse')
        methods = [method(SKY, signature) for signature in (
            'private static void initSmoke(', 'private static void resetSmoke(',
            'private static void updateSmokeOpacity(', 'private static void tickSmoke(',
            'private static void renderSmokeGroup(')]
        methods += [method(ATM, signature) for signature in (
            'private static void tickClouds(', 'private static void renderClouds(',
            'public static int moonCenterX(', 'static float moonIllumination(',
            'private static float getPhaseIlluminationFactor(', 'public static int withAlpha(')]
        methods.append(method(LIVING, 'private static void renderGasLantern('))
        harness = '''package com.eternalcraft.gripeverde.client.render;
import net.minecraft.client.gui.GuiGraphics;
public class MotionHarness {
 static final java.util.Random RND=new java.util.Random(0x5EEDF00DL);
 static final int NO_ANCHOR=Integer.MIN_VALUE;
 static float time;static float[] lanternHover;static int moonPhaseIndex=4;
''' + chimneys + smoke_fields + clouds + '\n'.join(methods) + r'''
 static void check(boolean b,String message){if(!b)throw new AssertionError(message);}
 static void smoke(){
  initSmoke();check(smokeParticles.length==45,"invisible smoke particles still simulated");
  for(float[] p:smokeParticles)check(p[1]<=0&&-p[1]<SMOKE_HEIGHT&&p[2]>=0,"bad initial smoke");
  float initial=smokeParticles[0][1];tickSmoke(0.05f);
  check(initial-smokeParticles[0][1]>0&&initial-smokeParticles[0][1]<0.002f,"smoke rises too fast");
  float stopped=smokeParticles[0][1];tickSmoke(Float.NaN);tickSmoke(0);tickSmoke(-1);
  check(smokeParticles[0][1]==stopped,"invalid delta changed smoke");
  int resets=0,visible=0;
  for(int tick=0;tick<600;tick++){
   float prev=smokeParticles[0][1];tickSmoke(0.05f);
   if(smokeParticles[0][1]>prev){resets++;check(smokeParticles[0][2]==0,"respawn flashes");}
   for(float[] p:smokeParticles){
    check(Float.isFinite(p[1])&&p[1]<=0&&-p[1]<=SMOKE_HEIGHT,"smoke escaped lifetime");
    check(p[2]>=0&&p[2]<=0.65f,"opacity outside range");
    if(p[2]>0.08f)visible++;
   }
  }
  check(resets>=3&&resets<=6,"smoke not lasting seconds");
  check(visible>600*30,"smoke missing for most of its lifetime");
  float[] p=new float[4];resetSmoke(p,0);check(p[2]==0,"mouth not transparent");
  resetSmoke(p,SMOKE_HEIGHT);check(p[2]==0,"top not transparent");
  for(float[] particle:smokeParticles)resetSmoke(particle,0.04f);
  AtmosphereRenderer.blobs=0;
  renderSmokeGroup(new GuiGraphics(),854,480,new int[]{NO_ANCHOR,-1000,2000},new int[]{10,10,10},new int[]{250,250,250},0,0,110);
  check(AtmosphereRenderer.blobs==0,"offscreen smoke drawn");
  renderSmokeGroup(new GuiGraphics(),854,480,new int[]{200},new int[]{10},new int[]{250},0,0,110);
  check(AtmosphereRenderer.blobs==3,"visible chimney missing three puffs");
  System.out.println("Smoke: 45 simulated particles, 600 ticks, "+resets+" first-puff recycles in 30 s; fades/culling passed");
 }
 static void clouds(){
  initCloudSpeeds();java.util.Arrays.fill(CLOUD_SPEEDS,0.008f);
  java.util.Arrays.fill(CLOUD_OFFSETS,0.99999f);tickClouds(0.05f);
  for(float phase:CLOUD_OFFSETS)check(phase>=0&&phase<1,"cloud travel not bounded");
  int cases=0;
  for(int w:new int[]{180,320,854,1920,3440})for(int h:new int[]{160,240,480,1080}){
   int cw=w/2;
   int before=ProceduralClouds.origin(w,cw,0,0.999999f);
   int after=ProceduralClouds.origin(w,cw,0,0.000001f);
   check(before>=w&&after+cw<=0,"cloud wraps while visible");
   for(int step=0;step<40;step++){
    GuiGraphics g=new GuiGraphics();
    java.util.Arrays.fill(CLOUD_OFFSETS,step/40f);renderClouds(g,w,h);
    check(g.fills<=85,"cloud fill budget increased");
    for(var rect:g.rects)check(rect.x()>=0&&rect.right()<=w&&rect.y()>=0&&rect.bottom()<=h,"cloud not clipped");
    cases++;
   }
  }
  GuiGraphics g=new GuiGraphics();ProceduralClouds.drawMass(g,-1000,100,30,10,100,1,854,480);
  ProceduralClouds.drawMass(g,100,100,30,10,1,1,854,480);
  ProceduralClouds.drawMass(null,100,100,30,10,100,1,854,480);
  check(g.fills==0,"culled cloud emitted fills");
  System.out.println("Clouds: "+cases+" size/travel states, invisible wrapping, clipping and <=85 fills passed");
 }
 static void lights(){
  int cases=0;
  for(int h:new int[]{160,260,480,800,1080})for(float t:new float[]{0,1,10,100})for(float hover:new float[]{0,1}){
   time=t;lanternHover=new float[]{hover};int ly=(int)(h*0.84f);
   GuiGraphics g=new GuiGraphics();renderGasLantern(g,200,ly,0,854,h);
   check(g.gradients==5,"lantern gradient budget changed");
   check(g.firstGradientFillCount==(h<200?4:52),"beam/base/halo painter order changed");
   var head=g.grads.get(0);check(head.bottom()<=ly-(int)(h*0.13f),"head halo at street instead of flame");
   check((head.color()>>>24)==0,"head edge not transparent");
   int prior=0;
   for(int band=2;band<5;band++){
    var r=g.grads.get(band);int width=r.right()-r.x();
    check(width>=prior,"reflection not widening");prior=width;
    check((r.endColor()>>>24)==0,"reflection has hard lower edge");
   }
   for(var r:g.rects)if((r.color()&0xFFFFFF)==0xFFEE88)check((r.color()>>>24)>0,"flame extinguished");
   cases++;
  }
  System.out.println("Lanterns: "+cases+" size/time/hover states, head halo, reflection and flame passed");
 }
 static void beams(){
  int states=0;
  for(int width:new int[]{32,180,854})for(int height:new int[]{160,200,260,480})for(int cx:new int[]{-8,0,20,179,854})for(float t:new float[]{0,1,10}){
   GuiGraphics g=new GuiGraphics();GaslightBeam.draw(g,cx,height/2,height-2,width,height,1.2f,1f,t);
   check(g.rects.size()<49,"unexpected beam geometry");
   for(var r:g.rects){check(r.x()>=0&&r.right()<=width&&r.y()>=0&&r.bottom()<=height,"beam escaped viewport");check((r.color()>>>24)<=12,"beam too opaque");}
   if(height<200)check(g.fills==0,"beam crowded small viewport");states++;
  }
  GuiGraphics g=new GuiGraphics();GaslightBeam.draw(g,20,10,100,200,260,Float.NaN,0,0);check(g.fills==0,"invalid flame painted");
  System.out.println("Gaslight beams: "+states+" clipped light states passed");
 }
 public static void main(String[] args){smoke();clouds();lights();beams();}
}
'''
        stubs = {
            PKG + 'MotionHarness.java': harness,
            PKG + 'GaslightBeam.java': (RENDER / 'GaslightBeam.java').read_text(),
            PKG + 'ProceduralClouds.java': (RENDER / 'ProceduralClouds.java').read_text(),
            PKG + 'AtmosphereRenderer.java': 'package com.eternalcraft.gripeverde.client.render;import net.minecraft.client.gui.GuiGraphics;public class AtmosphereRenderer {static int blobs;public static void drawSoftBlob(GuiGraphics g,int x,int y,int r,int a,int c){blobs++;}' + method(ATM, 'public static int withAlpha(') + '}',
            'net/minecraft/client/gui/GuiGraphics.java': '''package net.minecraft.client.gui;
public class GuiGraphics {
 public record Rect(int x,int y,int right,int bottom,int color,int endColor){}
 public java.util.List<Rect> rects=new java.util.ArrayList<>(),grads=new java.util.ArrayList<>();
 public int fills,gradients,firstGradientFillCount=-1;
 public void fill(int x,int y,int r,int b,int c){if(r<=x||b<=y)throw new AssertionError("invalid fill");rects.add(new Rect(x,y,r,b,c,c));fills++;}
 public void fillGradient(int x,int y,int r,int b,int c,int e){if(r<=x||b<=y)throw new AssertionError("invalid gradient");if(firstGradientFillCount<0)firstGradientFillCount=fills;grads.add(new Rect(x,y,r,b,c,e));gradients++;}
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
            subprocess.run(['java', '-cp', temp, 'com.eternalcraft.gripeverde.client.render.MotionHarness'], check=True, timeout=30)


if __name__ == '__main__':
    if '--require-java' in sys.argv:
        sys.argv.remove('--require-java')
        if not (shutil.which('java') and shutil.which('javac')):
            raise SystemExit('Java 17 required')
    unittest.main()
