#!/usr/bin/env python3
"""Compile all three real sliders and their shared painter with GUI doubles.

Checks emitted primitives/text, not screenshots, glyph rasters or a native client.
The input/vanilla geometry regression remains in test_slider_input and Gradle.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_slider_input import PARENT, LISTENER, CONTAINER
from test_language_screen import method
from test_shared_widgets import STUBS as SHARED, P, ROOT

WIDGETS = ROOT / 'src/main/java' / P / 'client/widgets'
NAMES = ('DiaryPointerSlider', 'DiarySlider', 'DiaryMusicSlider', 'DiaryAmbienceSlider', 'DiarySliderRenderer')
SOURCES = {P + 'client/widgets/' + name + '.java': (WIDGETS / (name + '.java')).read_text() for name in NAMES}
STUBS = {key: SHARED[key] for key in (
    'net/minecraft/client/Minecraft.java', 'net/minecraft/client/gui/GuiGraphics.java',
    'net/minecraft/network/chat/Component.java', P+'client/render/DiaryTheme.java',
    P+'client/render/DiaryTypography.java', P+'client/render/PaperTexture.java')}
STUBS.update({
    'net/minecraft/client/gui/components/events/GuiEventListener.java': LISTENER,
    'net/minecraft/client/gui/components/events/ContainerEventHandler.java': CONTAINER,
    'net/minecraft/client/gui/components/AbstractSliderButton.java': PARENT.replace(
        'public void setMessage(Component c) {}', '''private Component message;
        public void setMessage(Component c) {message=c;}
        public Component getMessage(){return message;}
        protected Component createNarrationMessage(){return message;}
        public boolean hovered;
        public boolean isHoveredOrFocused(){return hovered||isFocused();}
        public int getY(){return y;}
        public void renderWidget(net.minecraft.client.gui.GuiGraphics g,int x,int y,float t){}
        public void updateWidgetNarration(net.minecraft.client.gui.narration.NarrationElementOutput out){}''').replace(
        'this.value=value;', 'this.value=value;message=label;'),
    'net/minecraft/client/gui/Font.java': '''package net.minecraft.client.gui;
public class Font{public int lineHeight=9;public int width(String s){return s.length()*6;}
public String plainSubstrByWidth(String s,int w){return s.substring(0,Math.min(s.length(),Math.max(0,w/6)));}}''',
    'net/minecraft/client/gui/narration/NarrationElementOutput.java': '''package net.minecraft.client.gui.narration;
public interface NarrationElementOutput{void add(NarratedElementType t,net.minecraft.network.chat.Component c);}''',
    'net/minecraft/client/gui/narration/NarratedElementType.java': 'package net.minecraft.client.gui.narration;public enum NarratedElementType{TITLE}',
    'net/minecraft/util/Mth.java': 'package net.minecraft.util;public class Mth{public static double clamp(double v,double a,double b){return Math.max(a,Math.min(b,v));}}',
    'org/lwjgl/glfw/GLFW.java': '''package org.lwjgl.glfw;public class GLFW{public static final int
GLFW_KEY_LEFT=263,GLFW_KEY_RIGHT=262,GLFW_KEY_PAGE_DOWN=267,GLFW_KEY_PAGE_UP=266,GLFW_KEY_HOME=268,GLFW_KEY_END=269;}''',
    P+'client/render/DiaryChrome.java': SHARED[P+'client/render/DiaryChrome.java'].replace(
        'public static int marker=-1;', '''public static int marker=-1;
public static String tr(String s){return s;}
public static String fitCached(Font f,String s,int w){return fitText(f,s,w);}'''),
    P+'client/lore/Discoveries.java': 'package com.eternalcraft.gripeverde.client.lore;public class Discoveries{public static boolean isEnglish(){return true;}}',
    P+'client/audio/UiSounds.java': '''package com.eternalcraft.gripeverde.client.audio;
public class UiSounds{public static int hovers;public static void playHover(){hovers++;}public static void playClick(){}}''',
})
# Exercise the actual procedural worn border as well as the complete widgets.
PAPER = (ROOT / 'src/main/java' / P / 'client/render/PaperTexture.java').read_text()
STUBS[P+'client/render/PaperTexture.java'] = (
    'package com.eternalcraft.gripeverde.client.render;import net.minecraft.client.gui.GuiGraphics;'
    'public class PaperTexture{' + method(PAPER, 'public static void drawWornBorder(')
    + method(PAPER, 'private static int mix(') + '}')

for name in ('MenuMusic', 'MenuAmbience'):
    STUBS[P+'client/audio/'+name+'.java'] = ('package com.eternalcraft.gripeverde.client.audio;public class '+name+
        '{public static float getUserVolume(){return 0.5f;}public static void setUserVolumeLive(float v){}public static void setUserVolume(float v){}}')

HARNESS = '''import com.eternalcraft.gripeverde.client.widgets.*;
import com.eternalcraft.gripeverde.client.audio.UiSounds;
import net.minecraft.client.*;import net.minecraft.client.gui.*;import net.minecraft.network.chat.Component;
public class SliderRenderHarness{
static int checks;
static void check(boolean b,String message){checks++;if(!b)throw new AssertionError(message);}
static DiaryPointerSlider slider(int kind,int w,int h,double value)throws Exception{
 DiaryPointerSlider s=switch(kind){case 0->new DiarySlider(10,20,w,h,value,v->"Volume: 50%",null);
 case 1->new DiaryMusicSlider(10,20,w,h);default->new DiaryAmbienceSlider(10,20,w,h);};
 var field=net.minecraft.client.gui.components.AbstractSliderButton.class.getDeclaredField("value");
 field.setAccessible(true);field.setDouble(s,value);return s;
}
static void bounds(GuiGraphics g,int w,int h,Font font){
 for(var f:g.fills)check(f.x()>=10&&f.r()<=10+w&&f.y()>=20&&f.b()<=20+h,"slider primitive escaped bounds: "+f+" size "+w+"x"+h);
 for(var t:g.texts){
  check(t.x()>=10&&t.x()+font.width(t.value())<=10+w,"label overflow horizontally");
  check(t.y()>=20&&t.y()+font.lineHeight<=20+h,"label overflow vertically");
  for(int i=1;i<g.fills.size();i++){ // base paper can be behind the label, moving ink cannot
   var f=g.fills.get(i);
   if(f.color()==0x60422810)continue; // worn paper border, not a moving part
   check(f.r()<=t.x()||f.x()>=t.x()+font.width(t.value())||f.b()<=t.y()||f.y()>=t.y()+font.lineHeight,"moving part intersects label");
  }
 }
}
public static void main(String[] args)throws Exception{
 int first=args.length>1?Integer.parseInt(args[1]):0,last=args.length>1?first+1:3;
 switch(args[0]){
 case "geometry":
  int layouts=0;
  for(int kind=first;kind<last;kind++)for(int w:new int[]{-1,0,1,4,8,11,12,20,48,100,220,400})
   for(int h:new int[]{-1,0,1,4,5,9,10,11,12,14,18,20,24,36})for(int line:new int[]{9,12,18})
    for(double value:new double[]{Double.NaN,Double.POSITIVE_INFINITY,-1,0,0.5,1,2}){
     var s=slider(kind,w,h,value);var font=Minecraft.instance.font;font.lineHeight=line;
     s.setMessage(Component.literal("Long localized volume label: 50%"));var g=new GuiGraphics();s.renderWidget(g,0,0,0);
     if(w<=0||h<=0)check(g.fills.isEmpty()&&g.texts.isEmpty(),"zero/negative widget painted");else bounds(g,w,h,font);
     layouts++;
    }
  System.out.println("Slider render: "+layouts+" layouts checked (three real classes, GUI doubles)");break;
 case "labels":
  Minecraft.instance.font.lineHeight=9;
  for(int kind=first;kind<last;kind++)for(double value:new double[]{0,0.1,0.25,0.5,0.75,0.9,1}){
   var s=slider(kind,220,24,value);String full="Volume: 50%";s.setMessage(Component.literal(full));
   var g=new GuiGraphics();s.renderWidget(g,0,0,0);
   check(g.texts.size()==1&&g.texts.get(0).value().equals(full),"label split or lost around needle at "+value+" kind "+kind);
   check(s.getMessage().getString().equals(full),"render changed narration");
  }break;
 case "percentages":
  Minecraft.instance.font.lineHeight=9;
  for(int kind=first;kind<last;kind++)for(int w:new int[]{12,20,26,32,44,64,100,220})
   for(String pct:new String[]{"0%","9%","50%","100%","125%"}){
    String full="Nombre de volumen muy largo: "+pct;
    var s=slider(kind,w,24,0.5);s.setMessage(Component.literal(full));var g=new GuiGraphics();s.renderWidget(g,0,0,0);
    bounds(g,w,24,Minecraft.instance.font);
    if(Minecraft.instance.font.width(pct)<=w-8){
     check(g.texts.size()==1&&g.texts.get(0).value().endsWith(pct),"numeric percentage lost in narrow slider");
    }else check(g.texts.isEmpty(),"partial percentage drawn as a different setting");
    check(s.getMessage().getString().equals(full),"fitting replaced narration with shortened label");
   }
  break;
 case "guards":
  for(int kind=first;kind<last;kind++){
   var s=slider(kind,220,24,0.5);s.hovered=true;int before=UiSounds.hovers;
   s.renderWidget(null,0,0,0);check(UiSounds.hovers==before,"null graphics emitted hover");
   s.visible=false;var hidden=new GuiGraphics();s.renderWidget(hidden,0,0,0);
   check(hidden.fills.isEmpty()&&hidden.texts.isEmpty()&&UiSounds.hovers==before,"hidden direct render emitted output");
   s.visible=true;s.active=false;s.renderWidget(new GuiGraphics(),0,0,0);check(UiSounds.hovers==before,"disabled render emitted hover");
   s.active=true;s.renderWidget(new GuiGraphics(),0,0,0);s.renderWidget(new GuiGraphics(),0,0,0);
   check(UiSounds.hovers==before+1,"hover not deduplicated");
   Minecraft.instance.font=null;s.renderWidget(new GuiGraphics(),0,0,0);
   Minecraft.instance=null;s.renderWidget(new GuiGraphics(),0,0,0);Minecraft.instance=new Minecraft();
   s.setMessage(null);var noLabel=new GuiGraphics();s.renderWidget(noLabel,0,0,0);check(noLabel.texts.isEmpty(),"null message drew text");
  }break;
 default:throw new AssertionError(args[0]);
 }
 System.out.println("Slider render "+args[0]+": "+checks+" assertions passed");
}}
'''


class SliderRender(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('javac') or not shutil.which('java'):
            if '--require-java' in sys.argv:
                raise AssertionError('JDK 17 required')
            raise unittest.SkipTest('JDK unavailable; CI requires executable slider render checks')
        cls.temp = tempfile.TemporaryDirectory(prefix='gripeverde-slider-render-')
        cls.addClassCleanup(cls.temp.cleanup)
        cls.work = Path(cls.temp.name)
        paths = []
        for name, text in {**STUBS, **SOURCES, 'SliderRenderHarness.java': HARNESS}.items():
            p = cls.work / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text)
            paths.append(str(p))
        subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', str(cls.work), *paths], check=True, timeout=60)

    def run_case(self, case):
        for kind in range(3):
            with self.subTest(kind=kind):
                subprocess.run(['java', '-cp', str(self.work), 'SliderRenderHarness', case, str(kind)], check=True, timeout=45)

    def test_all_geometry(self):
        self.run_case('geometry')

    def test_labels_survive_every_thumb_position(self):
        self.run_case('labels')

    def test_percentages_survive_narrow_controls(self):
        self.run_case('percentages')

    def test_render_guards(self):
        self.run_case('guards')


class Wiring(unittest.TestCase):
    def test_ci_requires_execution(self):
        for path in ('.github/workflows/build.yml', 'tools/ci/build.yml'):
            self.assertIn('python3 tools/test_slider_render.py --require-java', (ROOT / path).read_text())


if __name__ == '__main__':
    unittest.main(argv=[arg for arg in sys.argv if arg != '--require-java'])
