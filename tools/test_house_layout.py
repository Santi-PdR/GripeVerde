#!/usr/bin/env python3
"""Compile the complete House screen; GUI/config/audio are doubles, not Minecraft."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_house_audio import CONFIG, FORGE
from test_public_candidate import STUBS as COMMON

ROOT = Path(__file__).resolve().parents[1]
P = 'com/eternalcraft/gripeverde/'
STUBS = {
 'net/minecraft/network/chat/Component.java': '''package net.minecraft.network.chat;public record Component(String text){public static Component literal(String s){return new Component(s);}public static Component translatable(String s){return literal(s);}public String getString(){return text;}}''',
 'net/minecraft/client/gui/Font.java': 'package net.minecraft.client.gui;public class Font{public int lineHeight=9;public int width(String s){return s.length()*6;}}',
 'net/minecraft/client/gui/GuiGraphics.java': '''package net.minecraft.client.gui;public class GuiGraphics{public record Text(String value,int x,int y,int w,int h){}public java.util.List<Text> texts=new java.util.ArrayList<>();public void drawString(Font f,String s,int x,int y,int c,boolean shadow){texts.add(new Text(s,x,y,f.width(s),f.lineHeight));}}''',
 'net/minecraft/client/gui/components/Tooltip.java': 'package net.minecraft.client.gui.components;public class Tooltip{public static Tooltip create(net.minecraft.network.chat.Component c){return new Tooltip();}}',
 'net/minecraft/client/gui/components/AbstractWidget.java': '''package net.minecraft.client.gui.components;public class AbstractWidget{public int x,y,width,height;public boolean visible=true,active=true;public net.minecraft.network.chat.Component message;public AbstractWidget(int x,int y,int w,int h,net.minecraft.network.chat.Component c){this.x=x;this.y=y;width=w;height=h;message=c;}public boolean isMouseOver(double mx,double my){return mx>=x&&mx<x+width&&my>=y&&my<y+height;}public boolean isFocused(){return false;}public void setTooltip(Tooltip t){}}''',
 'net/minecraft/client/gui/screens/Screen.java': '''package net.minecraft.client.gui.screens;
import net.minecraft.client.gui.*;import net.minecraft.client.gui.components.*;import net.minecraft.network.chat.Component;
public class Screen{public int width,height;public Font font=new Font();public net.minecraft.client.Minecraft minecraft=new net.minecraft.client.Minecraft();public java.util.List<AbstractWidget> widgets=new java.util.ArrayList<>();public Screen(Component c){}protected void init(){}public void rebuild(int w,int h){width=w;height=h;widgets.clear();init();}protected void rebuildWidgets(){rebuild(width,height);}protected <T extends AbstractWidget>T addRenderableWidget(T w){widgets.add(w);return w;}public void resize(net.minecraft.client.Minecraft mc,int w,int h){rebuild(w,h);}public void removed(){}public void onClose(){}public void tick(){}public void render(GuiGraphics g,int x,int y,float t){}public boolean mouseReleased(double x,double y,int b){return false;}}''',
 'net/minecraft/client/Minecraft.java': '''package net.minecraft.client;public class Minecraft{public net.minecraft.client.gui.screens.Screen screen;public void setScreen(net.minecraft.client.gui.screens.Screen s){screen=s;}}''',
 'net/minecraftforge/api/distmarker/Dist.java': 'package net.minecraftforge.api.distmarker;public enum Dist{CLIENT}',
 'net/minecraftforge/api/distmarker/OnlyIn.java': 'package net.minecraftforge.api.distmarker;public @interface OnlyIn{Dist value();}',
 'net/minecraftforge/common/ForgeConfigSpec.java': FORGE,
 P+'config/ClientConfig.java': CONFIG,
 P+'client/lore/Discoveries.java': 'package com.eternalcraft.gripeverde.client.lore;public class Discoveries{public static boolean english;public static boolean isEnglish(){return english;}}',
 P+'client/render/DiaryChrome.java': '''package com.eternalcraft.gripeverde.client.render;import net.minecraft.client.gui.*;public class DiaryChrome{public static int INK_TITLE=1,INK_SUBTITLE=2;public static String fitCached(Font f,String s,int w){return fitText(f,s,w);}public static String fitText(Font f,String s,int w){return s.substring(0,Math.min(s.length(),Math.max(0,w/6)));}public static int widthCached(Font f,String s){return f.width(s);}public static void drawPanelShadow(GuiGraphics g,int x,int y,int w,int h){}public static void drawInkDividerBetween(GuiGraphics g,int x,int r,int y){}}''',
 P+'client/render/PaperTexture.java': '''package com.eternalcraft.gripeverde.client.render;public class PaperTexture{public enum PaperKind{OFFICIAL}public static void drawTornSheet(net.minecraft.client.gui.GuiGraphics g,int x,int y,int w,int h,PaperKind k){}}''',
 P+'client/render/QuarantineSceneRenderer.java': '''package com.eternalcraft.gripeverde.client.render;public class QuarantineSceneRenderer{public static void tick(float dt){}public static void renderDiaryBackground(net.minecraft.client.gui.GuiGraphics g,int w,int h){}}''',
 P+'client/widgets/DiaryButton.java': '''package com.eternalcraft.gripeverde.client.widgets;import net.minecraft.client.gui.components.*;import net.minecraft.network.chat.Component;public class DiaryButton extends AbstractWidget{public enum Icon{NONE,SCROLL,DOOR}public enum Variant{SECONDARY,PRIMARY}public enum SoundProfile{OPTION_OPEN,BACK}public Runnable action;public DiaryButton(int x,int y,int w,int h,Component c,Icon i,Variant v,SoundProfile s,Runnable r){super(x,y,w,h,c);action=r;}}''',
 P+'client/widgets/DiarySlider.java': '''package com.eternalcraft.gripeverde.client.widgets;import java.util.function.*;import net.minecraft.client.gui.components.*;import net.minecraft.network.chat.Component;public class DiarySlider extends AbstractWidget{public DoubleConsumer change;public Runnable release;public DiarySlider(int x,int y,int w,int h,double v,DoubleFunction<String> label,DoubleConsumer change,boolean live,Runnable release){super(x,y,w,h,Component.literal(label.apply(v)));this.change=change;this.release=release;}}''',
 P+'client/widgets/DiaryToggle.java': '''package com.eternalcraft.gripeverde.client.widgets;import java.util.function.*;import net.minecraft.client.gui.components.*;import net.minecraft.network.chat.Component;public class DiaryToggle extends AbstractWidget{public Consumer<Boolean> setter;public DiaryToggle(int x,int y,int w,int h,Supplier<Boolean> get,Consumer<Boolean> set,Component c,Function<Boolean,Component> fmt,Runnable r){super(x,y,w,h,c);setter=set;}}''',
 P+'client/widgets/DiaryPointerSlider.java': '''package com.eternalcraft.gripeverde.client.widgets;public class DiaryPointerSlider{public static boolean releaseCaptured(net.minecraft.client.gui.screens.Screen s,double x,double y,int b){return false;}}''',
 P+'client/screens/DiaryMusicLibraryScreen.java': '''package com.eternalcraft.gripeverde.client.screens;public class DiaryMusicLibraryScreen extends net.minecraft.client.gui.screens.Screen{public DiaryMusicLibraryScreen(net.minecraft.client.gui.screens.Screen s){super(net.minecraft.network.chat.Component.literal("music"));}}''',
 P+'client/audio/UiSounds.java': 'package com.eternalcraft.gripeverde.client.audio;public class UiSounds{public static void back(){}}',
}
for screen in ('DiaryMusicToolsScreen', 'DiaryConfirmScreen'):
    key = P+'client/screens/'+screen+'.java'
    STUBS[key] = COMMON[key]
STUBS[P+'client/audio/UiSounds.java'] = COMMON[P+'client/audio/UiSounds.java']

for name, field in (('MenuMusic', 'MUSIC_VOLUME'), ('MenuAmbience', 'AMBIENCE_VOLUME')):
    STUBS[P+'client/audio/'+name+'.java'] = ('package com.eternalcraft.gripeverde.client.audio;import com.eternalcraft.gripeverde.config.ClientConfig;public class '+name+'{public static float volume=0.4f;public static int saves;public static float getUserVolume(){return volume;}public static void setUserVolumeLive(float f){volume=f;}public static void setUserVolume(float f){volume=f;saves++;ClientConfig.'+field+'.set((double)f);}public static void start(){}public static void stop(){}public static void setMuted(boolean m){ClientConfig.AMBIENCE_ENABLED.set(!m);}}')

STUBS[P+'client/audio/MenuAmbience.java'] = STUBS[P+'client/audio/MenuAmbience.java'].replace('volume=0.4f','volume=1.0f')

HARNESS = r'''import com.eternalcraft.gripeverde.client.screens.*;import com.eternalcraft.gripeverde.client.widgets.*;import com.eternalcraft.gripeverde.client.lore.Discoveries;import com.eternalcraft.gripeverde.client.audio.*;import com.eternalcraft.gripeverde.config.ClientConfig;import net.minecraft.client.gui.*;import net.minecraft.client.gui.screens.*;import net.minecraft.network.chat.Component;
public class HouseLayoutHarness{
 static void check(boolean b,String msg){if(!b)throw new AssertionError(msg);}
 static DiaryButton button(DiaryHouseScreen s,String label){return (DiaryButton)s.widgets.stream().filter(w->w instanceof DiaryButton&&w.message.getString().equals(label)).findFirst().orElseThrow();}
 static void bounds(DiaryHouseScreen s){for(var a:s.widgets){check(a.width>0&&a.height>=14&&a.x>=0&&a.y>=0&&a.x+a.width<=s.width&&a.y+a.height<=s.height,"widget outside "+s.width+"x"+s.height+" "+a.message);if(a instanceof DiarySlider)check(a.height>=16,"slider compressed below 16 px");for(var b:s.widgets)if(a!=b)check(!(a.x<b.x+b.width&&a.x+a.width>b.x&&a.y<b.y+b.height&&a.y+a.height>b.y),"overlap "+a.message+" / "+b.message);}
 GuiGraphics g=new GuiGraphics();s.render(g,-100,-100,0);for(var t:g.texts){check(t.x()>=0&&t.x()+t.w()<=s.width&&t.y()>=0&&t.y()+t.h()<=s.height,"text out of viewport");for(var a:s.widgets)check(!(t.x()<a.x+a.width&&t.x()+t.w()>a.x&&t.y()<a.y+a.height&&t.y()+t.h()>a.y),"header/footer text overlaps "+a.message);}}
 public static void main(String[] args){int cases=0;
 for(boolean en:new boolean[]{false,true})for(int w:new int[]{180,200,240,280,315,316,320,360,480,854})for(int h:new int[]{160,170,180,199,200,220,238,240,280,480}){
  Discoveries.english=en;var s=new DiaryHouseScreen(new Screen(Component.literal("parent")));s.rebuild(w,h);bounds(s);
  if(w<316){check(s.widgets.stream().filter(x->x instanceof DiarySlider).count()==3,"audio page missing volumes");button(s,en?"Display":"Pantalla").action.run();bounds(s);check(s.widgets.stream().filter(x->x instanceof DiaryToggle).count()==4,"display page missing switches");check(s.widgets.stream().noneMatch(x->x instanceof DiarySlider),"display page retained audio sliders");button(s,"Audio").action.run();bounds(s);}
  else check(s.widgets.stream().filter(x->x instanceof DiaryToggle).count()==6,"wide view missing switches");cases++;
 }
 Discoveries.english=false;var s=new DiaryHouseScreen(null);s.rebuild(240,160);
 var sliders=s.widgets.stream().filter(w->w instanceof DiarySlider).map(w->(DiarySlider)w).toList();
 sliders.get(0).change.accept(0.22);sliders.get(1).change.accept(0.33);sliders.get(2).change.accept(0.44);
 button(s,"Pantalla").action.run();check(MenuMusic.saves==1&&MenuAmbience.saves==1&&ClientConfig.UI_VOLUME.saves==1,"tab switch lost pending gains or failed persistence");
 s.resize(s.minecraft,854,480);bounds(s);s.resize(s.minecraft,240,160);bounds(s);
 check(!button(s,"Pantalla").active,"selected page lost on resize");
 check(MenuMusic.saves==1&&MenuAmbience.saves==1&&ClientConfig.UI_VOLUME.saves==1,"resize saved unchanged values again");
 button(s,"Audio").action.run();button(s,"Musica").action.run();check(s.minecraft.screen instanceof DiaryMusicLibraryScreen,"library not reachable");
 System.out.println("House: "+cases+" bilingual viewports, both narrow pages, slider heights, overlap checks, gain persistence and resize passed");
 }
}'''


class HouseLayout(unittest.TestCase):
    @unittest.skipUnless(shutil.which('java') and shutil.which('javac'), 'Java 17 required')
    def test_complete_house(self):
        sources = dict(STUBS)
        sources[P+'client/screens/DiaryHouseScreen.java'] = (ROOT / 'src/main/java' / P / 'client/screens/DiaryHouseScreen.java').read_text()
        sources['HouseLayoutHarness.java'] = HARNESS
        with tempfile.TemporaryDirectory() as temp:
            paths = []
            for name, text in sources.items():
                file = Path(temp) / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(text)
                paths.append(str(file))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', temp, *paths], check=True, timeout=60)
            subprocess.run(['java', '-cp', temp, 'HouseLayoutHarness'], check=True, timeout=30)


if __name__ == '__main__':
    if '--require-java' in sys.argv:
        sys.argv.remove('--require-java')
        if not (shutil.which('java') and shutil.which('javac')):
            raise SystemExit('Java 17 required')
    unittest.main()
