#!/usr/bin/env python3
"""Execute production mod detail renderer, metadata reads, wrapping and pointer handling.
Uses GUI doubles; does not launch Forge/Minecraft or follow mod links.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_language_screen import method
from test_public_candidate import STUBS as PUBLIC, P

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / ('src/main/java/'+P+'client/screens/DiaryModListScreen.java')).read_text()
SIGNATURES = ('private void drawInfoPage(', 'private Object resolveDetailEntry(', 'private int infoPanelLeft(',
              'private int detailVisibleLines(', 'private int detailMaxScroll(', 'private int detailThumbHeight(',
              'private int detailThumbTop(', 'private boolean overDetails(', 'private void dragDetailsTo(',
              'public boolean mouseScrolled(', 'public boolean mouseClicked(', 'public boolean mouseDragged(',
              'public boolean mouseReleased(', 'public void removed(', 'private java.util.List<String> wrapText(',
              'private String ellipsizeTo(', 'private static String infoText(', 'private static String stripCodes(')
HARNESS = r'''import java.util.*;
import net.minecraft.client.gui.*;
import com.eternalcraft.gripeverde.client.lore.Discoveries;
public class ModDetailsHarness {
 static int checks;
 static void check(boolean ok,String why){checks++;if(!ok)throw new AssertionError(why);}
 public static class Info{
  String id,name,description,version="1.2.3";
  Info(String id,String description){this.id=id;this.name="Long readable mod name "+id;this.description=description;}
  public String getModId(){return id;}public String getDisplayName(){return name;}
  public String getDescription(){return description;}public String getVersion(){return version;}
 }
 public static class Entry{Info info;Entry(Info info){this.info=info;}public Info getInfo(){return info;}}
 static class FakeList{
  List<Object> kids=new ArrayList<>();Object selected;
  List<Object> children(){return kids;}Object getSelected(){return selected;}
  int getRowLeft(){return 60;}int getRowWidth(){return 180;}
 }
 static class Parent{
  boolean mouseScrolled(double x,double y,double d){return false;}
  boolean mouseClicked(double x,double y,int b){return false;}
  boolean mouseDragged(double x,double y,int b,double dx,double dy){return false;}
  boolean mouseReleased(double x,double y,int b){return false;}
  void removed(){}
 }
 static class Mods extends Parent{
  FakeList list=new FakeList();Font font=new Font();int width,height,footerTop;
  Object hoveredEntry,detailEntry;Font detailFont;String detailSource="";int detailWidth=-1;
  List<String> detailLines=new ArrayList<>();int detailScroll,detailLeft,detailRight,detailTop,detailBottom;
  boolean detailsActive,draggingDetails;double detailsGrab;
  String infoAuthors(String id){return "Author One, Author Two, Author Three";}
  __METHODS__
 }
 static class FailingBody extends GuiGraphics{
  @Override public void drawString(Font f,String text,int x,int y,int color,boolean shadow){
   if(color==0xFF2A1C10)throw new IllegalStateException("body");super.drawString(f,text,x,y,color,shadow);
  }
 }
 static String description="First paragraph with metadata details. ".repeat(60)+"\n\nSecond paragraph "+"🎵".repeat(80)+"\nFINAL_SENTINEL";
 static Mods create(int width,int height,int lineHeight){
  Mods m=new Mods();m.width=width;m.height=height;m.footerTop=height-45;m.font.lineHeight=lineHeight;
  var e=new Entry(new Info("examplemod",description));m.list.kids.add(e);m.list.selected=e;return m;
 }
 public static void main(String[] args){
  int layouts=0;
  for(boolean english:new boolean[]{false,true})for(int width:new int[]{320,480,854})for(int height:new int[]{180,240,480})for(int lineHeight:new int[]{9,12}){
   Discoveries.english=english;Mods m=create(width,height,lineHeight);
   GuiGraphics g=new GuiGraphics();g.enableScissor(0,0,width,height);m.drawInfoPage(g);g.flush();
   check(m.detailsActive&&g.clips.size()==1,"detail clip or interaction activation broken");
   check(m.detailLines.size()>20,"detail still truncates at twenty lines");
   check(m.detailLines.get(m.detailLines.size()-1).contains("SENTINEL"),"final metadata lost");
   check(m.detailLines.contains(""),"description paragraph breaks removed");
   for(String line:m.detailLines){
    check(m.font.width(line)<=m.detailWidth,"detail line too wide");
    check(line.isEmpty()||!Character.isLowSurrogate(line.charAt(0)),"wrap split Unicode character");
    check(line.isEmpty()||!Character.isHighSurrogate(line.charAt(line.length()-1)),"wrap split trailing Unicode character");
   }
   for(var text:g.texts){
    check(text.x()>=0&&text.x()+text.width()<=width&&text.y()>=0&&text.y()+text.height()<=m.footerTop,"mod text outside page or over footer");
    if(text.color()==0xFF2A1C10)check(text.y()>=m.detailTop&&text.y()+text.height()<=m.detailBottom,"body entered heading or footer");
   }
   check(g.rectangles.stream().anyMatch(r->r.color()==0x306B5533),"detail rail missing");
   int x=m.detailLeft+1,y=m.detailTop+1;
   check(!m.mouseScrolled(0,y,-1),"details stole wheel outside column");
   for(double delta:new double[]{0,Double.NaN,Double.POSITIVE_INFINITY})check(!m.mouseScrolled(x,y,delta),"invalid delta consumed");
   check(m.mouseScrolled(x,y,-1)&&m.detailScroll==3,"body wheel did not move three lines");
   m.drawInfoPage(new GuiGraphics());check(m.detailScroll==3,"unchanged render reset scroll");
   m.detailScroll=0;
   int rail=m.detailRight-2,top=m.detailTop,thumb=m.detailThumbHeight();
   check(!m.mouseClicked(rail,top,1),"secondary click grabbed rail");
   check(m.mouseClicked(rail,top+thumb/2.0,0)&&m.draggingDetails&&m.detailScroll==0,"thumb grab jumped");
   m.mouseDragged(-100,m.detailBottom+1000,0,0,1000);check(m.detailScroll==m.detailMaxScroll(),"drag bottom clamp failed");
   check(m.detailThumbTop()+m.detailThumbHeight()==m.detailBottom,"thumb cannot reach end");
   m.mouseDragged(rail,Double.NaN,0,0,0);check(m.detailScroll==m.detailMaxScroll(),"invalid drag poisoned position");
   GuiGraphics end=new GuiGraphics();m.drawInfoPage(end);end.flush();
   check(end.texts.stream().anyMatch(t->t.value().contains("SENTINEL")),"last description line not reachable");
   check(!m.mouseReleased(rail,top,1)&&m.draggingDetails,"secondary release stole grab");
   check(m.mouseReleased(rail,top,0)&&!m.draggingDetails,"primary release retained grab");
   m.mouseClicked(rail,top,0);check(m.detailScroll<m.detailMaxScroll(),"track click did not seek");
   var replacement=new Entry(new Info("anothermod","New description"));m.list.kids.add(replacement);m.list.selected=replacement;
   check(!m.mouseScrolled(x,y,-1),"stale geometry intercepted new selection");
   m.drawInfoPage(new GuiGraphics());check(m.detailScroll==0&&!m.draggingDetails,"new mod inherited scroll or grab");
   m.list.kids.clear();m.hoveredEntry=replacement; // Native selection may remain stale after filtering.
   GuiGraphics empty=new GuiGraphics();m.drawInfoPage(empty);empty.flush();
   check(!m.detailsActive&&m.resolveDetailEntry()==null,"empty filter retained stale mod");
   check(empty.texts.stream().anyMatch(t->t.value().startsWith(english?"No mods":"Sin mods")),"empty filter unexplained");
   m.removed();check(!m.draggingDetails&&!m.detailsActive,"removed screen retained input");
   layouts++;
  }
  Mods m=create(480,360,9);m.list.selected=new Entry(new Info("stale","Stale"));check(m.resolveDetailEntry()==m.list.kids.get(0),"stale selection not rejected");
  ((Entry)m.list.kids.get(0)).info.description="";
  m.drawInfoPage(new GuiGraphics());check(m.detailSource.contains(Discoveries.english?"No description":"no incluye"),"missing description unexplained");
  for(boolean clip:new boolean[]{false,true}){
   GuiGraphics broken=clip?new GuiGraphics():new FailingBody();broken.enableScissor(0,0,480,360);broken.failClip=clip;
   try{m.drawInfoPage(broken);throw new AssertionError("failure not injected");}catch(IllegalStateException expected){}
   check(broken.clips.size()==1&&!m.detailsActive,"failed render leaked clip or active invisible region");
  }
  m=create(480,360,9);m.drawInfoPage(new GuiGraphics());m.draggingDetails=true;m.detailsActive=false;
  check(!m.mouseDragged(m.detailRight,999,0,0,99)&&!m.draggingDetails,"invisible details kept pointer capture");
  m.footerTop=70;GuiGraphics shortPage=new GuiGraphics();m.drawInfoPage(shortPage);
  check(shortPage.texts.isEmpty()&&!m.detailsActive,"short detail sheet overlaps footer");
  System.out.println("Mod details: "+layouts+" layouts and "+checks+" assertions passed");
 }
}
'''


class ModDetails(unittest.TestCase):
    def test_lifecycle_and_hover_wiring(self):
        self.assertIn('this.draggingDetails = false;', method(SOURCE, 'public void init('))
        self.assertIn('this.hoveredEntry = null;', method(SOURCE, 'public void render('))
        rows = method(SOURCE, 'private void paintRowsInk(')
        self.assertIn('mouseX >= left && mouseX < left + width', rows)
        self.assertIn('LedgerRowAccent.draw(', rows)

    def test_real_details_methods(self):
        if not shutil.which('javac') or not shutil.which('java'):
            if '--require-java' in sys.argv:
                self.fail('JDK required')
            self.skipTest('JDK unavailable')
        keys = ['net/minecraft/client/gui/Font.java', 'net/minecraft/client/gui/GuiGraphics.java',
                P+'client/lore/Discoveries.java', P+'client/render/DiaryChrome.java', P+'client/render/PaperTexture.java']
        files = {key: PUBLIC[key] for key in keys}
        files[P+'client/render/PaperTexture.java'] = files[P+'client/render/PaperTexture.java'].replace('enum PaperKind{OFFICIAL}', 'enum PaperKind{OFFICIAL,LEDGER}')
        files['ModDetailsHarness.java'] = HARNESS.replace('__METHODS__', '\n'.join(method(SOURCE, sig) for sig in SIGNATURES))
        # DiaryChrome's other no-op helpers mention these GUI types.
        files['net/minecraft/client/gui/components/AbstractSelectionList.java'] = PUBLIC['net/minecraft/client/gui/components/AbstractSelectionList.java']
        files['net/minecraft/client/gui/components/AbstractWidget.java'] = PUBLIC['net/minecraft/client/gui/components/AbstractWidget.java']
        files['net/minecraft/client/gui/components/Tooltip.java'] = PUBLIC['net/minecraft/client/gui/components/Tooltip.java']
        files['net/minecraft/client/gui/components/Renderable.java'] = PUBLIC['net/minecraft/client/gui/components/Renderable.java']
        files['net/minecraft/network/chat/Component.java'] = PUBLIC['net/minecraft/network/chat/Component.java']
        files['net/minecraft/client/gui/screens/Screen.java'] = 'package net.minecraft.client.gui.screens;public class Screen{public java.util.List<Object> renderables=new java.util.ArrayList<>();}'
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for name, text in files.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                paths.append(str(path))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', tmp, *paths], check=True, timeout=60)
            subprocess.run(['java', '-cp', tmp, 'ModDetailsHarness'], check=True, timeout=60)


if __name__ == '__main__':
    unittest.main(argv=[sys.argv[0]])
