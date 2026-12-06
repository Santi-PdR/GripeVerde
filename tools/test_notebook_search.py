#!/usr/bin/env python3
"""Production search helper and search-box renderer, using fixed-width GUI doubles."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_language_screen import method

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / 'src/main/java/com/eternalcraft/gripeverde/client'
SOURCE = (P / 'screens/ChangelogScreen.java').read_text()
HARNESS = r'''import java.util.*;
import com.eternalcraft.gripeverde.client.render.NotebookSearch;
public class NotebookSearchHarness {
 static int checks;
 static void check(boolean ok,String why){checks++;if(!ok)throw new AssertionError(why);}
 static class Font{int width(String s){return s.codePointCount(0,s.length())*6;}}
 static class GuiGraphics {
  record Text(String value,int x,int y,int color){} record Rect(int x,int y,int right,int bottom){}
  List<Text> texts=new ArrayList<>();List<Rect> fills=new ArrayList<>();
  void drawString(Font f,String value,int x,int y,int color,boolean shadow){check(!shadow,"search shadowed");texts.add(new Text(value,x,y,color));}
  void fill(int x,int y,int right,int bottom,int color){fills.add(new Rect(x,y,right,bottom));}
 }
 static class DiaryTheme{static final int BRONZE=1,PAPER=2,SEPIA_LIGHT=3,INK=4;static int withAlpha(int color,int alpha){return color;}}
 static class DiaryChrome{static String fitCached(Font f,String text,int width){while(!text.isEmpty()&&f.width(text)>width)text=text.substring(0,text.offsetByCodePoints(text.length(),-1));return text;}}
 static class Notebook {
  static final int SEARCH_W=96,SEARCH_H=12;
  Font font=new Font(),countSearchFont;boolean searchOpen=true,countSearchEmpty,countSearchEnglish,english;
  StringBuilder searchText=new StringBuilder();List<Integer> searchHits=new ArrayList<>();
  String countSearchText="",lastQuery="";int countSearchHits=-1,countSearchPos=-2,countSearchW,searchHitPos=-1,boxX;
  boolean isEnglishSelected(){return english;}boolean reducedFlashes(){return true;}int searchBoxX(){return boxX;}
  __RENDER__
 }
 public static void main(String[] args){
  check(NotebookSearch.normalize("  MÚSICA  ").equals("musica"),"accent search");
  check(NotebookSearch.normalize("MU\u0301SICA").equals("musica"),"decomposed accent search");
  check(NotebookSearch.normalize(null).isEmpty(),"null normalized incorrectly");
  Font font=new Font();
  for(int width=0;width<100;width++){
   String source="música 🎵 última palabra";String tail=NotebookSearch.tail(source,width,font::width);
   check(source.endsWith(tail)&&font.width(tail)<=width,"query tail not bounded suffix");
   check(tail.isEmpty()||!Character.isLowSurrogate(tail.charAt(0)),"tail split surrogate pair");
  }
  check(NotebookSearch.status(false,0,-1,true).equals("No results"),"empty results ambiguous");
  check(NotebookSearch.status(false,0,-1,false).equals("Sin resultados"),"Spanish missing");
  Notebook notebook=new Notebook();
  for(int width:new int[]{172,240,320,480})for(boolean english:new boolean[]{false,true})
  for(String query:new String[]{"", "  ", "no coincidence", "larga consulta musical 24"}){
   notebook.english=english;notebook.boxX=width-14-96;
   notebook.searchText.setLength(0);notebook.searchText.append(query);
   GuiGraphics g=new GuiGraphics();notebook.drawSearchBox(g,0,0,width,120);
   for(var t:g.texts)check(t.x()>=0&&t.x()+font.width(t.value())<=width,"search text outside paper");
   for(var rect:g.fills)check(rect.x()>=0&&rect.right()<=width,"caret outside paper");
   if(query.isBlank())check(g.texts.stream().anyMatch(t->t.value().startsWith(english?"Type":"Escribe")),"open empty search lacks prompt");
   else {
    String shown=NotebookSearch.tail(query,86,font::width);
    check(g.texts.stream().anyMatch(t->t.value().equals(shown)),"renderer not showing query tail");
    check(g.texts.get(0).value().startsWith(english?"No":"Sin"),"renderer missing no-results status");
   }
  }
  notebook.english=false;notebook.searchText.setLength(0);notebook.searchText.append("x");
  GuiGraphics es=new GuiGraphics();notebook.drawSearchBox(es,0,0,480,120);
  notebook.english=true;GuiGraphics en=new GuiGraphics();notebook.drawSearchBox(en,0,0,480,120);
  check(!es.texts.get(0).value().equals(en.texts.get(0).value()),"status language cache stale");
  notebook.searchHits.add(1);notebook.searchHits.add(4);notebook.searchHitPos=1;
  GuiGraphics hit=new GuiGraphics();notebook.drawSearchBox(hit,0,0,480,120);
  check(hit.texts.get(0).value().equals("2/2"),"hit count lost");
  System.out.println("Notebook search: "+checks+" assertions passed");
 }
}
'''


class NotebookSearchTests(unittest.TestCase):
    def test_renderer_and_helper(self):
        if not shutil.which('java') or not shutil.which('javac'):
            if '--require-java' in sys.argv:
                self.fail('JDK required')
            self.skipTest('JDK unavailable')
        files = {
            'NotebookSearchHarness.java': HARNESS.replace('__RENDER__', method(SOURCE, 'private void drawSearchBox(')),
            'com/eternalcraft/gripeverde/client/render/NotebookSearch.java': (P / 'render/NotebookSearch.java').read_text(),
            'com/eternalcraft/gripeverde/client/render/PaperTexture.java': 'package com.eternalcraft.gripeverde.client.render;public class PaperTexture{public static void drawWornBorder(Object g,int x,int y,int w,int h,int color,int seed){}}',
        }
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for name, text in files.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                paths.append(str(path))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', tmp, *paths], check=True, timeout=60)
            subprocess.run(['java', '-cp', tmp, 'NotebookSearchHarness'], check=True, timeout=30)


if __name__ == '__main__':
    unittest.main(argv=[sys.argv[0]])
