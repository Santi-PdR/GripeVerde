#!/usr/bin/env python3
"""Actual dispatch init/resize/input and language type-ahead methods with doubles.
No native Screen traversal, GPU, OS input or real language resource reload.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_language_screen import method

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / 'src/main/java/com/eternalcraft/gripeverde/client/screens'
DISPATCH = (P / 'DiaryDispatchScreen.java').read_text()
LANGUAGE = (P / 'DiaryLanguageScreen.java').read_text()
STUBS = {
 'com/eternalcraft/gripeverde/client/audio/UiSounds.java': 'package com.eternalcraft.gripeverde.client.audio;public class UiSounds{public static void open(){}}',
}
DISPATCH_HARNESS = r'''import java.util.*;import java.util.function.*;
public class DispatchNavigationHarness{
 static class Component{String value;Component(String v){value=v;}static Component literal(String s){return new Component(s);}static Component translatable(String s,Object...args){return literal(s);}String getString(){return value;}}
 static class Font{int width(String s){return s.length();}}
 static class Minecraft{}
 static class Util{static long getMillis(){return 10000;}}
 static class Tooltip{static Tooltip create(Component c){return new Tooltip();}}
 static class Widget{int x,y,w,h;Widget(int x,int y,int w,int h){this.x=x;this.y=y;this.w=w;this.h=h;}}
 static class DiaryButton extends Widget{enum Icon{DOOR,NONE}enum Variant{SECONDARY}DiaryButton(int x,int y,int w,int h,Component c,Icon i,Variant v,Runnable r){super(x,y,w,h);}DiaryButton noEllipsis(){return this;}}
 static class SlimButton extends Widget{enum Icon{DISPATCH_NOTE}SlimButton(int x,int y,int w,int h,Component c,Runnable r){super(x,y,w,h);}SlimButton withIcon(Icon i){return this;}void setTooltip(Tooltip t){}}
 static class DiaryTextField extends Widget{
  String value="";int cursor,highlight;Consumer<String> responder;
  record EditingState(String value,int cursor,int highlight){}
  DiaryTextField(Font f,int x,int y,int w,int h,Component c){super(x,y,w,h);}void setMaxLength(int n){}void setHint(Component c){}void setResponder(Consumer<String> r){responder=r;}
  void setValue(String s){value=s;cursor=highlight=s.length();if(responder!=null)responder.accept(s);}String getValue(){return value;}
  EditingState snapshotEditingState(){return new EditingState(value,cursor,highlight);}void restoreEditingState(EditingState s){if(s!=null){setValue(s.value());cursor=s.cursor();highlight=s.highlight();}}
 }
 static class CopyLCompatibility{static boolean available;static boolean isAvailable(){return available;}static void openSettings(Object s){}}
 static class DispatchLibrary{
  static final int SLOT_COUNT=20,UNBOUND=-1;static String[] messages=new String[20];static int[] keys=new int[20];static{Arrays.fill(messages,"");Arrays.fill(keys,-1);}
  static void ensureLoaded(){}static String message(int s){return messages[s];}static void setKey(int s,int k){keys[s]=k;}static int encodeMouse(int b){return b>=0&&b<=7?1000+b:UNBOUND;}
 }
 static class Screen{
  int width,height,delegatedKeys;Font font=new Font();Object focused;List<Widget> widgets=new ArrayList<>();
  void init(){}void resize(Minecraft m,int w,int h){width=w;height=h;rebuildWidgets();}void rebuildWidgets(){widgets.clear();focused=null;init();}
  void addRenderableWidget(Widget w){widgets.add(w);}Object getFocused(){return focused;}void setFocused(Object w){focused=w;}void setInitialFocus(Object w){focused=w;}
  boolean mouseScrolled(double x,double y,double d){return false;}boolean mouseClicked(double x,double y,int b){for(var w:widgets)if(x>=w.x&&x<w.x+w.w&&y>=w.y&&y<w.y+w.h){focused=w;return true;}return false;}
  boolean keyPressed(int k,int scan,int mods){delegatedKeys++;return k==258;}
  boolean charTyped(char c,int mods){if(focused instanceof DiaryTextField f){f.setValue(f.value+c);return true;}return false;}
 }
 static class DiaryDispatchScreen extends Screen{
  static final int PANEL_MAX_W=520,PANEL_MAX_H=380,ROW_H=16,ROW_GAP=10,ROW_STEP=26,GUTTER=30,MAX_TEXT=256;
  List<DiaryTextField> fields=new ArrayList<>();List<Integer> rowSlots=new ArrayList<>();
  int panelX,panelY,panelW,panelH,rowsTop,fieldX,fieldW,keyX,keyW,perPage,page,pageCount,toggleX,toggleY,toggleW,footerDivY,hintY,countY,footerBtnY,footerBtnH;
  int resizeAnchorSlot=-1,awaitingSlot=-1;DiaryTextField.EditingState resizeEditingState;boolean restoreFieldFocus,paperSoundDone;
  void onTextChanged(int slot,String text){DispatchLibrary.messages[slot]=text;}void setStatus(String s){}void setSaveStatus(String s){}void playSealSound(){}void saveIfNeeded(boolean force){}void onClose(){}boolean isModifierKey(int k){return k>=340&&k<=347;}
  __METHODS__
 }
 static void check(boolean b,String s){if(!b)throw new AssertionError(s);}
 static DiaryDispatchScreen screen(int w,int h){var s=new DiaryDispatchScreen();s.resize(new Minecraft(),w,h);return s;}
 public static void main(String[] args){
  int cases=0;
  for(boolean copy:new boolean[]{false,true})for(int w:new int[]{240,280,320,480,854})for(int h:new int[]{180,190,200,240,300,480}){
   CopyLCompatibility.available=copy;var s=screen(w,h);
   for(var a:s.widgets){check(a.x>=0&&a.y>=0&&a.x+a.w<=w&&a.y+a.h<=h,"widget outside screen "+w+"x"+h);for(var b:s.widgets)if(a!=b)check(!(a.x<b.x+b.w&&a.x+a.w>b.x&&a.y<b.y+b.h&&a.y+a.h>b.y),"overlapping widget");}
   for(var f:s.fields){check(f.y+f.h<s.footerDivY,"field collided with footer");check(s.keyX+s.keyW<=s.panelX+s.panelW,"key box escaped panel");}
   check(s.rowAt(s.keyX,s.rowsTop-.1)==-1,"fractional click above row accepted");
   check(s.rowAt(s.keyX+s.keyW,s.rowsTop)==-1&&s.rowAt(s.keyX,s.rowsTop+16)==-1,"exclusive row edge accepted");
   check(s.fieldRowAt(Double.NaN,s.rowsTop)==-1&&s.rowAt(s.keyX,Double.NaN)==-1,"nonfinite click accepted");
   check(!s.mouseScrolled(0,0,-1)&&!s.mouseScrolled(s.fieldX,s.footerBtnY,-1),"wheel outside rows changed page");
   for(double d:new double[]{0,Double.NaN,Double.POSITIVE_INFINITY})check(!s.mouseScrolled(s.fieldX,s.rowsTop,d),"invalid wheel changed page");
   if(s.pageCount>1){check(s.mouseScrolled(s.fieldX,s.rowsTop,-1)&&s.page==1,"valid wheel failed");s.turnPage(-1);}
   s.keyPressed(258,0,0);check(s.delegatedKeys==1,"Tab trapped in fields");
   s.mouseClicked(s.keyX,s.rowsTop,0);check(s.awaitingSlot==0&&s.getFocused()==null,"binding retained text focus");
   s.charTyped('x',0);check(DispatchLibrary.messages[0].isEmpty(),"binding typed into message");
   s.keyPressed(65,0,0);s.charTyped('a',0);check(DispatchLibrary.keys[0]==65&&DispatchLibrary.messages[0].isEmpty(),"assigned key leaked char event");
   s.mouseClicked(s.keyX,s.rowsTop,0);s.mouseClicked(s.fieldX,s.rowsTop,0);check(s.awaitingSlot==-1,"text click left invisible key capture");
   s.mouseClicked(s.keyX,s.rowsTop,0);s.mouseClicked(s.keyX,s.rowsTop,1);check(s.awaitingSlot==-1&&DispatchLibrary.keys[0]==-1,"unbind retained capture");cases++;
  }
  var s=screen(480,480);s.turnPage(1);int slot=s.rowSlots.get(2);var f=s.fields.get(2);f.setValue("preserve selected draft");f.cursor=3;f.highlight=12;s.setFocused(f);
  s.resize(new Minecraft(),240,180);check(s.rowSlots.contains(slot),"resize lost logical edited slot");var restored=s.fields.get(s.rowSlots.indexOf(slot));
  check(s.getFocused()==restored&&restored.cursor==3&&restored.highlight==12&&restored.value.equals("preserve selected draft"),"resize lost focus/cursor/selection/draft");
  s.mouseClicked(s.keyX,s.rowsTop,0);s.resize(new Minecraft(),854,480);check(s.awaitingSlot==-1,"resize retained invisible capture");
  System.out.println("Dispatch navigation: "+cases+" layouts plus resize, keyboard, capture, hit tests and wheel passed");
 }
}
'''
LANGUAGE_HARNESS = r'''import java.util.*;
public class LanguageInputHarness{
 static class Util{static long now=-1000;static long getMillis(){return now;}}
 static class UiSounds{static void playClick(){}}
 static class Component{String value;Component(String s){value=s;}String getString(){return value;}}
 static class Info{String name;Info(String n){name=n;}Component toComponent(){return new Component(name);}}
 static class LanguageList{Object selected;void selectAndCenter(Object e){selected=e;}}
 static class Parent{int delegated;boolean charTyped(char c,int mods){delegated++;return false;}boolean keyPressed(int k,int scan,int mods){delegated++;return false;}Object getFocused(){return null;}}
 static class DiaryLanguageScreen extends Parent{
  class LanguageEntry{String code;Info info;boolean fogTongue,hasClicked;long lastClickMs;LanguageEntry(String c,String name){code=c;info=name==null?null:new Info(name);fogTongue=name==null;}
   __CLICK__
  }
  boolean applyingLanguage;String searchBuffer="",pendingLanguageCode;long searchBufferUntilMs;LanguageList languageList=new LanguageList();
  List<LanguageEntry> languageEntries=List.of(new LanguageEntry("fog",null),new LanguageEntry("en_us","English"),new LanguageEntry("es_uy","Español"),new LanguageEntry("fr_fr","Français"));
  Button unicodeButton;static class Button{boolean active=true,visible=true;void onPress(){}}void applyAndClose(){}
  __METHODS__
 }
 static void check(boolean b,String s){if(!b)throw new AssertionError(s);}
 public static void main(String[] args){
  var s=new DiaryLanguageScreen();var entry=s.languageEntries.get(1);s.pendingLanguageCode="en_us";
  check(!entry.registerClick(-1000),"first click at negative origin auto-applied");
  check(entry.registerClick(-581),"valid double click missed");
  check(!entry.registerClick(-161),"exact double-click deadline accepted");
  check(!entry.registerClick(-200),"backward clock interpreted as double click");
  check(s.charTyped('f',0)&&s.pendingLanguageCode.equals("fr_fr"),"search failed or fog row dereferenced");
  check(!s.charTyped('e',2)&&s.searchBuffer.equals("f"),"Ctrl shortcut changed type-ahead");
  Util.now=500;check(s.charTyped('e',0)&&s.searchBuffer.equals("e"),"exact expiry retained old query");
  check(s.charTyped('s',0)&&s.pendingLanguageCode.equals("es_uy"),"multi-letter query failed");
  s.keyPressed(259,0,0);check(s.searchBuffer.equals("e")&&s.pendingLanguageCode.equals("en_us"),"backspace did not update selection");
  Util.now+=1500;s.keyPressed(259,0,0);check(s.searchBuffer.isEmpty(),"expired backspace revived query");
  s.searchBuffer="x".repeat(64);s.searchBufferUntilMs=Long.MAX_VALUE;s.charTyped('f',0);check(s.searchBuffer.equals("f"),"type-ahead state grew unbounded");
  s.applyingLanguage=true;String before=s.searchBuffer;s.charTyped('x',0);check(s.searchBuffer.equals(before),"pending reload accepted input");
  check(!s.selectFirstMatchingLanguage(null)&&!s.selectFirstMatchingLanguage(""),"empty query selected row");
  System.out.println("Language type-ahead: modifiers, deadline, backspace, bounds and synthetic row passed");
 }
}
'''

class NavigationInput(unittest.TestCase):
    def test_ci_requires_execution(self):
        for path in ('.github/workflows/build.yml', 'tools/ci/build.yml'):
            self.assertIn('python3 tools/test_navigation_input.py --require-java', (ROOT/path).read_text())

    def test_actual_navigation_methods(self):
        if not shutil.which('javac') or not shutil.which('java'):
            if '--require-java' in sys.argv:
                self.fail('JDK 17 required')
            self.skipTest('JDK unavailable; executable coverage mandatory in CI')
        dispatch_sigs = ('private boolean compactLayout(', 'public void resize(', 'protected void init(',
                         'private String pageLabel(', 'private int rowAt(', 'private int fieldRowAt(',
                         'private int rowIn(', 'private boolean overToggle(', 'private void turnPage(',
                         'public boolean mouseScrolled(', 'public boolean mouseClicked(', 'public boolean charTyped(', 'public boolean keyPressed(')
        language_sigs = ('public boolean charTyped(', 'private boolean selectFirstMatchingLanguage(', 'public boolean keyPressed(')
        dispatch = DISPATCH_HARNESS.replace('__METHODS__', '\n'.join(method(DISPATCH, sig) for sig in dispatch_sigs))
        language = LANGUAGE_HARNESS.replace('__METHODS__', '\n'.join(method(LANGUAGE, sig) for sig in language_sigs)).replace('__CLICK__', method(LANGUAGE, 'private boolean registerClick('))
        sources = dict(STUBS, **{'DispatchNavigationHarness.java': dispatch, 'LanguageInputHarness.java': language,
                               'org/lwjgl/glfw/GLFW.java': 'package org.lwjgl.glfw;public class GLFW{public static final int GLFW_KEY_BACKSPACE=259,GLFW_KEY_ENTER=257,GLFW_KEY_KP_ENTER=335;}'})
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for name, text in sources.items():
                path = Path(tmp)/name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                paths.append(str(path))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', tmp, *paths], check=True, timeout=60)
            for cls in ('DispatchNavigationHarness', 'LanguageInputHarness'):
                subprocess.run(['java', '-cp', tmp, cls], check=True, timeout=30)

if __name__ == '__main__':
    unittest.main(argv=[a for a in sys.argv if a != '--require-java'])
