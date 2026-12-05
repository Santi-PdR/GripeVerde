#!/usr/bin/env python3
"""Compile complete PaperButtons with typed vanilla widget/list doubles.
Checks transactional fallback, native action/label/state and weak ownership;
not real Forge event dispatch, narration speech or garbage collector timing.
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
SOURCE = (ROOT / f'src/main/java/{P}client/render/PaperButtons.java').read_text()
STUBS = {
 'net/minecraft/network/chat/Component.java': 'package net.minecraft.network.chat;public record Component(String text){}',
 'net/minecraft/client/gui/components/Renderable.java': 'package net.minecraft.client.gui.components;public interface Renderable {}',
 'net/minecraft/client/gui/components/events/GuiEventListener.java': 'package net.minecraft.client.gui.components.events;public interface GuiEventListener {void setFocused(boolean focused);}',
 'net/minecraft/client/gui/narration/NarratableEntry.java': 'package net.minecraft.client.gui.narration;public interface NarratableEntry {}',
 'net/minecraft/client/gui/components/AbstractWidget.java': '''package net.minecraft.client.gui.components;
import net.minecraft.network.chat.Component;public class AbstractWidget implements Renderable,net.minecraft.client.gui.components.events.GuiEventListener,net.minecraft.client.gui.narration.NarratableEntry {
 public int x=10,y=20,width=80,height=20;public boolean active=true,visible=true,focused;public void setFocused(boolean b){focused=b;}public boolean isFocused(){return focused;}public Component message=new Component("native");
 public int getX(){return x;}public int getY(){return y;}public int getWidth(){return width;}public int getHeight(){return height;}public Component getMessage(){return message;}public void setMessage(Component c){message=c;}}
''',
 'net/minecraft/client/gui/components/AbstractButton.java': 'package net.minecraft.client.gui.components;public class AbstractButton extends AbstractWidget {}',
 'net/minecraft/client/gui/components/Button.java': '''package net.minecraft.client.gui.components;public class Button extends AbstractButton {public int presses;public Runnable action=()->{};public void onPress(){presses++;action.run();}}''',
 P+'client/widgets/DiaryButton.java': '''package com.eternalcraft.gripeverde.client.widgets;
import net.minecraft.network.chat.Component;import net.minecraft.client.gui.components.AbstractButton;
public class DiaryButton extends AbstractButton {public enum Icon{NONE}public enum Variant{SECONDARY}public Runnable action;
 public DiaryButton(int x,int y,int w,int h,Component c,Icon i,Variant v,Runnable r){this.x=x;this.y=y;this.width=w;this.height=h;message=c;action=r;}
 public void onPress(){action.run();}}
''',
 'net/minecraft/client/gui/screens/Screen.java': '''package net.minecraft.client.gui.screens;
import java.util.*;import net.minecraft.client.gui.components.*;import net.minecraft.client.gui.components.events.GuiEventListener;import net.minecraft.client.gui.narration.NarratableEntry;
public class Screen {
 private GuiEventListener focused;public GuiEventListener getFocused(){return focused;}public void setFocused(GuiEventListener f){if(focused!=null)focused.setFocused(false);focused=f;if(f!=null)f.setFocused(true);}
 private List<Renderable> renderables=new ArrayList<>();private List<GuiEventListener> children=new ArrayList<>();private List<NarratableEntry> narratables=new ArrayList<>();
 public Screen(Button button,int immutable){setFocused(button);renderables.add(button);children.add(button);narratables.add(button);
  if(immutable==1)children=Collections.unmodifiableList(children);if(immutable==2)narratables=Collections.unmodifiableList(narratables);if(immutable==3)renderables=Collections.unmodifiableList(renderables);if(immutable==4)narratables=null;}
 public void addOther(AbstractWidget widget){renderables.add(widget);children.add(widget);narratables.add(widget);}public List<GuiEventListener> children(){return children;}public int rendered(){return renderables.size();}public int narrated(){return narratables==null?0:narratables.size();}
}
''',
}
HARNESS = r'''import java.util.*;import java.lang.ref.WeakReference;
import net.minecraft.client.gui.screens.Screen;import net.minecraft.client.gui.components.*;import net.minecraft.network.chat.Component;
import com.eternalcraft.gripeverde.client.widgets.DiaryButton;import com.eternalcraft.gripeverde.client.render.PaperButtons;
public class PaperButtonsHarness {
 static void check(boolean b,String why){if(!b)throw new AssertionError(why);}
 static class CustomButton extends Button{}
 public static void main(String[] args)throws Exception{
  for(int immutable=1;immutable<=4;immutable++){
   Button nativeButton=new Button();Screen screen=new Screen(nativeButton,immutable);int rendered=screen.rendered(),children=screen.children().size(),narrated=screen.narrated();
   check(PaperButtons.dressAll(screen).isEmpty(),"partial registration reported success");
   check(nativeButton.visible&&nativeButton.active,"failed replacement disabled native button");
   check(screen.rendered()==rendered&&screen.children().size()==children&&screen.narrated()==narrated,"failed replacement leaked a partial widget");
  }
  Button original=new Button();Screen screen=new Screen(original,0);var list=PaperButtons.dressPlain(screen);
  check(list.size()==1&&!original.visible&&screen.rendered()==2&&screen.children().size()==2&&screen.narrated()==2,"complete replacement missing event/render/narration registration");
  DiaryButton wrapped=list.get(0);check(screen.getFocused()==wrapped&&wrapped.isFocused()&&!original.isFocused(),"keyboard focus left on invisible native button");check(wrapped.getX()==original.getX()&&wrapped.getWidth()==original.getWidth(),"replacement changed geometry");
  check(PaperButtons.dressAll(screen).isEmpty(),"repeat decoration created duplicates");
  original.active=false;wrapped.onPress();check(original.presses==0,"disabled origin action fired before sync");
  PaperButtons.syncStates();check(!wrapped.active,"inactive native state not mirrored");
  original.active=true;original.setMessage(new Component("updated translated action"));PaperButtons.syncStates();
  check(wrapped.active&&wrapped.getMessage().equals(original.getMessage()),"native label/state became stale");wrapped.onPress();check(original.presses==1,"replacement did not forward exactly one action");
  AbstractWidget field=new AbstractWidget();screen.addOther(field);PaperButtons.hideNonButtons(screen);check(!field.visible&&!field.active&&wrapped.visible&&wrapped.active,"hiding non-buttons hid the paper action too");
  CustomButton custom=new CustomButton();Screen customScreen=new Screen(custom,0);check(PaperButtons.dressPlain(customScreen).isEmpty()&&custom.visible,"plain dressing replaced custom icon/state button");
  check(PaperButtons.register(null,wrapped)==false&&PaperButtons.register(screen,null)==false,"null registration accepted");
  var f=PaperButtons.class.getDeclaredField("ORIGINALS");f.setAccessible(true);Map<?,?> bindings=(Map<?,?>)f.get(null);
  check(bindings.values().stream().allMatch(v->v instanceof WeakReference<?>),"weak-key map retained screen through strong origin callback");
  for(Object value:bindings.values())((WeakReference<?>)value).clear();PaperButtons.syncStates();
  System.out.println("Paper buttons: transactional fallback, dynamic labels, action gating and weak ownership passed");
 }
}'''


class Wiring(unittest.TestCase):
    def test_sync_before_render(self):
        event = (ROOT / f'src/main/java/{P}client/ScreenEventHandler.java').read_text()
        self.assertIn('PaperButtons.syncStates();', method(event, 'public static void onScreenRenderPre('))

    def test_ci_requires_execution(self):
        for path in ('.github/workflows/build.yml', 'tools/ci/build.yml'):
            self.assertIn('python3 tools/test_paper_buttons.py --require-java', (ROOT / path).read_text())


class Executable(unittest.TestCase):
    def test_complete_paper_buttons(self):
        if not shutil.which('javac') or not shutil.which('java'):
            if '--require-java' in sys.argv:
                self.fail('JDK 17 required')
            self.skipTest('JDK unavailable; CI requires this scenario')
        files = dict(STUBS, **{P+'client/render/PaperButtons.java': SOURCE, 'PaperButtonsHarness.java': HARNESS})
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for name, text in files.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                paths.append(str(path))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', tmp, *paths], check=True, timeout=60)
            subprocess.run(['java', '-cp', tmp, 'PaperButtonsHarness'], check=True, timeout=60)


if __name__ == '__main__':
    unittest.main(argv=[a for a in sys.argv if a != '--require-java'])
