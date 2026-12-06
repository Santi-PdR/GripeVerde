#!/usr/bin/env python3
"""Optional Darkest Hours bridge, real reflection/event adapter and layout methods.

The JAR was inspected in CI, never linked or executed. These tests use a hook
shaped like its private static owner-drawn Button and assert identity/geometry.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_language_screen import method

ROOT = Path(__file__).resolve().parents[1]
P = 'com/eternalcraft/gripeverde/'
OWNER = (ROOT / f'src/main/java/{P}client/compat/DarkestHoursSoundCompat.java').read_text()
SCREEN = (ROOT / f'src/main/java/{P}client/screens/DiarySoundOptionsScreen.java').read_text()
STUBS = {
 'net/minecraft/network/chat/Component.java': 'package net.minecraft.network.chat;public record Component(String text){public static Component literal(String s){return new Component(s);}public String getString(){return text;}}',
 'net/minecraft/client/gui/components/Button.java': '''package net.minecraft.client.gui.components;import net.minecraft.network.chat.Component;
public class Button {int x,y,w=220;public boolean visible=true,active=true;public int calls;Component message=Component.literal("");public int getX(){return x;}public int getY(){return y;}public int getWidth(){return w;}public int getHeight(){return 24;}public void setX(int n){x=n;}public void setY(int n){y=n;}public void setWidth(int n){w=n;}public Component getMessage(){return message;}public void setMessage(Component c){message=c;}public void onPress(){calls++;}}
''',
 'net/minecraftforge/fml/ModList.java': 'package net.minecraftforge.fml;public class ModList{public static boolean loaded;public static ModList get(){return new ModList();}public boolean isLoaded(String s){return loaded;}}',
 'net/minecraftforge/api/distmarker/Dist.java': 'package net.minecraftforge.api.distmarker;public enum Dist{CLIENT}',
 'net/minecraftforge/fml/common/Mod.java': 'package net.minecraftforge.fml.common;public @interface Mod{public @interface EventBusSubscriber{String modid();net.minecraftforge.api.distmarker.Dist value();}}',
 'net/minecraftforge/eventbus/api/EventPriority.java': 'package net.minecraftforge.eventbus.api;public enum EventPriority{LOWEST}',
 'net/minecraftforge/eventbus/api/SubscribeEvent.java': 'package net.minecraftforge.eventbus.api;public @interface SubscribeEvent{EventPriority priority();}',
 'net/minecraftforge/client/event/ScreenEvent.java': '''package net.minecraftforge.client.event;public class ScreenEvent{Object screen;public ScreenEvent(Object s){screen=s;}public Object getScreen(){return screen;}public static class Init{public static class Post extends ScreenEvent{public Post(Object s){super(s);}}}public static class Render{public static class Pre extends ScreenEvent{public Pre(Object s){super(s);}}}}''',
 P+'GripeVerdeMod.java': 'package com.eternalcraft.gripeverde;public class GripeVerdeMod{public static final String MOD_ID="gripeverde";}',
 'com/eternalcraft/darkesthours/item/kinetics/guandao/EternalVolumeHooks.java': '''package com.eternalcraft.darkesthours.item.kinetics.guandao;import net.minecraft.client.gui.components.Button;public class EternalVolumeHooks{private static Button button;public static void install(Button b){button=b;}}''',
}
SHIM = '''package com.eternalcraft.gripeverde.client.screens;
import java.util.*;import net.minecraft.client.gui.components.Button;import net.minecraft.network.chat.Component;
public class DiarySoundOptionsScreen {
 int panelX,panelY,panelW,panelH;public int width,height;Button optionalVolumeButton;List<Button> children=new ArrayList<>();public List<Button> renderables=new ArrayList<>();ListBox reflectedList=new ListBox();Scroll smoothScroll=new Scroll();
 public static class ListBox{int bottom;public int getBottom(){return bottom;}public void updateSize(int w,int h,int top,int bottom){this.bottom=bottom;}}
 static class Scroll{void snapToCurrent(Object o){}}
 public List<Button> children(){return children;}void addWidget(Button b){children.add(b);}void removeWidget(Button b){children.remove(b);renderables.remove(b);}
 public void resize(int w,int h){width=w;height=h;panelW=Math.min(340,w-24);panelH=Math.max(120,Math.min(380,h-16));panelX=(w-panelW)/2;panelY=(h-panelH)/2;children.clear();optionalVolumeButton=null;}
 __METHODS__
 public int listBottom(){return listBottomY();}public int musicTop(){return musicSliderY();}
}'''
HARNESS = '''import com.eternalcraft.gripeverde.client.compat.*;import com.eternalcraft.gripeverde.client.screens.*;import com.eternalcraft.darkesthours.item.kinetics.guandao.EternalVolumeHooks;
import net.minecraft.client.gui.components.Button;import net.minecraftforge.fml.ModList;import net.minecraftforge.client.event.ScreenEvent;
public class OptionalSoundHarness{static void check(boolean b,String s){if(!b)throw new AssertionError(s);}public static void main(String[] args){
 ModList.loaded=false;check(DarkestHoursSoundCompat.findOriginalButton()==null,"absent mod produced a button");
 int cases=0;for(int w:new int[]{240,280,320,480,854})for(int h:new int[]{180,190,200,240,280,360,480}){
  var s=new DiarySoundOptionsScreen();s.resize(w,h);s.layoutOptionalVolumeButton();int unreserved=s.listBottom();
  ModList.loaded=true;var original=new Button();EternalVolumeHooks.install(original);DarkestHoursSoundCompat.afterInit(new ScreenEvent.Init.Post(s));
  check(s.children().size()==1&&s.children().get(0)==original&&s.renderables.isEmpty(),"original owner-drawn button copied/double-rendered");
  for(int i=0;i<5;i++)DarkestHoursSoundCompat.beforeRender(new ScreenEvent.Render.Pre(s));check(s.children().size()==1,"repeated layout duplicated listener");
  check(original.getX()>=0&&original.getX()+original.getWidth()<=w&&original.getY()>=0,"external button escaped viewport");
  check(original.getY()+24+4<=s.musicTop(),"external glow overlaps music controls");
  check(s.listBottom()<=original.getY()-4&&s.listBottom()<unreserved,"native options overlap external button");
  original.onPress();check(original.calls==1,"original action was replaced");
  Button replacement=new Button();EternalVolumeHooks.install(replacement);s.layoutOptionalVolumeButton();check(s.children().size()==1&&s.children().get(0)==replacement,"reinit retained old callback");
  EternalVolumeHooks.install(null);s.layoutOptionalVolumeButton();check(s.children().isEmpty()&&s.listBottom()==unreserved,"missing button retained phantom row");
  ModList.loaded=false;cases++;
 }
 System.out.println("Optional sound button: "+cases+" sizes, identity, absence and replacement passed");
}}'''


class Wiring(unittest.TestCase):
    def test_no_link_or_version_dependency(self):
        self.assertNotIn('import com.eternalcraft.darkesthours', OWNER)
        self.assertIn('isLoaded("darkesthours")', OWNER)
        self.assertIn('EventPriority.LOWEST', OWNER)
        self.assertNotIn('darkesthours', (ROOT / 'build.gradle').read_text())
        self.assertNotIn('darkesthours', (ROOT / 'src/main/resources/META-INF/mods.toml').read_text())

    def test_ci(self):
        for path in ('.github/workflows/build.yml', 'tools/ci/build.yml'):
            self.assertIn('python3 tools/test_optional_sound_button.py --require-java', (ROOT / path).read_text())


class Executable(unittest.TestCase):
    def test_original_button_bridge(self):
        if not shutil.which('java') or not shutil.which('javac'):
            if '--require-java' in sys.argv:
                self.fail('JDK 17 required')
            self.skipTest('JDK unavailable; CI requires execution')
        signatures = ('private boolean compactLayout(', 'private int listTopY(', 'private int listBottomY(',
                      'private int musicSliderY(', 'public void layoutOptionalVolumeButton(')
        shim = SHIM.replace('__METHODS__', '\n'.join(method(SCREEN, sig) for sig in signatures))
        files = {**STUBS, P+'client/compat/DarkestHoursSoundCompat.java': OWNER,
                 P+'client/screens/DiarySoundOptionsScreen.java': shim, 'OptionalSoundHarness.java': HARNESS}
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for name, text in files.items():
                file = Path(tmp) / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(text)
                paths.append(str(file))
            subprocess.run(['javac', '--release', '17', '-d', tmp, *paths], check=True, timeout=60)
            subprocess.run(['java', '-cp', tmp, 'OptionalSoundHarness'], check=True, timeout=30)


if __name__ == '__main__':
    unittest.main(argv=[arg for arg in sys.argv if arg != '--require-java'])
