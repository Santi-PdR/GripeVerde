#!/usr/bin/env python3
"""Execute actual shared text fitting and four option-screen wheel handlers.
No Minecraft/font rasterization/audio device is started.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_language_screen import method

ROOT = Path(__file__).resolve().parents[1]
CLIENT = ROOT / 'src/main/java/com/eternalcraft/gripeverde/client'
SCREENS = ('DiaryChatOptionsScreen', 'DiaryOnlineOptionsScreen',
           'DiaryAccessibilityOptionsScreen', 'DiarySoundOptionsScreen')
HARNESS = r'''import net.minecraft.client.gui.Font;
import com.eternalcraft.gripeverde.client.audio.UiSounds;
public class TextWheelHarness {
 static int checks;
 static void check(boolean ok,String why){checks++;if(!ok)throw new AssertionError(why);}
 __SHORTEN__
 static String oldFit(Font f,String value,int width){
  String t=value.trim();if(t.isEmpty()||width<=0)return "";if(f.width(t)<=width)return t;
  int cut=t.length();while(cut>0&&f.width(t.substring(0,cut))>width)cut--;
  if(cut<=0)return "";int space=t.lastIndexOf(' ',cut);return t.substring(0,space>0?space:cut).trim();
 }
 static void text(){
  Font font=new Font();
  String[][] clusters={
   {"A","🎵","B"}, {"C","a","f","e\u0301","t","e","r","i","a"},
   {"👩‍💻","T","e","s","t"}, {"🇺🇾","m","o","d"}, {"👍🏽","g","o"},
   {"1️⃣","t","e","x","t"}, {"👨‍👩‍👧‍👦","m","o","d"},
   {"क्‍ष","म","त","ा"}
  };
  for(String[] parts:clusters){
   String full=String.join("",parts);
   for(int width=-2;width<=font.width(full)+4;width++){
    String fitted=shorten(font,full,width);
    check(font.width(fitted)<=Math.max(0,width),"fitted cluster too wide");
    check(full.startsWith(fitted),"fitter changed original text");
    String prefix="";boolean whole=fitted.isEmpty();
    for(String cluster:parts){prefix+=cluster;if(fitted.equals(prefix))whole=true;}
    // Java 17's grapheme implementation can divide some Indic conjuncts;
    // the emoji, flag, modifier and combining-accent cases must stay atomic.
    if(parts!=clusters[7])check(whole,"cut inside visible character: "+full+" -> "+fitted);
    check(fitted.isEmpty()||!Character.isHighSurrogate(fitted.charAt(fitted.length()-1)),"dangling surrogate");
   }
  }
  for(String value:new String[]{"", " ", "Alpha", "  Alpha Beta  ","longwordwithoutspace", "A B C", "A  B C"})
   for(int width=-2;width<200;width++)check(shorten(font,value,width).equals(oldFit(font,value,width)),"ASCII behavior changed");
  for(String space:new String[]{"\u00a0","\u2003","\u202f","\t"}){
   check(shorten(font,"Uno"+space+"dos mas",30).equals("Uno"),"Unicode word boundary lost");
   check(shorten(font,"Uno"+space+"dos mas",25).equals("Uno"),"Unicode trailing gap retained");
  }
  check(shorten(null,"abc",20).isEmpty()&&shorten(font,null,20).isEmpty(),"null fallback changed");
 }
 static class FakeList {int getTop(){return 40;}int getBottom(){return 100;}}
 static class Smooth {int calls;boolean accepts=true;double delta;boolean wheel(FakeList l,double d,double pixels){calls++;delta=d;return accepts;}}
 static class Parent {int calls;boolean mouseScrolled(double x,double y,double delta){calls++;return true;}}
 interface Handler {boolean run(double x,double y,double delta);Smooth smooth();Parent parent();void missing();}
 __HANDLERS__
 static void wheel(Handler screen){
  var smooth=screen.smooth();var parent=screen.parent();
  double[] xs={Double.NaN,Double.NEGATIVE_INFINITY,-1,10,11.99,12,13,50,107.99,108,109,200,Double.POSITIVE_INFINITY};
  double[] ys={Double.NaN,Double.NEGATIVE_INFINITY,0,39,40,41,99.99,100,101,500,Double.POSITIVE_INFINITY};
  double[] deltas={Double.NaN,Double.NEGATIVE_INFINITY,-100,-1,0,1,100,Double.POSITIVE_INFINITY};
  for(double x:xs)for(double y:ys)for(double d:deltas){
   int calls=smooth.calls,audio=UiSounds.calls;
   boolean expected=Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(d)&&d!=0&&x>=12&&x<108&&y>=40&&y<100;
   check(screen.run(x,y,d)==expected,"wheel containment invalid");
   check(smooth.calls==calls+(expected?1:0),"wheel duplicated or leaked outside parchment");
   check(parent.calls==0,"native dispatch bypasses paper bounds");
   check(UiSounds.calls==audio+(expected?1:0),"scroll sound without a valid gesture");
   if(expected)check(smooth.delta==d,"wheel direction or amount changed");
  }
  UiSounds.fail=true;check(screen.run(30,50,-1),"audio failure swallowed wheel");UiSounds.fail=false;
  smooth.accepts=false;int calls=parent.calls;check(!screen.run(30,50,-1)&&parent.calls==calls,"rejected smooth event dispatched twice");
  screen.missing();check(screen.run(30,50,-1)&&parent.calls==calls+1,"missing native list no longer delegates");
  check(!screen.run(Double.NaN,50,-1)&&parent.calls==calls+1,"invalid input reaches native path");
 }
 public static void main(String[] args){text();__RUN__ System.out.println("Shared text and 4 option wheel handlers: "+checks+" assertions passed");}
}
'''


class TextAndWheel(unittest.TestCase):
    def test_real_methods(self):
        if not shutil.which('javac') or not shutil.which('java'):
            if '--require-java' in sys.argv:
                self.fail('JDK required')
            self.skipTest('JDK unavailable')
        chrome = (CLIENT / 'render/DiaryChrome.java').read_text()
        handlers = []
        for i, name in enumerate(SCREENS):
            source = (CLIENT / f'screens/{name}.java').read_text()
            wheel = method(source, 'public boolean mouseScrolled(')
            field = 'reflectedList' if name == 'DiarySoundOptionsScreen' else 'list'
            handlers.append(f'''static class Screen{i} extends Parent implements Handler{{
                int panelX=10,panelW=100;FakeList {field}=new FakeList();Smooth smoothScroll=new Smooth();
                {wheel}
                public boolean run(double x,double y,double d){{return mouseScrolled(x,y,d);}}
                public Smooth smooth(){{return smoothScroll;}}public Parent parent(){{return this;}}
                public void missing(){{{field}=null;}}
                }}''')
        harness = HARNESS.replace('__SHORTEN__', method(chrome, 'public static String shorten(')).replace(
            '__HANDLERS__', '\n'.join(handlers)).replace('__RUN__', ''.join(f'wheel(new Screen{i}());' for i in range(len(SCREENS))))
        files = {
            'TextWheelHarness.java': harness,
            'net/minecraft/client/gui/Font.java': '''package net.minecraft.client.gui;public class Font{
public int width(String value){return value.codePoints().map(cp->Character.getType(cp)==Character.NON_SPACING_MARK||cp==0x200d||cp==0xfe0f?0:6).sum();}}''',
            'com/eternalcraft/gripeverde/client/audio/UiSounds.java': '''package com.eternalcraft.gripeverde.client.audio;
public class UiSounds{public static boolean fail;public static int calls;public static void scroll(){calls++;if(fail)throw new IllegalStateException("audio");}}''',
        }
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for name, content in files.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
                paths.append(str(path))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', tmp, *paths], check=True, timeout=60)
            subprocess.run(['java', '-cp', tmp, 'TextWheelHarness'], check=True, timeout=60)


if __name__ == '__main__':
    unittest.main(argv=[arg for arg in sys.argv if arg != '--require-java'])
