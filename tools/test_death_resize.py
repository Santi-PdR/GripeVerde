#!/usr/bin/env python3
"""Compile full death decoration against GUI/component/client doubles.
Native fallback, localized cause, resize, mod subclass isolation and geometry.
Not a Minecraft render, real respawn flow or native reflection mappings test.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_language_screen import method
from test_public_candidate import STUBS as BASE, P

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / f'src/main/java/{P}client/render/DeathPaper.java').read_text()
STUBS = dict(BASE)
STUBS['net/minecraft/client/gui/screens/Screen.java'] = STUBS['net/minecraft/client/gui/screens/Screen.java'].replace(
    'public void clearWidgets(){', 'public Component getTitle(){return title;}public java.util.List<net.minecraft.client.gui.components.Renderable> children(){return renderables;}public void clearWidgets(){')
STUBS['net/minecraft/network/chat/Component.java'] = '''package net.minecraft.network.chat;
public record Component(String value){public String getString(){return value;}public static Component empty(){return new Component("");}public static Component literal(String s){return new Component(s);}public static Component translatable(String s){return new Component(s);}}
'''
STUBS['net/minecraft/client/gui/screens/DeathScreen.java'] = '''package net.minecraft.client.gui.screens;
import net.minecraft.network.chat.Component;import net.minecraft.client.gui.components.AbstractWidget;
public class DeathScreen extends Screen {
 public final Component cause;public Component score;public static Component constant=Component.literal("Do not touch");
 public DeathScreen(String cause,String score){super(Component.literal("You died!"));this.cause=Component.literal(cause);this.score=Component.literal(score);}
 public void buttons(int y){renderables.clear();addRenderableWidget(new AbstractWidget(width/2-100,y,200,20));}
}
'''
STUBS['net/minecraft/client/Minecraft.java'] = '''package net.minecraft.client;
import net.minecraft.client.gui.Font;import net.minecraft.client.gui.screens.Screen;
public class Minecraft {public static Minecraft instance=new Minecraft();public Font font=new Font();public Level level=new Level();public Player player=new Player();public Screen screen;
 public static Minecraft getInstance(){return instance;}public void setScreen(Screen s){screen=s;}
 public static class Player{public int experienceLevel=10;public int getBlockX(){return 1;}public int getBlockY(){return 64;}public int getBlockZ(){return -2;}}
 public static class Level{public long getDayTime(){return 24000;}public Dimension dimension(){return new Dimension();}}
 public static class Dimension{public Dimension location(){return this;}public String getPath(){return "overworld";}}
}
'''
STUBS[P+'client/render/PaperButtons.java'] = 'package com.eternalcraft.gripeverde.client.render;public class PaperButtons {public static void dressAll(net.minecraft.client.gui.screens.Screen screen){}}'
STUBS[P+'client/render/DiaryChrome.java'] = STUBS[P+'client/render/DiaryChrome.java'].replace(
    'public class DiaryChrome {', 'public class DiaryChrome {public static void drawPencilRule(net.minecraft.client.gui.GuiGraphics g,int x,int y,int w,int seed){}')
HARNESS = r'''import net.minecraft.client.gui.screens.*;import net.minecraft.client.gui.*;
import net.minecraft.network.chat.Component;import com.eternalcraft.gripeverde.client.render.DeathPaper;
public class DeathSafetyHarness {
 static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
 static class ModDeath extends DeathScreen{public Component message=Component.literal("A much longer custom mod button or prompt");ModDeath(){super("Short cause","Puntuación: 42");}}
 static String cause()throws Exception{var f=DeathPaper.class.getDeclaredField("capturedCause");f.setAccessible(true);return (String)f.get(null);}
 static void fallback(DeathScreen screen){
  String title=screen.title.getString(),cause=screen.cause.getString(),score=screen.score.getString();DeathPaper.onInit(screen);
  check(screen.title.getString().equals(title)&&screen.cause.getString().equals(cause)&&screen.score.getString().equals(score),"fallback blanked native death text");
  GuiGraphics g=new GuiGraphics();DeathPaper.render(g,screen);g.flush();check(g.texts.isEmpty(),"unsupported death got decoration");
 }
 public static void main(String[] args)throws Exception{
  for(int w:new int[]{180,219,220,240,320,480,854})for(int h:new int[]{160,199,200,240,360,480}){
   DeathScreen s=new DeathScreen("Drowned","Puntuación localizada larguísima: 123456789");s.width=w;s.height=h;s.buttons(h/4+72);
   if(w<220||h<200){fallback(s);continue;}
   DeathPaper.onInit(s);check(cause().equals("Drowned"),"localized score was mistaken for cause");
   check(s.title.getString().isEmpty()&&s.cause.getString().isEmpty(),"native duplicate text not hidden");
   for(int resize=0;resize<10;resize++){s.score=Component.literal("Puntuación actualizada: 5");DeathPaper.onInit(s);check(cause().equals("Drowned"),"resize erased real cause");}
   GuiGraphics g=new GuiGraphics();DeathPaper.render(g,s);g.flush();
   int buttonY=h/4+72;for(var text:g.texts)check(text.y()+text.height()<=buttonY-8,"death text touched a button");
   check(g.texts.stream().anyMatch(t->t.value().startsWith("Drowned")),"cause not rendered");
   s.width=180;DeathPaper.onInit(s);check(s.cause.getString().equals("Drowned"),"shrinking did not restore native cause");
   check(s.title.getString().equals("You died!"),"shrinking lost native title");
   s.width=w;DeathPaper.onInit(s);check(cause().equals("Drowned"),"growing lost cause");
  }
  ModDeath mod=new ModDeath();mod.width=854;mod.height=480;fallback(mod);check(!mod.message.getString().isEmpty(),"mod-owned component altered");
  DeathScreen crowded=new DeathScreen("Hit","Score 2");crowded.width=320;crowded.height=240;crowded.buttons(40);fallback(crowded);
  DeathScreen empty=new DeathScreen("","Puntaje: 33");empty.width=320;empty.height=240;DeathPaper.onInit(empty);check(cause().isEmpty(),"empty cause became score or previous death");
  System.out.println("Death: 42 sizes, repeated init, native restore, localized scores and mod isolation passed");
 }
}'''


class Wiring(unittest.TestCase):
    def test_on_init_restores_before_fallback(self):
        body = method(SOURCE, 'public static void onInit(')
        self.assertLess(body.index('restoreNativeText(screen);'), body.index('paperBounds(screen)'))
        self.assertIn('screen.getClass() != DeathScreen.class', body)

    def test_ci_requires_execution(self):
        for name in ('.github/workflows/build.yml', 'tools/ci/build.yml'):
            self.assertIn('python3 tools/test_death_resize.py --require-java', (ROOT / name).read_text())


class Executable(unittest.TestCase):
    def test_death_safety(self):
        if not shutil.which('javac') or not shutil.which('java'):
            if '--require-java' in sys.argv:
                self.fail('JDK 17 required')
            self.skipTest('JDK unavailable; CI requires this scenario')
        files = dict(STUBS, **{P+'client/render/DeathPaper.java': SOURCE, 'DeathSafetyHarness.java': HARNESS})
        # House/Watch are unrelated to this suite and use the other client API.
        files.pop(P+'client/screens/DiaryHouseScreen.java', None)
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for name, text in files.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                paths.append(str(path))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', tmp, *paths], check=True, timeout=60)
            subprocess.run(['java', '-cp', tmp, 'DeathSafetyHarness'], check=True, timeout=60)


if __name__ == '__main__':
    unittest.main(argv=[a for a in sys.argv if a != '--require-java'])
