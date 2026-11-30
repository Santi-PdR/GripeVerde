#!/usr/bin/env python3
"""Execute production geometry/methods with GUI doubles; no GPU/FPS or screenshot claim."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_language_screen import method

ROOT = Path(__file__).resolve().parents[1]
RENDER = ROOT / 'src/main/java/com/eternalcraft/gripeverde/client/render'
PKG = 'com/eternalcraft/gripeverde/client/render/'
ATM = (RENDER / 'AtmosphereRenderer.java').read_text()
LIVING = (RENDER / 'LivingAtmosphere.java').read_text()
SKY = (RENDER / 'VictorianSkyline.java').read_text()
SCENE = (RENDER / 'QuarantineSceneRenderer.java').read_text()


def between(text, start, end):
    return text[text.index(start):text.index(end, text.index(start))]


class Background(unittest.TestCase):
    def test_pipeline_and_native_gradient(self):
        scene = method(SCENE, 'public static void renderTitleScene(')
        self.assertLess(scene.index('renderDistantFactoryGlow('), scene.index('VictorianSkyline.renderBackground('))
        self.assertLess(scene.index('renderInfectedHorizon('), scene.index('VictorianSkyline.renderBackground('))
        diary = method(SCENE, 'public static void renderDiaryBackground(')
        self.assertLess(diary.index('if (hasActiveWorld())'), diary.index('renderSkyLight('))
        self.assertLess(diary.index('return;'), diary.index('renderSkyLight('))
        self.assertNotIn('TitleBackdrop', SCENE)
        gradient = method(ATM, 'public static void fillGradientV(')
        self.assertIn('g.fillGradient(', gradient)
        self.assertNotIn('Tesselator', gradient.split('//')[0])
        self.assertNotIn('RenderSystem.disableBlend()', ATM)
        tick = method(SCENE, 'public static void tick(')
        self.assertIn('!Float.isFinite(delta)', tick)
        self.assertIn('delta = Math.min(delta, 0.1f)', tick)
        self.assertLess(tick.index('hasActiveWorld()'), tick.index('AtmosphereRenderer.tick('))

    @unittest.skipUnless(shutil.which('java') and shutil.which('javac'), 'Java 17 required')
    def test_real_geometry_and_fog(self):
        star_fields = between(ATM, '    private static final int STAR_COUNT', '    // Moon phases:')
        facade_fields = between(SKY, '    private static int[] bgRoofs', '    public static void renderBackground(')
        buildings = between(SKY, '    private static final float[][] BG_BUILDINGS', '    private static final float[][] CHIMNEYS_BG')
        street_fields = between(LIVING, '    private static int streetLayoutW', '    public static void renderStreet(')
        fog_fields = between(LIVING, '    private static final float[][] FOG_DRIFT_BANDS', '    public static void renderFogDrift(')
        low_fields = between(LIVING, '    private static final float[][] FOG_LOW_BANDS', '    };') + '    };'
        pieces = [method(ATM, 'private static void ensureStarCache('),
                  method(LIVING, 'public static void renderStreet('),
                  method(LIVING, 'public static void renderFogLow('),
                  method(LIVING, 'public static void renderFogDrift('),
                  method(LIVING, 'private static void drawFogBand(')]
        source = '''package com.eternalcraft.gripeverde.client.render;
import net.minecraft.client.gui.GuiGraphics;
public class BackgroundHarness {
static float time,parallax;
''' + star_fields + buildings + facade_fields + street_fields + fog_fields + low_fields + '\n'.join(pieces) + r'''
static void check(boolean b,String msg){if(!b)throw new AssertionError(msg);}
static void stars(){
 ensureStarCache(640,480);int[] xs=STAR_X.clone(),ys=STAR_Y.clone();float[] phases=STAR_PHASE.clone();
 ensureStarCache(1280,960);
 for(int i=0;i<STAR_COUNT;i++){
  check(Math.abs(STAR_X[i]-xs[i]*2)<=1,"star jumps on resize");
  check(Math.abs(STAR_Y[i]-ys[i]*2)<=1,"star height jumps on resize");
  check(STAR_PHASE[i]==phases[i],"twinkle phase jumps on resize");
 }
 ensureStarCache(640,480);check(java.util.Arrays.equals(xs,STAR_X),"roundtrip sky unstable");
 ensureStarCache(1,1);for(int i=0;i<STAR_COUNT;i++)check(STAR_X[i]==0&&STAR_Y[i]==0,"tiny sky invalid");
}
static int oldRoofs(int w,int h){
 int count=0;for(float[] b:BG_BUILDINGS)count+=((int)(w*b[2])+4)/5;
 for(float[] b:FG_BUILDINGS)count+=((int)(w*b[2])+3)/4;
 return count;
}
static void roofs(){
 for(int w:new int[]{180,320,640,854,1920,3440})for(int h:new int[]{160,240,480,1080}){
  ensureFacadeLayout(w,h);int[] bg=bgRoofs,fg=fgRoofs;
  ensureFacadeLayout(w,h);check(bg==bgRoofs&&fg==fgRoofs,"roof cache rebuilt in same frame size");
  check(bg.length<=BG_BUILDINGS.length*20&&fg.length<=FG_BUILDINGS.length*20,"roof budget exceeded");
  GuiGraphics g=new GuiGraphics();ProceduralRoofline.draw(g,bg,1);ProceduralRoofline.draw(g,fg,2);
  int calls=g.fills;
  ensureFacadeLayout(w+1,h);ensureFacadeLayout(w,h);
  check(java.util.Arrays.equals(bg,bgRoofs)&&java.util.Arrays.equals(fg,fgRoofs),"roof generation is not deterministic");
  if(w>=640)check(calls<oldRoofs(w,h)/2,"roof fill reduction below 50 percent");
  if(h==480)System.out.println("Roof fills at "+w+": "+oldRoofs(w,h)+" -> "+calls);
 }
 for(int width=1;width<=20;width++){
  int[] tiny=ProceduralRoofline.build(new int[]{0},new int[]{width},new int[]{10},true);
  GuiGraphics g=new GuiGraphics();ProceduralRoofline.draw(g,tiny,1);
 }
}
static void street(){
 int cases=0;
 for(int w:new int[]{180,320,640,854,1920,3440})for(int h:new int[]{160,259,260,399,400,799,800,1080}){
  ensureStreetLayout(w,h);int[] cached=stRowY1;
  ensureStreetLayout(w,h);check(cached==stRowY1,"street cache rebuilt");
  check(stRowY1[0]==stTop&&stRowY2[stRowY2.length-1]==h,"street does not cover depth");
  int prevHeight=0;
  for(int i=0;i<stRowY1.length;i++){
   int height=stRowY2[i]-stRowY1[i];check(height>=prevHeight-1,"perspective rows shrink toward viewer");
   if(i>0)check(stRowY1[i]==stRowY2[i-1],"street row gap");
   prevHeight=height;check(stRowStep[i]>0,"unbounded seam loop");
  }
  renderStreet(new GuiGraphics(),w,h);cases++;
 }
 renderStreet(null,320,240);renderStreet(new GuiGraphics(),0,0);
 System.out.println("Street perspective: "+cases+" geometries passed");
}
static void fog(){
 for(int w:new int[]{180,854,3440}){
  GuiGraphics g=new GuiGraphics();time=0;parallax=0;renderFogLow(g,w,480);renderFogDrift(g,w,480);
  check(g.fills==0&&g.gradients==12,"unexpected fog budget");
  check(g.maxRight==w&&g.minLeft==0,"fog overdraw outside viewport width");
  GuiGraphics later=new GuiGraphics();time=10;renderFogDrift(later,w,480);
  GuiGraphics start=new GuiGraphics();time=0;renderFogDrift(start,w,480);
  check(start.hash!=later.hash,"fog does not drift");
  GuiGraphics shifted=new GuiGraphics();parallax=1;renderFogDrift(shifted,w,480);
  check(start.hash!=shifted.hash,"fog parallax has no effect");
 }
 GuiGraphics g=new GuiGraphics();renderFogLow(g,0,480);renderFogDrift(g,854,0);renderFogLow(null,854,480);
 check(g.gradients==0,"invalid viewport emitted fog");
}
public static void main(String[] args){stars();roofs();street();fog();
 AtmosphereRenderer.moonPhaseIndex=4;float full=AtmosphereRenderer.moonIllumination();
 AtmosphereRenderer.moonPhaseIndex=0;float dark=AtmosphereRenderer.moonIllumination();
 check(full==1f&&dark<0.2f,"moon reflection not phase-aware");
 GuiGraphics g=new GuiGraphics();AtmosphereRenderer.fillGradientV(g,0,0,10,10,1,2);
 AtmosphereRenderer.fillGradientV(g,10,0,0,10,1,2);check(g.gradients==1,"gradient guard broken");
 System.out.println("Stable stars, roof caching, perspective, native gradients and fog checks passed");}
}
'''
        stubs = {
            PKG + 'BackgroundHarness.java': source,
            PKG + 'ProceduralRoofline.java': (RENDER / 'ProceduralRoofline.java').read_text(),
            PKG + 'AtmosphereRenderer.java': 'package com.eternalcraft.gripeverde.client.render;import net.minecraft.client.gui.GuiGraphics;public class AtmosphereRenderer {' + method(ATM, 'public static void fillGradientV(') + method(ATM, 'public static int withAlpha(') + method(ATM, 'public static int moonCenterX(') + 'static int moonPhaseIndex=-1;' + method(ATM, 'static float moonIllumination(') + method(ATM, 'private static float getPhaseIlluminationFactor(') + '}',
            'net/minecraft/client/gui/GuiGraphics.java': '''package net.minecraft.client.gui;
public class GuiGraphics {
 public int fills,gradients,minLeft=Integer.MAX_VALUE,maxRight,hash;
 public void fill(int x,int y,int r,int b,int c){if(r<=x||b<=y)throw new AssertionError("invalid rectangle "+x+","+y+","+r+","+b);fills++;}
 public void fillGradient(int x,int y,int r,int b,int t,int c){if(r<=x||b<=y)throw new AssertionError("invalid gradient");gradients++;minLeft=Math.min(minLeft,x);maxRight=Math.max(maxRight,r);hash=31*hash+y+b+t;}
}''',
        }
        stubs[PKG + 'SceneTickHarness.java'] = ('''package com.eternalcraft.gripeverde.client.render;
public class SceneTickHarness {
 static boolean world;static int dust;static boolean hasActiveWorld(){return world;}
 static void tickDust(float delta){dust++;}
''' + method(SCENE, 'public static void tick(') + '''
 public static void main(String[] args){
  for(float delta:new float[]{Float.NaN,Float.POSITIVE_INFINITY,-1,0})tick(delta);
  if(dust!=0)throw new AssertionError("invalid delta advanced scene");
  tick(5);if(dust!=1||AtmosphereRenderer.lastDelta!=0.1f||VictorianSkyline.lastDelta!=0.1f||LivingAtmosphere.lastDelta!=0.1f)
   throw new AssertionError("large delta not clamped");
  tick(0.05f);if(AtmosphereRenderer.lastDelta!=0.05f)throw new AssertionError("normal delta changed");
  world=true;tick(0.05f);if(dust!=2)throw new AssertionError("active world ticked title scene");
  System.out.println("Scene tick: invalid delta, resume clamp, normal tick and active-world guards passed");
 }
}''')
        stubs[PKG + 'AtmosphereRenderer.java'] = stubs[PKG + 'AtmosphereRenderer.java'].replace(
            'public class AtmosphereRenderer {',
            'public class AtmosphereRenderer {static float lastDelta;public static void tick(float dt){lastDelta=dt;}')
        for name in ('VictorianSkyline', 'LivingAtmosphere'):
            stubs[PKG + name + '.java'] = ('package com.eternalcraft.gripeverde.client.render;public class '
                + name + '{static float lastDelta;public static void tick(float dt){lastDelta=dt;}}')
        for name in ('MenuMusic', 'MenuAmbience'):
            stubs['com/eternalcraft/gripeverde/client/audio/' + name + '.java'] = (
                'package com.eternalcraft.gripeverde.client.audio;public class ' + name + '{public static void tick(){}}')
        with tempfile.TemporaryDirectory() as temp:
            files = []
            for name, text in stubs.items():
                file = Path(temp) / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(text)
                files.append(str(file))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', temp, *files], check=True, timeout=60)
            subprocess.run(['java', '-cp', temp, 'com.eternalcraft.gripeverde.client.render.BackgroundHarness'], check=True, timeout=30)
            subprocess.run(['java', '-cp', temp, 'com.eternalcraft.gripeverde.client.render.SceneTickHarness'], check=True, timeout=30)


if __name__ == '__main__':
    if '--require-java' in sys.argv:
        sys.argv.remove('--require-java')
        if not (shutil.which('java') and shutil.which('javac')):
            raise SystemExit('Java 17 required')
    unittest.main()
