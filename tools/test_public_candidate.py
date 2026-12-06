#!/usr/bin/env python3
"""Release-candidate regressions: real Credits/Watch classes, real mod-row and
cabinet-count methods with GUI/Forge doubles. Not a native Minecraft smoke test.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_language_screen import method
from test_pack_screen import STUBS as PACK
from test_house_audio import CONFIG, FORGE

ROOT = Path(__file__).resolve().parents[1]
P = 'com/eternalcraft/gripeverde/'
S = ROOT / 'src/main/java' / P
CREDITS = (S / 'client/screens/DiaryCreditsScreen.java').read_text()
HOUSE = (S / 'client/screens/DiaryHouseScreen.java').read_text()
MODS = (S / 'client/screens/DiaryModListScreen.java').read_text()
OPTIONS = (S / 'client/screens/DiaryOptionsScreen.java').read_text()
STUBS = {
 'net/minecraft/Util.java': 'package net.minecraft;public class Util {public static long now=10000;public static long getMillis(){return now;}}',
 'net/minecraft/client/gui/Font.java': '''package net.minecraft.client.gui;
public class Font {public int lineHeight=9;public int width(String s){return s.length()*6;}}''',
 'net/minecraft/client/gui/GuiGraphics.java': PACK['net/minecraft/client/gui/GuiGraphics.java'].replace(
     'public Deque<int[]> clips=', 'public boolean failClip,failFlush;public Deque<int[]> clips=').replace(
     'events.add("flush");', 'if(failFlush)throw new IllegalStateException("flush");events.add("flush");').replace(
     'public void enableScissor(int x,int y,int r,int b){', 'public void enableScissor(int x,int y,int r,int b){if(failClip)throw new IllegalStateException("clip");'),
 'net/minecraft/network/chat/Component.java': '''package net.minecraft.network.chat;
public record Component(String value) {public static Component literal(String v){return new Component(v);}public static Component translatable(String v){return literal(v);}public String getString(){return value;}}''',
 'net/minecraft/client/gui/components/Renderable.java': '''package net.minecraft.client.gui.components;
public interface Renderable {void render(net.minecraft.client.gui.GuiGraphics g,int x,int y,float tick);}''',
 'net/minecraft/client/gui/screens/Screen.java': '''package net.minecraft.client.gui.screens;
import java.util.*;import net.minecraft.client.gui.*;import net.minecraft.client.gui.components.*;import net.minecraft.network.chat.Component;
public class Screen {public int width,height;public Font font=new Font();public Component title;
 public net.minecraft.client.Minecraft minecraft=net.minecraft.client.Minecraft.getInstance();public List<Renderable> renderables=new ArrayList<>();
 public Screen(Component c){title=c;}protected void init(){}public void rebuild(int w,int h){width=w;height=h;clearWidgets();init();}
 public void clearWidgets(){renderables.clear();}public <T extends Renderable>T addRenderableWidget(T r){renderables.add(r);return r;}
 public void resize(net.minecraft.client.Minecraft mc,int w,int h){rebuild(w,h);}public void removed(){}public void tick(){}public void render(GuiGraphics g,int x,int y,float tick){}public void renderBackground(GuiGraphics g){}public void onClose(){}
 public boolean mouseDragged(double x,double y,int button,double dx,double dy){return false;}
 public boolean mouseClicked(double x,double y,int button){return false;}public boolean mouseScrolled(double x,double y,double delta){return false;}
 public boolean keyPressed(int key,int scan,int mods){return false;}}
''',
 'net/minecraft/client/Minecraft.java': '''package net.minecraft.client;
import net.minecraft.client.gui.*;import net.minecraft.client.gui.screens.Screen;
public class Minecraft {public static Minecraft instance=new Minecraft();public Font font=new Font();public Object player=new Object();public Level level=new Level();public Screen screen;public Options options=new Options();
 public static Minecraft getInstance(){return instance;}public void setScreen(Screen s){screen=s;}
 public static class Options{public boolean hideGui,renderDebug;}
 public static class Level {public long time=24000;public boolean storm;public int timeReads;public long getDayTime(){timeReads++;return time;}public boolean isRaining(){return false;}public boolean isThundering(){return storm;}public int hashCode(){return 1;}}}
''',
 P+'GripeVerdeMod.java': 'package com.eternalcraft.gripeverde;public class GripeVerdeMod {public static final String VERSION="test";}',
 P+'client/widgets/DiaryButton.java': '''package com.eternalcraft.gripeverde.client.widgets;
import net.minecraft.client.gui.*;import net.minecraft.network.chat.Component;
public class DiaryButton implements net.minecraft.client.gui.components.Renderable {
 public int x,y,w,h;public Runnable action;public enum Icon{GEAR,DOOR}public enum Variant{PRIMARY,SECONDARY}public enum SoundProfile{OPTION_OPEN,BACK}
 public DiaryButton(int x,int y,int w,int h,Component c,Icon i,Variant v,SoundProfile s,Runnable action){this.x=x;this.y=y;this.w=w;this.h=h;this.action=action;}
 public void render(GuiGraphics g,int x,int y,float t){} }
''',
 P+'client/screens/DiaryHouseScreen.java': '''package com.eternalcraft.gripeverde.client.screens;public class DiaryHouseScreen extends net.minecraft.client.gui.screens.Screen{public DiaryHouseScreen(net.minecraft.client.gui.screens.Screen parent){super(parent.title);}}''',
 P+'client/render/QuarantineSceneRenderer.java': '''package com.eternalcraft.gripeverde.client.render;public class QuarantineSceneRenderer {public static void tick(float t){}public static void renderDiaryBackground(net.minecraft.client.gui.GuiGraphics g,int w,int h){}}''',
 P+'client/render/PaperTexture.java': '''package com.eternalcraft.gripeverde.client.render;public class PaperTexture {
 public enum PaperKind{OFFICIAL}public static boolean fail;public static int slips;
 public static void drawTornSheet(net.minecraft.client.gui.GuiGraphics g,int x,int y,int w,int h,PaperKind k){}
 public static void drawTornSlip(net.minecraft.client.gui.GuiGraphics g,int x,int y,int w,int h,int p,int e,int a){if(fail)throw new IllegalStateException("paper");slips++;}}
''',
 P+'client/render/DiaryTheme.java': '''package com.eternalcraft.gripeverde.client.render;public class DiaryTheme {
 public static final int SEPIA_MID=1,REDCOAT_DARK=2,INK=3,INK_FADED=4,BRONZE_DARK=5,GOLD_TARNISHED=6;public static int withAlpha(int color,int a){return color;}}
''',
 P+'client/render/DiaryChrome.java': '''package com.eternalcraft.gripeverde.client.render;
import net.minecraft.client.gui.*;
public class DiaryChrome {
 public static final int INK_TITLE=1,INK_SUBTITLE=2,INK_FLAVOR=3;
 public static String fitText(Font f,String text,int w){return shorten(f,text,w);}public static int widthCached(Font f,String s){return f.width(s);}
 public static String shorten(Font f,String text,int w){return text.substring(0,Math.min(text.length(),Math.max(0,w/6)));}
 public static String tr(String s){return s;}
 public static int rowTopOf(Object list,int i){return 104-(int)((net.minecraft.client.gui.components.AbstractSelectionList<?>)list).getScrollAmount()+i*36;}
 public static void drawPanelShadow(GuiGraphics g,int x,int y,int w,int h){}public static void drawInkDividerBetween(GuiGraphics g,int l,int r,int y){}
 public static void drawCornerOrnaments(GuiGraphics g,int x,int y,int w,int h){}public static void drawRegistryTag(GuiGraphics g,int x,int y,int w,int h,String s){}
}
''',
 P+'client/lore/Discoveries.java': '''package com.eternalcraft.gripeverde.client.lore;
public class Discoveries{public static boolean english;public static final String HINGE="hinge";public static int rewards;public static boolean isEnglish(){return english;}public static void discover(String id){rewards++;}public static void drawToast(net.minecraft.client.gui.GuiGraphics g,int w){}}
''',
 P+'client/lore/ChroniclerMemory.java': '''package com.eternalcraft.gripeverde.client.lore;
public class ChroniclerMemory{public static int count;public static int bump(String key){return ++count;}public static int discoveredCount(){return 12;}public static int collectibleCount(){return 3;}}
''',
 P+'client/lore/Marginalia.java': '''package com.eternalcraft.gripeverde.client.lore;
public class Marginalia{public static final String N_HINGE="hinge";public static int notes;public static void queueOnce(String s){notes++;}public static void poll(){}public static void drawHorizontal(net.minecraft.client.gui.GuiGraphics g,int x,int y){}}
''',
 P+'client/audio/UiSounds.java': 'package com.eternalcraft.gripeverde.client.audio;public class UiSounds{public static void open(){}public static void back(){}public static void testSound(){}public static void notification(){}public static void tab(){}public static void error(){}}',
 P+'client/util/MotionPolicy.java': 'package com.eternalcraft.gripeverde.client.util;public class MotionPolicy{public static boolean isReduced(){return true;}}',
 'net/minecraftforge/fml/ModList.java': 'package net.minecraftforge.fml;public class ModList {public static boolean loaded;public static ModList get(){return new ModList();}public boolean isLoaded(String id){return loaded;}}',
 'net/minecraft/client/gui/components/AbstractSelectionList.java': '''package net.minecraft.client.gui.components;
import java.util.*;public class AbstractSelectionList<T>{public List<T> kids=new ArrayList<>();public double scroll;public T selected;public int getRowLeft(){return 60;}public int getRowWidth(){return 180;}public int getTop(){return 100;}public int getBottom(){return 220;}public List<T> children(){return kids;}public double getScrollAmount(){return scroll;}public T getSelected(){return selected;}}
''',
}
STUBS[P+'client/screens/DiaryMusicLibraryScreen.java'] = '''package com.eternalcraft.gripeverde.client.screens;public class DiaryMusicLibraryScreen extends net.minecraft.client.gui.screens.Screen{public DiaryMusicLibraryScreen(net.minecraft.client.gui.screens.Screen parent){super(parent.title);}}'''

# Full House screen shares these GUI/config doubles with Credits/Watch.
STUBS.update({
 'net/minecraft/client/gui/components/Tooltip.java': 'package net.minecraft.client.gui.components;public class Tooltip{public static Tooltip create(net.minecraft.network.chat.Component c){return new Tooltip();}}',
 'net/minecraft/client/gui/components/AbstractWidget.java': '''package net.minecraft.client.gui.components;
import net.minecraft.client.gui.*;import net.minecraft.network.chat.Component;
public class AbstractWidget implements Renderable {public int x,y,width,height;public boolean visible=true,active=true,focused;public net.minecraft.client.gui.components.Tooltip tooltip;
 public AbstractWidget(int x,int y,int w,int h){this.x=x;this.y=y;width=w;height=h;}public int getX(){return x;}public int getY(){return y;}public int getHeight(){return height;}
 public boolean isFocused(){return focused;}public void setTooltip(net.minecraft.client.gui.components.Tooltip t){tooltip=t;}public boolean isMouseOver(double mx,double my){return mx>=x&&mx<x+width&&my>=y&&my<y+height;}public void render(GuiGraphics g,int x,int y,float t){}}
''',
 P+'client/widgets/DiaryButton.java': '''package com.eternalcraft.gripeverde.client.widgets;
import net.minecraft.network.chat.Component;import net.minecraft.client.gui.components.AbstractWidget;
public class DiaryButton extends AbstractWidget {
 public int w,h;public Runnable action;public enum Icon{NONE,GEAR,DOOR,SCROLL}public enum Variant{PRIMARY,SECONDARY}public enum SoundProfile{OPTION_OPEN,BACK}
 public DiaryButton(int x,int y,int w,int h,Component c,Icon i,Variant v,SoundProfile s,Runnable action){super(x,y,w,h);this.w=w;this.h=h;this.action=action;}}
''',
 P+'client/widgets/DiaryToggle.java': '''package com.eternalcraft.gripeverde.client.widgets;
import java.util.function.*;import net.minecraft.network.chat.Component;import net.minecraft.client.gui.components.AbstractWidget;
public class DiaryToggle extends AbstractWidget {public DiaryToggle(int x,int y,int w,int h,Supplier<Boolean> get,Consumer<Boolean> set,Component label,Function<Boolean,Component> fmt,Runnable r){super(x,y,w,h);}}
''',
 P+'client/widgets/DiarySlider.java': '''package com.eternalcraft.gripeverde.client.widgets;
import java.util.function.*;import net.minecraft.client.gui.components.AbstractWidget;
public class DiarySlider extends AbstractWidget {public DiarySlider(int x,int y,int w,int h,double value,DoubleFunction<String> label,DoubleConsumer change,boolean live,Runnable release){super(x,y,w,h);}}
''',
 P+'client/widgets/DiaryPointerSlider.java': '''package com.eternalcraft.gripeverde.client.widgets;public class DiaryPointerSlider {public static boolean releaseCaptured(Object s,double x,double y,int b){return false;}}''',
 P+'config/ClientConfig.java': CONFIG,
 'net/minecraftforge/common/ForgeConfigSpec.java': FORGE,
 'net/minecraftforge/api/distmarker/Dist.java': 'package net.minecraftforge.api.distmarker;public enum Dist{CLIENT}',
 'net/minecraftforge/api/distmarker/OnlyIn.java': 'package net.minecraftforge.api.distmarker;public @interface OnlyIn{Dist value();}',
})
for audio in ('MenuMusic', 'MenuAmbience'):
    STUBS[P+f'client/audio/{audio}.java'] = (f'package com.eternalcraft.gripeverde.client.audio;public class {audio} {{'
        'public static float getUserVolume(){return 1;}public static void setUserVolume(float v){}public static void setUserVolumeLive(float v){}'
        'public static void setMuted(boolean m){}public static void start(){}public static void stop(){}}')
name = 'net/minecraft/client/gui/screens/Screen.java'
STUBS[name] = STUBS[name].replace('public void clearWidgets(){', 'public void rebuildWidgets(){rebuild(width,height);}public boolean mouseReleased(double x,double y,int b){return false;}public void clearWidgets(){')
name = P+'client/render/DiaryChrome.java'
STUBS[name] = STUBS[name].replace('public static String fitText(', 'public static String fitCached(Font f,String s,int w){return shorten(f,s,w);}public static String fitText(')
STUBS[P+'client/screens/DiaryMusicToolsScreen.java'] = """package com.eternalcraft.gripeverde.client.screens;
import net.minecraft.client.gui.screens.Screen;import net.minecraft.network.chat.Component;import java.util.*;import java.util.function.*;
public class DiaryMusicToolsScreen extends Screen{
 public record Action(Supplier<String> label,BooleanSupplier enabled,Runnable run,Supplier<String> unavailable,Supplier<String> description){
 public Action(Supplier<String> l,BooleanSupplier e,Runnable r){this(l,e,r,()->"",()->"");}
 public Action(Supplier<String> l,BooleanSupplier e,Runnable r,Supplier<String> u){this(l,e,r,u,()->"");}}
 public final List<Action> actions;public final Screen parent;
 public DiaryMusicToolsScreen(Screen p,Component c,List<Action> a){super(c);parent=p;actions=List.copyOf(a);}}
