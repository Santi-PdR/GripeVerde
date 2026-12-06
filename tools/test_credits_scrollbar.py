#!/usr/bin/env python3
"""Execute the actual credits input/scroll geometry methods, without Minecraft/GPU."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_language_screen import method

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / 'src/main/java/com/eternalcraft/gripeverde/client/screens/DiaryCreditsScreen.java').read_text()
SIGNATURES = ('private int bodyTop(', 'private int bodyBottom(', 'private int maxRegistryScroll(',
              'private void scrollRegistry(', 'private int registryTrackX(', 'private int registryThumbHeight(',
              'private int registryThumbTop(', 'private void dragRegistryTo(', 'public boolean mouseClicked(',
              'public boolean mouseDragged(', 'public boolean mouseReleased(', 'public boolean mouseScrolled(',
              'public void removed(')
HARNESS = r'''
public class CreditsScrollHarness {
 static class Parent {
  boolean mouseClicked(double x,double y,int b){return false;}
  boolean mouseDragged(double x,double y,int b,double dx,double dy){return false;}
  boolean mouseReleased(double x,double y,int b){return false;}
  boolean mouseScrolled(double x,double y,double d){return false;}
  void removed(){}
 }
 static class Credits extends Parent {
  int registryHeight=169;void ensureRegistry(){}
  int panelX=18,panelY=18,panelW,panelH;
  double registryScroll,registryGrab;boolean draggingRegistry;
  __METHODS__
 }
 static int checks;
 static void check(boolean ok,String why){checks++;if(!ok)throw new AssertionError(why);}
 public static void main(String[] args) {
  int cases=0;
  for(int width:new int[]{144,204,284,360})for(int height:new int[]{104,124,144,164,204,264,284,320}) {
   var c=new Credits();c.panelW=width;c.panelH=height;
   int x=c.registryTrackX()+1,top=c.bodyTop(),bottom=c.bodyBottom(),thumb=c.registryThumbHeight();
   check(thumb>=0&&thumb<=bottom-top,"thumb escapes track");
   check(c.registryThumbTop()==top,"initial thumb not at top");
   for(double invalid:new double[]{Double.NaN,Double.NEGATIVE_INFINITY,Double.POSITIVE_INFINITY,0}) {
    check(!c.mouseScrolled(x,top,invalid),"invalid wheel accepted");
    c.scrollRegistry(invalid);check(Double.isFinite(c.registryScroll),"invalid delta poisoned scroll");
   }
   if(c.maxRegistryScroll()==0||bottom==top) {
    check(!c.mouseClicked(x,top,0)&&!c.draggingRegistry,"non-scrollable rail captured input");cases++;continue;
   }
   check(!c.mouseClicked(x,top,1),"secondary click grabbed rail");
   check(!c.mouseClicked(x,Double.NaN,0),"NaN click grabbed rail");
   check(!c.mouseClicked(Double.POSITIVE_INFINITY,top,0),"infinite click grabbed rail");
   check(!c.mouseClicked(c.registryTrackX()-2.01,top,0),"left margin grabbed rail");
   check(!c.mouseClicked(c.registryTrackX()+5,top,0),"exclusive right edge grabbed rail");
   check(!c.mouseClicked(x,bottom,0),"footer grabbed rail");
   check(!c.mouseScrolled(0,top,-1)&&!c.mouseScrolled(x,bottom,-1),"wheel outside body consumed");
   check(c.mouseClicked(x,top+thumb/2.0,0)&&c.draggingRegistry,"thumb not grabbable");
   check(c.registryScroll==0,"grabbing thumb jumped scroll");
   check(c.mouseDragged(-999,bottom+1000,0,0,1000),"active drag lost outside rail");
   check(c.registryScroll==c.maxRegistryScroll(),"drag failed bottom clamp");
   check(c.registryThumbTop()+thumb==bottom,"thumb does not reach bottom");
   c.mouseDragged(x,Double.NaN,0,0,0);check(c.registryScroll==c.maxRegistryScroll(),"invalid drag poisoned position");
   c.mouseDragged(x,top-1000,0,0,-1000);check(c.registryScroll==0,"drag failed top clamp");
   check(!c.mouseReleased(x,top,1)&&c.draggingRegistry,"secondary release stole drag");
   check(c.mouseReleased(x,top,0)&&!c.draggingRegistry,"primary release retained drag");
   check(!c.mouseDragged(x,bottom,0,0,10)&&c.registryScroll==0,"released rail still drags");
   check(c.mouseClicked(x,bottom-1,0)&&c.registryScroll>0,"track click did not seek");
   c.removed();check(!c.draggingRegistry,"removed screen retained drag");
   c.scrollRegistry(-9999);check(c.mouseScrolled(x,top,-1)&&c.registryScroll>0,"valid wheel lost");
   check(c.registryScroll<=c.maxRegistryScroll(),"wheel escaped range");
   c.mouseClicked(x,c.registryThumbTop(),0);c.mouseClicked(0,0,0);check(!c.draggingRegistry,"new primary click retained drag");
   cases++;
  }
  System.out.println("Credits scrollbar: "+cases+" geometries, "+checks+" assertions passed");
 }
}
'''


class CreditsScrollbar(unittest.TestCase):
    def test_visible_rail_and_lifecycle_wiring(self):
        render = method(SOURCE, 'public void render(')
        self.assertIn('g.fill(trackX, bodyTop(), trackX + 3, bodyBottom()', render)
        self.assertIn('thumbY + registryThumbHeight()', render)
        self.assertIn('draggingRegistry ?', render)
        self.assertIn('this.draggingRegistry = false;', method(SOURCE, 'protected void init('))
        self.assertIn('g.enableScissor(', render)
        self.assertIn('g.disableScissor()', render)

    def test_ci_requires_java(self):
        for name in ('.github/workflows/build.yml', 'tools/ci/build.yml'):
            self.assertIn('python3 tools/test_credits_scrollbar.py --require-java',
                          (ROOT / name).read_text())

    def test_input_and_geometry(self):
        if not shutil.which('javac') or not shutil.which('java'):
            if '--require-java' in sys.argv:
                self.fail('JDK required')
            self.skipTest('JDK unavailable')
        code = HARNESS.replace('__METHODS__', '\n'.join(method(SOURCE, sig) for sig in SIGNATURES))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'CreditsScrollHarness.java'
            path.write_text(code)
            subprocess.run(['javac', '--release', '17', '-d', tmp, str(path)], check=True, timeout=60)
            subprocess.run(['java', '-cp', tmp, 'CreditsScrollHarness'], check=True, timeout=30)


if __name__ == '__main__':
    unittest.main(argv=[sys.argv[0]])
