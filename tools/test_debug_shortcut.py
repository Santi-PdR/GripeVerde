#!/usr/bin/env python3
"""Execute real client tick decision method with native input/client doubles.
No Minecraft world is opened/disconnected; checks guard and latch decisions.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_language_screen import method

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / 'src/main/java/com/eternalcraft/gripeverde/client/ScreenEventHandler.java').read_text()
HARNESS = r'''public class DebugShortcutHarness {
 static boolean ctrlZeroLatch=true,worldAudioStopHandled,enabled=true;static int leaves;
 static boolean debugShortcutEnabled(){return enabled;}static void leaveWorldSilently(Minecraft mc){leaves++;}
 static class TickEvent{enum Phase{START,END}static class ClientTickEvent{Phase phase;ClientTickEvent(Phase p){phase=p;}}}
 static class Window{long getWindow(){return 42;}}
 static class Minecraft{
  static Minecraft instance=new Minecraft();Object level=new Object(),screen,overlay;Window window=new Window();boolean active=true;
  static Minecraft getInstance(){return instance;}Window getWindow(){return window;}boolean isWindowActive(){return active;}Object getOverlay(){return overlay;}
 }
 static class GLFW{static final int GLFW_PRESS=1,GLFW_KEY_LEFT_CONTROL=341,GLFW_KEY_RIGHT_CONTROL=345,GLFW_KEY_0=48;
  static boolean ctrl,zero;static int reads;
  static int glfwGetKey(long w,int key){reads++;return (key==48?zero:ctrl)?1:0;}}
 __METHOD__
 static void tick(){onClientTick(new TickEvent.ClientTickEvent(TickEvent.Phase.END));}
 static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
 static void reset(){ctrlZeroLatch=true;worldAudioStopHandled=false;enabled=true;leaves=0;GLFW.reads=0;GLFW.ctrl=false;GLFW.zero=false;Minecraft.instance=new Minecraft();}
 public static void main(String[] args){
  reset();GLFW.ctrl=GLFW.zero=true;tick();check(leaves==0,"startup-held destructive combo fired");GLFW.zero=false;tick();GLFW.zero=true;tick();tick();check(leaves==1,"fresh combo must fire once");
  for(String blocked:new String[]{"config","world","window","focus","screen","overlay","client"}){
   reset();tick();Minecraft mc=Minecraft.instance;int reads=GLFW.reads;
   switch(blocked){case "config"->enabled=false;case "world"->mc.level=null;case "window"->mc.window=null;case "focus"->mc.active=false;case "screen"->mc.screen=new Object();case "overlay"->mc.overlay=new Object();case "client"->Minecraft.instance=null;}
   GLFW.ctrl=GLFW.zero=true;tick();tick();check(leaves==0&&GLFW.reads==reads,"blocked combo sampled/disconnected: "+blocked);
   enabled=true;mc.level=new Object();mc.window=new Window();mc.active=true;mc.screen=mc.overlay=null;Minecraft.instance=mc;
   tick();tick();check(leaves==0,"held combo fired on resume: "+blocked);
   GLFW.zero=false;tick();GLFW.zero=true;tick();check(leaves==1,"fresh post-resume combo failed: "+blocked);
  }
  reset();onClientTick(new TickEvent.ClientTickEvent(TickEvent.Phase.START));check(GLFW.reads==0&&leaves==0,"START phase polled");
  System.out.println("Debug shortcut: startup, hold/release, 7 blocked/resume states and tick phase passed");
 }
}'''


class Wiring(unittest.TestCase):
    def test_native_poll_follows_all_guards(self):
        body = method(SOURCE, 'public static void onClientTick(')
        for guard in ('!mc.isWindowActive()', 'mc.getOverlay() != null', 'mc.screen != null', '!debugShortcutEnabled()'):
            self.assertLess(body.index(guard), body.index('GLFW.glfwGetKey('))

    def test_ci_requires_execution(self):
        for name in ('.github/workflows/build.yml', 'tools/ci/build.yml'):
            self.assertIn('python3 tools/test_debug_shortcut.py --require-java', (ROOT / name).read_text())


class Executable(unittest.TestCase):
    def test_debug_guard_and_latch(self):
        if not shutil.which('javac') or not shutil.which('java'):
            if '--require-java' in sys.argv:
                self.fail('JDK 17 required')
            self.skipTest('JDK unavailable; CI requires this scenario')
        files = {'DebugShortcutHarness.java': HARNESS.replace('__METHOD__', method(SOURCE, 'public static void onClientTick('))}
        for audio in ('MenuMusic', 'MenuAmbience'):
            files[f'com/eternalcraft/gripeverde/client/audio/{audio}.java'] = (
                f'package com.eternalcraft.gripeverde.client.audio;public class {audio} {{public static void stop(){{}}}}')
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for name, text in files.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                paths.append(str(path))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', tmp, *paths], check=True, timeout=60)
            subprocess.run(['java', '-cp', tmp, 'DebugShortcutHarness'], check=True, timeout=60)


if __name__ == '__main__':
    unittest.main(argv=[a for a in sys.argv if a != '--require-java'])
