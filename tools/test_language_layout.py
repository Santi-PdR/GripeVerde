#!/usr/bin/env python3
"""Compile complete language screen with GUI/service doubles, not native Minecraft."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_house_layout import STUBS as HOUSE, P, ROOT

SOURCE = (ROOT / f'src/main/java/{P}client/screens/DiaryLanguageScreen.java').read_text()
STUBS = {key: HOUSE[key] for key in (
    'net/minecraft/client/gui/Font.java', P+'client/lore/Discoveries.java',
    P+'client/render/QuarantineSceneRenderer.java')}
STUBS.update({
 'net/minecraft/Util.java': 'package net.minecraft;public class Util{public static long now=10000;public static long getMillis(){return now;}}',
 'net/minecraft/network/chat/Component.java': '''package net.minecraft.network.chat;
public class Component{String text;public Component(String s){text=s;}public static Component literal(String s){return new Component(s);}public static Component empty(){return literal("");}public String getString(){return text;}public Component append(String s){text+=s;return this;}public Component append(Component c){return append(c.getString());}public static Component translatable(String s){return literal(switch(s){case "options.on"->"ON";case "options.off"->"OFF";case "options.forceUnicodeFont"->"Force Unicode font";case "gripeverde.options.button.done"->"Done";default->"Long translated language heading";});}}''',
 'net/minecraft/client/gui/GuiGraphics.java': '''package net.minecraft.client.gui;public class GuiGraphics{public record Text(String value,int x,int y,int w,int h,int color){}public record Fill(int x,int y,int r,int b){}public java.util.List<Text> texts=new java.util.ArrayList<>();public String tooltip;public void renderTooltip(Font f,net.minecraft.network.chat.Component c,int x,int y){tooltip=c.getString();}public java.util.List<Fill> fills=new java.util.ArrayList<>();public void fill(int x,int y,int r,int b,int c){fills.add(new Fill(x,y,r,b));}public void drawString(Font f,String s,int x,int y,int c,boolean shadow){if(!s.isEmpty())texts.add(new Text(s,x,y,f.width(s),f.lineHeight,c));}}''',
 'net/minecraft/client/gui/components/Tooltip.java': 'package net.minecraft.client.gui.components;public record Tooltip(net.minecraft.network.chat.Component message){public static Tooltip create(net.minecraft.network.chat.Component c){return new Tooltip(c);}}',
 'net/minecraft/client/gui/components/AbstractWidget.java': '''package net.minecraft.client.gui.components;public class AbstractWidget{public int x,y,width,height;public boolean active=true,visible=true;public net.minecraft.network.chat.Component message;public Tooltip tooltip;public AbstractWidget(int x,int y,int w,int h){this.x=x;this.y=y;width=w;height=h;}public int getWidth(){return width;}public void setTooltip(Tooltip t){tooltip=t;}}''',
 'net/minecraft/client/gui/screens/Screen.java': '''package net.minecraft.client.gui.screens;
import net.minecraft.client.gui.*;import net.minecraft.client.gui.components.*;import net.minecraft.network.chat.Component;
public class Screen{public int width,height;public Font font=new Font();protected Component title;public net.minecraft.client.Minecraft minecraft=new net.minecraft.client.Minecraft();public java.util.List<AbstractWidget> widgets=new java.util.ArrayList<>();Object focused;public Screen(Component c){title=c;}protected void init(){}public void rebuild(int w,int h){width=w;height=h;widgets.clear();init();}protected <T extends AbstractWidget>T addRenderableWidget(T w){widgets.add(w);return w;}protected <T extends AbstractWidget>T addWidget(T w){widgets.add(w);return w;}public Object getFocused(){return focused;}public void onClose(){}public void tick(){}public void render(GuiGraphics g,int x,int y,float t){}public boolean mouseClicked(double x,double y,int b){return false;}public boolean keyPressed(int k,int s,int m){return false;}public boolean charTyped(char c,int m){return false;}}''',
 'net/minecraft/client/Options.java': '''package net.minecraft.client;public class Options{public String languageCode="en_us";public int saves;public static class Bool{boolean value;public boolean get(){return value;}public void set(boolean b){value=b;}}Bool unicode=new Bool();public Bool forceUnicodeFont(){return unicode;}public void save(){saves++;}}''',
 'net/minecraft/client/Minecraft.java': '''package net.minecraft.client;public class Minecraft{public net.minecraft.client.gui.screens.Screen screen;public void setScreen(net.minecraft.client.gui.screens.Screen s){screen=s;}public java.util.concurrent.CompletableFuture<Void> reloadResourcePacks(){return new java.util.concurrent.CompletableFuture<>();}public void execute(Runnable r){r.run();}}''',
 'net/minecraft/client/resources/language/LanguageInfo.java': '''package net.minecraft.client.resources.language;public record LanguageInfo(String name){public net.minecraft.network.chat.Component toComponent(){return net.minecraft.network.chat.Component.literal(name);}}''',
 'net/minecraft/client/resources/language/LanguageManager.java': '''package net.minecraft.client.resources.language;public class LanguageManager{public java.util.Map<String,LanguageInfo> languages=new java.util.LinkedHashMap<>();String selected="en_us";public LanguageManager(){languages.put("en_us",new LanguageInfo("English (United States)"));languages.put("es_es",new LanguageInfo("Español (España)"));for(int i=0;i<40;i++)languages.put("code"+i,new LanguageInfo("Extremely long language name ".repeat(8)+i));}public String getSelected(){return selected;}public void setSelected(String s){selected=s;}public java.util.Map<String,LanguageInfo> getLanguages(){return languages;}}''',
 'net/minecraft/client/gui/components/ObjectSelectionList.java': '''package net.minecraft.client.gui.components;
import java.util.*;import net.minecraft.client.gui.*;import net.minecraft.network.chat.Component;
public class ObjectSelectionList<E extends ObjectSelectionList.Entry<E>> extends AbstractWidget{
 protected int y0,y1;int step;double scroll;E selected;List<E> entries=new ArrayList<>();
 public ObjectSelectionList(net.minecraft.client.Minecraft mc,int w,int h,int top,int bottom,int step){super(0,top,w,h);y0=top;y1=bottom;this.step=step;}
 public void setLeftPos(int x){this.x=x;}public void setRenderBackground(boolean b){}public void setRenderTopAndBottom(boolean b){}public void setRenderSelection(boolean b){}
 public void addEntry(E e){entries.add(e);}public List<E> children(){return entries;}public void setSelected(E e){selected=e;}public void centerScrollOn(E e){setScrollAmount(entries.indexOf(e)*step-height/2.0+step/2.0);}
 public double getScrollAmount(){return scroll;}public int getMaxScroll(){return Math.max(0,entries.size()*step+4-height);}public void setScrollAmount(double s){scroll=Math.max(0,Math.min(s,getMaxScroll()));}
 public int getRowWidth(){return width-10;}public int getRowLeft(){return x+width/2-getRowWidth()/2+2;}protected int getScrollbarPosition(){return x+width-6;}
 public boolean isMouseOver(double mx,double my){return mx>=x&&mx<x+width&&my>=y0&&my<y1;}public boolean mouseScrolled(double x,double y,double d){return false;}
 public void render(GuiGraphics g,int mx,int my,float t){for(int i=0;i<entries.size();i++){int top=y0+4+i*step-(int)scroll;if(top>=y0&&top+step-4<=y1)entries.get(i).render(g,i,top,getRowLeft(),getRowWidth(),step-4,mx,my,isMouseOver(mx,my)&&my>=top&&my<top+step-4,t);}}
 public abstract static class Entry<T extends Entry<T>>{public abstract void render(GuiGraphics g,int i,int top,int left,int w,int h,int mx,int my,boolean hover,float t);public abstract boolean mouseClicked(double x,double y,int b);public abstract Component getNarration();}}
''',
 P+'client/widgets/DiaryButton.java': '''package com.eternalcraft.gripeverde.client.widgets;import net.minecraft.client.gui.components.*;import net.minecraft.network.chat.Component;public class DiaryButton extends AbstractWidget{public enum Icon{NONE,DOOR}public enum Variant{SECONDARY,PRIMARY}public Runnable action;public DiaryButton(int x,int y,int w,int h,Component c,Icon i,Variant v,Runnable r){super(x,y,w,h);message=c;action=r;}public void setMessage(Component c){message=c;}public void onPress(){action.run();}}''',
 P+'client/render/DiaryChrome.java': '''package com.eternalcraft.gripeverde.client.render;import net.minecraft.client.gui.*;public class DiaryChrome{public static final int INK_TITLE=1,INK_SUBTITLE=2,INK_FLAVOR=3,INK_DIVIDER=4;public static String tr(String s){return "Translated subtitle or flavor";}public static String fitText(Font f,String s,int w){return s.substring(0,Math.min(s.length(),Math.max(0,w/6)));}public static int widthCached(Font f,String s){return f.width(s);}public static void drawPanelShadow(GuiGraphics g,int x,int y,int w,int h){}public static void drawInkDividerBetween(GuiGraphics g,int x,int r,int y){}public static void drawCornerOrnaments(GuiGraphics g,int x,int y,int w,int h){}public static void drawRegistryTag(GuiGraphics g,int x,int y,int w,int h,String t){}public static void drawScrollThumb(GuiGraphics g,int x,int y,int b,double s,int m){}}''',
 P+'client/render/PaperTexture.java': '''package com.eternalcraft.gripeverde.client.render;public class PaperTexture{public enum PaperKind{ARCHIVE,CORRESPONDENCE}public static void drawTornSheet(net.minecraft.client.gui.GuiGraphics g,int x,int y,int w,int h,PaperKind k){}}''',
 P+'client/render/FlagRenderer.java': '''package com.eternalcraft.gripeverde.client.render;public class FlagRenderer{public static final int FLAG_H=8;public static void draw(net.minecraft.client.gui.GuiGraphics g,String code,int x,int y){g.fill(x,y,x+14,y+8,1);}}''',
 P+'client/util/SmoothScroll.java': '''package com.eternalcraft.gripeverde.client.util;public class SmoothScroll{public SmoothScroll(double a,double b){}public void snapToCurrent(Object list){}public void tick(Object list){}public boolean wheel(Object list,double delta,double scale){return false;}}''',
 P+'client/util/MotionPolicy.java': 'package com.eternalcraft.gripeverde.client.util;public class MotionPolicy{public static boolean reduced;public static boolean isReduced(){return reduced;}}',
 P+'client/lore/ChroniclerMemory.java': '''package com.eternalcraft.gripeverde.client.lore;public class ChroniclerMemory{public static int discoveredCount(){return 10;}public static int counter(String s){return -1;}public static void setCounter(String s,int i){}}''',
 P+'client/lore/Marginalia.java': '''package com.eternalcraft.gripeverde.client.lore;public class Marginalia{public static final String N_LANGUAGE="language";public static void queueOnce(String s){}public static void poll(){}public static void drawHorizontal(net.minecraft.client.gui.GuiGraphics g,int x,int y){}}''',
 P+'client/audio/UiSounds.java': '''package com.eternalcraft.gripeverde.client.audio;public class UiSounds{public static void open(){}public static void back(){}public static void success(){}public static void error(){}public static void playClick(){}public static void scroll(){}public static void playCustom(Object sound,float v,float p){}}''',
 P+'client/audio/ModSounds.java': '''package com.eternalcraft.gripeverde.client.audio;public class ModSounds{public static final Sound MENU_AMBIENT_OCCASIONAL=new Sound();public static class Sound{public Object get(){return null;}}}''',
 'org/lwjgl/glfw/GLFW.java': 'package org.lwjgl.glfw;public class GLFW{public static final int GLFW_KEY_ENTER=257,GLFW_KEY_KP_ENTER=335,GLFW_KEY_BACKSPACE=259;}',
})
STUBS[P+'client/render/QuarantineSceneRenderer.java'] = STUBS[P+'client/render/QuarantineSceneRenderer.java'].replace('public static void tick', 'public static boolean hasActiveWorld(){return false;}public static void tick')
STUBS[P+'client/lore/Discoveries.java'] = STUBS[P+'client/lore/Discoveries.java'].replace('public static boolean english;', 'public static final String FOG_TONGUE="fog";public static boolean discover(String id){return true;}public static void drawToast(net.minecraft.client.gui.GuiGraphics g,int w){}public static boolean english;')
for name in ('MenuAmbience', 'MenuMusic'):
    STUBS[P+f'client/audio/{name}.java'] = 'package com.eternalcraft.gripeverde.client.audio;public class '+name+'{public static void recoverAfterResourceReload(){}}'

HARNESS = r'''import java.util.*;
import com.eternalcraft.gripeverde.client.screens.*;import com.eternalcraft.gripeverde.client.widgets.*;import com.eternalcraft.gripeverde.client.lore.*;import com.eternalcraft.gripeverde.client.util.*;
import net.minecraft.client.*;import net.minecraft.client.gui.*;import net.minecraft.client.gui.components.*;import net.minecraft.client.resources.language.*;
public class LanguageLayoutHarness{
 static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
 static Object field(Object s,String name)throws Exception{var f=s.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(s);}
 static int n(Object s,String name)throws Exception{return (int)field(s,name);}
 static void set(Object s,String name,Object v)throws Exception{var f=s.getClass().getDeclaredField(name);f.setAccessible(true);f.set(s,v);}
 static void call(Object s,String name)throws Exception{var m=s.getClass().getDeclaredMethod(name);m.setAccessible(true);m.invoke(s);}
 static void textBounds(GuiGraphics g,int width,int height){for(var t:g.texts)check(t.x()>=0&&t.x()+t.w()<=width&&t.y()>=0&&t.y()+t.h()<=height,"text escaped viewport: "+t);}
 public static void main(String[] args)throws Exception{
  var manager=new LanguageManager();var options=new Options();var s=new DiaryLanguageScreen(null,options,manager);int cases=0;
  for(boolean english:new boolean[]{false,true})for(int w:new int[]{180,200,240,280,320,359,360,480,854})for(int h:new int[]{160,170,180,200,240,259,260,300,480}){
   Discoveries.english=english;s.rebuild(w,h);
   check(n(s,"listH")>=40,"compact language list has fewer than two full rows");
   for(var a:s.widgets){check(a.width>0&&a.height>0&&a.x>=0&&a.y>=0&&a.x+a.width<=w&&a.y+a.height<=h,"control outside viewport");for(var b:s.widgets)if(a!=b)check(!(a.x<b.x+b.width&&a.x+a.width>b.x&&a.y<b.y+b.height&&a.y+a.height>b.y),"language controls overlap");}
   for(int state=0;state<3;state++){
    set(s,"languageReloadFailed",state==1);set(s,"searchBuffer",state==2?"es":"");set(s,"searchBufferUntilMs",20000L);
    var g=new GuiGraphics();s.render(g,-100,-100,0);textBounds(g,w,h);
    int top=n(s,"listY"),bottom=top+n(s,"listH");
    for(var t:g.texts){if(t.y()<top){check(t.y()+t.h()<=top-4,"header/status overlaps list paper");for(var other:g.texts)if(other!=t&&other.y()<top)check(!(t.x()<other.x()+other.w()&&t.x()+t.w()>other.x()&&t.y()<other.y()+other.h()&&t.y()+t.h()>other.y()),"header/status texts overlap");}
     else check(t.y()+t.h()<=bottom,"language row outside list");}
   }
   var unicode=(DiaryButton)field(s,"unicodeButton");check(unicode.tooltip!=null&&unicode.tooltip.message().getString().contains("Unicode"),"abbreviated font button lacks full help");
   unicode.action.run();check(unicode.message.getString().contains(options.forceUnicodeFont().get()?"ON":"OFF"),"font button lost state");
   set(s,"applyingLanguage",true);var overlay=new GuiGraphics();s.render(overlay,0,0,0);textBounds(overlay,w,h);for(var f:overlay.fills)check(f.x()>=0&&f.r()<=w&&f.y()>=0&&f.b()<=h,"overlay/paint escaped viewport");set(s,"applyingLanguage",false);cases++;
  }
  set(s,"searchBuffer","");set(s,"languageReloadFailed",false);s.rebuild(180,160);
  var hover=new GuiGraphics();s.render(hover,n(s,"listX")+30,n(s,"listY")+6,0);
  check("English (United States)".equals(hover.tooltip),"truncated language has no full-name tooltip");
  var away=new GuiGraphics();s.render(away,-100,-100,0);check(away.tooltip==null,"stale row tooltip remained after leaving list");
  @SuppressWarnings("unchecked") var entries=(List<ObjectSelectionList.Entry<?>>)field(s,"languageEntries");
  for(var entry:entries)for(boolean applied:new boolean[]{false,true})for(int rowWidth:new int[]{100,140,200,300,500}){
   String code=(String)field(entry,"code");set(s,"appliedLanguageCode",applied?code:"missing");set(s,"pendingLanguageCode",code);
   var g=new GuiGraphics();entry.render(g,0,50,20,rowWidth,16,0,0,true,0);
   for(var t:g.texts){check(t.x()>=42&&t.x()+t.w()<=20+rowWidth-(applied?16:6),"row text overlaps flag/checkmark");
    for(var other:g.texts)if(other!=t)check(t.x()+t.w()<=other.x()||other.x()+other.w()<=t.x(),"language name overlaps locale code");}

  }
  var list=(ObjectSelectionList<?>)field(s,"languageList");ObjectSelectionList.Entry<?> fog=list.children().stream().filter(e->!entries.contains(e)).findFirst().orElseThrow();
  MotionPolicy.reduced=true;var a=new GuiGraphics();fog.render(a,0,50,20,100,16,0,0,false,0);net.minecraft.Util.now+=400;var b=new GuiGraphics();fog.render(b,0,50,20,100,16,0,0,false,0);
  check(a.texts.equals(b.texts),"fog language pulses with reduced motion");for(var t:a.texts)check(t.x()>=42&&t.x()+t.w()<=114,"fog name not fitted");
  set(s,"pendingLanguageCode","es_es");list.setScrollAmount(100);s.rebuild(854,480);check(field(s,"pendingLanguageCode").equals("es_es"),"resize applied/lost pending language");check(manager.getSelected().equals("en_us"),"layout changed applied language");
  System.out.println("Language layout: "+cases+" bilingual viewports, 3 header states, overlays, 420 row states, pending selection and reduced-motion fog passed");
 }
}'''

class LanguageLayout(unittest.TestCase):
    def test_complete_screen(self):
        if not shutil.which('java') or not shutil.which('javac'):
            if '--require-java' in sys.argv:
                self.fail('JDK 17 required')
            self.skipTest('JDK unavailable')
        with tempfile.TemporaryDirectory() as temp:
            files = {**STUBS, P+'client/screens/DiaryLanguageScreen.java': SOURCE,
                     'LanguageLayoutHarness.java': HARNESS}
            paths = []
            for name, text in files.items():
                path = Path(temp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                paths.append(str(path))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', temp, *paths], check=True, timeout=60)
            subprocess.run(['java', '-cp', temp, 'LanguageLayoutHarness'], check=True, timeout=30)

if __name__ == '__main__':
    unittest.main(argv=[arg for arg in sys.argv if arg != '--require-java'])