"""
STUBS[P+'client/screens/DiaryConfirmScreen.java'] = """package com.eternalcraft.gripeverde.client.screens;
import net.minecraft.client.gui.screens.Screen;import net.minecraft.network.chat.Component;
public class DiaryConfirmScreen extends Screen{public Screen parent;public String detail;
public DiaryConfirmScreen(Component c){super(c);}public static DiaryConfirmScreen information(Component c,Component d,Screen p){var s=new DiaryConfirmScreen(c);s.parent=p;s.detail=d.getString();return s;}}
"""
STUBS[P+'client/screens/DiaryHouseScreen.java'] = HOUSE
STUBS[P+'client/render/LedgerRowAccent.java'] = (S / 'client/render/LedgerRowAccent.java').read_text()
HARNESS = r'''import java.util.*;import java.lang.reflect.*;
import net.minecraft.client.*;import net.minecraft.client.gui.*;import net.minecraft.client.gui.components.*;
import com.eternalcraft.gripeverde.client.screens.*;
import com.eternalcraft.gripeverde.client.lore.*;import com.eternalcraft.gripeverde.client.render.*;
public class PublicCandidateHarness {
 static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
 static Object field(Object object,String name)throws Exception{Field f=object.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(object);}
 static class Mods {
  AbstractSelectionList<Object> list=new AbstractSelectionList<>();int itemHeight=36;String hoveredModDesc;Object hoveredEntry;
  String[] modNameAndVersion(Object entry){return new String[]{"Mod "+entry,"1.0"};}
  String modId(Object e){return "id"+e;}String modDescription(Object e){return "description";}
  int infoPanelLeft(){return 400;}String ellipsizeTo(Font f,String s,int w){return DiaryChrome.shorten(f,s,w);}
  __ROWS__
 }
 static class Cabinet {boolean cabinetCounted;__COUNT__}
 static void rows(){
  Mods s=new Mods();for(int i=0;i<360;i++)s.list.kids.add(i);s.list.scroll=200*36+.5;
  GuiGraphics g=new GuiGraphics();g.enableScissor(0,0,800,600);s.paintRowsInk(g,80,120);
  check(g.clips.size()==1,"mod row clip leaked");check(g.texts.stream().anyMatch(t->t.value().equals("Mod 200")),"row after 160 not dressed");
  for(var t:g.texts)check(t.y()>=100&&t.y()+t.height()<=220,"mod text escaped viewport");
  int n=g.texts.size();g.flush();check(g.texts.size()==n,"mod text remained deferred beyond scissor");
  s.list.selected=s.list.kids.get(201);g=new GuiGraphics();s.paintRowsInk(g,-1,-1);
  check(g.rectangles.stream().anyMatch(r->r.color()==0xFF78452D),"selected mod lacks ink corners without hover");
  s.hoveredEntry=null;g=new GuiGraphics();s.paintRowsInk(g,s.list.getRowLeft()-1,120);
  check(s.hoveredEntry==null,"mod hover leaks into left margin");
  g=new GuiGraphics();s.paintRowsInk(g,s.list.getRowLeft(),120);
  check(s.hoveredEntry==s.list.kids.get(200),"mod hover misses row inside column");
  s.hoveredEntry=null;g=new GuiGraphics();s.paintRowsInk(g,s.list.getRowLeft()+s.list.getRowWidth(),120);
  check(s.hoveredEntry==null,"mod hover includes exclusive right edge");
  g=new GuiGraphics();g.failClip=true;s.paintRowsInk(g,0,0);check(g.texts.isEmpty()&&g.rectangles.isEmpty(),"failed clip painted mods");
  for(boolean flush:new boolean[]{false,true}){
   g=new GuiGraphics();g.enableScissor(0,0,800,600);PaperTexture.fail=!flush;g.failFlush=flush;
   try{s.paintRowsInk(g,0,0);throw new AssertionError("failure not injected");}catch(IllegalStateException expected){}
   check(g.clips.size()==1,"failed mod paint/flush leaked scissor");PaperTexture.fail=false;
  }
 }
 static void credits()throws Exception{int cases=0;
  for(int w:new int[]{240,280,320,360,480,854})for(int h:new int[]{180,200,240,300,360,480}){
   DiaryCreditsScreen s=new DiaryCreditsScreen(null);s.rebuild(w,h);
   int px=(int)field(s,"panelX"),py=(int)field(s,"panelY"),pw=(int)field(s,"panelW"),ph=(int)field(s,"panelH");
   DiaryButtonCheck(s,px,py,pw,ph);
   int top=py+68,bottom=Math.max(top,py+ph-60);
   check(!s.mouseScrolled(0,0,-99),"credits intercepted wheel outside body");
   for(int key:new int[]{268,267,269,266,268}){
    s.keyPressed(key,0,0);GuiGraphics g=new GuiGraphics();g.enableScissor(0,0,w,h);s.render(g,0,0,0);g.flush();
    check(g.clips.size()==1,"credits leaked clip");
    for(var t:g.texts)if(!t.value().equals(field(s,"headerTitle"))&&!t.value().equals(field(s,"headerSubtitle"))&&!t.value().equals(field(s,"headerFlavor"))&&!t.value().endsWith("%")){
     check(t.y()>=top&&t.y()+t.height()<=bottom,"credits text entered footer/header");
     check(t.x()>=px+18&&t.x()+t.width()<=px+pw-18,"credits text escaped sheet");
    }
   }
   s.keyPressed(269,0,0);GuiGraphics end=new GuiGraphics();s.render(end,0,0,0);end.flush();
   check(end.texts.stream().anyMatch(t->t.value().contains("1897")),"last credits note inaccessible");
   s.mouseScrolled(px+30,top+1,999);check((double)field(s,"registryScroll")==0,"credits wheel did not clamp top");
   s.mouseScrolled(px+30,top+1,-999);
   if((int)field(s,"registryHeight")>bottom-top&&bottom>top){
    s.keyPressed(268,0,0);int rail=px+pw-20;
    check(s.mouseClicked(rail,top+1,0),"actual credits rail not clickable");
    GuiGraphics dragging=new GuiGraphics();s.render(dragging,0,0,0);dragging.flush();
    check(dragging.rectangles.stream().anyMatch(r->r.color()==0x306B5533&&r.y()==top&&r.bottom()==bottom),"actual rail track missing");
    check(dragging.rectangles.stream().anyMatch(r->r.color()==0xFF78452D),"dragging thumb lacks ink feedback");
    s.mouseDragged(-200,bottom+999,0,0,999);
    GuiGraphics dragged=new GuiGraphics();s.render(dragged,0,0,0);dragged.flush();
    check(dragged.texts.stream().anyMatch(t->t.value().contains("1897")),"drag did not reveal final note");
    s.rebuild(w,h);check(!(boolean)field(s,"draggingRegistry"),"resize retained grab");
    check(!s.mouseDragged(rail,top,0,0,-999),"resize allowed stale dragging");
   }
   s.rebuild(854,480);
   check((double)field(s,"registryScroll")>=0,"credits resize lost valid position");cases++;
  }
  System.out.println("Credits: "+cases+" sizes with scroll/keyboard/resize passed");
 }
 static void creditsFlow()throws Exception{
  int cases=0;
  for(boolean english:new boolean[]{false,true})for(int width:new int[]{180,240,320,480})for(int height:new int[]{180,240,480})for(int lineHeight:new int[]{9,12}){
   Discoveries.english=english;var s=new DiaryCreditsScreen(null);s.font.lineHeight=lineHeight;s.rebuild(width,height);
   @SuppressWarnings("unchecked") var lines=(List<Object>)field(s,"registryLines");
   StringBuilder document=new StringBuilder();int previous=-999;
   for(Object line:lines){
    var textMethod=line.getClass().getDeclaredMethod("text");textMethod.setAccessible(true);String text=(String)textMethod.invoke(line);
    var topMethod=line.getClass().getDeclaredMethod("top");topMethod.setAccessible(true);int top=(int)topMethod.invoke(line);
    check(s.font.width(text)<=((int)field(s,"panelW"))-52,"wrapped credits line too wide");
    check(top>=previous+lineHeight+2,"wrapped credits overlap");previous=top;
    document.append(text).append(' ');
   }
   String plain=document.toString().replaceAll("\\s+","");
   for(String needed:english?new String[]{"EternalCraft","S.Pereira","A.Vergil","Streets,lampsanddocks","OneThousandandOneNights","Minecraft1.20.1","Forge47.4","filesread:12","drawerkeepsakes:3","1897"}
    :new String[]{"EternalCraft","S.Pereira","A.Vergil","Calles,farolesymuelles","Lasmilyunanoches","Minecraft1.20.1","Forge47.4","fichasleidas:12","objetosdelcajon:3","1897"})
     check(plain.contains(needed),"credits truncated information: "+needed);
   int panelY=(int)field(s,"panelY"),panelH=(int)field(s,"panelH");int body=Math.max(0,panelH-128);
   int total=(int)field(s,"registryHeight");check(total>previous&&total>=lines.size()*(lineHeight+2),"credits height not measured");
   s.keyPressed(269,0,0);check((double)field(s,"registryScroll")==Math.max(0,total-body),"dynamic credits end not reachable");
   GuiGraphics g=new GuiGraphics();s.render(g,0,0,0);g.flush();check(g.texts.stream().anyMatch(t->t.value().equals("100%")),"reading progress not complete at end");
   cases++;
  }
  Discoveries.english=false;var s=new DiaryCreditsScreen(null);s.rebuild(240,180);
  @SuppressWarnings("unchecked") var offsets=(List<Integer>)field(s,"paragraphOffsets");
  var scrollField=s.getClass().getDeclaredField("registryScroll");scrollField.setAccessible(true);scrollField.set(s,(double)offsets.get(6));
  s.resize(s.minecraft,320,180);
  @SuppressWarnings("unchecked") var after=(List<Integer>)field(s,"paragraphOffsets");
  check((double)field(s,"registryScroll")==after.get(6),"resize lost credits paragraph anchor");
  System.out.println("Credits flow: "+cases+" full-content/font/language layouts and paragraph anchor passed");
 }
 static void DiaryButtonCheck(DiaryCreditsScreen s,int x,int y,int w,int h){
  check(s.renderables.size()==3,"credits duplicated buttons");int right=x;
  for(var r:s.renderables.subList(0,2)){var b=(com.eternalcraft.gripeverde.client.widgets.DiaryButton)r;
   check(b.x>=x+18&&b.x+b.w<=x+w-18&&b.y>=y+h-46&&b.y+b.h<=y+h-20,"credits buttons escaped paper");check(b.x>=right,"credits buttons overlap");right=b.x+b.w;
  }
 }
 static void house()throws Exception{int cases=0;
  for(int width:new int[]{240,280,320,360,480,854})for(int height:new int[]{180,190,200,210,220,240,280,320,324,360,480}){
   DiaryHouseScreen s=new DiaryHouseScreen(null);s.rebuild(width,height);
   for(var r:s.renderables){AbstractWidget a=(AbstractWidget)r;
    check(a.tooltip!=null,"house control lacks full help tooltip");
    check(a.width>0&&a.height>0&&a.x>=0&&a.y>=0&&a.x+a.width<=width&&a.y+a.height<=height,"house widget outside screen");
    for(var other:s.renderables)if(other!=r){AbstractWidget b=(AbstractWidget)other;
     check(!(a.x<b.x+b.width&&a.x+a.width>b.x&&a.y<b.y+b.height&&a.y+a.height>b.y),"house hitboxes overlap at "+height);
    }
   }
   for(int mouse:new int[]{-100,0,1,2,6,7}){
    int mx=-100,my=-100;if(mouse>=0&&mouse<s.renderables.size()){var w=(AbstractWidget)s.renderables.get(mouse);mx=w.x+2;my=w.y+2;}
    GuiGraphics g=new GuiGraphics();s.render(g,mx,my,0);g.flush();
    for(var t:g.texts){check(t.x()>=0&&t.x()+t.width()<=width,"house text outside screen");for(var r:s.renderables){var a=(AbstractWidget)r;
     check(!(t.x()<a.x+a.width&&t.x()+t.width()>a.x&&t.y()<a.y+a.height&&t.y()+t.height()>a.y),"house help/header overlaps control");
    }}
   }
   if((boolean)field(s,"showHelpStrip")){
    ((AbstractWidget)s.renderables.get(0)).focused=true;GuiGraphics focusedHelp=new GuiGraphics();s.render(focusedHelp,-100,-100,0);focusedHelp.flush();
    check(focusedHelp.texts.stream().anyMatch(t->t.value().startsWith("Enciende")),"keyboard focus did not show control help");
    var hovered=(AbstractWidget)s.renderables.get(2);GuiGraphics mouseHelp=new GuiGraphics();s.render(mouseHelp,hovered.x+1,hovered.y+1,0);mouseHelp.flush();
    check(mouseHelp.texts.stream().anyMatch(t->t.value().startsWith("Menos vaiven")),"focused widget stole help from hovered widget");
   }
   check(s.renderables.stream().filter(r->r instanceof com.eternalcraft.gripeverde.client.widgets.DiarySlider).count()==3,"compact window lost volume controls");
   int expectedControls=width<316?11:13;
   s.rebuild(width,height);check(s.renderables.size()==expectedControls,"house resize duplicated/lost controls");cases++;
  }
  System.out.println("House: "+cases+" compact/roomy sizes with help and resize passed");
 }
 public static void main(String[] args)throws Exception{
  rows();credits();creditsFlow();house();for(int i=0;i<25;i++){Cabinet c=new Cabinet();for(int resize=0;resize<10;resize++)c.recordCabinetOpening();}
  check(ChroniclerMemory.count==25&&Discoveries.rewards==1&&Marginalia.notes==1,"resize repeated cabinet count/reward");
 }
}
'''


class Wiring(unittest.TestCase):
    def test_ci_requires_execution(self):
        for file in ('.github/workflows/build.yml', 'tools/ci/build.yml'):
            self.assertIn('python3 tools/test_public_candidate.py --require-java', (ROOT / file).read_text())

    def test_counter_is_per_instance_and_wired(self):
        self.assertIn('recordCabinetOpening();', method(OPTIONS, 'protected void init('))
        self.assertIn('private boolean cabinetCounted = false;', OPTIONS)

    def test_metadata_rejects_unbuilt_game_api(self):
        import tomllib
        data = tomllib.loads((ROOT / 'src/main/resources/META-INF/mods.toml').read_text())
        deps = {dep['modId']: dep['versionRange'] for dep in data['dependencies']['gripeverde']}
        self.assertEqual(deps, {'forge': '[47,48)', 'minecraft': '[1.20.1,1.20.2)'})
        self.assertEqual(data['loaderVersion'], '[47,48)')


class Executable(unittest.TestCase):
    def test_actual_classes_and_methods(self):
        if not shutil.which('javac') or not shutil.which('java'):
            if '--require-java' in sys.argv:
                self.fail('JDK 17 required')
            self.skipTest('JDK unavailable; executable tests mandatory in CI')
        harness = HARNESS.replace('__ROWS__', method(MODS, 'private void paintRowsInk(')).replace(
            '__COUNT__', method(OPTIONS, 'private void recordCabinetOpening('))
        files = dict(STUBS, **{P+'client/screens/DiaryCreditsScreen.java': CREDITS,
                              'PublicCandidateHarness.java': harness})
        files['net/minecraft/client/Minecraft.java'] = files['net/minecraft/client/Minecraft.java'].replace(
            'public static Minecraft instance=', 'public Keyboard keyboardHandler=new Keyboard();public static class Keyboard{public String clipboard;public void setClipboard(String s){clipboard=s;}}public static Minecraft instance=')
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for name, text in files.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                paths.append(str(path))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', tmp, *paths], check=True, timeout=60)
            subprocess.run(['java', '-cp', tmp, 'PublicCandidateHarness'], check=True, timeout=60)


if __name__ == '__main__':
    unittest.main(argv=[a for a in sys.argv if a != '--require-java'])
