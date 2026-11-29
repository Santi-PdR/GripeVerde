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

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / f'src/main/java/{P}client/screens/DiaryMusicLibraryScreen.java').read_text()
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
    'public void tick(){}', 'public void setInitialFocus(com.eternalcraft.gripeverde.client.widgets.DiaryTextField field){field.focused=true;}public void tick(){}')
STUBS.update({
    'org/lwjgl/glfw/GLFW.java': 'package org.lwjgl.glfw;public class GLFW{public static final int GLFW_KEY_ENTER=257,GLFW_KEY_KP_ENTER=335,GLFW_KEY_PAGE_UP=266,GLFW_KEY_PAGE_DOWN=267,GLFW_KEY_HOME=268,GLFW_KEY_END=269;}',
    P+'client/widgets/DiaryButton.java': '''package com.eternalcraft.gripeverde.client.widgets;
import net.minecraft.network.chat.Component;import net.minecraft.client.gui.components.AbstractWidget;
public class DiaryButton extends AbstractWidget {public Runnable action;public boolean active=true;public Component message;public enum Icon{NONE}public enum Variant{SECONDARY}
public DiaryButton(int x,int y,int w,int h,Component c,Icon i,Variant v,Runnable r){super(x,y,w,h);message=c;action=r;}public void setMessage(Component c){message=c;}}
''',
    P+'client/widgets/DiaryTextField.java': '''package com.eternalcraft.gripeverde.client.widgets;
import net.minecraft.network.chat.Component;import net.minecraft.client.gui.Font;import net.minecraft.client.gui.components.AbstractWidget;
public class DiaryTextField extends AbstractWidget {public String value="";public boolean focused,editable=true;public int max;
public DiaryTextField(Font f,int x,int y,int w,int h,Component c){super(x,y,w,h);}public String getValue(){return value;}public void setValue(String s){value=s;}public boolean isFocused(){return focused;}public void setMaxLength(int n){max=n;}public void setHint(Component c){}public void setEditable(boolean e){editable=e;}public void tick(){}}
''',
    P+'client/screens/DiaryConfirmScreen.java': '''package com.eternalcraft.gripeverde.client.screens;
import net.minecraft.network.chat.Component;import net.minecraft.client.gui.screens.Screen;import java.util.function.Consumer;
public class DiaryConfirmScreen extends Screen{public Consumer<Boolean> action;
public DiaryConfirmScreen(Consumer<Boolean> c,Component title,Component message,Screen parent){super(title);action=c;}
public DiaryConfirmScreen(Consumer<Boolean> c,Component title,Component message,Component yes,Component no,Screen parent){this(c,title,message,parent);}}
''',
    P+'client/audio/LocalMusicLibrary.java': '''package com.eternalcraft.gripeverde.client.audio;import java.util.*;import java.net.URI;
public class LocalMusicLibrary {public record Track(String id,String title){}
public enum Mode{MOD,LOCAL,MIXED;public Mode next(){return values()[(ordinal()+1)%3];}}
public record Snapshot(List<Track> tracks,Mode mode,boolean busy,String status){public Snapshot(List<Track> t,boolean e,boolean b,String s){this(t,e?Mode.LOCAL:Mode.MOD,b,s);}public boolean enabled(){return mode!=Mode.MOD;}}
public record ImportProgress(String stage,int percent){}
public ImportProgress download=new ImportProgress("preparing",-1);public ImportProgress progress(){return download;}
public Snapshot state=new Snapshot(List.of(),false,false,"ready");public int imports,cancels,removes;public String imported;
public Snapshot snapshot(){return state;}public void importLink(String u){imports++;imported=u;}public void cancelImport(){cancels++;}public void setEnabled(boolean v){setMode(v?Mode.LOCAL:Mode.MOD);}public void setMode(Mode v){if(!state.busy())state=new Snapshot(state.tracks(),v,false,"ready");}public void remove(String id){removes++;}
public static URI validateLink(String s){if(!s.startsWith("https://"))throw new IllegalArgumentException();return URI.create(s);}}

''',
    P+'client/audio/LocalMenuMusic.java': '''package com.eternalcraft.gripeverde.client.audio;
public class LocalMenuMusic {public static LocalMusicLibrary lib=new LocalMusicLibrary();public static boolean paused;public static String playing,error="";
public static LocalMusicLibrary library(){return lib;}public static boolean isPlaying(){return playing!=null;}public static boolean isPaused(){return paused;}public static String currentId(){return playing;}public static String playbackStatus(){return error;}
public static void play(String id){playing=id;}public static void togglePause(){paused=!paused;}public static void skip(int d){}public static void stop(){playing=null;}}
''',
})
HARNESS = r'''import java.util.*;import java.lang.reflect.*;
import com.eternalcraft.gripeverde.client.screens.*;import com.eternalcraft.gripeverde.client.widgets.*;import com.eternalcraft.gripeverde.client.audio.*;
import net.minecraft.client.*;import net.minecraft.client.gui.*;import net.minecraft.client.gui.screens.Screen;import net.minecraft.client.gui.components.*;import net.minecraft.network.chat.Component;
public class MusicScreenHarness {
 static void check(boolean ok,String why){if(!ok)throw new AssertionError(why);}
 static Object field(Object s,String name)throws Exception{var f=s.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(s);}
 static void invoke(Object s,String name,Object...args)throws Exception{var m=Arrays.stream(s.getClass().getDeclaredMethods()).filter(v->v.getName().equals(name)).findFirst().orElseThrow();m.setAccessible(true);m.invoke(s,args);}
 public static void main(String[] args)throws Exception{
  Screen parent=new Screen(Component.literal("parent"));var lib=LocalMenuMusic.library();List<LocalMusicLibrary.Track> tracks=new ArrayList<>();
  for(int i=0;i<40;i++)tracks.add(new LocalMusicLibrary.Track("id"+i,"Very long audio title ".repeat(10)+i));
  int cases=0;
  for(int width:new int[]{180,200,240,280,320,360,480,854})for(int height:new int[]{160,170,180,190,200,220,240,280,360,480}){
   LocalMenuMusic.error="";lib.state=new LocalMusicLibrary.Snapshot(tracks,true,false,"ready");DiaryMusicLibraryScreen screen=new DiaryMusicLibraryScreen(parent);screen.rebuild(width,height);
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
   check(!screen.mouseScrolled(0,0,-1)&&!screen.mouseScrolled(sx+20,sy+40,-1),"wheel outside list changed page");
   check(!screen.mouseScrolled(sx+20,sy+65,Double.NaN)&&!screen.mouseScrolled(sx+20,sy+65,0),"invalid wheel delta accepted");
   check(screen.mouseScrolled(sx+20,sy+65,-1)&&(int)field(screen,"page")==1,"wheel did not advance");
   check(((DiaryTextField)field(screen,"link")).getValue().equals("https://youtu.be/example"),"wheel lost link");
   screen.mouseScrolled(sx+20,sy+65,1);((DiaryTextField)field(screen,"link")).focused=false;
   check(!screen.keyPressed(269,0,2)&&(int)field(screen,"page")==0,"modified shortcut hijacked");
   check(screen.keyPressed(269,0,0)&&(int)field(screen,"page")>0,"End did not reach last page");
   check(!((DiaryButton)field(screen,"pageNext")).active&&((DiaryButton)field(screen,"pagePrevious")).active,"last page boundary buttons wrong");
   int end=(int)field(screen,"page");screen.keyPressed(266,0,0);check((int)field(screen,"page")==end-1,"PageUp did not move");
   screen.keyPressed(267,0,0);check((int)field(screen,"page")==end,"PageDown did not move");
   screen.keyPressed(268,0,0);check((int)field(screen,"page")==0,"Home did not return to start");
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
   check(Minecraft.instance.screen instanceof DiaryConfirmScreen,"deletion lost its safety confirmation");
   ((DiaryConfirmScreen)Minecraft.instance.screen).action.accept(false);check(lib.removes==removes&&Minecraft.instance.screen==screen,"cancel deleted audio or lost screen");
   invoke(screen,"confirmRemove",tracks.get(0));((DiaryConfirmScreen)Minecraft.instance.screen).action.accept(true);
   check(lib.removes==removes+1,"confirmed removal missing");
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
   screen.onClose();check(Minecraft.instance.screen==parent,"music library lost its parent");cases++;
  }
  System.out.println("Music library GUI: "+cases+" layouts, resize, direct imports, deletion confirmation and pagination passed");
 }
}'''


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
            files = {**STUBS, P+'client/screens/DiaryMusicLibraryScreen.java': SOURCE, 'MusicScreenHarness.java': HARNESS}
            paths = []
            for name, text in files.items():
                path = Path(temp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                paths.append(str(path))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', temp, *paths], check=True, timeout=60)
            subprocess.run(['java', '-cp', temp, 'MusicScreenHarness'], check=True, timeout=30)


if __name__ == '__main__':
    unittest.main(argv=[arg for arg in sys.argv if arg != '--require-java'])
