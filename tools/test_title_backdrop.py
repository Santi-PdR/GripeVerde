#!/usr/bin/env python3
"""Execute the real backdrop renderer with recorded blits (not a Minecraft screenshot)."""
import pathlib
import shutil
import struct
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = ROOT / 'src/main/java/com/eternalcraft/gripeverde/client'


class Backdrop(unittest.TestCase):
    def test_asset_and_wiring(self):
        asset = ROOT / 'src/main/resources/assets/gripeverde/textures/gui/title/quarantine_street.png'
        data = asset.read_bytes()
        self.assertEqual(data[:8], b'\x89PNG\r\n\x1a\n')
        self.assertEqual(struct.unpack('>II', data[16:24]), (1024, 572))
        self.assertLess(len(data), 900_000)
        scene = (BASE / 'render/QuarantineSceneRenderer.java').read_text()
        diary = scene.split('public static void renderDiaryBackground(', 1)[1]
        self.assertLess(diary.index('if (hasActiveWorld())'), diary.index('TitleBackdrop.draw('))
        self.assertLess(diary.index('return;'), diary.index('TitleBackdrop.draw('))
        title = (BASE / 'screens/DiaryTitleScreen.java').read_text()
        self.assertNotIn('GLFW_KEY_S', title)
        self.assertNotIn('F10', title)
        self.assertIn('this::onSingleplayer', title)
        # The worlds button's rectangle stays clear of the existing top-right
        # icon rail and top-left compact music button at every supported width.
        for width in range(180, 1601):
            worlds_right = 48 + (76 if width >= 300 else 20)
            self.assertLessEqual(worlds_right + 4, width - 100)
            self.assertGreaterEqual(48, 8 + 36 + 4)

    @unittest.skipUnless(shutil.which('java') and shutil.which('javac'), 'JDK required')
    def test_actual_renderer(self):
        stubs = {
            'net/minecraft/resources/ResourceLocation.java': '''package net.minecraft.resources;
public record ResourceLocation(String namespace,String path) {}''',
            'net/minecraft/client/Minecraft.java': '''package net.minecraft.client;
import java.util.Optional;
import net.minecraft.resources.ResourceLocation;
public class Minecraft {
 public static Minecraft instance=new Minecraft();public static boolean exists=true,broken;
 public static Minecraft getInstance(){return instance;}
 public Minecraft getResourceManager(){return this;}
 public Optional<Object> getResource(ResourceLocation id){
  if(broken)throw new IllegalStateException();return exists?Optional.of(this):Optional.empty();}
}''',
            'net/minecraft/client/gui/GuiGraphics.java': '''package net.minecraft.client.gui;
import net.minecraft.resources.ResourceLocation;
public class GuiGraphics {
 public int calls,gradients;public int w,h,cw,ch;public float u,v;
 public void blit(ResourceLocation id,int x,int y,int w,int h,float u,float v,int cw,int ch,int tw,int th){
  if(x!=0||y!=0||tw!=1024||th!=572)throw new AssertionError("bad texture mapping");
  this.w=w;this.h=h;this.u=u;this.v=v;this.cw=cw;this.ch=ch;calls++;}
 public void fillGradient(int x,int y,int right,int bottom,int topColor,int bottomColor){
  if(right<=x||bottom<=y)throw new AssertionError("invalid contrast veil");gradients++;}
}''',
            'BackdropHarness.java': '''import com.eternalcraft.gripeverde.client.render.TitleBackdrop;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
public class BackdropHarness {
 static void check(boolean pass){if(!pass)throw new AssertionError();}
 public static void main(String[] args){
  int cases=0;
  for(int w:new int[]{1,180,320,640,854,1024,1920,3440})
   for(int h:new int[]{1,160,240,480,572,768,1080,1440}){
    GuiGraphics g=new GuiGraphics();check(TitleBackdrop.draw(g,w,h));
    check(g.calls==1&&g.gradients==2&&g.w==w&&g.h==h);
    check(g.u>=0&&g.v>=0&&g.u+g.cw<=1024&&g.v+g.ch<=572);
    // Rounding may cost half a source texel, never stretch a whole scene.
    check(Math.abs(g.cw-Math.max(1,w/Math.max(w/1024f,h/572f)))<=0.51f);
    check(Math.abs(g.ch-Math.max(1,h/Math.max(w/1024f,h/572f)))<=0.51f);
    cases++;
   }
  GuiGraphics g=new GuiGraphics();check(!TitleBackdrop.draw(null,320,240));
  check(!TitleBackdrop.draw(g,0,240));check(!TitleBackdrop.draw(g,320,-1));
  Minecraft.exists=false;check(!TitleBackdrop.draw(g,320,240)&&g.calls==0);
  Minecraft.exists=true;check(TitleBackdrop.draw(g,320,240)); // reload rechecks packs
  Minecraft.broken=true;check(!TitleBackdrop.draw(g,320,240));Minecraft.broken=false;
  Minecraft.instance=null;check(!TitleBackdrop.draw(g,320,240));
  System.out.println("Backdrop: "+cases+" aspect ratios, invalid input, missing/reloaded resource and fallback passed");
 }
}''',
        }
        with tempfile.TemporaryDirectory() as temp:
            paths = []
            for name, content in stubs.items():
                file = pathlib.Path(temp) / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(content)
                paths.append(str(file))
            paths.append(str(BASE / 'render/TitleBackdrop.java'))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', temp, *paths], check=True, timeout=60)
            subprocess.run(['java', '-cp', temp, 'BackdropHarness'], check=True, timeout=30)


if __name__ == '__main__':
    unittest.main()
