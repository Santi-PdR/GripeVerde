#!/usr/bin/env python3
"""Compile real toggle/progress widgets with GUI doubles; no Minecraft/pixel claim."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_public_candidate import STUBS as BASE, P, ROOT

STUBS = dict(BASE)
STUBS.update({
 'net/minecraft/network/chat/Component.java': '''package net.minecraft.network.chat;
public record Component(String value){public static Component empty(){return literal("");}public static Component literal(String s){return new Component(s);}public static Component translatable(String s){return literal(s);}public String getString(){return value;}public Component append(Component c){return literal(value+c.value);}public Component append(String s){return literal(value+s);}}''',
 'net/minecraft/client/OptionInstance.java': '''package net.minecraft.client;public class OptionInstance<T>{T value;public T get(){return value;}public void set(T v){value=v;}}''',
 'net/minecraft/client/Minecraft.java': '''package net.minecraft.client;public class Minecraft{public static Minecraft instance=new Minecraft();public Object level;public net.minecraft.client.gui.Font font=new net.minecraft.client.gui.Font();public Options options=new Options();public static Minecraft getInstance(){return instance;}public static class Options{public void save(){}}}''',
 'net/minecraft/client/sounds/SoundManager.java': 'package net.minecraft.client.sounds;public class SoundManager{}',
 'net/minecraft/client/gui/narration/NarrationElementOutput.java': 'package net.minecraft.client.gui.narration;public interface NarrationElementOutput{}',
 'net/minecraft/client/gui/components/AbstractButton.java': '''package net.minecraft.client.gui.components;
import net.minecraft.network.chat.Component;import net.minecraft.client.gui.*;import net.minecraft.client.gui.narration.NarrationElementOutput;
public abstract class AbstractButton{public int x,y,width,height;public boolean active=true,visible=true,focused,hovered;Component message;
public AbstractButton(int x,int y,int w,int h,Component c){this.x=x;this.y=y;width=w;height=h;message=c;}public int getX(){return x;}public int getY(){return y;}public boolean isHoveredOrFocused(){return focused||hovered;}public boolean isFocused(){return focused;}public boolean isMouseOver(double mx,double my){return mx>=x&&mx<x+width&&my>=y&&my<y+height;}public void setMessage(Component c){message=c;}public Component getMessage(){return message;}public abstract void onPress();public void playDownSound(net.minecraft.client.sounds.SoundManager sm){}protected abstract void renderWidget(GuiGraphics g,int x,int y,float t);public void render(GuiGraphics g,int x,int y,float t){renderWidget(g,x,y,t);}protected abstract void updateWidgetNarration(NarrationElementOutput o);public void narrate(){updateWidgetNarration(null);}public void defaultButtonNarrationText(NarrationElementOutput o){}}
''',
 'net/minecraft/client/gui/GuiGraphics.java': '''package net.minecraft.client.gui;public class GuiGraphics{
public record Text(String value,int x,int y){}public record Fill(int x,int y,int r,int b,int color){}public java.util.List<Text> texts=new java.util.ArrayList<>();public java.util.List<Fill> fills=new java.util.ArrayList<>();public void fill(int x,int y,int r,int b,int c){if(r<x||b<y)throw new AssertionError("inverted rectangle");fills.add(new Fill(x,y,r,b,c));}public void drawString(Font f,String s,int x,int y,int c,boolean shadow){texts.add(new Text(s,x,y));}}''',
 P+'client/render/PaperTexture.java': '''package com.eternalcraft.gripeverde.client.render;public class PaperTexture{public static void drawWornBorder(net.minecraft.client.gui.GuiGraphics g,int x,int y,int w,int h,int c,int seed){}}''',
 P+'client/render/DiaryTypography.java': '''package com.eternalcraft.gripeverde.client.render;import net.minecraft.client.gui.*;public class DiaryTypography{public static String fitString(Font f,String s,int w){return DiaryChrome.fitText(f,s,w);}public static void draw(GuiGraphics g,Font f,String s,int x,int y,int c){g.drawString(f,s,x,y,c,false);}}''',
 P+'client/util/EasedValue.java': '''package com.eternalcraft.gripeverde.client.util;public class EasedValue{public EasedValue(float f){}public void snapTo(boolean v){}public void setTarget(boolean v){}public void tick(float f){}public static int animations;public static boolean lastReduced;public void animate(boolean on,boolean reduced){animations++;lastReduced=reduced;}public float getEased(){return 0;}public int lerpColor(int a,int b){return a;}}''',
 P+'client/audio/UiSounds.java': 'package com.eternalcraft.gripeverde.client.audio;public class UiSounds{public static boolean fail;public static int hovers;public static void toggle(){if(fail)throw new IllegalStateException("audio");}public static void playHover(){hovers++;if(fail)throw new IllegalStateException("audio");}}',
})
STUBS[P+'client/util/MotionPolicy.java'] = 'package com.eternalcraft.gripeverde.client.util;public class MotionPolicy{public static boolean reduced=true;public static boolean isReduced(){return reduced;}}'
STUBS[P+'client/render/DiaryTheme.java'] = (ROOT / 'src/main/java' / P / 'client/render/DiaryTheme.java').read_text()
STUBS[P+'client/render/DiaryChrome.java'] = '''package com.eternalcraft.gripeverde.client.render;import net.minecraft.client.gui.*;public class DiaryChrome{public static int marker=-1;public static String fitText(Font f,String s,int w){return s.substring(0,Math.min(s.length(),Math.max(0,w/6)));}public static int widthCached(Font f,String s){return f.width(s);}public static void drawDivisorLozenge(GuiGraphics g,int x,int y){marker=x;}}'''
HARNESS = '''import net.minecraft.client.*;import net.minecraft.client.gui.*;import net.minecraft.network.chat.Component;import com.eternalcraft.gripeverde.client.widgets.*;import com.eternalcraft.gripeverde.client.render.DiaryChrome;
public class SharedWidgetHarness{
static void check(boolean b,String s){if(!b)throw new AssertionError(s);}static Boolean value=false;static int changes;
public static void main(String[] args){
 DiaryToggle toggle=new DiaryToggle(10,20,220,24,()->value,v->value=v,Component.literal("Label"),v->Component.literal(v?"enabled with very long localized value":"off"),()->changes++);
 value=true;toggle.narrate();check(toggle.getMessage().getString().contains("enabled"),"external state not narrated");
 value=false;toggle.render(new GuiGraphics(),0,0,0);check(toggle.getMessage().getString().endsWith("off"),"external state not refreshed at render");
 toggle.active=false;toggle.onPress();toggle.active=true;toggle.visible=false;toggle.onPress();check(!value&&changes==0,"disabled/hidden action executed");
 toggle.visible=true;toggle.onPress();check(value&&changes==1,"valid action not dispatched exactly once");
 DiaryToggle fallback=new DiaryToggle(0,0,100,18,()->null,v->value=v,null,v->null,null);check(fallback.getMessage().getString().contains("options.off"),"null state/formatter fallback failed");fallback.onPress();check(value,"nullable getter not toggled");
 for(int w:new int[]{1,6,25,80,149,150,220})for(int h:new int[]{9,17,18,24}){
  DiaryToggle t=new DiaryToggle(10,20,w,h,()->true,v->{},Component.literal("Long label that will not fit"),v->Component.literal("A very long localized value"),null);
  GuiGraphics g=new GuiGraphics();t.render(g,0,0,0);for(var text:g.texts){check(text.x()>=10&&text.x()+text.value().length()*6<=10+w,"toggle text escaped horizontal bounds");check(text.y()>=20&&text.y()+9<=20+h,"toggle text escaped vertical bounds");}
 }
 GuiGraphics zero=new GuiGraphics();new DiaryToggle(0,0,0,0,()->true,v->{},null,null,null).render(zero,0,0,0);check(zero.fills.isEmpty(),"zero widget painted");
 for(int w:new int[]{1,2,4,5,6,10,100})for(int h:new int[]{1,4,5,9,18})for(float p:new float[]{Float.NaN,Float.POSITIVE_INFINITY,-1,0,0.5f,1,2}){
  GuiGraphics g=new GuiGraphics();DiaryProgressBar.draw(g,10,20,w,h,p,"long progress label",null,1);
  for(var text:g.texts)check(text.x()>=10&&text.x()+text.value().length()*6<=10+w,"progress label escaped bar");
  if(w<5||h<5)for(var f:g.fills)check(f.x()>=10&&f.y()>=20&&f.r()<=10+w&&f.b()<=20+h,"tiny progress overflow");
 }
 DiaryProgressBar.draw(new GuiGraphics(),10,20,100,18,1,null,null,1);check(DiaryChrome.marker==107,"100 percent marker outside inner area");
 int layouts=0;
 for(int lineHeight:new int[]{9,12,16})for(int w:new int[]{25,80,149,150,220,300})for(int h:new int[]{9,17,18,24,30}){
  Minecraft.getInstance().font.lineHeight=lineHeight;
  DiaryToggle t=new DiaryToggle(10,20,w,h,()->true,v->{},Component.literal("Localized option label"),v->Component.literal("Mantener / Hold"),null);
  t.focused=true;GuiGraphics g=new GuiGraphics();t.render(g,-100,-100,0);
  check(g.fills.stream().anyMatch(f->f.color()==0xFFD0A04A),"keyboard focus invisible");
  for(var f:g.fills)if(f.color()==0xFFD0A04A)check(f.x()>=10&&f.y()>=20&&f.r()<=10+w&&f.b()<=20+h,"focus escapes hitbox");
  for(var text:g.texts)check(text.x()>=10&&text.x()+text.value().length()*6<=10+w&&text.y()>=20&&text.y()+lineHeight<=20+h,"localized/font text overflow");
  g=new GuiGraphics();t.render(g,11,21,.9f);check(g.fills.stream().noneMatch(f->f.color()==0xFFD0A04A),"mouse hover confused with keyboard focus");
  t.active=false;g=new GuiGraphics();t.render(g,-100,-100,0);check(g.fills.stream().noneMatch(f->f.color()==0xFFD0A04A),"disabled toggle retains focus ring");
  check(com.eternalcraft.gripeverde.client.util.EasedValue.lastReduced,"disabled toggle retains animation");
  t.visible=false;g=new GuiGraphics();t.render(g,11,21,0);check(g.fills.isEmpty()&&g.texts.isEmpty(),"hidden toggle paints");
  layouts++;
 }
 Minecraft.getInstance().font.lineHeight=12;
 DiaryToggle translated=new DiaryToggle(10,20,220,18,()->true,v->{},Component.literal("Agacharse"),v->Component.literal("Mantener"),null);
 GuiGraphics fullState=new GuiGraphics();translated.render(fullState,0,0,0);
 check(fullState.texts.stream().anyMatch(text->text.value().equals("Mantener")),"localized state still clipped by fixed plate");
 Minecraft.getInstance().font.lineHeight=9;
 DiaryToggle audio=new DiaryToggle(10,20,220,24,()->true,v->{},Component.literal("Sound-safe"),null,null);
 audio.hovered=true;com.eternalcraft.gripeverde.client.audio.UiSounds.fail=true;audio.render(new GuiGraphics(),0,0,0);audio.playDownSound(null);
 com.eternalcraft.gripeverde.client.audio.UiSounds.fail=false;
 int hovers=com.eternalcraft.gripeverde.client.audio.UiSounds.hovers;audio.render(new GuiGraphics(),0,0,0);
 check(com.eternalcraft.gripeverde.client.audio.UiSounds.hovers==hovers,"persistent hover repeats sound");
 audio.visible=false;audio.render(new GuiGraphics(),0,0,0);audio.visible=true;audio.render(new GuiGraphics(),0,0,0);
 check(com.eternalcraft.gripeverde.client.audio.UiSounds.hovers==hovers+1,"hidden toggle did not reset hover");
 com.eternalcraft.gripeverde.client.util.MotionPolicy.reduced=false;Minecraft.getInstance().level=null;
 int animations=com.eternalcraft.gripeverde.client.util.EasedValue.animations;audio.render(new GuiGraphics(),0,0,.9f);
 check(com.eternalcraft.gripeverde.client.util.EasedValue.animations==animations+1&&!com.eternalcraft.gripeverde.client.util.EasedValue.lastReduced,"title toggle does not use elapsed-time animator");
 Minecraft.getInstance().level=new Object();audio.render(new GuiGraphics(),0,0,.9f);
 check(com.eternalcraft.gripeverde.client.util.EasedValue.lastReduced,"live-world toggle animates");
 Minecraft.getInstance().level=null;com.eternalcraft.gripeverde.client.util.MotionPolicy.reduced=true;
 System.out.println("Toggle polish: "+layouts+" font/size layouts, focus and silent-device fallback passed");
 DiaryProgressBar.draw(null,0,0,100,18,Float.NaN);System.out.println("Shared widgets: state, narration, 28 toggle layouts and 245 progress combinations passed");
}}
'''

class SharedWidgets(unittest.TestCase):
    def test_ci_requires_execution(self):
        for path in ('.github/workflows/build.yml', 'tools/ci/build.yml'):
            self.assertIn('python3 tools/test_shared_widgets.py --require-java', (ROOT / path).read_text())

    def test_real_widgets(self):
        if not shutil.which('javac') or not shutil.which('java'):
            if '--require-java' in sys.argv:
                self.fail('JDK 17 required')
            self.skipTest('JDK unavailable; executable coverage mandatory in CI')
        sources = dict(STUBS)
        for name in ('DiaryToggle', 'DiaryProgressBar'):
            sources[P+f'client/widgets/{name}.java'] = (ROOT / 'src/main/java' / P / f'client/widgets/{name}.java').read_text()
        sources['SharedWidgetHarness.java'] = HARNESS
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for name, content in sources.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
                paths.append(str(path))
            # Only the dependencies used by these widgets; unrelated BASE stubs need not compile.
            keep = ('net/minecraft/client/gui/Font.java', 'net/minecraft/client/gui/GuiGraphics.java',
                    'net/minecraft/network/chat/Component.java', 'net/minecraft/client/OptionInstance.java',
                    'net/minecraft/client/Minecraft.java', 'net/minecraft/client/sounds/SoundManager.java',
                    'net/minecraft/client/gui/narration/NarrationElementOutput.java', 'net/minecraft/client/gui/components/AbstractButton.java')
            names = list(keep) + [P+f'client/{x}.java' for x in (
                'render/PaperTexture','render/DiaryTheme','render/DiaryChrome','render/DiaryTypography',
                'util/EasedValue','util/MotionPolicy','audio/UiSounds','widgets/DiaryToggle','widgets/DiaryProgressBar')] + ['SharedWidgetHarness.java']
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', tmp, *[str(Path(tmp)/n) for n in names]], check=True, timeout=60)
            subprocess.run(['java', '-cp', tmp, 'SharedWidgetHarness'], check=True, timeout=30)

if __name__ == '__main__':
    unittest.main(argv=[a for a in sys.argv if a != '--require-java'])
