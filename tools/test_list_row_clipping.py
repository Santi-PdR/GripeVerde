#!/usr/bin/env python3
"""Execute world/server row paint methods with deferred text and clip doubles.

Checks anchoring, icon geometry and failure cleanup, not Minecraft pixels,
actual texture loading, live networking, fonts or OS input.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_language_screen import method
from test_list_interaction import STUBS as BASE_STUBS, WORLD, MULTI
from test_pack_screen import STUBS as PACK_STUBS

ROOT = Path(__file__).resolve().parents[1]
STUBS = dict(BASE_STUBS)
STUBS['com/eternalcraft/gripeverde/client/render/DiaryChrome.java'] = STUBS['com/eternalcraft/gripeverde/client/render/DiaryChrome.java'].replace('public class DiaryChrome {', 'public class DiaryChrome {public static final int INK_SUBTITLE=2;')
STUBS['net/minecraft/client/gui/Font.java'] = PACK_STUBS['net/minecraft/client/gui/Font.java']
name = 'net/minecraft/client/gui/GuiGraphics.java'
STUBS[name] = PACK_STUBS[name].replace('public List<Text> texts=', 'public List<Text> requestedTexts=new ArrayList<>();public List<Fill> requestedFills=new ArrayList<>();public boolean failClip;public List<Text> texts=')
STUBS[name] = STUBS[name].replace('pending.add(new Pending(f,text,x,y,color));', 'requestedTexts.add(new Text(text,x,y,f.width(text),f.lineHeight,color));pending.add(new Pending(f,text,x,y,color));')
STUBS[name] = STUBS[name].replace('public void enableScissor(int x,int y,int r,int b){', 'public void enableScissor(int x,int y,int r,int b){if(failClip)throw new IllegalStateException("clip acquisition");')
STUBS[name] = STUBS[name].replace('public void fill(int x,int y,int r,int b,int color){', 'public void fill(int x,int y,int r,int b,int color){requestedFills.add(new Fill(x,y,r,b,color));')
STUBS.update({
    'net/minecraft/resources/ResourceLocation.java': 'package net.minecraft.resources;public class ResourceLocation {}',
    'net/minecraft/world/level/storage/LevelSummary.java': '''package net.minecraft.world.level.storage;
public class LevelSummary {public String name;public boolean fail;public LevelSummary(String name){this.name=name;}public boolean isLifecycleExperimental(){return true;}}''',
    'net/minecraft/client/multiplayer/ServerData.java': '''package net.minecraft.client.multiplayer;
import net.minecraft.network.chat.Component;
public class ServerData {public String name,ip="test.example";public boolean fail,pinged=true;public long ping=42;public int protocol=763;public Component motd=Component.translatable("server description");public ServerData(String name){this.name=name;}}''',
    'com/eternalcraft/gripeverde/client/integration/RecentAddresses.java': '''package com.eternalcraft.gripeverde.client.integration;
public class RecentAddresses {public static java.util.List<String> list(){return java.util.List.of();}}''',
})
HARNESS = r'''import java.util.*;
import net.minecraft.client.gui.*;import net.minecraft.client.multiplayer.ServerData;
import net.minecraft.world.level.storage.LevelSummary;import net.minecraft.resources.ResourceLocation;
import com.eternalcraft.gripeverde.client.render.DiaryChrome;
public class ListRowClipHarness {
 static class FakeList {List<Object> kids=new ArrayList<>();int top=100,bottom=220;double scroll;
  List<Object> children(){return kids;}int getTop(){return top;}int getBottom(){return bottom;}
  int getRowLeft(){return 100;}int getRowWidth(){return 300;}double getScrollAmount(){return scroll;}Object getSelected(){return null;}}
 static class World {
  FakeList vanillaList=new FakeList();Font font=new Font();int width=800,rowItemHeight=36,iconsThisFrame;
  static Map<String,Long> WORLD_SIZES=new HashMap<>();
  int ledgerLeft(){return 10;}int ledgerRight(){return 790;}int numColumnRight(){return 44;}int rowStep(){return 36;}
  int rowTopAt(int index,double scroll){return 104-(int)scroll+index*36;}
  int firstVisibleRow(int count,double scroll){return 0;}
  LevelSummary summaryOf(Object entry){return (LevelSummary)entry;}
  String levelTitle(LevelSummary summary){if(summary.fail)throw new IllegalStateException("summary failed");return summary.name;}
  String levelGameMode(LevelSummary summary,boolean english){return "Survival";}
  String levelStamp(LevelSummary summary){return "25 XI 2026";}String levelFolder(LevelSummary summary){return "";}
  String formatBytes(long bytes,boolean english){return bytes+" B";}
  ResourceLocation worldIcon(String folder){return null;}
  boolean drawWorldIcon(GuiGraphics g,String folder,ResourceLocation icon,int x,int y,int size){return false;}
  __WORLD__
 }
 static class Multiplayer {
  FakeList vanillaList=new FakeList();Font font=new Font();int width=800,vanillaItemHeight=36,vanillaListY0=100,vanillaHeaderHeight;
  Object rowTopMethod=new Object();
  int rowStepNow(){return 36;}int rowTopOf(int index){return 104-(int)vanillaList.scroll+index*36;}
  ServerData extractServerDataFromEntry(Object entry){return entry instanceof ServerData data?data:null;}
  boolean isPinnedServer(ServerData data){return false;}
  ResourceLocation serverIcon(ServerData data){if(data.fail)throw new IllegalStateException("favicon failed");return new ResourceLocation();}
  void drawServerIcon(GuiGraphics g,ServerData data,ResourceLocation icon,int x,int y,int size){g.fill(x,y,x+size,y+size,0xFF000321);}
  String serverPlayers(ServerData data){return "2/10";}
  __MULTI__
 }
 static void check(boolean ok,String why){if(!ok)throw new AssertionError(why);}
 static void verify(GuiGraphics g,int bottom){
  check(g.clips.size()==1,"renderer leaked or popped caller clip");
  for(var t:g.texts)check(t.y()>=100&&t.y()+t.height()<=bottom,"deferred row text escaped viewport");
  for(var r:g.rectangles)check(r.y()>=100&&r.bottom()<=bottom,"row image escaped viewport");
 }
 static void sweep(){int cases=0;
  for(boolean multi:new boolean[]{false,true})for(int view:new int[]{1,8,14,40,120,240})for(double scroll:new double[]{0,.5,1,20.5,31,32,35.99,36,60.5,71,72,99.5}){
   GuiGraphics g=new GuiGraphics();g.enableScissor(0,0,800,600);int bottom=100+view;
   if(multi){Multiplayer s=new Multiplayer();s.vanillaList.bottom=bottom;s.vanillaList.scroll=scroll;
    for(int i=0;i<20;i++)s.vanillaList.kids.add(new ServerData("Server "+i));s.paintServerRowsInk(g,-1,-1);
   }else{World s=new World();s.vanillaList.bottom=bottom;s.vanillaList.scroll=scroll;
    for(int i=0;i<20;i++)s.vanillaList.kids.add(new LevelSummary("World "+i));s.paintWorldRowsInk(g);
   }
   verify(g,bottom);
   for(var t:g.requestedTexts)if(t.value().startsWith(multi?"Server ":"World ")){
    int index=Integer.parseInt(t.value().substring(t.value().indexOf(' ')+1));
    int expected=104-(int)scroll+index*36+(multi?3:4);
    check(t.y()==expected,"partial-row title moved to viewport instead of row: "+t.y()+" != "+expected);
   }
   int iconColor=multi?0xFF000321:0x2A6B5533;
   for(var r:g.rectangles)if(r.color()==iconColor)check(r.right()-r.x()==28,"server/world icon cropped horizontally by viewport");
   for(var r:g.requestedFills)if(r.color()==iconColor){
    check(r.right()-r.x()==28&&r.bottom()-r.y()==28,"partial row shrank/stretched image");
    int offset=multi?2:1;
    check(Math.floorMod(r.y()-(104-(int)scroll)-offset,36)==0,"partial row shifted image");
   }
   int count=g.texts.size();g.flush();check(g.texts.size()==count,"renderer left text pending after clip release");
   g.disableScissor();g.drawString(new Font(),"footer",20,10,1,false);g.flush();check(g.texts.get(g.texts.size()-1).y()==10,"row clip trapped later screen UI");cases++;
  }
  System.out.println("List row clipping: "+cases+" world/server viewport/scroll cases passed");
 }
 static void failure(boolean multi,boolean acquire){
  GuiGraphics g=new GuiGraphics();g.enableScissor(0,0,800,600);g.failClip=acquire;
  if(multi){Multiplayer s=new Multiplayer();ServerData entry=new ServerData("Server 0");entry.fail=true;s.vanillaList.kids.add(entry);s.paintServerRowsInk(g,0,0);}
  else{World s=new World();LevelSummary entry=new LevelSummary("World 0");entry.fail=true;s.vanillaList.kids.add(entry);s.paintWorldRowsInk(g);}
  check(g.clips.size()==1,"failed row painter left clip active");
  if(acquire)check(g.requestedTexts.isEmpty()&&g.requestedFills.isEmpty(),"paint continued after clip acquisition failed");
  g.failClip=false;g.disableScissor();g.drawString(new Font(),"later UI",0,0,1,false);g.flush();check(g.texts.get(g.texts.size()-1).y()==0,"later UI lost after painter failure");
 }
 static void lan(){Multiplayer s=new Multiplayer();s.vanillaList.scroll=20.5;s.vanillaList.kids.add(null);GuiGraphics g=new GuiGraphics();s.paintServerRowsInk(g,0,0);
  check(g.requestedTexts.stream().anyMatch(t->t.y()==88),"LAN title snapped to clipped row top");check(g.texts.isEmpty(),"offscreen LAN text leaked into viewport");check(g.clips.isEmpty(),"LAN row leaked clip");
 }
 static void motd(){Multiplayer s=new Multiplayer();ServerData data=new ServerData("Server 0");
  data.motd=net.minecraft.network.chat.Component.translatable("detail ".repeat(30));s.vanillaList.kids.add(data);
  GuiGraphics g=new GuiGraphics();s.paintServerRowsInk(g,0,0);
  check(g.requestedTexts.stream().filter(t->t.value().startsWith("detail")).count()==2,"stable row geometry lost second MOTD line");
 }
 public static void main(String[] args){motd();sweep();for(boolean multi:new boolean[]{false,true})for(boolean acquire:new boolean[]{false,true})failure(multi,acquire);lan();}
}
'''


class Guards(unittest.TestCase):
    def test_ci_requires_execution(self):
        for path in ('.github/workflows/build.yml', 'tools/ci/build.yml'):
            self.assertIn('python3 tools/test_list_row_clipping.py --require-java', (ROOT / path).read_text())

    def test_world_drag_resets_on_rebuild_and_remove(self):
        for sig in ('protected void init(', 'public void removed('):
            self.assertIn('this.draggingWorldScroll = false;', method(WORLD, sig))

    def test_row_painters_fail_closed_and_release_after_flush(self):
        for source, signature, graphics in ((WORLD, 'private void paintWorldRowsInk(', 'g'),
                                             (MULTI, 'private void paintServerRowsInk(', 'gfx')):
            body = method(source, signature)
            self.assertNotIn('scissored', body)
            self.assertIn(f'try {{ {graphics}.flush(); }} finally {{ {graphics}.disableScissor(); }}', body)
            self.assertNotIn('textLeft, drawTop +', body)


class Executable(unittest.TestCase):
    def test_actual_row_painters(self):
        if not shutil.which('javac') or not shutil.which('java'):
            if '--require-java' in sys.argv:
                self.fail('JDK 17 required')
            self.skipTest('JDK unavailable; executable checks required in CI')
        harness = HARNESS.replace('__WORLD__', method(WORLD, 'private void paintWorldRowsInk('))
        harness = harness.replace('__MULTI__', '\n'.join(method(MULTI, signature) for signature in (
            'private void paintServerRowsInk(', 'private static String motdText(', 'private static String serverConnectionLabel(',
            'private static int serverConnectionColor(', 'private static java.util.List<String> wrapToWidth(')))
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for name, text in dict(STUBS, **{'ListRowClipHarness.java': harness}).items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                paths.append(str(path))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', tmp, *paths], check=True, timeout=60)
            subprocess.run(['java', '-cp', tmp, 'ListRowClipHarness'], check=True, timeout=60)


if __name__ == '__main__':
    unittest.main(argv=[arg for arg in sys.argv if arg != '--require-java'])
