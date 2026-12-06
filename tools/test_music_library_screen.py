#!/usr/bin/env python3
"""Compile the real music library screen with GUI/library doubles.

Tests viewport bounds, non-overlapping controls, pagination, typed link survival,
direct imports, deletion confirmation, busy state and return to parent. Not a pixel/render test.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_public_candidate import STUBS as PUBLIC, P
from test_language_screen import method

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / f'src/main/java/{P}client/screens/DiaryMusicLibraryScreen.java').read_text()
TOOLS_SOURCE = (ROOT / f'src/main/java/{P}client/screens/DiaryMusicToolsScreen.java').read_text()
KEYS = [
    'net/minecraft/client/gui/Font.java', 'net/minecraft/client/gui/GuiGraphics.java',
    'net/minecraft/network/chat/Component.java', 'net/minecraft/client/gui/components/Renderable.java',
    'net/minecraft/client/gui/screens/Screen.java', 'net/minecraft/client/Minecraft.java',
    'net/minecraft/client/gui/components/AbstractWidget.java',
    'net/minecraft/client/gui/components/AbstractSelectionList.java',
    P+'client/render/DiaryChrome.java', P+'client/render/PaperTexture.java',
    P+'client/render/QuarantineSceneRenderer.java', P+'client/lore/Discoveries.java',
]
STUBS = {name: PUBLIC[name] for name in KEYS}
STUBS['net/minecraft/client/gui/screens/Screen.java'] = STUBS['net/minecraft/client/gui/screens/Screen.java'].replace(
    'public void tick(){}', 'public Object focus;public Object getFocused(){return focus;}public void setFocused(Object value){focus=value;}public void setInitialFocus(com.eternalcraft.gripeverde.client.widgets.DiaryTextField field){field.focused=true;}public void tick(){}')
STUBS['net/minecraft/client/gui/GuiGraphics.java'] = STUBS['net/minecraft/client/gui/GuiGraphics.java'].replace(
    'public class GuiGraphics {', 'public class GuiGraphics {public java.util.List<String> tooltips=new java.util.ArrayList<>();public void renderTooltip(Font font,net.minecraft.network.chat.Component text,int x,int y){tooltips.add(text.getString());}')
STUBS[P+'client/render/NotebookSearch.java'] = (ROOT / ('src/main/java/'+P+'client/render/NotebookSearch.java')).read_text()
STUBS.update({
    P+'client/audio/UiSounds.java': '''package com.eternalcraft.gripeverde.client.audio;public class UiSounds{public static int successes,errors,opens,tabs;public static boolean fail;
public static void open(){opens++;if(fail)throw new IllegalStateException("audio");}
public static void tab(){tabs++;if(fail)throw new IllegalStateException("audio");}public static void success(){successes++;if(fail)throw new IllegalStateException("audio");}public static void error(){errors++;if(fail)throw new IllegalStateException("audio");}}''',
    P+'client/render/PlaybackSeal.java': (ROOT / ('src/main/java/'+P+'client/render/PlaybackSeal.java')).read_text(),
    P+'client/util/MotionPolicy.java': 'package com.eternalcraft.gripeverde.client.util;public class MotionPolicy{public static boolean reduced;public static boolean isReduced(){return reduced;}}',
    'org/lwjgl/glfw/GLFW.java': 'package org.lwjgl.glfw;public class GLFW{public static final int GLFW_KEY_ENTER=257,GLFW_KEY_KP_ENTER=335,GLFW_KEY_PAGE_UP=266,GLFW_KEY_PAGE_DOWN=267,GLFW_KEY_HOME=268,GLFW_KEY_END=269,GLFW_KEY_F=70,GLFW_KEY_L=76,GLFW_KEY_ESCAPE=256,GLFW_KEY_SPACE=32,GLFW_KEY_LEFT=263,GLFW_KEY_RIGHT=262,GLFW_MOD_CONTROL=2,GLFW_MOD_ALT=4;}',
    P+'client/widgets/DiaryButton.java': '''package com.eternalcraft.gripeverde.client.widgets;
import net.minecraft.network.chat.Component;import net.minecraft.client.gui.components.AbstractWidget;
public class DiaryButton extends AbstractWidget {public Runnable action;public boolean active=true;public Component message;public net.minecraft.client.gui.components.Tooltip tooltip;public enum Icon{NONE}public enum Variant{PRIMARY,SECONDARY}
public Variant variant;public DiaryButton(int x,int y,int w,int h,Component c,Icon i,Variant v,Runnable r){super(x,y,w,h);message=c;action=r;variant=v;}public void setMessage(Component c){message=c;}public void setTooltip(net.minecraft.client.gui.components.Tooltip t){tooltip=t;}}
''',
    P+'client/widgets/DiaryTextField.java': '''package com.eternalcraft.gripeverde.client.widgets;
import net.minecraft.network.chat.Component;import net.minecraft.client.gui.Font;import net.minecraft.client.gui.components.AbstractWidget;
public class DiaryTextField extends AbstractWidget {public String value="";public boolean focused,editable=true;public int max=Integer.MAX_VALUE,cursor,highlight;
public DiaryTextField(Font f,int x,int y,int w,int h,Component c){super(x,y,w,h);}public String getValue(){return value;}public void setValue(String s){value=s.substring(0,Math.min(s.length(),max));cursor=value.length();}public boolean isFocused(){return focused;}public void setFocused(boolean f){focused=f;}public int getCursorPosition(){return cursor;}public void setCursorPosition(int p){cursor=Math.max(0,Math.min(value.length(),p));}public record EditingState(String value,int cursor,int highlight){}public EditingState snapshotEditingState(){return new EditingState(value,cursor,highlight);}public void restoreEditingState(EditingState s){if(s!=null){setValue(s.value());setCursorPosition(s.cursor());highlight=s.highlight();}}public void setHighlightPos(int p){highlight=p;}public void setMaxLength(int n){max=n;}public void setHint(Component c){}public void setEditable(boolean e){editable=e;}public void tick(){}}
''',
    P+'client/screens/DiaryConfirmScreen.java': '''package com.eternalcraft.gripeverde.client.screens;
import net.minecraft.network.chat.Component;import net.minecraft.client.gui.screens.Screen;import java.util.function.Consumer;
public class DiaryConfirmScreen extends Screen{public Consumer<Boolean> action;public boolean destructive,information;public String detail;
public static DiaryConfirmScreen information(Component title,Component message,Screen parent){var info=new DiaryConfirmScreen(ignored->{},title,message,parent);info.information=true;return info;}
public DiaryConfirmScreen(Consumer<Boolean> c,Component title,Component message,Screen parent){super(title);action=c;detail=message.getString();}
public DiaryConfirmScreen(Consumer<Boolean> c,Component title,Component message,Screen parent,boolean destructive){this(c,title,message,parent);this.destructive=destructive;}
public DiaryConfirmScreen(Consumer<Boolean> c,Component title,Component message,Component yes,Component no,Screen parent){this(c,title,message,parent);}}
''',
    P+'client/audio/LocalMusicLibrary.java': '''package com.eternalcraft.gripeverde.client.audio;import java.util.*;import java.net.URI;
public class LocalMusicLibrary {public static final int MAX_TRACKS=40;public int recoverable,recovers;public int recoverableTracks(){return recoverable;}public void recoverMissingTracks(){recovers++;}public record Track(String id,String title,boolean favorite){public Track(String id,String title){this(id,title,false);}}
public enum Mode{MOD,LOCAL,MIXED;public Mode next(){return values()[(ordinal()+1)%3];}}
public record Snapshot(List<Track> tracks,Mode mode,boolean busy,String status){public Snapshot(List<Track> t,boolean e,boolean b,String s){this(t,e?Mode.LOCAL:Mode.MOD,b,s);}public boolean enabled(){return mode!=Mode.MOD;}}
public record ImportProgress(String stage,int percent){}
public ImportProgress download=new ImportProgress("preparing",-1);public ImportProgress progress(){return download;}
public Snapshot state=new Snapshot(List.of(),false,false,"ready");public int imports,cancels,removes;public String imported;
public boolean random,repeat;public boolean shuffle(){return random;}public boolean repeatOne(){return repeat;}public long usedBytes(){return 1024;}public void setPlaybackOptions(boolean s,boolean r){random=s;repeat=r;}public int favorites,renames;public String renamed;
public void toggleFavorite(String id){favorites++;state=new Snapshot(state.tracks().stream().map(t->t.id().equals(id)?new Track(t.id(),t.title(),!t.favorite()):t).toList(),state.mode(),state.busy(),state.status());}
public void rename(String id,String value){renames++;renamed=value;state=new Snapshot(state.tracks().stream().map(t->t.id().equals(id)?new Track(t.id(),value,t.favorite()):t).toList(),state.mode(),state.busy(),state.status());}
public Snapshot snapshot(){return state;}public void importLink(String u){imports++;imported=u;}public void cancelImport(){cancels++;}public void setEnabled(boolean v){setMode(v?Mode.LOCAL:Mode.MOD);}public void setMode(Mode v){if(!state.busy())state=new Snapshot(state.tracks(),v,false,"ready");}public void remove(String id){removes++;}
public static URI validateLink(String s){if(!s.startsWith("https://"))throw new IllegalArgumentException();return URI.create(s);}}

''',
    P+'client/audio/LocalMenuMusic.java': '''package com.eternalcraft.gripeverde.client.audio;
public class LocalMenuMusic {public static LocalMusicLibrary lib=new LocalMusicLibrary();public static boolean paused,stopped;public static int plays,toggles,retries,skipCalls,lastSkip;public static String title="Playing";public static String playing,error="";
public static LocalMusicLibrary library(){return lib;}public static boolean isPlaying(){return playing!=null&&!paused&&!stopped;}public static boolean isPaused(){return paused;}public static String currentId(){return playing;}public static String playbackStatus(){return error;}
public static void play(String id){plays++;playing=id;}public static void togglePause(){toggles++;paused=!paused;}public static int skips;public static void skip(int d){skipCalls++;lastSkip=d;skips+=d;}public static long elapsedSeconds(){return 72;}public static String currentTitle(){return title;}public static boolean currentIsBundled(){return playing!=null&&playing.startsWith("mod:");}public static int trackCount(){return !lib.state.enabled()?0:lib.state.tracks().size()+(lib.state.mode()==LocalMusicLibrary.Mode.MIXED?4:0);}public static void retryPlayback(){retries++;paused=false;error="";}public static void stop(){playing=null;}}
''',
})
# The paste flow uses the production allowlist, not a permissive URL double.
STUBS[P+'client/audio/LocalMusicLibrary.java'] = STUBS[P+'client/audio/LocalMusicLibrary.java'].replace(
    'public static URI validateLink(String s){if(!s.startsWith("https://"))throw new IllegalArgumentException();return URI.create(s);}',
    method((ROOT / ('src/main/java/'+P+'client/audio/LocalMusicLibrary.java')).read_text(), 'public static URI validateLink('))
STUBS['net/minecraft/client/gui/components/Tooltip.java'] = 'package net.minecraft.client.gui.components;public class Tooltip{public String text;public static Tooltip create(net.minecraft.network.chat.Component c){Tooltip t=new Tooltip();t.text=c.getString();return t;}}'
STUBS['net/minecraft/client/Minecraft.java'] = STUBS['net/minecraft/client/Minecraft.java'].replace('public class Minecraft {', 'public class Minecraft {public Keyboard keyboardHandler=new Keyboard();public static class Keyboard{public String clipboard="";public int reads;public boolean fail;public String getClipboard(){reads++;if(fail)throw new IllegalStateException("clipboard unavailable");return clipboard;}public void setClipboard(String s){if(fail)throw new IllegalStateException("clipboard unavailable");clipboard=s;}}')
STUBS['net/minecraft/client/gui/screens/Screen.java'] = STUBS['net/minecraft/client/gui/screens/Screen.java'].replace('public void setInitialFocus', 'public net.minecraft.network.chat.Component getTitle(){return net.minecraft.network.chat.Component.literal("Tools");}public void setInitialFocus')

HARNESS = r'''import java.util.*;import java.lang.reflect.*;
import com.eternalcraft.gripeverde.client.screens.*;import com.eternalcraft.gripeverde.client.widgets.*;import com.eternalcraft.gripeverde.client.audio.*;
import net.minecraft.client.*;import net.minecraft.client.gui.*;import net.minecraft.client.gui.screens.Screen;import net.minecraft.client.gui.components.*;import net.minecraft.network.chat.Component;
public class MusicScreenHarness {
 static void check(boolean ok,String why){if(!ok)throw new AssertionError(why);}
 static Object field(Object s,String name)throws Exception{var f=s.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(s);}
 static Object invoke(Object s,String name,Object...args)throws Exception{var m=Arrays.stream(s.getClass().getDeclaredMethods()).filter(v->v.getName().equals(name)).findFirst().orElseThrow();m.setAccessible(true);return m.invoke(s,args);}
 public static void main(String[] args)throws Exception{
  Screen parent=new Screen(Component.literal("parent"));var lib=LocalMenuMusic.library();List<LocalMusicLibrary.Track> tracks=new ArrayList<>();
  for(int i=0;i<40;i++)tracks.add(new LocalMusicLibrary.Track("id"+i,"Very long audio title ".repeat(10)+i,i%2==0));
  int cases=0;
  for(int width:new int[]{180,200,240,280,320,360,480,854})for(int height:new int[]{160,170,180,190,200,220,240,280,360,480}){
   lib.random=false;lib.repeat=false;LocalMenuMusic.error="";lib.state=new LocalMusicLibrary.Snapshot(tracks,true,false,"ready");DiaryMusicLibraryScreen screen=new DiaryMusicLibraryScreen(parent);screen.rebuild(width,height);
   for(var render:screen.renderables){AbstractWidget a=(AbstractWidget)render;
    check(a.width>0&&a.height>0&&a.x>=0&&a.y>=0&&a.x+a.width<=width&&a.y+a.height<=height,"music control outside viewport "+width+"x"+height);
    for(var other:screen.renderables)if(other!=render){AbstractWidget b=(AbstractWidget)other;
     check(!(a.x<b.x+b.width&&a.x+a.width>b.x&&a.y<b.y+b.height&&a.y+a.height>b.y),"music controls overlap");}
   }
   ((DiaryButton)field(screen,"mode")).action.run();screen.tick();check(lib.snapshot().mode()==LocalMusicLibrary.Mode.MIXED&&((DiaryButton)field(screen,"mode")).message.getString().equals("Mezcla"),"mode did not select Mixed");
   ((DiaryButton)field(screen,"mode")).action.run();screen.tick();check(lib.snapshot().mode()==LocalMusicLibrary.Mode.MOD&&!((DiaryButton)field(screen,"pause")).active,"mode did not select Mod");
   ((DiaryButton)field(screen,"mode")).action.run();screen.tick();check(lib.snapshot().mode()==LocalMusicLibrary.Mode.LOCAL,"mode did not select Local");
   DiaryTextField link=(DiaryTextField)field(screen,"link");link.setValue("https://youtu.be/example");screen.tick();
   check(!((DiaryButton)field(screen,"pagePrevious")).active&&((DiaryButton)field(screen,"pageNext")).active,"first page boundary buttons wrong");
   invoke(screen,"changePage",Integer.MIN_VALUE);check(field(screen,"link")==link,"boundary page action rebuilt widgets");
   check(!screen.keyPressed(269,0,0)&&(int)field(screen,"page")==0,"End hijacked URL editing");
   int sx=(int)field(screen,"x"),sy=(int)field(screen,"y");
   int rowsTop=(int)field(screen,"rowsTop");
   check(!screen.mouseScrolled(0,0,-1)&&!screen.mouseScrolled(sx+20,sy+40,-1),"wheel outside list changed page");
   check(!screen.mouseScrolled(sx+20,sy+rowsTop+3,Double.NaN)&&!screen.mouseScrolled(sx+20,sy+rowsTop+3,0),"invalid wheel delta accepted");
   check(screen.mouseScrolled(sx+20,sy+rowsTop+3,-1)&&(int)field(screen,"page")==1,"wheel did not advance");
   check(((DiaryTextField)field(screen,"link")).getValue().equals("https://youtu.be/example"),"wheel lost link");
   screen.mouseScrolled(sx+20,sy+rowsTop+3,1);((DiaryTextField)field(screen,"link")).focused=false;
   check(!screen.keyPressed(269,0,2)&&(int)field(screen,"page")==0,"modified shortcut hijacked");
   invoke(screen,"changePage",Integer.MAX_VALUE);
   check(!((DiaryButton)field(screen,"pageNext")).active&&((DiaryButton)field(screen,"pagePrevious")).active,"last page boundary buttons wrong");
   int end=(int)field(screen,"page");((DiaryButton)field(screen,"pagePrevious")).action.run();check((int)field(screen,"page")==end-1,"previous page button failed");
   ((DiaryButton)field(screen,"pageNext")).action.run();check((int)field(screen,"page")==end,"next page button failed");
   invoke(screen,"changePage",Integer.MIN_VALUE);check((int)field(screen,"page")==0,"page return failed");
   int oldSize=screen.renderables.size();invoke(screen,"changePage",1000);check((int)field(screen,"page")>0,"pagination never advanced");
   check(((DiaryTextField)field(screen,"link")).getValue().equals("https://youtu.be/example"),"pagination lost typed link");
   invoke(screen,"changePage",-1000);screen.rebuild(width,height);check(screen.renderables.size()==oldSize,"resize duplicated widgets");
   GuiGraphics g=new GuiGraphics();screen.render(g,-100,-100,0);g.flush();
   for(var t:g.texts){check(t.x()>=0&&t.x()+t.width()<=width,"music header outside viewport");
    for(var r:screen.renderables){var a=(AbstractWidget)r;check(!(t.x()<a.x+a.width&&t.x()+t.width()>a.x&&t.y()<a.y+a.height&&t.y()+t.height()>a.y),"music header overlaps control");}}
   int imports=lib.imports;Screen before=Minecraft.instance.screen;invoke(screen,"requestImport");
   check(lib.imports==imports+1&&lib.imported.equals("https://youtu.be/example"),"Add did not import exactly once");
   check(Minecraft.instance.screen==before,"Add opened a confirmation modal");
   ((DiaryTextField)field(screen,"link")).focused=true;screen.keyPressed(257,0,0);
   check(lib.imports==imports+2&&Minecraft.instance.screen==before,"Enter did not import directly exactly once");
   int removes=lib.removes;invoke(screen,"confirmRemove",tracks.get(0));
   check(Minecraft.instance.screen instanceof DiaryConfirmScreen&&((DiaryConfirmScreen)Minecraft.instance.screen).destructive,"deletion lost its explicit destructive confirmation");
   ((DiaryConfirmScreen)Minecraft.instance.screen).action.accept(false);check(lib.removes==removes&&Minecraft.instance.screen==screen,"cancel deleted audio or lost screen");
   invoke(screen,"confirmRemove",tracks.get(0));((DiaryConfirmScreen)Minecraft.instance.screen).action.accept(true);
   check(lib.removes==removes+1,"confirmed removal missing");
   LocalMenuMusic.playing="id0";lib.state=new LocalMusicLibrary.Snapshot(tracks,true,true,"importing");
   invoke(screen,"confirmRemove",tracks.get(0));((DiaryConfirmScreen)Minecraft.instance.screen).action.accept(true);
   check(lib.removes==removes+1&&"id0".equals(LocalMenuMusic.playing),"stale delete confirmation interrupted audio during another operation");
   lib.state=new LocalMusicLibrary.Snapshot(tracks.subList(1,tracks.size()),true,false,"ready");
   invoke(screen,"confirmRemove",tracks.get(0));((DiaryConfirmScreen)Minecraft.instance.screen).action.accept(true);
   check(lib.removes==removes+1&&"id0".equals(LocalMenuMusic.playing),"removed-track confirmation interrupted unrelated playback");
   LocalMenuMusic.playing=null;lib.state=new LocalMusicLibrary.Snapshot(tracks,true,false,"ready");

   int oldCancels=lib.cancels;lib.state=new LocalMusicLibrary.Snapshot(tracks,true,true,"saving");invoke(screen,"requestImport");
   check(lib.cancels==oldCancels&&lib.imports==imports+2,"Add during save cancelled another operation");
   LocalMenuMusic.error="playback_error";
   for(String code:List.of("ready","imported","removed","cancelled")){
    lib.state=new LocalMusicLibrary.Snapshot(tracks,true,false,code);GuiGraphics error=new GuiGraphics();screen.render(error,0,0,0);error.flush();
    check(error.texts.stream().anyMatch(t->t.value().startsWith("No se pudo reproducir")),"playback error hidden by "+code);
   }
   lib.state=new LocalMusicLibrary.Snapshot(tracks,true,false,"storage_error");GuiGraphics storage=new GuiGraphics();screen.render(storage,0,0,0);storage.flush();
   check(storage.texts.stream().anyMatch(t->t.value().startsWith("Error de almacenamiento")),"playback error hid storage failure");
   lib.state=new LocalMusicLibrary.Snapshot(tracks,false,false,"ready");GuiGraphics disabled=new GuiGraphics();screen.render(disabled,0,0,0);disabled.flush();
   check(disabled.texts.stream().noneMatch(t->t.value().startsWith("No se pudo reproducir")),"stale playback error shown with local disabled");
   lib.state=new LocalMusicLibrary.Snapshot(tracks,true,true,"importing");screen.tick();check(((DiaryButton)field(screen,"add")).message.getString().equals("Cancelar"),"busy did not expose cancel");
   for(var progress:List.of(new LocalMusicLibrary.ImportProgress("preparing",-1),new LocalMusicLibrary.ImportProgress("downloading",42),new LocalMusicLibrary.ImportProgress("converting",-1),new LocalMusicLibrary.ImportProgress("saving",-1))){
    lib.download=progress;GuiGraphics install=new GuiGraphics();screen.render(install,0,0,0);install.flush();
    if(progress.percent()==42)check(install.texts.stream().anyMatch(t->t.value().contains("42%")),"download percentage not visible");
    else check(install.texts.stream().noneMatch(t->t.value().contains("%")),"phase fabricated a percentage");
    for(var bar:install.rectangles){
     check(bar.x()>=0&&bar.right()<=width&&bar.y()>=0&&bar.bottom()<=height,"progress bar outside viewport");
     for(var widget:screen.renderables){var box=(AbstractWidget)widget;check(!(bar.x()<box.x+box.width&&bar.right()>box.x&&bar.y()<box.y+box.height&&bar.bottom()>box.y),"progress bar overlaps a control");}
    }
   }
   check(!((DiaryButton)field(screen,"mode")).active,"busy import allowed mode mutation");
   ((DiaryTextField)field(screen,"link")).focused=true;
   int beforeRepeat=lib.cancels,beforeImports=lib.imports;
   for(int repeat=0;repeat<5;repeat++){screen.keyPressed(257,0,0);screen.keyPressed(335,0,0);}
   check(lib.cancels==beforeRepeat&&lib.imports==beforeImports,"repeated Enter cancelled an in-flight download");
   int cancels=lib.cancels;invoke(screen,"requestImport");check(lib.cancels==cancels+1,"cancel did not reach importer");
   lib.state=new LocalMusicLibrary.Snapshot(List.of(),false,false,"ready");screen.tick();check((int)field(screen,"page")==0,"empty list retained invalid page");
   check(!((DiaryButton)field(screen,"pagePrevious")).active&&!((DiaryButton)field(screen,"pageNext")).active,"empty library retained page actions");
   lib.state=new LocalMusicLibrary.Snapshot(tracks,true,false,"ready");screen.tick();
   for(var widget:List.copyOf(screen.renderables))if(widget instanceof DiaryButton button&&button.y==sy+60&&button.message.getString().equals("☆"))button.action.run();
   check(((List<?>)field(screen,"displayed")).size()==20,"favorite-only view ignored flags");
   for(var widget:List.copyOf(screen.renderables))if(widget instanceof DiaryButton button&&button.y==sy+60&&button.message.getString().equals("★"))button.action.run();
   check(((List<?>)field(screen,"displayed")).size()==40,"favorite filter did not restore all songs");
   DiaryTextField search=(DiaryTextField)field(screen,"search");
   ((DiaryTextField)field(screen,"link")).focused=false;search.setFocused(true);
   search.setValue("39");screen.tick();check(((List<?>)field(screen,"displayed")).size()==1,"search did not filter to one title");
   invoke(screen,"clearFilters");check(((List<?>)field(screen,"displayed")).size()==40,"clear button did not reset search");
   search=(DiaryTextField)field(screen,"search");search.setValue("no matching title");screen.tick();
   GuiGraphics noMatch=new GuiGraphics();screen.render(noMatch,0,0,0);noMatch.flush();
   check(((DiaryButton)field(screen,"emptyAction")).tooltip.text.startsWith("Sin coincidencias")&&((DiaryButton)field(screen,"emptyAction")).message.getString().equals("Limpiar filtros"),"filtered empty state pretended library was empty");
   LocalMenuMusic.playing="id39";screen.focusPlaying();check((int)field(screen,"page")>0&&((List<?>)field(screen,"displayed")).size()==40,"find playing did not reset filters and reveal page");
   ((DiaryTextField)field(screen,"search")).focused=false;((DiaryTextField)field(screen,"link")).focused=false;
   boolean wasPaused=LocalMenuMusic.paused;((DiaryButton)field(screen,"pause")).action.run();check(LocalMenuMusic.paused!=wasPaused,"pause button failed");
   int oldSkips=LocalMenuMusic.skips;((DiaryButton)field(screen,"next")).action.run();check(LocalMenuMusic.skips==oldSkips+1,"next track button failed");
   ((DiaryTextField)field(screen,"search")).focused=true;oldSkips=LocalMenuMusic.skips;
   check(!screen.keyPressed(262,0,4)&&oldSkips==LocalMenuMusic.skips,"transport hijacked editor");
   invoke(screen,"showTools");check(Minecraft.instance.screen instanceof DiaryMusicToolsScreen,"tools sheet did not open");
   var tools=(DiaryMusicToolsScreen)Minecraft.instance.screen;tools.rebuild(width,height);
   for(int actionPage=0;actionPage<12;actionPage++){
    for(var widget:tools.renderables){var a=(AbstractWidget)widget;check(a.width>0&&a.x>=0&&a.y>=0&&a.x+a.width<=width&&a.y+a.height<=height,"tools outside viewport");
     for(var other:tools.renderables)if(other!=widget){var b=(AbstractWidget)other;check(!(a.x<b.x+b.width&&a.x+a.width>b.x&&a.y<b.y+b.height&&a.y+a.height>b.y),"tools overlap");}}
    invoke(tools,"changePage",1);
   }
   int lastToolsPage=11/(int)field(tools,"perPage");
   invoke(tools,"changePage",Integer.MIN_VALUE);check((int)field(tools,"page")==0,"tools previous-page control failed");
   check(!tools.keyPressed(267,0,2)&&(int)field(tools,"page")==0,"modified tools shortcut hijacked");
   invoke(tools,"changePage",1);check((int)field(tools,"page")==Math.min(1,lastToolsPage),"tools PageDown failed");
   invoke(tools,"changePage",Integer.MAX_VALUE);check((int)field(tools,"page")==lastToolsPage,"tools End failed");
   invoke(tools,"changePage",-1);check((int)field(tools,"page")==Math.max(0,lastToolsPage-1),"tools PageUp failed");
   invoke(tools,"changePage",Integer.MIN_VALUE);int tx=(int)field(tools,"x"),ty=(int)field(tools,"y");
   check(!tools.mouseScrolled(0,0,-1)&&!tools.mouseScrolled(tx+20,ty+35,Double.NaN),"invalid/outside tools wheel accepted");
   check(tools.mouseScrolled(tx+20,ty+(int)field(tools,"actionsTop")+5,-1)&&(int)field(tools,"page")==Math.min(1,lastToolsPage),"tools wheel failed");
   invoke(tools,"changePage",Integer.MAX_VALUE);check((int)field(tools,"page")==lastToolsPage,"tools large page overflow");
   invoke(tools,"changePage",Integer.MIN_VALUE);check((int)field(tools,"page")==0,"tools negative page overflow");
   boolean[] allowed={true};String[] liveLabel={"Old"};int[] runs={0};
   var liveTools=new DiaryMusicToolsScreen(screen,Component.literal("Live"),List.of(new DiaryMusicToolsScreen.Action(()->liveLabel[0],()->allowed[0],()->runs[0]++)));
   liveTools.rebuild(width,height);
   @SuppressWarnings("unchecked") var liveButtons=(List<DiaryButton>)field(liveTools,"actionButtons");DiaryButton live=liveButtons.get(0);
   allowed[0]=false;liveLabel[0]="Updated";live.action.run();check(runs[0]==0,"stale action ignored live predicate");
   int liveWidgets=liveTools.renderables.size();liveTools.tick();check(!live.active&&live.message.getString().equals("Updated"),"tools state/label did not refresh");
   allowed[0]=true;liveTools.tick();check(live.active&&((List<?>)field(liveTools,"actionButtons")).get(0)==live,"live tools rebuilt widgets or stayed disabled");
   live.action.run();check(runs[0]==1,"re-enabled action failed");
   for(int i=0;i<100;i++)liveTools.tick();check(liveWidgets==liveTools.renderables.size(),"live tools accumulated widgets");
   @SuppressWarnings("unchecked") var actions=(List<DiaryMusicToolsScreen.Action>)field(tools,"actions");
   actions.get(0).run().run();check(lib.shuffle(),"shuffle action did not update preference");
   actions.get(1).run().run();check(lib.repeatOne(),"repeat action did not update preference");
   actions.get(3).run().run();check(Minecraft.instance.keyboardHandler.clipboard.contains("Very long audio title")&&!Minecraft.instance.keyboardHandler.clipboard.contains("https://"),"copy action omitted titles or leaked links");
   LocalMenuMusic.paused=true;LocalMenuMusic.error="playback_error";actions.get(4).run().run();check(!LocalMenuMusic.paused&&LocalMenuMusic.error.isEmpty(),"retry action did not recover");
   int oldRecovers=lib.recovers;lib.recoverable=2;
   lib.state=new LocalMusicLibrary.Snapshot(tracks.subList(0,2),true,false,"recoverable");
   check(actions.get(7).enabled().getAsBoolean(),"recovery action disabled with space/candidates");
   actions.get(7).run().run();check(lib.recovers==oldRecovers+1,"recovery action did not invoke worker");
   lib.state=new LocalMusicLibrary.Snapshot(tracks,true,false,"ready");check(!actions.get(7).enabled().getAsBoolean(),"full library allowed recovery");
   lib.state=new LocalMusicLibrary.Snapshot(tracks.subList(0,2),true,true,"importing");check(!actions.get(7).enabled().getAsBoolean(),"busy library allowed recovery");
   lib.recoverable=0;lib.state=new LocalMusicLibrary.Snapshot(tracks,true,false,"ready");
   String[] renamed={null};int[] saves={0};var editor=new DiaryMusicToolsScreen(screen,Component.literal("Rename"),"old",value->{renamed[0]=value;saves[0]++;});editor.rebuild(width,height);
   DiaryTextField titleField=(DiaryTextField)field(editor,"field");titleField.setValue("   ");editor.tick();
   check(!((DiaryButton)field(editor,"save")).active,"blank rename enabled Save");
   ((DiaryButton)field(editor,"save")).action.run();check(saves[0]==0,"blank rename committed");
   titleField.setValue("new draft");titleField.setCursorPosition(3);editor.tick();
   check(((DiaryButton)field(editor,"save")).active,"valid rename stayed disabled");editor.rebuild(width,height);
   check(((DiaryTextField)field(editor,"field")).getCursorPosition()==3,"rename resize lost cursor");
   check(!editor.keyPressed(267,0,0)&&!editor.mouseScrolled(width/2,height/2,-1),"rename editor hijacked paging gestures");
   check(((DiaryTextField)field(editor,"field")).getValue().equals("new draft"),"rename resize lost draft");
   editor.keyPressed(257,0,0);check("new draft".equals(renamed[0])&&Minecraft.instance.screen==screen,"rename did not save/return");
   editor.keyPressed(257,0,0);editor.keyPressed(335,0,0);check(saves[0]==1,"repeated rename submission committed twice");
   renamed[0]=null;editor.onClose();check(renamed[0]==null,"Back committed rename");
   LocalMenuMusic.playing=null;screen.onClose();check(Minecraft.instance.screen==parent,"music library lost its parent");cases++;
  }
  System.out.println("Music library GUI: "+cases+" layouts, resize, direct imports, deletion confirmation and pagination passed");
 }
}'''


EXPERIENCE_HARNESS = r'''import java.util.*;import java.lang.reflect.*;
import com.eternalcraft.gripeverde.client.screens.*;import com.eternalcraft.gripeverde.client.widgets.*;import com.eternalcraft.gripeverde.client.audio.*;
import net.minecraft.client.*;import net.minecraft.client.gui.screens.Screen;import net.minecraft.network.chat.Component;
public class MusicExperienceHarness{
 static int checks;
 static void check(boolean ok,String why){checks++;if(!ok)throw new AssertionError(why);}
 static Object field(Object s,String name)throws Exception{var f=s.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(s);}
 static void set(Object s,String name,Object v)throws Exception{var f=s.getClass().getDeclaredField(name);f.setAccessible(true);f.set(s,v);}
 static Object call(Object s,String name,Object...args)throws Exception{var m=Arrays.stream(s.getClass().getDeclaredMethods()).filter(v->v.getName().equals(name)).findFirst().orElseThrow();m.setAccessible(true);return m.invoke(s,args);}
 static DiaryTextField editor(Object s,String name)throws Exception{return (DiaryTextField)field(s,name);}
 static DiaryButton button(Object s,String name)throws Exception{return (DiaryButton)field(s,name);}
 static int number(Object s,String name)throws Exception{return (int)field(s,name);}
 public static void main(String[] args)throws Exception{
 var lib=LocalMenuMusic.library();var tracks=new ArrayList<LocalMusicLibrary.Track>();
 for(int i=0;i<40;i++)tracks.add(new LocalMusicLibrary.Track("t"+i,"Música del Café "+i,i%2==0));
 lib.state=new LocalMusicLibrary.Snapshot(tracks,true,false,"ready");
 var screen=new DiaryMusicLibraryScreen(new Screen(Component.literal("parent")));screen.rebuild(480,360);
 switch(args[0]){
 case "transport_live_guards": {
 for(var mode:LocalMusicLibrary.Mode.values())for(int size:new int[]{0,1,40})for(boolean busy:new boolean[]{false,true})for(boolean playing:new boolean[]{false,true}){
  lib.state=new LocalMusicLibrary.Snapshot(tracks,LocalMusicLibrary.Mode.LOCAL,false,"ready");screen.rebuild(480,360);
  var pause=button(screen,"pause");var previous=button(screen,"previous");var next=button(screen,"next");
  // The old widgets are still active: change ownership/queue without ticking.
  lib.state=new LocalMusicLibrary.Snapshot(tracks.subList(0,size),mode,busy,busy?"importing":"ready");
  LocalMenuMusic.playing=playing?"t0":null;LocalMenuMusic.paused=false;LocalMenuMusic.stopped=false;
  boolean allowed=mode!=LocalMusicLibrary.Mode.MOD&&(size>0||mode==LocalMusicLibrary.Mode.MIXED);
  int toggles=LocalMenuMusic.toggles,retries=LocalMenuMusic.retries,skips=LocalMenuMusic.skipCalls;
  pause.action.run();check(LocalMenuMusic.toggles==toggles+(allowed&&playing?1:0)&&LocalMenuMusic.retries==retries+(allowed&&!playing?1:0),"stale transport changed unavailable queue or rejected valid playback");
  next.action.run();check(LocalMenuMusic.skipCalls==skips+(allowed?1:0),"stale Next bypassed live ownership");if(allowed)check(LocalMenuMusic.lastSkip==1,"Next direction reversed");
  previous.action.run();check(LocalMenuMusic.skipCalls==skips+(allowed?2:0),"stale Previous bypassed live ownership");if(allowed)check(LocalMenuMusic.lastSkip==-1,"Previous direction reversed");
  screen.tick();check(button(screen,"pause").active==allowed&&button(screen,"next").active==allowed&&button(screen,"previous").active==allowed,"visible transport disagrees with action predicates");
 }
 check(lib.imports==0&&lib.cancels==0&&lib.removes==0,"transport touched import or storage");
 break; }
 case "playing_locator_live": {
 for(var mode:LocalMusicLibrary.Mode.values())for(String id:new String[]{"t25","missing","mod:0",""})for(boolean paused:new boolean[]{false,true})for(boolean stopped:new boolean[]{false,true})for(boolean busy:new boolean[]{false,true}){
  lib.state=new LocalMusicLibrary.Snapshot(tracks,mode,busy,busy?"importing":"ready");
  LocalMenuMusic.playing=id.isEmpty()?null:id;LocalMenuMusic.paused=paused;LocalMenuMusic.stopped=stopped;
  editor(screen,"search").setValue("missing");set(screen,"favoritesOnly",true);screen.tick();
  var search=editor(screen,"search");editor(screen,"link").setValue("https://youtu.be/keep");
  boolean allowed=mode!=LocalMusicLibrary.Mode.MOD&&id.equals("t25")&&(paused||!stopped);
  check(button(screen,"nowPlaying").active==allowed,"locator UI accepts stale/bundled/removed playback");
  call(screen,"showTools");var tools=(DiaryMusicToolsScreen)Minecraft.instance.screen;
  @SuppressWarnings("unchecked") var actions=(List<DiaryMusicToolsScreen.Action>)field(tools,"actions");
  check(actions.get(2).enabled().getAsBoolean()==allowed,"tools locator disagrees with player");
  screen.focusPlaying();
  if(allowed){check(editor(screen,"search").getValue().isEmpty()&&!(boolean)field(screen,"favoritesOnly"),"valid locator did not clear filters");int start=number(screen,"page")*number(screen,"perPage");check(start<=25&&25<start+number(screen,"perPage"),"valid locator missed playing ID");}
  else check(editor(screen,"search")==search&&search.getValue().equals("missing")&&(boolean)field(screen,"favoritesOnly"),"stale locator erased user's filtered view");
  check(editor(screen,"link").getValue().equals("https://youtu.be/keep"),"locator erased import draft");
 }
 var search=editor(screen,"search");String before=search.getValue();call(screen,"locateTrack","deleted");call(screen,"locateTrack",(Object)null);
 check(editor(screen,"search")==search&&search.getValue().equals(before),"removed-track locator reset view");
 break; }
 case "mixed_retry_live": {
 for(var mode:LocalMusicLibrary.Mode.values())for(int size:new int[]{0,1,40})for(boolean busy:new boolean[]{false,true}){
  lib.state=new LocalMusicLibrary.Snapshot(tracks.subList(0,size),mode,busy,busy?"importing":"ready");
  call(screen,"showTools");var tools=(DiaryMusicToolsScreen)Minecraft.instance.screen;
  @SuppressWarnings("unchecked") var actions=(List<DiaryMusicToolsScreen.Action>)field(tools,"actions");
  boolean allowed=mode!=LocalMusicLibrary.Mode.MOD&&(size>0||mode==LocalMusicLibrary.Mode.MIXED);
  check(actions.get(4).enabled().getAsBoolean()==allowed,"retry disagrees with real queue, including Mixed without locals");
  LocalMenuMusic.paused=true;LocalMenuMusic.error="playback_error";int retries=LocalMenuMusic.retries;var before=Minecraft.instance.screen;
  actions.get(4).run().run();check(LocalMenuMusic.retries==retries+(allowed?1:0),"retry action skipped valid or changed disabled playback");
  check(allowed?(!LocalMenuMusic.paused&&LocalMenuMusic.error.isEmpty()&&Minecraft.instance.screen==screen):(LocalMenuMusic.paused&&LocalMenuMusic.error.equals("playback_error")&&Minecraft.instance.screen==before),"blocked retry changed state/navigation");
  lib.state=new LocalMusicLibrary.Snapshot(List.of(),LocalMusicLibrary.Mode.MOD,false,"ready");retries=LocalMenuMusic.retries;before=Minecraft.instance.screen;
  actions.get(4).run().run();check(LocalMenuMusic.retries==retries&&Minecraft.instance.screen==before,"retained retry ignores new mode");
 }
 break; }
 case "row_playback_context": {
 for(boolean english:new boolean[]{false,true})for(var mode:LocalMusicLibrary.Mode.values())for(boolean paused:new boolean[]{false,true})for(boolean stopped:new boolean[]{false,true}){
  com.eternalcraft.gripeverde.client.lore.Discoveries.english=english;lib.state=new LocalMusicLibrary.Snapshot(tracks,mode,false,"ready");
  editor(screen,"search").setValue("");set(screen,"favoritesOnly",false);screen.tick();call(screen,"changePage",Integer.MIN_VALUE);
  LocalMenuMusic.playing="t0";LocalMenuMusic.paused=paused;LocalMenuMusic.stopped=stopped;screen.tick();
  @SuppressWarnings("unchecked") var rows=(List<DiaryButton>)field(screen,"trackButtons");
  boolean current=mode!=LocalMusicLibrary.Mode.MOD&&(paused||!stopped);
  check(rows.get(0).message.getString().startsWith("|| ")== (current&&paused),"paused row marker incorrect");
  check(rows.get(0).message.getString().startsWith("> ")== (current&&!paused),"playing row marker survived stop/mode switch");
  check(rows.get(0).tooltip.text.contains(tracks.get(0).title()),"row help hides full title");
  check(rows.get(0).tooltip.text.contains(english?"beginning":"inicio")==current,"row action doesn't explain replay from beginning");
  check(rows.get(1).tooltip.text.contains(english?"Play local":"Reproducir pista local"),"other track misrepresented as current");
  check(!rows.get(1).tooltip.text.contains(english?"beginning":"inicio"),"other track described as current replay");
  String transport=button(screen,"next").tooltip.text;
  check(transport.contains(mode==LocalMusicLibrary.Mode.MOD?(english?"mode":"modo"):(english?"Full queue":"Cola completa")),"transport help missing ownership/full queue");
  editor(screen,"search").setValue("39");screen.tick();
  if(mode!=LocalMusicLibrary.Mode.MOD)check(button(screen,"next").tooltip.text.contains(mode==LocalMusicLibrary.Mode.MIXED?"44":"40"),"filter changed described playback queue");
 }
 break; }
 case "retained_row_actions": {
 @SuppressWarnings("unchecked") var rows=(List<DiaryButton>)field(screen,"trackButtons");var old=rows.get(0);int plays=LocalMenuMusic.plays;
 var reversed=new ArrayList<>(tracks);Collections.reverse(reversed);
 lib.state=new LocalMusicLibrary.Snapshot(reversed,true,false,"ready");old.action.run();
 check(LocalMenuMusic.plays==plays+1&&LocalMenuMusic.playing.equals("t0"),"reordered list action played new occupant instead of captured track ID");
 lib.state=new LocalMusicLibrary.Snapshot(tracks.subList(1,40),true,false,"ready");plays=LocalMenuMusic.plays;old.action.run();check(LocalMenuMusic.plays==plays,"removed row still plays");
 lib.state=new LocalMusicLibrary.Snapshot(tracks,true,true,"importing");old.action.run();check(LocalMenuMusic.plays==plays,"busy row still plays");
 check(lib.imports==0&&lib.removes==0,"retained playback action modifies library");
 break; }
 case "player_source_context": {
 for(boolean english:new boolean[]{false,true})for(var mode:LocalMusicLibrary.Mode.values())for(int size:new int[]{0,40})for(String id:new String[]{"t0","missing","mod:0",""})for(boolean paused:new boolean[]{false,true})for(boolean stopped:new boolean[]{false,true})for(int height:new int[]{180,360}){
  com.eternalcraft.gripeverde.client.lore.Discoveries.english=english;
  lib.state=new LocalMusicLibrary.Snapshot(tracks.subList(0,size),mode,false,"ready");
  LocalMenuMusic.playing=id.isEmpty()?null:id;LocalMenuMusic.paused=paused;LocalMenuMusic.stopped=stopped;LocalMenuMusic.title="OwnerTrack";
  screen.rebuild(480,height);
  boolean actual=mode!=LocalMusicLibrary.Mode.MOD&&(paused||!stopped)&&((id.equals("t0")&&size>0)||(id.equals("mod:0")&&mode==LocalMusicLibrary.Mode.MIXED));
  check((boolean)call(screen,"hasCurrentPlayback")==actual,"owner validation accepts removed/stopped/foreign track");
  String info=(String)call(screen,"nowPlayingText");
  check(info.contains("OwnerTrack")==actual,"player claims stale title as current");
  if(mode!=LocalMusicLibrary.Mode.MOD)check(info.startsWith(actual?(paused?(english?"Paused":"Pausa"):(english?"Playing":"Suena")):(english?"Not playing":"Sin reproducción")),"player status disagrees with source");
  var g=new net.minecraft.client.gui.GuiGraphics();screen.render(g,-100,-100,0);g.flush();
  if(height==360){
   check(g.rectangles.stream().anyMatch(r->r.color()==(actual?0xFF96723D:0xFF86775F)),"engraved record disagrees with idle/active source");
  }else{
   check(g.texts.stream().anyMatch(t->t.value().contains("OwnerTrack"))==(actual&&!paused&&!stopped),"compact header exposes stale elapsed/title");
  }
  call(screen,"showTools");var tools=(DiaryMusicToolsScreen)Minecraft.instance.screen;
  @SuppressWarnings("unchecked") var actions=(List<DiaryMusicToolsScreen.Action>)field(tools,"actions");
  check(actions.get(10).enabled().getAsBoolean()==actual,"copy current enabled for unavailable source");
 }
 break; }
 case "copy_current_live": {
 for(boolean playing:new boolean[]{false,true})for(boolean paused:new boolean[]{false,true})for(String title:new String[]{"Playing\nTitle","", "  ","\u0000\u0001","\u2028\u2029"}){
  LocalMenuMusic.playing=playing?"t0":null;LocalMenuMusic.stopped=false;LocalMenuMusic.paused=paused;LocalMenuMusic.title=title;
  Minecraft.instance.keyboardHandler.clipboard="Keep clipboard";set(screen,"clipboardNoticeTicks",0);call(screen,"copyCurrentTitle");
  boolean allowed=playing&&title.equals("Playing\nTitle");
  check(Minecraft.instance.keyboardHandler.clipboard.equals(allowed?"Playing Title":"Keep clipboard"),"stale/blank current title overwrote clipboard");
  check(number(screen,"clipboardNoticeTicks")== (allowed?60:0),"no-op copy announced success");
 }
 lib.state=new LocalMusicLibrary.Snapshot(List.of(),LocalMusicLibrary.Mode.MIXED,false,"ready");
 LocalMenuMusic.playing="mod:0";LocalMenuMusic.title="Bundled title";LocalMenuMusic.paused=false;call(screen,"copyCurrentTitle");
 check(Minecraft.instance.keyboardHandler.clipboard.equals("Bundled title"),"bundled title copy regressed");
 break; }
 case "pending_query_navigation": {
 for(int width:new int[]{240,320,480,854})for(int height:new int[]{180,224,280,360,480})for(int navigation:new int[]{0,1,2}){
  editor(screen,"search").setValue("");screen.tick();screen.rebuild(width,height);call(screen,"changePage",2);
  editor(screen,"link").setValue("https://youtu.be/draft");editor(screen,"link").setCursorPosition(9);editor(screen,"link").setHighlightPos(2);
  editor(screen,"search").setValue("1");editor(screen,"search").setCursorPosition(1);editor(screen,"search").setFocused(true);editor(screen,"link").setFocused(false);
  int tabs=UiSounds.tabs;
  if(navigation==1)screen.rebuild(width,height+1);
  else if(navigation==2)check(screen.mouseScrolled(number(screen,"x")+20,number(screen,"y")+number(screen,"rowsTop")+3,-1),"pending-query wheel not handled");
  else call(screen,"changePage",1);
  check(number(screen,"page")==0,"pending query skipped first results");
  check(((List<?>)field(screen,"displayed")).size()==13,"pending query not applied before navigation");
  check(editor(screen,"search").getValue().equals("1")&&editor(screen,"search").cursor==1&&editor(screen,"search").isFocused(),"pending query/cursor/focus lost");
  check(editor(screen,"link").getValue().equals("https://youtu.be/draft")&&editor(screen,"link").cursor==9&&editor(screen,"link").highlight==2,"navigation lost link selection");
  check(UiSounds.tabs==tabs,"query synchronization sounded like page turn");
 }
 check(lib.imports==0&&lib.removes==0,"search/navigation modified stored audio");
 break; }
 case "library_page_feedback": {
 for(boolean fail:new boolean[]{false,true}){
  UiSounds.fail=fail;call(screen,"changePage",Integer.MIN_VALUE);int tabs=UiSounds.tabs;
  call(screen,"changePage",0);call(screen,"changePage",-1);check(UiSounds.tabs==tabs,"first-page boundary/no-op made sound");
  call(screen,"changePage",1);check(UiSounds.tabs==tabs+1&&number(screen,"page")==1,"page turn failed or sounded twice");
  call(screen,"changePage",Integer.MAX_VALUE);int last=number(screen,"page"),end=UiSounds.tabs;
  var stable=editor(screen,"search");call(screen,"changePage",1);check(number(screen,"page")==last&&UiSounds.tabs==end&&editor(screen,"search")==stable,"end boundary rebuilt fields or sounded");
  call(screen,"changePage",Integer.MIN_VALUE);check(number(screen,"page")==0&&UiSounds.tabs==end+1,"return page did not complete under audio failure");
 }
 break; }
 case "clear_state": {
 check(!button(screen,"clearSearch").active,"clear active without filters");
 for(String query:new String[]{"cafe","missing"," ","\u00a0"}){
  editor(screen,"search").setValue(query);screen.tick();check(button(screen,"clearSearch").active,"clear disabled with typed query");
  button(screen,"clearSearch").action.run();check(!button(screen,"clearSearch").active&&editor(screen,"search").getValue().isEmpty(),"clear state stale after clearing");
 }
 set(screen,"favoritesOnly",true);screen.tick();check(button(screen,"clearSearch").active,"favorite-only filter cannot be cleared");
 button(screen,"clearSearch").action.run();check(!button(screen,"clearSearch").active&&!(boolean)field(screen,"favoritesOnly"),"favorite filter retained");
 lib.state=new LocalMusicLibrary.Snapshot(tracks,true,true,"importing");editor(screen,"search").setValue("1");screen.tick();
 check(button(screen,"clearSearch").active,"busy library unnecessarily locks view-only clear");
 button(screen,"clearSearch").action.run();check(!button(screen,"clearSearch").active&&lib.imports==0&&lib.cancels==0&&lib.removes==0,"clear changed import lifecycle");
 break; }
 case "feedback_failure_isolation": {
 UiSounds.fail=true;
 for(String code:new String[]{"imported","runtime_error","recovered","invalid_link"}){
  lib.state=new LocalMusicLibrary.Snapshot(tracks,true,true,"importing");screen.tick();
  editor(screen,"search").setValue("1");lib.state=new LocalMusicLibrary.Snapshot(tracks,true,false,code);
  int cues=UiSounds.successes+UiSounds.errors;screen.tick();
  check(UiSounds.successes+UiSounds.errors==cues+1,"failed cue not attempted");
  check(((List<?>)field(screen,"displayed")).size()==13&&editor(screen,"link").editable,"failed cue blocked filtering or control updates");
  screen.tick();screen.rebuild(320,280);screen.tick();check(UiSounds.successes+UiSounds.errors==cues+1,"failed cue repeated after resize/tick");
  editor(screen,"search").setValue("");screen.tick();
 }
 break; }
 case "status_tooltip": {
 for(boolean english:new boolean[]{false,true})for(int width:new int[]{180,240,320,480,854})for(int height:new int[]{160,224,360})for(String code:new String[]{"ready","runtime_error","imported"}){
  com.eternalcraft.gripeverde.client.lore.Discoveries.english=english;screen.rebuild(width,height);int x=number(screen,"x"),y=number(screen,"y"),w=number(screen,"w");
  String message="Important detailed status ".repeat(20);
  for(int mx:new int[]{x+7,x+8,x+20,x+w-9,x+w-8})for(int my:new int[]{y+19,y+20,y+32,y+33}){
   var g=new net.minecraft.client.gui.GuiGraphics();call(screen,"drawStatusTooltip",g,code,message,mx,my);
   boolean inside=mx>=x+8&&mx<x+w-8&&my>=y+20&&my<y+33;
   check(g.tooltips.equals(inside?List.of(message):List.of()),"status tooltip bounds/full text incorrect");
  }
  var g=new net.minecraft.client.gui.GuiGraphics();call(screen,"drawStatusTooltip",g,code,"OK",x+20,y+22);check(g.tooltips.isEmpty(),"fitting status shows unnecessary tooltip");
  int available=w-20-(code.equals("ready")?0:12);
  for(int chars:new int[]{available/6,available/6+1}){
   g=new net.minecraft.client.gui.GuiGraphics();String edge="W".repeat(chars);call(screen,"drawStatusTooltip",g,code,edge,x+20,y+22);
   check(g.tooltips.size()==(screen.font.width(edge)>available?1:0),"status fitting ignored severity icon width");
  }
 }
 screen.rebuild(240,180);lib.state=new LocalMusicLibrary.Snapshot(tracks,true,false,"runtime_error");
 var g=new net.minecraft.client.gui.GuiGraphics();screen.render(g,number(screen,"x")+20,number(screen,"y")+22,0);
 check(g.tooltips.size()==1,"render did not expose full status");
 break; }
 case "paste": {
 var keyboard=Minecraft.instance.keyboardHandler;
 check(keyboard.reads==0,"clipboard inspected on open");
 editor(screen,"link").setValue("https://youtu.be/draft");editor(screen,"link").setCursorPosition(3);editor(screen,"link").setHighlightPos(8);
 var before=editor(screen,"link").snapshotEditingState();
 for(String value:List.of("", "password-not-a-link", "https://evil.example/private", "https://open.spotify.com/track/123", "x".repeat(2049))){
  keyboard.clipboard=value;call(screen,"pasteLink");
  check(editor(screen,"link").snapshotEditingState().equals(before),"invalid clipboard replaced draft/selection");
  check(lib.imports==0,"paste started a download");
 }
 keyboard.fail=true;call(screen,"pasteLink");keyboard.fail=false;
 check(editor(screen,"link").snapshotEditingState().equals(before),"clipboard failure changed draft");
 for(String value:List.of("  https://youtu.be/valid  ","https://soundcloud.com/artist/song","https://artist.bandcamp.com/track/song")){
  keyboard.clipboard=value;button(screen,"paste").action.run();check(editor(screen,"link").getValue().equals(value.strip()),"supported link not pasted");
  check(editor(screen,"link").isFocused()&&lib.imports==0,"paste did not focus field or started import");
 }
 int reads=keyboard.reads;
 lib.state=new LocalMusicLibrary.Snapshot(tracks,true,true,"importing");screen.tick();
 check(!button(screen,"paste").active,"paste enabled during import");call(screen,"pasteLink");check(keyboard.reads==reads,"stale paste read clipboard during import");
 lib.state=new LocalMusicLibrary.Snapshot(tracks,true,false,"ready");screen.tick();
 screen.rebuild(240,280);check(field(screen,"paste")==null,"paste crowded narrow viewport");
 screen.rebuild(480,360);check(editor(screen,"link").getValue().equals("https://artist.bandcamp.com/track/song"),"resizing lost pasted link");
 for(int i=0;i<60;i++)screen.tick();check((int)field(screen,"clipboardNoticeTicks")==0,"clipboard notice did not expire");
 check(keyboard.reads==reads,"render/tick/resize inspected clipboard");
 break; }
 case "feedback":
 lib.state=new LocalMusicLibrary.Snapshot(tracks,true,true,"importing");screen.tick();
 lib.state=new LocalMusicLibrary.Snapshot(tracks,true,false,"imported");screen.tick();
 check(UiSounds.successes==1&&UiSounds.errors==0,"completion cue missing");
 screen.rebuild(320,280);for(int i=0;i<20;i++)screen.tick();
 check(UiSounds.successes==1,"resize/repeated tick replayed completion");
 lib.state=new LocalMusicLibrary.Snapshot(tracks,true,true,"importing");screen.tick();
 lib.state=new LocalMusicLibrary.Snapshot(tracks,true,false,"runtime_error");screen.tick();screen.tick();
 check(UiSounds.errors==1,"failure cue missing or repeated");
 var reopened=new DiaryMusicLibraryScreen(null);reopened.rebuild(320,280);reopened.tick();
 check(UiSounds.errors==1,"opening old error sounded like a new failure");
 lib.state=new LocalMusicLibrary.Snapshot(tracks,true,false,"cancelled");screen.tick();
 check(UiSounds.errors==1,"cancel treated as failure");break;
 case "record":
 LocalMenuMusic.playing="t0";screen.tick();float angle=(float)field(screen,"recordTurns");
 check(angle>0,"record did not turn while playing");
 LocalMenuMusic.paused=true;for(int i=0;i<20;i++)screen.tick();
 check((float)field(screen,"recordTurns")==angle,"paused record moved");
 LocalMenuMusic.paused=false;com.eternalcraft.gripeverde.client.util.MotionPolicy.reduced=true;
 for(int i=0;i<20;i++)screen.tick();check((float)field(screen,"recordTurns")==angle,"reduced motion moved record");
 for(boolean playing:new boolean[]{false,true})for(boolean paused:new boolean[]{false,true})for(float phase:new float[]{0,0.25f,0.5f,0.75f,Float.NaN}){
  var g=new net.minecraft.client.gui.GuiGraphics();
  com.eternalcraft.gripeverde.client.render.PlaybackSeal.draw(g,10,20,playing,paused,phase);
  for(var r:g.rectangles)check(r.x()>=10&&r.y()>=20&&r.right()<=30&&r.bottom()<=40,"record overflowed its reserved column");
 }
 break;
 case "search":
 var before=List.copyOf(tracks);
 check(MusicLibraryView.select(tracks,"CAFE música",MusicLibraryView.Sort.IMPORTED,false).size()==40,"out of order/accent search failed");
 check(MusicLibraryView.select(tracks,"  cafe\u00a0\u2003música  ",MusicLibraryView.Sort.IMPORTED,true).size()==20,"unicode spaces/favorite search failed");
 check(MusicLibraryView.select(tracks,"cafe missing",MusicLibraryView.Sort.IMPORTED,false).isEmpty(),"search used OR instead of AND");
 check(MusicLibraryView.select(tracks,"t1",MusicLibraryView.Sort.IMPORTED,false).isEmpty(),"query matched private ID instead of title");
 MusicLibraryView.select(tracks,"cafe",MusicLibraryView.Sort.RECENT,false);check(tracks.equals(before),"view changed playback order");break;
 case "filters":
 editor(screen,"link").setValue("https://youtu.be/keep-draft");set(screen,"favoritesOnly",true);editor(screen,"search").setValue("not found");screen.tick();
 check(((List<?>)field(screen,"displayed")).isEmpty(),"filter fixture did not empty view");
 var clear=screen.renderables.stream().filter(r->r instanceof DiaryButton b&&b.tooltip!=null&&b.tooltip.text.startsWith("Limpiar búsqueda")).map(r->(DiaryButton)r).findFirst().orElseThrow();clear.action.run();
 check(!(boolean)field(screen,"favoritesOnly")&&editor(screen,"search").getValue().isEmpty()&&((List<?>)field(screen,"displayed")).size()==40,"clear did not restore entire library");
 check(editor(screen,"link").getValue().equals("https://youtu.be/keep-draft"),"clear lost import draft");
 set(screen,"favoritesOnly",true);editor(screen,"search").setValue("cafe");editor(screen,"link").setFocused(false);editor(screen,"search").setFocused(true);screen.tick();
 check(!screen.keyPressed(256,0,0)&&!editor(screen,"search").getValue().isEmpty(),"Escape was hijacked instead of leaving normal Back behavior");
 call(screen,"clearFilters");check(!(boolean)field(screen,"favoritesOnly"),"clear control left favorite filter active");break;
 case "mouse_controls":
 editor(screen,"link").setValue("https://youtu.be/selected");editor(screen,"search").setValue("cafe");screen.tick();
 editor(screen,"link").setFocused(false);editor(screen,"search").setFocused(false);
 int removedSkips=LocalMenuMusic.skips;boolean paused=LocalMenuMusic.paused;int pageBefore=number(screen,"page");
 for(int[] binding:new int[][]{{70,2},{76,2},{263,4},{262,4},{32,0},{266,0},{267,0},{268,0},{269,0}})
  check(!screen.keyPressed(binding[0],0,binding[1]),"removed menu shortcut still handled");
 check(LocalMenuMusic.skips==removedSkips&&LocalMenuMusic.paused==paused&&number(screen,"page")==pageBefore,"removed shortcuts mutated state");
 var search=editor(screen,"search");search.setFocused(true);search.setCursorPosition(4);search.setHighlightPos(1);
 screen.rebuild(480,320);check(editor(screen,"search").cursor==4&&editor(screen,"search").highlight==1,"mouse selection lost on resize");
 check(lib.imports==0,"key combination imported audio");break;
 case "player":
 LocalMenuMusic.playing="t25";screen.tick();var now=button(screen,"nowPlaying");
 check(now!=null&&now.active&&now.message.getString().contains("1:12")&&now.message.getString().contains("Local"),"dedicated player missing time/source");
 set(screen,"favoritesOnly",true);editor(screen,"search").setValue("missing");screen.tick();button(screen,"nowPlaying").action.run();
 check(!(boolean)field(screen,"favoritesOnly")&&editor(screen,"search").getValue().isEmpty(),"find playing did not clear filters");
 int page=number(screen,"page"),per=number(screen,"perPage");check(25>=page*per&&25<(page+1)*per,"find playing missed selected page");
 LocalMenuMusic.paused=true;screen.tick();check(button(screen,"pause").message.getString().equals("Reanudar")&&button(screen,"nowPlaying").message.getString().startsWith("Pausa"),"pause state not explicit");
 check(!button(screen,"nowPlaying").message.getString().contains("0:00"),"paused player fabricated elapsed time");
 @SuppressWarnings("unchecked") var rows=(List<DiaryButton>)field(screen,"trackButtons");
 check(rows.stream().anyMatch(b->b.message.getString().startsWith("|| ")),"paused selection disappeared from list");
 LocalMenuMusic.paused=false;screen.tick();check(button(screen,"pause").message.getString().equals("Pausa"),"pause mislabeled Stop");
 screen.rebuild(320,180);check(field(screen,"nowPlaying")==null&&button(screen,"pause").tooltip.text.contains("Local"),"compact viewport lost player details");break;
 case "resize":
 call(screen,"changePage",2);int anchor=number(screen,"page")*number(screen,"perPage");
 screen.rebuild(320,224);int start=number(screen,"page")*number(screen,"perPage");
 check(start<=anchor&&anchor<start+number(screen,"perPage"),"resize lost visible track anchor");
 check(((List<?>)field(screen,"displayed")).size()==40,"resize mutated library view");break;
 case "empty_actions":
 editor(screen,"link").setValue("https://youtu.be/draft");set(screen,"favoritesOnly",true);editor(screen,"search").setValue("missing");screen.tick();
 check(button(screen,"emptyAction").message.getString().equals("Limpiar filtros"),"no actionable empty search");
 button(screen,"emptyAction").action.run();
 check(!(boolean)field(screen,"favoritesOnly")&&editor(screen,"search").getValue().isEmpty()&&((List<?>)field(screen,"displayed")).size()==40,"empty view action failed to restore tracks");
 check(editor(screen,"link").getValue().endsWith("draft")&&lib.removes==0&&lib.imports==0,"clear action changed data/import draft");
 lib.state=new LocalMusicLibrary.Snapshot(List.of(),true,false,"ready");screen.tick();
 check(button(screen,"emptyAction").message.getString().equals("Añadir canción"),"empty library did not offer import focus");
 editor(screen,"link").setFocused(false);button(screen,"emptyAction").action.run();
 check(editor(screen,"link").isFocused()&&lib.imports==0,"empty library action downloaded without explicit Add");
 lib.state=new LocalMusicLibrary.Snapshot(List.of(),true,true,"loading");screen.tick();
 check(!button(screen,"emptyAction").active,"empty library import hint active during loading");break;
 case "hints":
 check(button(screen,"mode").tooltip.text.contains("solo canciones locales")&&button(screen,"mode").tooltip.text.contains("mod + canciones locales"),"mode hint omits current/next source");
 var oldHint=button(screen,"mode").tooltip;var oldAdd=button(screen,"add").tooltip;screen.tick();
 check(button(screen,"mode").tooltip==oldHint&&button(screen,"add").tooltip==oldAdd,"stable hints rebuilt on every tick");
 button(screen,"mode").action.run();screen.tick();check(button(screen,"mode").tooltip.text.contains("solo música del mod"),"mode hint stale after cycle");
 lib.state=new LocalMusicLibrary.Snapshot(tracks,true,true,"importing");screen.tick();check(button(screen,"add").tooltip.text.contains("Cancelar"),"cancel action has import hint");
 lib.state=new LocalMusicLibrary.Snapshot(tracks,true,false,"ready");LocalMenuMusic.playing="t0";screen.tick();
 check(button(screen,"pause").tooltip.text.startsWith("Pausar"),"pause hint omits action");
 LocalMenuMusic.paused=true;screen.tick();check(button(screen,"pause").tooltip.text.startsWith("Reanudar"),"resume action has stale hint");break;
 case "page_badge":
 for(boolean english:new boolean[]{false,true})for(int width:new int[]{180,240,320,480,854})for(int height:new int[]{160,180,240,480}){
  com.eternalcraft.gripeverde.client.lore.Discoveries.english=english;screen.rebuild(width,height);call(screen,"changePage",Integer.MAX_VALUE);
  var g=new net.minecraft.client.gui.GuiGraphics();screen.render(g,-100,-100,0);g.flush();
  int pages=(tracks.size()+number(screen,"perPage")-1)/number(screen,"perPage");String badge=pages+"/"+pages;
  var label=g.texts.stream().filter(t->t.value().equals(badge)).findFirst().orElseThrow();
  int right=number(screen,"x")+number(screen,"w")-10;
  check(label.x()+screen.font.width(badge)==right,"page badge clipped or misplaced");
  for(var t:g.texts)if(t!=label&&t.y()==label.y())check(t.x()+screen.font.width(t.value())<=label.x()-8,"header overlaps badge");
 }
 break;
 case "empty_layouts":
 for(boolean english:new boolean[]{false,true})for(int width:new int[]{180,200,240,280,320,360,480,854})for(int height:new int[]{160,170,180,190,200,220,240,280,360,480})for(boolean empty:new boolean[]{false,true}){
  com.eternalcraft.gripeverde.client.lore.Discoveries.english=english;
  lib.state=new LocalMusicLibrary.Snapshot(empty?List.of():tracks,true,false,"ready");
  editor(screen,"search").setValue(empty?"":"missing");screen.rebuild(width,height);
  check(button(screen,"emptyAction")!=null,"empty layout lacks recovery action");
  for(var widget:screen.renderables){var box=(net.minecraft.client.gui.components.AbstractWidget)widget;
   check(box.x>=0&&box.y>=0&&box.x+box.width<=width&&box.y+box.height<=height,"empty state widget escaped viewport");
   for(var other:screen.renderables)if(other!=widget){var second=(net.minecraft.client.gui.components.AbstractWidget)other;
    check(!(box.x<second.x+second.width&&box.x+box.width>second.x&&box.y<second.y+second.height&&box.y+box.height>second.y),"empty state widgets overlap");
   }
  }
  var g=new net.minecraft.client.gui.GuiGraphics();screen.render(g,-100,-100,0);g.flush();
  for(var t:g.texts)for(var widget:screen.renderables){var box=(net.minecraft.client.gui.components.AbstractWidget)widget;
   check(!(t.x()<box.x+box.width&&t.x()+screen.font.width(t.value())>box.x&&t.y()<box.y+box.height&&t.y()+screen.font.lineHeight>box.y),"empty header overlaps recovery button");
  }
 }
 break;
 case "reduced_progress":
 lib.state=new LocalMusicLibrary.Snapshot(tracks,true,true,"importing");lib.download=new LocalMusicLibrary.ImportProgress("connecting",-1);
 com.eternalcraft.gripeverde.client.util.MotionPolicy.reduced=true;
 var a=new net.minecraft.client.gui.GuiGraphics();screen.render(a,0,0,0);a.flush();Thread.sleep(35);
 var b=new net.minecraft.client.gui.GuiGraphics();screen.render(b,0,0,0);b.flush();
 check(a.rectangles.equals(b.rectangles),"indeterminate progress moves with reduced motion");
 lib.download=new LocalMusicLibrary.ImportProgress("downloading",42);var progress=new net.minecraft.client.gui.GuiGraphics();screen.render(progress,0,0,0);progress.flush();
 check(progress.texts.stream().anyMatch(t->t.value().contains("42%")),"reduced motion hid real download progress");break;
 case "tools_resize": {
 var actions=new ArrayList<DiaryMusicToolsScreen.Action>();
 for(int i=0;i<40;i++){final int n=i;actions.add(new DiaryMusicToolsScreen.Action(()->"Tool "+n,()->true,()->{}));}
 for(int from:new int[]{160,180,224,280,360,480})for(int to:new int[]{160,180,224,280,360,480})for(int requested:new int[]{0,1,2,20}){
  var tools=new DiaryMusicToolsScreen(screen,Component.literal("Tools"),actions);tools.rebuild(320,from);call(tools,"changePage",requested);
  int toolAnchor=number(tools,"page")*number(tools,"perPage");tools.rebuild(320,to);
  int toolStart=number(tools,"page")*number(tools,"perPage");
  check(toolStart<=toolAnchor&&toolAnchor<toolStart+number(tools,"perPage"),"tools resize lost first visible action");
  check(((List<?>)field(tools,"actionButtons")).size()<=number(tools,"perPage"),"resize duplicated action buttons");
 }
 break; }
 case "rename_selection": {
 int[] saves={0};String original="Nombre largo para probar selección";
 var rename=new DiaryMusicToolsScreen(screen,Component.literal("Rename"),original,v->saves[0]++);rename.rebuild(480,360);
 editor(rename,"field").setValue(original+" draft");editor(rename,"field").setCursorPosition(12);editor(rename,"field").setHighlightPos(3);
 for(int[] size:new int[][]{{180,160},{320,224},{854,480},{240,180}}){
  rename.rebuild(size[0],size[1]);var input=editor(rename,"field");
  check(input.getValue().equals(original+" draft")&&input.cursor==12&&input.highlight==3,"rename lost draft or selection on resize");
  check(saves[0]==0,"resize committed rename");
 }
 rename.onClose();check(saves[0]==0,"Back committed selected draft");break; }
 case "tools_audio": {
 for(boolean fail:new boolean[]{false,true}) {
  UiSounds.fail=fail;int opens=UiSounds.opens,tabs=UiSounds.tabs;
  var actions=new ArrayList<DiaryMusicToolsScreen.Action>();
  for(int i=0;i<30;i++)actions.add(new DiaryMusicToolsScreen.Action(()->"Tool",()->true,()->{}));
  var tools=new DiaryMusicToolsScreen(screen,Component.literal("Tools"),actions);tools.rebuild(320,180);
  check(UiSounds.opens==opens+1,"tools lacks opening feedback");
  tools.rebuild(480,360);tools.rebuild(320,180);check(UiSounds.opens==opens+1,"resize repeated opening audio");
  call(tools,"changePage",1);check(number(tools,"page")==1&&UiSounds.tabs==tabs+1,"page turn feedback lost");
  call(tools,"changePage",0);check(UiSounds.tabs==tabs+1,"no-op paging made sound");
  call(tools,"changePage",Integer.MAX_VALUE);int end=UiSounds.tabs;
  call(tools,"changePage",1);check(UiSounds.tabs==end,"end boundary made sound");
  check(UiSounds.opens==opens+1,"paging replayed opening audio");
  var rename=new DiaryMusicToolsScreen(screen,Component.literal("Rename"),"Draft",v->{});rename.rebuild(320,180);rename.rebuild(480,360);
  check(UiSounds.opens==opens+2,"rename opening feedback missing or repeated");
 }
 UiSounds.fail=false;break; }
 case "tools_reasons": {
 boolean[] allowed={false};String[] reason={"Wait for import"};int[] runs={0};
 var actions=List.of(
  new DiaryMusicToolsScreen.Action(()->"First tool",()->allowed[0],()->runs[0]++,()->reason[0]),
  new DiaryMusicToolsScreen.Action(()->"Second tool",()->true,()->runs[0]++));
 for(boolean english:new boolean[]{false,true})for(int width:new int[]{180,240,320,480,854})for(int height:new int[]{160,180,224,360,480}) {
  com.eternalcraft.gripeverde.client.lore.Discoveries.english=english;
  var tools=new DiaryMusicToolsScreen(screen,Component.literal("Tools"),actions);tools.rebuild(width,height);
  @SuppressWarnings("unchecked") var buttons=(List<DiaryButton>)field(tools,"actionButtons");
  var first=buttons.get(0);var second=buttons.get(1);
  check(!first.active&&first.tooltip.text.contains("Wait for import"),"disabled tool lacks full explanation");
  int x=number(tools,"x"),y=number(tools,"y"),h=number(tools,"h");
  var g=new net.minecraft.client.gui.GuiGraphics();tools.render(g,-100,-100,0);g.flush();
  check(g.texts.stream().anyMatch(t->t.y()==y+h-43&&t.value().startsWith("Wait")),"no visible default disabled reason");
  tools.setFocused(second);var focus=new net.minecraft.client.gui.GuiGraphics();tools.render(focus,-100,-100,0);focus.flush();
  check(focus.texts.stream().anyMatch(t->t.y()==y+h-43&&t.value().equals("Second tool")),"focus does not select explanation");
  var hovered=new net.minecraft.client.gui.GuiGraphics();tools.render(hovered,x+11,y+31,0);hovered.flush();
  check(hovered.texts.stream().anyMatch(t->t.y()==y+h-43&&t.value().startsWith("Wait")),"disabled hover lost to focus");
  for(var text:hovered.texts){
   check(text.x()>=0&&text.y()>=0&&text.x()+tools.font.width(text.value())<=width&&text.y()+tools.font.lineHeight<=height,"tool help outside viewport");
   for(var widget:tools.renderables){var box=(net.minecraft.client.gui.components.AbstractWidget)widget;
    check(!(text.x()<box.x+box.width&&text.x()+tools.font.width(text.value())>box.x&&text.y()<box.y+box.height&&text.y()+tools.font.lineHeight>box.y),"tool help overlaps controls");
   }
  }
  first.action.run();check(runs[0]==0,"disabled action ran");
  reason[0]="Operation changed";tools.tick();check(first.tooltip.text.contains("Operation changed"),"reason stale without label change");
  var hint=first.tooltip;tools.tick();check(first.tooltip==hint,"unchanged reason rebuilt tooltip");
  allowed[0]=true;tools.tick();check(first.active&&first.tooltip.text.equals("First tool"),"enabled tool retains disabled warning");
  first.action.run();check(runs[0]==1,"re-enabled action did not run");
  allowed[0]=false;reason[0]="Wait for import";runs[0]=0;
  check(!tools.mouseScrolled(x+11,y+h-42,-1),"explanation line turns page");
 }
 break; }
 case "tools_availability": {
 for(boolean english:new boolean[]{false,true}) {
  com.eternalcraft.gripeverde.client.lore.Discoveries.english=english;
  lib.state=new LocalMusicLibrary.Snapshot(tracks,LocalMusicLibrary.Mode.LOCAL,true,"importing");screen.tick();
  call(screen,"showTools");var tools=(DiaryMusicToolsScreen)Minecraft.instance.screen;tools.rebuild(320,224);
  @SuppressWarnings("unchecked") var actions=(List<DiaryMusicToolsScreen.Action>)field(tools,"actions");
  check(!actions.get(0).enabled().getAsBoolean()&&actions.get(0).unavailable().get().contains(english?"Wait":"Espera"),"shuffle busy reason incorrect");
  check(!actions.get(1).enabled().getAsBoolean()&&!actions.get(7).enabled().getAsBoolean(),"busy operations enabled");
  lib.state=new LocalMusicLibrary.Snapshot(tracks,LocalMusicLibrary.Mode.LOCAL,false,"ready");lib.recoverable=1;
  check(!actions.get(7).enabled().getAsBoolean()&&actions.get(7).unavailable().get().contains("40"),"recovery capacity reason absent");
  lib.state=new LocalMusicLibrary.Snapshot(List.of(),LocalMusicLibrary.Mode.MOD,false,"ready");screen.tick();
  check(!actions.get(4).enabled().getAsBoolean()&&actions.get(4).unavailable().get().contains(english?"mode":"modo"),"retry mode reason incorrect");
  check(!actions.get(3).enabled().getAsBoolean()&&actions.get(3).unavailable().get().contains(english?"titles":"títulos"),"empty export reason missing");
  lib.state=new LocalMusicLibrary.Snapshot(List.of(),LocalMusicLibrary.Mode.LOCAL,false,"ready");
  check(!actions.get(4).enabled().getAsBoolean()&&actions.get(4).unavailable().get().contains(english?"track":"pista"),"empty retry reason incorrect");
  lib.recoverable=0;check(!actions.get(7).enabled().getAsBoolean()&&actions.get(7).unavailable().get().contains(english?"No audio":"No hay"),"no-recovery reason missing");
  LocalMenuMusic.playing="mod:0";check(!actions.get(2).enabled().getAsBoolean()&&actions.get(2).unavailable().get().contains(english?"local":"local"),"bundled track presented as local");
  lib.state=new LocalMusicLibrary.Snapshot(tracks,LocalMusicLibrary.Mode.LOCAL,false,"ready");LocalMenuMusic.playing="t0";
  check(actions.get(0).enabled().getAsBoolean()&&actions.get(2).enabled().getAsBoolean(),"ready tools stayed disabled");
 }
 check(lib.imports==0&&lib.removes==0,"checking availability changed library data");break; }
 case "tools_navigation": {
 var actions=new ArrayList<DiaryMusicToolsScreen.Action>();for(int i=0;i<40;i++){final int n=i;actions.add(new DiaryMusicToolsScreen.Action(()->"Tool "+n,()->true,()->{},()->"",()->"Purpose "+n));}
 for(int width:new int[]{180,240,320,480,854})for(int height:new int[]{160,180,224,360,480}){
  var tools=new DiaryMusicToolsScreen(screen,Component.literal("Tools"),actions);tools.rebuild(width,height);
  check(!button(tools,"firstPageButton").active&&!button(tools,"previousPageButton").active,"start navigation active");
  tools.setFocused(button(tools,"lastPageButton"));button(tools,"lastPageButton").action.run();
  int navPer=number(tools,"perPage"),last=(39/navPer);check(number(tools,"page")==last,"last page shortcut failed");
  check(tools.getFocused()==button(tools,"lastPageButton"),"paging discarded button focus");
  check(!button(tools,"lastPageButton").active&&!button(tools,"nextPageButton").active,"end navigation active");
  var g=new net.minecraft.client.gui.GuiGraphics();tools.render(g,-100,-100,0);g.flush();
  String range=(last*navPer+1)+"-40/40";check(g.texts.stream().anyMatch(t->t.value().endsWith(range)),"tool range missing");
  for(var widget:tools.renderables){var box=(net.minecraft.client.gui.components.AbstractWidget)widget;
   check(box.x>=0&&box.y>=0&&box.x+box.width<=width&&box.y+box.height<=height,"tool control outside viewport");
   for(var other:tools.renderables)if(other!=widget){var second=(net.minecraft.client.gui.components.AbstractWidget)other;
    check(!(box.x<second.x+second.width&&box.x+box.width>second.x&&box.y<second.y+second.height&&box.y+box.height>second.y),"tool navigation overlaps controls");
   }
  }
  button(tools,"firstPageButton").action.run();check(number(tools,"page")==0,"first page shortcut failed");
  call(tools,"changePage",2);navPer=number(tools,"perPage");
  @SuppressWarnings("unchecked") var navRows=(List<DiaryButton>)field(tools,"actionButtons");
  int chosen=Math.min(1,navRows.size()-1),logical=number(tools,"page")*navPer+chosen;tools.setFocused(navRows.get(chosen));
  tools.rebuild(320,180);
  @SuppressWarnings("unchecked") var resized=(List<DiaryButton>)field(tools,"actionButtons");
  int newRow=logical-number(tools,"page")*number(tools,"perPage");
  check(newRow>=0&&newRow<resized.size()&&tools.getFocused()==resized.get(newRow),"resize lost focused logical action");
  check(resized.get(newRow).tooltip.text.contains("Purpose "+logical),"enabled purpose not in tooltip");
 }
 break; }
 case "tools_inline": {
 for(boolean english:new boolean[]{false,true}){
  com.eternalcraft.gripeverde.client.lore.Discoveries.english=english;
  lib.state=new LocalMusicLibrary.Snapshot(tracks,LocalMusicLibrary.Mode.LOCAL,false,"ready");screen.tick();
  call(screen,"showTools");var tools=(DiaryMusicToolsScreen)Minecraft.instance.screen;tools.rebuild(480,360);
  @SuppressWarnings("unchecked") var actions=(List<DiaryMusicToolsScreen.Action>)field(tools,"actions");
  boolean shuffle=lib.random,repeat=lib.repeat;
  actions.get(0).run().run();tools.tick();check(lib.random!=shuffle&&Minecraft.instance.screen==tools,"shuffle left tools instead of updating inline");
  actions.get(1).run().run();tools.tick();check(lib.repeat!=repeat&&Minecraft.instance.screen==tools,"repeat left tools instead of updating inline");
  String state=english?(lib.random?"On":"Off"):(lib.random?"Sí":"No");check(actions.get(0).label().get().endsWith(state),"toggle state not localized");
  check(actions.get(0).description().get().contains(english?"queue":"cola"),"shuffle has no purpose");
  check(actions.get(3).description().get().contains(english?"never links":"nunca enlaces"),"copy purpose omits privacy");
  actions.get(0).run().run();actions.get(1).run().run();
 }
 check(lib.imports==0&&lib.removes==0,"inline preferences changed audio files");break; }
 case "information_sheets": {
 for(boolean english:new boolean[]{false,true}){
  com.eternalcraft.gripeverde.client.lore.Discoveries.english=english;
  call(screen,"showHelp");var help=(DiaryConfirmScreen)Minecraft.instance.screen;
  check(help.information&&!help.destructive,"music help still asks for a decision");
  check(help.detail.contains("Spotify")&&help.detail.contains("Windows"),"help migration dropped compatibility information");
  call(screen,"showTools");var tools=(DiaryMusicToolsScreen)Minecraft.instance.screen;tools.rebuild(480,360);
  @SuppressWarnings("unchecked") var actions=(List<DiaryMusicToolsScreen.Action>)field(tools,"actions");
  actions.get(5).run().run();var storage=(DiaryConfirmScreen)Minecraft.instance.screen;
  check(storage.information&&!storage.destructive,"storage view still asks for a decision");
  check(storage.detail.contains("512 MiB")&&storage.detail.contains("40"),"storage limits lost");
 }
 check(lib.imports==0&&lib.removes==0&&lib.recovers==0,"reading info changed library files");break; }
 case "tools_stable": {
 String[] title={"Initial"};boolean[] allowed={true};int[] runs={0};
 var tools=new DiaryMusicToolsScreen(screen,Component.literal("Live"),List.of(new DiaryMusicToolsScreen.Action(()->title[0],()->allowed[0],()->runs[0]++)));
 tools.rebuild(320,224);
 @SuppressWarnings("unchecked") var buttons=(List<DiaryButton>)field(tools,"actionButtons");var action=buttons.get(0);
 var hint=action.tooltip;var message=action.message;
 for(int i=0;i<100;i++)tools.tick();check(action.tooltip==hint&&action.message==message,"stable tools recreate labels/tooltips every tick");
 allowed[0]=false;tools.tick();check(!action.active&&action.tooltip==hint,"enabled change rebuilt hint or ignored state");
 title[0]="Updated";tools.tick();check(action.message.getString().equals("Updated")&&action.tooltip.text.equals("Updated")&&action.tooltip!=hint,"label cache hid live change");
 action.action.run();check(runs[0]==0,"cached label bypassed click-time predicate");
 allowed[0]=true;action.action.run();check(runs[0]==1,"live predicate was cached with label");break; }
 case "tools_badges": {
 for(boolean english:new boolean[]{false,true})for(int width:new int[]{180,240,320,480,854})for(int height:new int[]{160,180,224,360,480})for(boolean editing:new boolean[]{false,true}){
  com.eternalcraft.gripeverde.client.lore.Discoveries.english=english;
  var tools=editing?new DiaryMusicToolsScreen(screen,Component.literal("Título extremadamente largo / Very long title"),"a".repeat(120),v->{})
   :new DiaryMusicToolsScreen(screen,Component.literal("Título extremadamente largo / Very long title"),List.of());
  tools.rebuild(width,height);var g=new net.minecraft.client.gui.GuiGraphics();tools.render(g,-100,-100,0);g.flush();
  String badge=editing?"120/120":"1/1 · 0-0/0";var text=g.texts.stream().filter(t->t.value().equals(badge)).findFirst().orElseThrow();
  check(text.x()+tools.font.width(badge)==number(tools,"x")+number(tools,"w")-10,"tools badge not right aligned");
  for(var t:g.texts){
   check(t.x()>=0&&t.x()+tools.font.width(t.value())<=width,"tools text outside viewport");
   if(t!=text&&t.y()==text.y())check(t.x()+tools.font.width(t.value())<=text.x()-8,"tools heading overlaps badge");
  }
  if(!editing)check(g.texts.stream().anyMatch(t->t.value().startsWith(english?"No tools":"Sin herramientas")),"empty tools sheet is unexplained");
 }
 break; }
 case "rename_feedback": {
 for(boolean english:new boolean[]{false,true})for(int width:new int[]{180,240,320,480,854})for(int height:new int[]{160,180,224,360,480}){
  com.eternalcraft.gripeverde.client.lore.Discoveries.english=english;
  int[] saves={0};var tools=new DiaryMusicToolsScreen(screen,Component.literal("Rename"),"Original",v->saves[0]++);
  tools.rebuild(width,height);
  for(String value:new String[]{"", "   ", "Good title", "🎵".repeat(120), "a".repeat(121), "🎵".repeat(119)+"ab"}){
   editor(tools,"field").setValue(value);tools.tick();
   var save=button(tools,"save");int length=value.codePointCount(0,value.length());
   boolean valid=!value.isBlank()&&length<=120;
   check(save.active==valid,"inline validation and Save disagree");
   check(save.variant==DiaryButton.Variant.PRIMARY,"Save is not the primary action");
   var g=new net.minecraft.client.gui.GuiGraphics();tools.render(g,-100,-100,0);g.flush();
   int y=number(tools,"y");
   var feedback=g.texts.stream().filter(t->t.y()==y+88).findFirst().orElseThrow();
   String expected=value.isBlank()?(english?"Enter":"Escribe"):length>120?(english?"Remove 1":"Sobran 1"):(english?"Ready":"Listo");
   check(feedback.value().startsWith(expected),"rename feedback wrong for current draft");
   check(g.texts.stream().anyMatch(t->t.y()==y+101&&t.value().startsWith(english?"Only":"Solo")),"local-only explanation missing");
   for(var t:g.texts){
    check(t.x()>=0&&t.x()+tools.font.width(t.value())<=width&&t.y()>=0&&t.y()+tools.font.lineHeight<=height,"rename feedback outside viewport");
    for(var widget:tools.renderables){var box=(net.minecraft.client.gui.components.AbstractWidget)widget;
     check(!(t.x()<box.x+box.width&&t.x()+tools.font.width(t.value())>box.x&&t.y()<box.y+box.height&&t.y()+tools.font.lineHeight>box.y),"rename feedback overlaps controls");
    }
   }
   check(saves[0]==0,"validation/render saved draft");
  }
 }
 break; }
 case "rename_unicode": {
 String title="🎵".repeat(120);int[] saves={0};String[] saved={null};
 var rename=new DiaryMusicToolsScreen(screen,Component.literal("Rename"),title,v->{saves[0]++;saved[0]=v;});rename.rebuild(320,224);
 check(editor(rename,"field").max>=title.length(),"field cap truncates a valid supplementary-character title");
 check(editor(rename,"field").getValue().equals(title),"opening rename lost Unicode characters");
 var g=new net.minecraft.client.gui.GuiGraphics();rename.render(g,-100,-100,0);g.flush();
 check(g.texts.stream().anyMatch(t->t.value().equals("120/120")),"counter counts UTF-16 units instead of code points");
 editor(rename,"field").setValue("x".repeat(121));rename.tick();check(!button(rename,"save").active,"oversized name can be saved");
 call(rename,"saveRename");rename.keyPressed(257,0,0);check(saves[0]==0,"direct/Enter submit bypassed Unicode title limit");
 check(button(rename,"save").tooltip.text.contains("120"),"oversized title has no explanation");
 editor(rename,"field").setValue(title);rename.tick();check(button(rename,"save").active,"valid Unicode name stayed disabled");
 rename.rebuild(180,160);check(editor(rename,"field").getValue().equals(title),"resize cut valid supplementary title");
 call(rename,"saveRename");check(saves[0]==1&&title.equals(saved[0]),"valid supplementary title not saved intact");
 break; }
 case "tools_search50": {
 boolean[] enabled={false};String[] description={"Brújula sonora"};
 var actions=new ArrayList<DiaryMusicToolsScreen.Action>();
 actions.add(new DiaryMusicToolsScreen.Action(()->"Áudio local",()->enabled[0],()->{},()->"Espera motor",()->description[0]));
 for(int i=1;i<30;i++){final int n=i;actions.add(new DiaryMusicToolsScreen.Action(()->"Tool "+n,()->true,()->{}));}
 for(boolean english:new boolean[]{false,true})for(int width:new int[]{180,240,320,480,854})for(int height:new int[]{160,180,224,360,480}){
  com.eternalcraft.gripeverde.client.lore.Discoveries.english=english;
  var tools=new DiaryMusicToolsScreen(screen,Component.literal("Tools"),actions);tools.rebuild(width,height);
  var input=editor(tools,"toolSearch");tools.setInitialFocus(input);
  check(button(tools,"availableButton").tooltip.text.contains("29/30"),"availability count missing");
  for(String query:new String[]{"AUDIO", "brujula", "motor", "local audio", "sonora\u00a0local"}) {
   editor(tools,"toolSearch").setValue(query);tools.tick();
   check(((List<?>)field(tools,"visibleActions")).size()==1,"tool search fails accents, metadata, token order or Unicode whitespace: "+query);
   check(number(tools,"page")==0,"tool search did not return to first page");
   @SuppressWarnings("unchecked") var newRows50=(List<DiaryButton>)field(tools,"actionButtons");
   check(!newRows50.get(0).active&&newRows50.get(0).tooltip.text.contains("motor"),"search hid blocked reason");
  }
  editor(tools,"toolSearch").setCursorPosition(3);editor(tools,"toolSearch").setHighlightPos(1);
  tools.rebuild(width,height);
  check(editor(tools,"toolSearch").cursor==3&&editor(tools,"toolSearch").highlight==1&&editor(tools,"toolSearch").isFocused(),"tool query selection or focus lost on resize");
  int toolX=number(tools,"x"),toolY=number(tools,"y");
  check(!tools.mouseScrolled(toolX+12,toolY+35,-1),"wheel in search turns pages");
  button(tools,"availableButton").action.run();
  check(((List<?>)field(tools,"visibleActions")).isEmpty(),"available-only includes disabled tool");
  var empty=new net.minecraft.client.gui.GuiGraphics();tools.render(empty,-100,-100,0);empty.flush();
  check(empty.texts.stream().anyMatch(t->t.value().startsWith(english?"No matches":"Sin coincidencias")),"filtered zero tools unclear");
  enabled[0]=true;tools.tick();check(((List<?>)field(tools,"visibleActions")).size()==1,"availability filter not live");
  check(button(tools,"availableButton").tooltip.text.contains("30/30"),"availability count not live");
  description[0]="Other purpose";tools.tick();check(((List<?>)field(tools,"visibleActions")).isEmpty(),"description filter not live");
  description[0]="Brújula sonora";enabled[0]=false;
  button(tools,"clearSearchButton").action.run();check(((List<?>)field(tools,"visibleActions")).size()==30,"clear did not reset both filters");
  check(editor(tools,"toolSearch").getValue().isEmpty()&&editor(tools,"toolSearch").isFocused(),"clear not ready for new query");
  check(!button(tools,"clearSearchButton").active,"inactive clear still enabled");
  editor(tools,"toolSearch").setValue("Tool");tools.tick();call(tools,"changePage",1);
  check(editor(tools,"toolSearch").getValue().equals("Tool"),"paging lost tool query");
  var g=new net.minecraft.client.gui.GuiGraphics();tools.render(g,-100,-100,0);g.flush();
  check(g.texts.stream().anyMatch(t->t.value().endsWith("(30)")),"filtered counter hides total");
  for(var text:g.texts){check(text.x()>=0&&text.x()+tools.font.width(text.value())<=width&&text.y()>=0&&text.y()+tools.font.lineHeight<=height,"filtered text outside viewport");
   for(var widget:tools.renderables){var box=(net.minecraft.client.gui.components.AbstractWidget)widget;
    check(!(text.x()<box.x+box.width&&text.x()+tools.font.width(text.value())>box.x&&text.y()<box.y+box.height&&text.y()+tools.font.lineHeight>box.y),"filtered feedback overlaps control");
   }
  }
 }
 break; }
 case "rename_helpers50": {
 for(boolean english:new boolean[]{false,true})for(int width:new int[]{180,240,320,480,854})for(int height:new int[]{224,280,360,480}){
  com.eternalcraft.gripeverde.client.lore.Discoveries.english=english;
  int[] saves={0};var tools=new DiaryMusicToolsScreen(screen,Component.literal("Rename"),"Original",v->saves[0]++);
  tools.rebuild(width,height);
  check(!button(tools,"resetTitleButton").active&&!button(tools,"trimTitleButton").active,"unchanged title enables helpers");
  var g=new net.minecraft.client.gui.GuiGraphics();tools.render(g,-100,-100,0);g.flush();
  check(g.texts.stream().anyMatch(t->t.value().startsWith(english?"No changes":"Sin cambios")),"unchanged draft not explained");
  check(g.texts.stream().anyMatch(t->t.value().startsWith(english?"Remaining:":"Disponibles:")),"remaining space hidden");
  editor(tools,"field").setValue("\u00a0  New  title\u2003");tools.tick();
  check(button(tools,"trimTitleButton").active&&button(tools,"resetTitleButton").active,"changed title helpers inactive");
  button(tools,"trimTitleButton").action.run();
  check(editor(tools,"field").getValue().equals("New  title"),"trim changes interior spaces or misses Unicode whitespace");
  check(editor(tools,"field").isFocused()&&!button(tools,"trimTitleButton").active,"trim not ready for editing");
  button(tools,"resetTitleButton").action.run();check(editor(tools,"field").getValue().equals("Original")&&saves[0]==0,"restore commits or loses original");
  check(button(tools,"resetTitleButton").tooltip.text.equals("Original"),"original unavailable in tooltip");
  for(String invalid:new String[]{"\u00a0\u2003", "Line\nBreak", "Line\tBreak", "Null\u0000", "Line\u2028Break", "Line\u2029Break"}){
   editor(tools,"field").setValue(invalid);tools.tick();check(!button(tools,"save").active,"invalid title enabled Save");
   call(tools,"saveRename");tools.keyPressed(257,0,0);check(saves[0]==0,"invalid title bypassed save validation");
  }
  for(var widget:tools.renderables){var box=(net.minecraft.client.gui.components.AbstractWidget)widget;
   check(box.x>=0&&box.y>=0&&box.x+box.width<=width&&box.y+box.height<=height,"rename helper out of bounds");
   for(var other:tools.renderables)if(other!=widget){var second=(net.minecraft.client.gui.components.AbstractWidget)other;
    check(!(box.x<second.x+second.width&&box.x+box.width>second.x&&box.y<second.y+second.height&&box.y+box.height>second.y),"rename helpers overlap");}
  }
  editor(tools,"field").setValue("Changed");tools.tick();g=new net.minecraft.client.gui.GuiGraphics();tools.render(g,-100,-100,0);g.flush();
  if(number(tools,"h")>=236)check(g.texts.stream().anyMatch(t->t.value().contains("Original: Original")),"original preview missing");
  for(var text:g.texts)for(var widget:tools.renderables){var box=(net.minecraft.client.gui.components.AbstractWidget)widget;
   check(!(text.x()<box.x+box.width&&text.x()+tools.font.width(text.value())>box.x&&text.y()<box.y+box.height&&text.y()+tools.font.lineHeight>box.y),"rename helper overlaps feedback");
  }
  tools.onClose();check(saves[0]==0,"cancel saved modified title");
 }
 boolean[] fail={true};int[] attempts={0};
 var tools=new DiaryMusicToolsScreen(screen,Component.literal("Rename"),"Original",v->{attempts[0]++;if(fail[0])throw new IllegalStateException("disk");});tools.rebuild(480,360);
 editor(tools,"field").setValue("Draft");Minecraft.instance.screen=tools;call(tools,"saveRename");
 check(Minecraft.instance.screen==tools&&editor(tools,"field").getValue().equals("Draft"),"save failure closes sheet or discards draft");
 check(!(boolean)field(tools,"submitted")&&(boolean)field(tools,"saveFailed")&&button(tools,"save").active,"save failure permanently latches Save");
 var error=new net.minecraft.client.gui.GuiGraphics();tools.render(error,-100,-100,0);error.flush();
 check(error.texts.stream().anyMatch(t->t.value().startsWith("Could not save")||t.value().startsWith("No se pudo guardar")),"save failure invisible");
 editor(tools,"field").setValue("Updated");tools.tick();check(!(boolean)field(tools,"saveFailed"),"failure stale after edit");
 fail[0]=false;call(tools,"saveRename");call(tools,"saveRename");check(attempts[0]==2&&Minecraft.instance.screen==screen,"retry missing or duplicate save");
 tools=new DiaryMusicToolsScreen(screen,Component.literal("Rename"),"Original",v->{});tools.rebuild(480,360);
 editor(tools,"field").setValue("Draft 🎵");call(tools,"selectTitle");
 check(editor(tools,"field").cursor==8&&editor(tools,"field").highlight==0,"Select all misses Unicode end");
 int reads=Minecraft.instance.keyboardHandler.reads;tools.tick();tools.render(new net.minecraft.client.gui.GuiGraphics(),0,0,0);
 check(Minecraft.instance.keyboardHandler.reads==reads,"rename reads clipboard without button action");
 Minecraft.instance.keyboardHandler.clipboard="Pasted 🎵";call(tools,"pasteTitle");
 check(editor(tools,"field").getValue().equals("Pasted 🎵")&&Minecraft.instance.keyboardHandler.reads==reads+1,"paste title incorrect");
 for(String rejected:new String[]{"", "x".repeat(121), "🎵".repeat(121)}){
  Minecraft.instance.keyboardHandler.clipboard=rejected;call(tools,"pasteTitle");
  check(editor(tools,"field").getValue().equals("Pasted 🎵")&&!(String.valueOf(field(tools,"renameNotice"))).isEmpty(),"rejected paste truncated or destroyed draft");
 }
 call(tools,"copyOriginal");check(Minecraft.instance.keyboardHandler.clipboard.equals("Original")&&editor(tools,"field").getValue().equals("Pasted 🎵"),"copy original changes draft");
 Minecraft.instance.keyboardHandler.fail=true;call(tools,"pasteTitle");call(tools,"copyOriginal");
 check(editor(tools,"field").getValue().equals("Pasted 🎵")&&(boolean)field(tools,"renameNoticeError"),"clipboard error loses draft or claims success");
 Minecraft.instance.keyboardHandler.fail=false;editor(tools,"field").setValue("Edited");tools.tick();
 check(field(tools,"renameNotice").equals(""),"clipboard error survives later edit");
 var nullTitle=new DiaryMusicToolsScreen(screen,Component.literal("Rename"),(String)null,v->{});nullTitle.rebuild(320,224);
 check(editor(nullTitle,"field").getValue().isEmpty(),"null original crashes rename");
 break; }
 case "track_tools50": {
 for(boolean english:new boolean[]{false,true}){
  com.eternalcraft.gripeverde.client.lore.Discoveries.english=english;
  var track=new LocalMusicLibrary.Track("detail-id","Title\nwith lines",false);
  lib.state=new LocalMusicLibrary.Snapshot(List.of(track),true,false,"ready");screen.rebuild(480,360);
  call(screen,"showTrackTools",track.id());var tools=(DiaryMusicToolsScreen)Minecraft.instance.screen;tools.rebuild(480,360);
  @SuppressWarnings("unchecked") var actions=(List<DiaryMusicToolsScreen.Action>)field(tools,"actions");
  check(actions.size()==6,"track action menu incomplete");
  actions.get(0).run().run();check(track.id().equals(LocalMenuMusic.playing)&&Minecraft.instance.screen==screen,"track play action wrong");
  Minecraft.instance.screen=tools;int favorites=lib.favorites;
  actions.get(2).run().run();tools.tick();
  check(lib.favorites==favorites+1&&Minecraft.instance.screen==tools&&actions.get(2).label().get().startsWith(english?"Remove":"Quitar"),"inline favorite stale or leaves sheet");
  actions.get(3).run().run();check(Minecraft.instance.keyboardHandler.clipboard.equals("Title with lines")&&Minecraft.instance.screen==screen,"single-title copy unsafe or failed");
  check(field(screen,"clipboardStatus").equals("title_copied"),"copy has no feedback");
  Minecraft.instance.keyboardHandler.fail=true;call(screen,"copyTrackTitle",track.id());
  check(field(screen,"clipboardStatus").equals("clipboard_unavailable"),"failed title copy claims success");Minecraft.instance.keyboardHandler.fail=false;
  editor(screen,"search").setValue("not found");screen.tick();actions.get(4).run().run();
  check(editor(screen,"search").getValue().isEmpty()&&((List<?>)field(screen,"displayed")).size()==1,"locate retained filters");
  LocalMenuMusic.playing=track.id();LocalMenuMusic.paused=true;
  String info=(String)call(screen,"trackInformation",track.id());
  check(info.contains("detail-id")&&info.contains("1/1")&&info.contains(english?"Paused":"En pausa")&&info.contains(english?"Yes":"Sí"),"track information stale or incomplete");
  actions.get(5).run().run();var sheet=(DiaryConfirmScreen)Minecraft.instance.screen;
  check(sheet.information&&sheet.detail.contains("detail-id"),"track information asks for confirmation");
  actions.get(1).run().run();var rename=(DiaryMusicToolsScreen)Minecraft.instance.screen;rename.rebuild(480,360);
  check(editor(rename,"field").getValue().equals(track.title()),"track rename opens stale title");
  lib.state=new LocalMusicLibrary.Snapshot(List.of(track),true,true,"saving");tools.tick();
  @SuppressWarnings("unchecked") var newRows50=(List<DiaryButton>)field(tools,"actionButtons");
  check(!newRows50.get(0).active&&!newRows50.get(1).active&&!newRows50.get(2).active&&newRows50.get(3).active,"busy state blocks reads or allows edits");
  LocalMenuMusic.playing=null;newRows50.get(0).action.run();check(LocalMenuMusic.playing==null,"stale Play ignores busy");
  editor(rename,"field").setValue("New title");int renames=lib.renames;call(rename,"saveRename");check(lib.renames==renames&&(boolean)field(rename,"saveFailed"),"rename during busy commits or loses error");
  lib.state=new LocalMusicLibrary.Snapshot(List.of(),true,false,"ready");tools.tick();
  for(var row:newRows50)check(!row.active,"removed track leaves active actions");
  check(((String)call(screen,"trackInformation",track.id())).contains(english?"no longer":"ya no"),"missing track unexplained");
  var screenBefore50=Minecraft.instance.screen;call(screen,"showTrackTools","missing-id");check(Minecraft.instance.screen==screenBefore50,"missing track opens empty menu");
 }
 break; }
 case "view_tools50": {
 for(boolean english:new boolean[]{false,true}){
  com.eternalcraft.gripeverde.client.lore.Discoveries.english=english;
  lib.state=new LocalMusicLibrary.Snapshot(tracks,true,false,"ready");screen.rebuild(320,224);
  call(screen,"showTools");var tools=(DiaryMusicToolsScreen)Minecraft.instance.screen;tools.rebuild(320,224);
  @SuppressWarnings("unchecked") var actions=(List<DiaryMusicToolsScreen.Action>)field(tools,"actions");
  check(actions.size()==12&&editor(tools,"toolSearch")!=null,"library tools missing new navigation or search");
  check(!actions.get(8).enabled().getAsBoolean()&&actions.get(9).enabled().getAsBoolean(),"first/last tool boundary wrong");
  actions.get(9).run().run();check(number(screen,"page")==39/number(screen,"perPage")&&Minecraft.instance.screen==screen,"last track page missing");
  actions.get(8).run().run();check(number(screen,"page")==0,"first track page missing");
  lib.state=new LocalMusicLibrary.Snapshot(tracks,LocalMusicLibrary.Mode.MIXED,false,"ready");
  LocalMenuMusic.playing="mod:0";LocalMenuMusic.paused=false;actions.get(10).run().run();
  check(Minecraft.instance.keyboardHandler.clipboard.equals("Playing")&&field(screen,"clipboardStatus").equals("title_copied"),"current bundled title copy failed");
  LocalMenuMusic.playing=null;check(!actions.get(10).enabled().getAsBoolean(),"copy enabled without playing");
  editor(screen,"search").setValue("cafe");screen.tick();actions.get(11).run().run();
  var sheet=(DiaryConfirmScreen)Minecraft.instance.screen;
  check(sheet.information&&sheet.detail.contains("cafe")&&sheet.detail.contains("40/40")&&sheet.detail.contains(english?"queue":"cola"),"view summary missing context or privacy");
  check(lib.imports==0&&lib.removes==0,"view tools mutated library");
 }
 break; }
 case "mixed":
 lib.state=new LocalMusicLibrary.Snapshot(List.of(),LocalMusicLibrary.Mode.MIXED,false,"ready");screen.rebuild(480,360);
 check(button(screen,"pause").active&&button(screen,"previous").active&&button(screen,"next").active,"Mixed without locals disabled bundled queue transport");
 int skips=LocalMenuMusic.skips;button(screen,"next").action.run();check(LocalMenuMusic.skips==skips+1,"next action failed for bundled queue");
 lib.state=new LocalMusicLibrary.Snapshot(List.of(),LocalMusicLibrary.Mode.MOD,false,"ready");screen.tick();
 check(!button(screen,"pause").active&&button(screen,"nowPlaying").message.getString().startsWith("Modo Mod"),"Mod owner misrepresented as local transport");
 check(lib.imports==0&&lib.removes==0,"transport touched stored audio");break;
 default:throw new AssertionError(args[0]);
 }
 System.out.println("Music experience "+args[0]+": "+checks+" assertions passed");
 }
}
'''

class Wiring(unittest.TestCase):
    def test_worker_not_called_from_render(self):
        from test_language_screen import method
        for entry in ('public void render(', 'public void tick('):
            self.assertNotIn('.importLink(', method(SOURCE, entry))

    def test_ci_requires_java(self):
        for name in ('.github/workflows/build.yml', 'tools/ci/build.yml'):
            self.assertIn('python3 tools/test_music_library_screen.py --require-java', (ROOT / name).read_text())


class Executable(unittest.TestCase):
    def test_full_screen(self):
        if not shutil.which('java') or not shutil.which('javac'):
            if '--require-java' in sys.argv:
                self.fail('JDK 17 required')
            self.skipTest('JDK unavailable; CI requires execution')
        with tempfile.TemporaryDirectory() as temp:
            files = {**STUBS, P+'client/screens/DiaryMusicLibraryScreen.java': SOURCE,
                     P+'client/screens/DiaryMusicToolsScreen.java': TOOLS_SOURCE,
                     P+'client/audio/MusicLibraryView.java': (ROOT / f'src/main/java/{P}client/audio/MusicLibraryView.java').read_text(),
                     'MusicScreenHarness.java': HARNESS, 'MusicExperienceHarness.java': EXPERIENCE_HARNESS}
            paths = []
            for name, text in files.items():
                path = Path(temp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                paths.append(str(path))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', temp, *paths], check=True, timeout=60)
            subprocess.run(['java', '-cp', temp, 'MusicScreenHarness'], check=True, timeout=30)
            for case in ('player_source_context', 'transport_live_guards', 'playing_locator_live', 'mixed_retry_live', 'row_playback_context', 'retained_row_actions', 'copy_current_live', 'pending_query_navigation', 'library_page_feedback', 'clear_state', 'feedback_failure_isolation', 'status_tooltip', 'paste', 'feedback', 'record', 'search', 'filters', 'mouse_controls', 'player', 'resize', 'mixed', 'empty_actions', 'hints', 'page_badge', 'empty_layouts', 'reduced_progress', 'tools_resize', 'rename_selection', 'tools_stable', 'tools_badges', 'rename_unicode', 'rename_feedback', 'tools_audio', 'tools_reasons', 'tools_availability', 'tools_navigation', 'tools_inline', 'information_sheets', 'tools_search50', 'rename_helpers50', 'track_tools50', 'view_tools50'):
                with self.subTest(experience=case):
                    subprocess.run(['java', '-cp', temp, 'MusicExperienceHarness', case], check=True, timeout=30)


if __name__ == '__main__':
    unittest.main(argv=[arg for arg in sys.argv if arg != '--require-java'])
