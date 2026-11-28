#!/usr/bin/env python3
"""Execute real death-cause capture methods against Component/Screen doubles.
Checks repeat init/resize and new instances; not a native death screen render.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_language_screen import method

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / 'src/main/java/com/eternalcraft/gripeverde/client/render/DeathPaper.java').read_text()
HARNESS = '''import net.minecraft.client.gui.screens.Screen;
public class DeathResizeHarness {
 private static String capturedCause="";
 private static java.lang.ref.WeakReference<Screen> causeScreen=new java.lang.ref.WeakReference<>(null);
 __METHODS__
 static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
 public static void main(String[] args){
  Screen first=new Screen("Player fell from a high place");
  captureCause(first);check(capturedCause.equals("Player fell from a high place"),"first cause not captured");
  check(first.cause.getString().isEmpty(),"native cause not hidden");
  for(int i=0;i<10;i++)captureCause(first);
  check(capturedCause.equals("Player fell from a high place"),"resize erased captured cause");
  Screen second=new Screen("Player drowned");captureCause(second);
  check(capturedCause.equals("Player drowned"),"new death retained previous cause");
  Screen empty=new Screen("");captureCause(empty);check(capturedCause.isEmpty(),"blank death retained previous cause");
 }
}'''


class Wiring(unittest.TestCase):
    def test_on_init_still_captures_cause(self):
        self.assertIn('captureCause(screen);', method(SOURCE, 'public static void onInit('))

    def test_ci_requires_execution(self):
        for name in ('.github/workflows/build.yml', 'tools/ci/build.yml'):
            self.assertIn('python3 tools/test_death_resize.py --require-java', (ROOT / name).read_text())


class Executable(unittest.TestCase):
    def test_capture_across_resize(self):
        if not shutil.which('javac') or not shutil.which('java'):
            if '--require-java' in sys.argv:
                self.fail('JDK 17 required')
            self.skipTest('JDK unavailable; CI requires this scenario')
        methods = '\n'.join(method(SOURCE, sig) for sig in (
            'private static void captureCause(', 'private static java.util.List<java.lang.reflect.Field> componentFields('))
        files = {
            'DeathResizeHarness.java': HARNESS.replace('__METHODS__', methods),
            'net/minecraft/network/chat/Component.java': '''package net.minecraft.network.chat;
public record Component(String value){public String getString(){return value;}public static Component empty(){return new Component("");}}''',
            'net/minecraft/client/gui/screens/Screen.java': '''package net.minecraft.client.gui.screens;
import net.minecraft.network.chat.Component;public class Screen {
 public Component title=new Component("You died!"),score=new Component("Score: 4"),cause;
 public static final Component CONSTANT=new Component("DO NOT MODIFY");
 public Screen(String text){cause=new Component(text);}public Component getTitle(){return title;}}''',
        }
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for name, text in files.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                paths.append(str(path))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', tmp, *paths], check=True, timeout=60)
            subprocess.run(['java', '-cp', tmp, 'DeathResizeHarness'], check=True, timeout=60)


if __name__ == '__main__':
    unittest.main(argv=[a for a in sys.argv if a != '--require-java'])
