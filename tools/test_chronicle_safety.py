#!/usr/bin/env python3
"""Execute real chronicle layout, init, pointer, search and keyboard methods.
Layout/model/font/audio are doubles; full native rendering/resource IO not run.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_language_screen import method

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / 'src/main/java/com/eternalcraft/gripeverde/client/screens/ChangelogScreen.java').read_text()
HARNESS = r'''import com.eternalcraft.gripeverde.client.render.NotebookSearch;import java.util.*;import java.io.*;import java.nio.charset.StandardCharsets;
public class ChronicleSafetyHarness {
 static final int PANEL_MX=56,PANEL_TOP=34,PANEL_BOT=54,PAD_X=18,PAD_Y=30,CLOSE_W=130,CLOSE_H=28,SCROLL_SPD=28,SEARCH_W=96,SEARCH_H=12,SEARCH_MAX=24,INDEX_LINE_H=14;
 static class Font{int scale;int splits;Font(int scale){this.scale=scale;}List<FormattedCharSequence> split(Component c,int w){splits++;return List.of(new FormattedCharSequence(c.getString()+scale));}}
 record FormattedCharSequence(String value){}
 record Component(String text){static Component literal(String s){return new Component(s);}static Component translatable(String s){return literal(s);}String getString(){return text;}}
 static class SlimButton{int x,y,w,h;Runnable action;SlimButton(int x,int y,int w,int h,Component c,Runnable r){this.x=x;this.y=y;this.w=w;this.h=h;action=r;}}
 record ResourceLocation(String namespace,String path){}
 static class Resources{boolean fail;int closed;Map<String,String> documents;Set<String> broken=new HashSet<>();List<String> opened=new ArrayList<>();
  InputStream open(ResourceLocation location)throws IOException{opened.add(location.path());
   if(documents!=null&&!documents.containsKey(location.path()))throw new FileNotFoundException(location.path());
   String text=documents==null?"first line\nsecond line\n":documents.get(location.path());
   return new InputStream(){byte[] data=text.getBytes(StandardCharsets.UTF_8);int pos;
   public int read()throws IOException{if((fail||broken.contains(location.path()))&&pos>=11)throw new IOException("broken resource read");return pos<data.length?data[pos++]:-1;}
   public void close(){closed++;}};}}
 static class LanguageManager{String selected="en_us";String getSelected(){return selected;}}
 static class Minecraft{static Minecraft instance;static Minecraft getInstance(){return instance;}LanguageManager language=new LanguageManager();LanguageManager getLanguageManager(){return language;}Object screen;Resources resources=new Resources();Resources getResourceManager(){return resources;}void setScreen(Object s){screen=s;}}
 static class Screen{
  int width=480,height=360;Font font=new Font(1);Minecraft minecraft=new Minecraft();List<SlimButton> buttons=new ArrayList<>();
  void clearWidgets(){buttons.clear();}void addRenderableWidget(SlimButton b){buttons.add(b);}
  void removed(){}boolean mouseClicked(double x,double y,int b){return false;}boolean mouseDragged(double x,double y,int b,double dx,double dy){return false;}
  boolean mouseReleased(double x,double y,int b){return false;}boolean mouseScrolled(double x,double y,double d){return false;}boolean charTyped(char c,int mods){return false;}boolean keyPressed(int k,int scan,int mods){return false;}
 }
 static class GLFW{static final int GLFW_KEY_ESCAPE=256,GLFW_KEY_ENTER=257,GLFW_KEY_KP_ENTER=335,GLFW_KEY_BACKSPACE=259,GLFW_KEY_SLASH=47,
  GLFW_KEY_UP=265,GLFW_KEY_DOWN=264,GLFW_KEY_PAGE_UP=266,GLFW_KEY_PAGE_DOWN=267,GLFW_KEY_HOME=268,GLFW_KEY_END=269;}
 static class DiaryChrome{static boolean overAnyWidget(Object s,double x,double y){return false;}}
 enum LT{GAP,SEPARATOR,TEXT}
 static class Row{LT type=LT.TEXT;String text="needle text";}
 __WRAP__
 static class ChangelogScreen extends Screen {
  final Screen parent;final boolean diaryMode;boolean initialized,paperSoundDone,draggingScrollbar,loadError,indexOpen,penActive,searchOpen,searchWasOpen;
  double smoothScrollY,targetScrollY,scrollbarGrabY;int scrollY,maxScroll,openedAtScrollY,wordCount=-1,indexScroll,lastContentW=-1,rowHeightCacheW=-1,searchHitPos=-1,scrollBeforeSearch=-1;
  Font rowHeightFont;int[] rowHeightCache=new int[0];long lastScrollSoundMs;
  List<Row> rows=new ArrayList<>(),freshRows=new ArrayList<>();Row newVersionRow;
  StringBuilder searchText=new StringBuilder();List<Integer> searchHits=new ArrayList<>();
  static int lastScrollY,lastVersionsScrollY;static String lastQuery="";int freshJumps,selected=-1;
  int[] diarySectionLabels=new int[]{1},indexRowSection={0,1,2,3,4};boolean[] indexRowIsMonth={false,false,false,false,false};
  ChangelogScreen(Screen parent,boolean diary){this.parent=parent;this.diaryMode=diary;}
  static Row parseLine(String text){Row row=new Row();row.text=text;return row;}
  void loadAndParse(){for(int i=0;i<100;i++)rows.add(new Row());}
  void jumpToFreshVersion(){freshJumps++;}void buildDiarySections(){}int rowHeight(Row row,int w){return 10*font.scale;}
  boolean isEnglishSelected(){return false;}boolean hasShiftDown(){return false;}
  int indexX(){return 100;}int indexY(){return 90;}int indexWidth(){return 180;}int indexHeight(){return 98;}
  int indexVisibleRows(){return 5;}int indexMaxScroll(){return 10;}int indexClampedScroll(){return Math.max(0,Math.min(10,indexScroll));}int indexRowsTotal(){return 5;}
  boolean overIndex(double x,double y){return x>=100&&x<280&&y>=90&&y<188;}
  void jumpToDiarySection(int row){selected=row;indexOpen=false;}void toggleIndex(){indexOpen=!indexOpen;}
  __METHODS__
 }
 static void check(boolean ok,String reason){if(!ok)throw new AssertionError(reason);}
 static ChangelogScreen screen(int w,int h,boolean diary){var s=new ChangelogScreen(new Screen(),diary);s.width=w;s.height=h;s.init();return s;}
 static void geometry(){int cases=0;
  for(boolean diary:new boolean[]{false,true})for(int w:new int[]{240,280,320,400,480,640,854})for(int h:new int[]{180,200,220,240,300,480}){
   var s=screen(w,h,diary);
   if(diary&&s.panelW()>=172)check(s.buttons.size()==3,"narrow diary lost Versions/Index access");
   int bodyBottom=s.contentY()+s.contentH(),footTop=s.panelY()+s.panelH()-20;
   check(bodyBottom<=footTop-3,"body overlaps footer");
   for(var b:s.buttons){check(b.x>=0&&b.y>=0&&b.x+b.w<=w&&b.y+b.h<=h,"chronicle control outside screen");
    check(b.y>=s.panelY()+s.panelH()||b.y>s.panelY()+s.panelH()-19+SEARCH_H,"footer control overlaps search/paper");
    for(var other:s.buttons)if(other!=b)check(!(b.x<other.x+other.w&&b.x+b.w>other.x&&b.y<other.y+other.h&&b.y+b.h>other.y),"chronicle buttons overlap");
   }
   s.setScrollTarget(400,true);s.init();check(s.scrollY==Math.min(400,s.maxScroll),"resize lost current reading position");check(s.freshJumps==1,"resize replayed first-open effects");cases++;
  }
  System.out.println("Chronicle: "+cases+" diary/technical viewport geometries passed");
 }
 static void scroll(){int cases=0;
  for(int height:new int[]{1,8,20,50,90,200})for(int max:new int[]{1,10,999,Integer.MAX_VALUE})for(double fraction:new double[]{0,.25,.5,.75,1}){
   var s=screen(480,240,false);s.height=height+(height<116?124:158);s.maxScroll=max;s.setScrollTarget(max*fraction,true);
   int th=s.scrollbarHeight(),top=s.scrollbarTop(),travel=s.contentH()-th;
   check(th>=0&&th<=s.contentH(),"scroll thumb outside track");double y=top+th*.3;double x=s.panelX()+s.panelW()-5;
   int before=s.scrollY;s.mouseClicked(x,y,0);check(s.draggingScrollbar&&s.scrollY==before,"thumb grab jumped");
   s.mouseDragged(x,y,1,0,0);check(s.scrollY==before,"right drag moved held left thumb");
   s.mouseReleased(x,y,1);check(s.draggingScrollbar,"right release ended left drag");
   if(travel>0){s.mouseDragged(x,999999,0,0,0);check(s.scrollY==max,"drag below track not clamped");s.mouseDragged(x,-999999,0,0,0);check(s.scrollY==0,"drag above track not clamped");}
   s.mouseReleased(x,y,0);check(!s.draggingScrollbar,"left release did not end drag");
   s.draggingScrollbar=true;s.removed();check(!s.draggingScrollbar,"removal retained pointer capture");cases++;
  }
  System.out.println("Chronicle: "+cases+" thumb/scroll/drag boundary cases passed");
 }
 static void searchAndModal(){var s=screen(480,360,true);s.setScrollTarget(400,true);
  s.mouseClicked(s.searchBoxX()+1,s.panelY()+s.panelH()-18,0);check(s.searchOpen&&s.searchWasOpen&&s.scrollBeforeSearch==400,"mouse search did not remember reader position");
  s.charTyped('n',0);s.setScrollTarget(0,true);s.keyPressed(GLFW.GLFW_KEY_ESCAPE,0,0);check(!s.searchOpen&&s.scrollY==400,"closing mouse search did not restore reading position");
  s.indexOpen=true;s.searchOpen=true;s.searchText.append("text");int before=s.scrollY;
  s.charTyped('a',0);s.keyPressed(GLFW.GLFW_KEY_BACKSPACE,0,0);check(s.searchText.toString().equals("text"),"modal index allowed hidden search editing");
  s.keyPressed(GLFW.GLFW_KEY_DOWN,0,0);check(s.indexScroll==1&&s.scrollY==before,"index key scrolled background");
  s.mouseScrolled(110,130,-1);check(s.scrollY==before&&s.indexScroll==3,"index wheel scrolled background");
  check(s.indexRowAt(110,117,0,0,0,0)==-1,"index header selected first row");check(s.indexRowAt(110,118,0,0,0,0)>=0,"first index row missing");
  s.mouseClicked(s.searchBoxX()+1,s.panelY()+s.panelH()-18,0);check(!s.indexOpen&&s.scrollY==before,"outside modal click activated background");
  s.indexOpen=true;s.keyPressed(GLFW.GLFW_KEY_ESCAPE,0,0);check(!s.indexOpen&&s.searchOpen,"Escape closed underlying search before index");
  s.setScrollTarget(355,true);s.onClose();check(s.minecraft.screen==s.parent,"close did not return to parent");
  var technical=screen(480,360,false);technical.setScrollTarget(22,true);technical.onClose();
  check(ChangelogScreen.lastScrollY==355&&ChangelogScreen.lastVersionsScrollY==22,"diary/version remembered positions mixed");
 }
 static void newReaderCases(){
  var s=screen(480,360,true);s.setScrollTarget(300,true);int before=s.scrollY;
  check(!s.mouseScrolled(0,0,-1)&&s.targetScrollY==before,"wheel outside page moved reading position");
  for(double d:new double[]{0,Double.NaN,Double.POSITIVE_INFINITY})check(!s.mouseScrolled(s.contentX()+1,s.contentY()+1,d),"invalid wheel consumed");
  check(!s.mouseScrolled(Double.NaN,s.contentY()+1,-1),"invalid pointer consumed");
  s.mouseScrolled(s.contentX()+1,s.contentY()+1,-1);check(s.targetScrollY>before,"body wheel stopped working");
  s.indexOpen=true;int index=s.indexScroll;s.mouseScrolled(0,0,-1);check(s.indexScroll==index,"wheel outside modal changed index");
  s.mouseClicked(0,0,1);check(s.indexOpen,"secondary modal click closed index");
  s.mouseScrolled(110,130,-1);check(s.indexScroll>index,"index body wheel no longer works");
  s.indexOpen=false;s.searchOpen=true;double pos=s.targetScrollY;
  for(int key:new int[]{GLFW.GLFW_KEY_UP,GLFW.GLFW_KEY_DOWN,GLFW.GLFW_KEY_PAGE_UP,GLFW.GLFW_KEY_PAGE_DOWN,GLFW.GLFW_KEY_HOME,GLFW.GLFW_KEY_END}){
   s.keyPressed(key,0,0);check(s.targetScrollY==pos,"editing query navigated document");
  }
  s.rows.get(0).text="Música y cuarentena";s.searchText.setLength(0);s.searchText.append("MUSICA");s.searchRecalc();
  check(s.searchHits.equals(List.of(0)),"accent/case independent search failed");
  s.searchText.setLength(0);s.searchText.append("   ");s.searchRecalc();check(s.searchHits.isEmpty(),"blank query selects every row");
  s.searchOpen=false;s.indexOpen=false;s.setScrollTarget(100,true);s.lastScrollSoundMs=0;
  int sounds=com.eternalcraft.gripeverde.client.audio.UiSounds.scrolls;
  net.minecraft.Util.now=1000;s.mouseScrolled(s.contentX()+1,s.contentY()+1,-1);
  check(com.eternalcraft.gripeverde.client.audio.UiSounds.scrolls==sounds+1,"first wheel silent");
  net.minecraft.Util.now=1100;s.scrollByWithSound(10);check(com.eternalcraft.gripeverde.client.audio.UiSounds.scrolls==sounds+1,"keyboard/wheel use different throttle clocks");
  net.minecraft.Util.now=1400;s.scrollByWithSound(10);check(com.eternalcraft.gripeverde.client.audio.UiSounds.scrolls==sounds+2,"monotonic scroll feedback stuck");
  System.out.println("Chronicle: new wheel/modal/query regressions passed");
 }
 static void fonts(){WrapCache cache=new WrapCache();Font a=new Font(1),b=new Font(2);var old=cache.of(a,"text",80);check(cache.of(a,"text",80)==old&&a.splits==1,"wrap cache missed");check(cache.of(b,"text",80)!=old&&b.splits==1,"wrap cache reused different font");
  var s=screen(480,360,false);int oldHeight=s.contentTotalH;s.font=b;s.recalcMaxScroll();check(s.contentTotalH==oldHeight*2,"height cache reused different font");}
 static void resources(){var s=screen(480,360,false);s.rows.clear();s.minecraft.resources.fail=true;
  check(!s.tryLoad("es_uy"),"broken document read succeeded");check(s.rows.isEmpty(),"partial localized rows polluted fallback");check(s.minecraft.resources.closed>0,"failed input leaked reader");
  s.minecraft.resources.fail=false;check(s.tryLoad("en_us")&&s.rows.size()==2,"fallback did not commit exactly the complete document");
 }
 static void localeFallback(){
  var s=screen(480,360,false);s.rows.clear();Minecraft.instance=s.minecraft;
  var r=s.minecraft.resources;r.documents=new HashMap<>();
  r.documents.put("changelog/es_es.md","shared spanish");r.documents.put("changelog/en_us.md","english");
  for(String locale:List.of("es_uy","es_mx","es_ar","es_419","es_es")){
   s.rows.clear();r.opened.clear();s.minecraft.language.selected=locale;s.loadResources();
   check(!s.loadError&&s.rows.get(0).text.equals("shared spanish"),"lost Spanish fallback for "+locale);
   check(r.opened.get(0).equals("changelog/"+locale+".md"),"regional override not tried first");
  }
  s.minecraft.language.selected="es_uy";r.documents.put("changelog/es_uy.md","regional pack");
  s.rows.clear();s.loadResources();check(s.rows.get(0).text.equals("regional pack"),"resource pack overridden by canonical");
  r.broken.add("changelog/es_uy.md");r.documents.put("changelog/es_uy.md","first line\nsecond line\n");
  s.rows.clear();s.loadResources();check(s.rows.size()==1&&s.rows.get(0).text.equals("shared spanish"),"broken regional document polluted fallback");
  r.documents.clear();s.rows.clear();s.loadResources();check(s.loadError&&s.rows.isEmpty(),"missing documents not reported");
  r.documents.put("changelog/en_us.md","recovered");s.loadResources();check(!s.loadError&&s.rows.get(0).text.equals("recovered"),"successful reload retained error");
  check(ChangelogLocales.candidates(null).equals(List.of("en_us")),"null language");
  check(ChangelogLocales.candidates("en_us").equals(List.of("en_us")),"duplicate fallback");
  check(ChangelogLocales.candidates("fr_fr").equals(List.of("fr_fr","en_us")),"unknown locale fallback");
 }
 public static void main(String[] args){geometry();scroll();searchAndModal();newReaderCases();fonts();resources();localeFallback();}
}'''
# Field used by the real recalc method.
HARNESS = HARNESS.replace('int scrollY,maxScroll,', 'int contentTotalH,scrollY,maxScroll,')
METHODS = ('private boolean tryLoad(', 'protected void init(', 'private int panelMx(', 'private int panelX(', 'private int panelY(', 'private int panelW(',
           'private boolean stackedFooter(', 'private int panelH(', 'private int contentX(', 'private int contentY(',
           'private int contentW(', 'private int contentH(', 'private void ensureRowHeights(', 'private int heightAt(',
           'private void recalcMaxScroll(', 'private void clampScroll(', 'private void setScrollTarget(',
           'private void scrollToTopOrBottom(', 'private void scrollByWithSound(', 'private void scrollBy(', 'private int scrollbarHeight(',
           'private int scrollbarTop(', 'private boolean overScrollbar(', 'private void setScrollFromMouse(',
           'private boolean overFolio(', 'private int searchBoxX(', 'private boolean overSearchBox(',
           'private void openSearchWithLastQuery(', 'private void closeSearch(', 'private void searchRecalc(',
           'private void jumpToHit(', 'private int indexRowAt(', 'public boolean mouseClicked(',
           'public boolean mouseDragged(', 'public boolean mouseReleased(', 'public boolean mouseScrolled(',
           'public boolean charTyped(', 'public boolean keyPressed(', 'public void onClose(', 'public void removed(')


class Wiring(unittest.TestCase):
    def test_render_flushes_under_finally(self):
        body = method(SOURCE, 'public void render(')
        self.assertIn('try { g.flush(); } finally { g.disableScissor(); }', body)
        self.assertIn('int th  = scrollbarHeight();', body)
        self.assertIn('int ty2 = scrollbarTop();', body)

    def test_ci_requires_execution(self):
        for name in ('.github/workflows/build.yml', 'tools/ci/build.yml'):
            self.assertIn('python3 tools/test_chronicle_safety.py --require-java', (ROOT / name).read_text())


class Executable(unittest.TestCase):
    def test_chronicle_methods(self):
        if not shutil.which('javac') or not shutil.which('java'):
            if '--require-java' in sys.argv:
                self.fail('JDK 17 required')
            self.skipTest('JDK unavailable; CI requires these scenarios')
        harness = HARNESS.replace('__METHODS__', '\n'.join(method(SOURCE, sig) for sig in METHODS))
        harness = harness.replace('__WRAP__', method(SOURCE, 'private static final class WrapCache'))
        loader = method(SOURCE, 'private void loadAndParse(').replace('loadAndParse()', 'loadResources()')
        harness = harness.replace('  void jumpToFreshVersion()', loader + '\n  void jumpToFreshVersion()')
        locales = (ROOT / 'src/main/java/com/eternalcraft/gripeverde/client/screens/ChangelogLocales.java').read_text()
        # Compile the actual helper, sharing imports with this default-package harness.
        helper = locales[locales.index('/**'):].replace('Locale.ROOT', 'java.util.Locale.ROOT')
        harness += '\n' + helper
        files = {
            'com/eternalcraft/gripeverde/client/render/NotebookSearch.java': (ROOT / 'src/main/java/com/eternalcraft/gripeverde/client/render/NotebookSearch.java').read_text(),
            'net/minecraft/Util.java': 'package net.minecraft;public class Util{public static long now=1000;public static long getMillis(){return now;}}',
            'ChronicleSafetyHarness.java': harness,
            'com/eternalcraft/gripeverde/client/audio/UiSounds.java': 'package com.eternalcraft.gripeverde.client.audio;public class UiSounds {public static void open(){}public static void back(){}public static int scrolls;public static void scroll(){scrolls++;}}',
            'com/eternalcraft/gripeverde/client/render/QuarantineSceneRenderer.java': 'package com.eternalcraft.gripeverde.client.render;public class QuarantineSceneRenderer {public static boolean hasActiveWorld(){return false;}}',
        }
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for name, text in files.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                paths.append(str(path))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', tmp, *paths], check=True, timeout=60)
            subprocess.run(['java', '-cp', tmp, 'ChronicleSafetyHarness'], check=True, timeout=60)


if __name__ == '__main__':
    unittest.main(argv=[a for a in sys.argv if a != '--require-java'])
