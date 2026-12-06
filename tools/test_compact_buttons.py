#!/usr/bin/env python3
"""Full compact button/typography classes with instrumented GUI and pose doubles.

No native Minecraft, real glyph rasterization, OpenGL or screenshots.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_shared_widgets import STUBS as SHARED, P, ROOT
from test_slider_render import STUBS as SLIDER
from test_language_screen import method

S = ROOT / 'src/main/java' / P / 'client'
SOURCES = {P+'client/'+name+'.java': (S/(name+'.java')).read_text() for name in (
    'widgets/SlimButton', 'widgets/GreenFluButton', 'widgets/DiaryButton', 'render/DiaryTypography', 'util/EasedValue', 'util/ButtonPressFeedback')}
STUBS = {key: SHARED[key] for key in (
    'net/minecraft/client/Minecraft.java', 'net/minecraft/client/sounds/SoundManager.java',
    'net/minecraft/network/chat/Component.java', 'net/minecraft/client/gui/narration/NarrationElementOutput.java',
    P+'client/render/DiaryTheme.java')}
STUBS.update({
    'net/minecraftforge/api/distmarker/Dist.java': 'package net.minecraftforge.api.distmarker;public enum Dist{CLIENT}',
    'net/minecraftforge/api/distmarker/OnlyIn.java': 'package net.minecraftforge.api.distmarker;public @interface OnlyIn{Dist value();}',
    'net/minecraft/util/FormattedCharSequence.java': 'package net.minecraft.util;public interface FormattedCharSequence{}',
    'net/minecraft/resources/ResourceLocation.java': 'package net.minecraft.resources;public record ResourceLocation(String namespace,String path){public String getPath(){return path;}}',
    'net/minecraft/client/gui/components/AbstractButton.java': SHARED['net/minecraft/client/gui/components/AbstractButton.java'].replace(
        'public boolean isHoveredOrFocused(){return focused||hovered;}', '''public boolean isHoveredOrFocused(){return focused||hovered;}
public void setFocused(boolean f){focused=f;}
protected boolean clicked(double mx,double my){return mx>=x&&mx<x+width&&my>=y&&my<y+height;}
protected boolean isValidClickButton(int b){return b==0;}
public boolean mouseClicked(double mx,double my,int b){if(!active||!visible||!isValidClickButton(b)||!clicked(mx,my))return false;onPress();return true;}'''),
    'net/minecraft/client/gui/Font.java': '''package net.minecraft.client.gui;
public class Font{public int lineHeight=9;public int width(String s){return s.length()*6;}
public int width(net.minecraft.util.FormattedCharSequence s){return 12;}
public java.util.List<net.minecraft.util.FormattedCharSequence> split(net.minecraft.network.chat.Component s,int w){return java.util.List.of();}}''',
    'net/minecraft/client/gui/GuiGraphics.java': '''package net.minecraft.client.gui;
public class GuiGraphics{
 public record Text(String value,double x,double y,double w,double h){}public record Fill(int x,int y,int r,int b,int color){}
 public java.util.List<Text> texts=new java.util.ArrayList<>();public java.util.List<Fill> fills=new java.util.ArrayList<>();
 public boolean failDraw,failTranslate,failScale;private Pose pose=new Pose();public Pose pose(){return pose;}
 public void fill(int x,int y,int r,int b,int c){if(r<x||b<y)throw new AssertionError("inverted rectangle");fills.add(new Fill(x,y,r,b,c));}
 public void drawString(Font f,String s,int x,int y,int c,boolean shadow){if(failDraw)throw new IllegalStateException("draw failure");
 texts.add(new Text(s,pose.tx+x*pose.sx,pose.ty+y*pose.sy,f.width(s)*pose.sx,f.lineHeight*pose.sy));}
 public void drawString(Font f,net.minecraft.util.FormattedCharSequence s,int x,int y,int c,boolean shadow){}
 public class Pose{
  public double tx,ty,sx=1,sy=1;public java.util.Deque<double[]> stack=new java.util.ArrayDeque<>();
  public void pushPose(){stack.push(new double[]{tx,ty,sx,sy});}
  public void popPose(){var a=stack.pop();tx=a[0];ty=a[1];sx=a[2];sy=a[3];}
  public void translate(double x,double y,double z){if(failTranslate)throw new IllegalStateException("translate failure");tx+=x*sx;ty+=y*sy;}
  public void scale(float x,float y,float z){if(failScale)throw new IllegalStateException("scale failure");sx*=x;sy*=y;}
 }
}''',
    P+'client/render/PaperTexture.java': SLIDER[P+'client/render/PaperTexture.java'].replace(
        'public class PaperTexture{', 'public class PaperTexture{public static int seals;public static void drawSealRing(GuiGraphics g,int x,int y,int w,int h,float t){seals++;}'),
    P+'client/render/DiaryChrome.java': '''package com.eternalcraft.gripeverde.client.render;import net.minecraft.client.gui.Font;
public class DiaryChrome{public static int widthCached(Font f,String s){return f.width(s);}'''+method(
        (S/'render/DiaryChrome.java').read_text(), 'public static String shorten(')+'}',
    P+'client/audio/UiSounds.java': '''package com.eternalcraft.gripeverde.client.audio;public class UiSounds{
public static int hovers,clicks;public static void playHover(){hovers++;if(fail)throw new IllegalStateException("audio");}public static boolean fail;public static void playClick(){clicks++;if(fail)throw new IllegalStateException("audio");}public static void cleanClick(){playClick();}public static void optionOpen(){playClick();}public static void back(){playClick();}public static void clickDestroy(){playClick();}public static void buttonSection(){playClick();}}''',
    P+'client/util/MotionPolicy.java': '''package com.eternalcraft.gripeverde.client.util;public class MotionPolicy{
public static boolean reduced=true;public static boolean isReduced(){return reduced;}}''',
})

HARNESS = '''import com.eternalcraft.gripeverde.client.widgets.*;import com.eternalcraft.gripeverde.client.render.*;
import com.eternalcraft.gripeverde.client.audio.UiSounds;import com.eternalcraft.gripeverde.client.util.MotionPolicy;
import net.minecraft.client.*;import net.minecraft.client.gui.*;import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.network.chat.Component;
public class CompactHarness{
static int checks;
static void check(boolean b,String s){checks++;if(!b)throw new AssertionError(s);}
static final String LONG="A very long localized label that cannot possibly fit into a tiny button";
static AbstractButton make(int kind,int w,int h){
 if(kind>=6)return new DiaryButton(10,20,w,h,Component.literal(LONG),
 DiaryButton.Icon.values()[(kind-6)%DiaryButton.Icon.values().length],DiaryButton.Variant.values()[(kind-6)%3],null);
 return kind<4?new SlimButton(10,20,w,h,Component.literal(LONG),null).withIcon(SlimButton.Icon.values()[kind]):
 new GreenFluButton(10,20,w,h,Component.literal(LONG),Component.literal("A long subtitle"),kind==5?new net.minecraft.resources.ResourceLocation("gripeverde","textures/gui/mods.png"):null,null);
}
static void bounds(GuiGraphics g,int w,int h,int pad){
 for(var f:g.fills)check(f.x()>=10-pad&&f.y()>=20-pad&&f.r()<=10+w+pad&&f.b()<=20+h+pad,"button primitive outside bounds: "+f+" at "+w+"x"+h);
 for(var t:g.texts){check(t.x()>=9.999&&t.x()+t.w()<=10+w+0.001,"text horizontal overflow: "+t+" width "+w);
 check(t.y()>=19.999&&t.y()+t.h()<=20+h+0.001,"text vertical overflow");}
 if(g.texts.size()==2)check(g.texts.get(0).y()+g.texts.get(0).h()<=g.texts.get(1).y(),"title/subtitle overlap");
 check(g.pose().stack.isEmpty()&&g.pose().sx==1&&g.pose().sy==1,"render leaked pose");
}
public static void main(String[] args){switch(args[0]){
 case "geometry":
 int cases=0;
 for(int kind=0;kind<15;kind++)for(int w:new int[]{-1,0,1,4,8,11,12,14,20,40,119,120,220})
 for(int h:new int[]{-1,0,1,4,8,9,10,11,12,14,20,24,38,48})for(int line:new int[]{9,12,18})for(boolean enabled:new boolean[]{false,true}){
 var font=Minecraft.instance.font;font.lineHeight=line;var b=make(kind,w,h);b.active=enabled;b.setFocused(true);var g=new GuiGraphics();b.render(g,-100,-100,0);
 if(w<=0||h<=0)check(g.fills.isEmpty()&&g.texts.isEmpty(),"nonpositive button painted");
 else{boolean full=kind>=6?w>=64&&h>=Math.max(18,line+6):kind>=4&&w>=120&&h>=Math.max(38,2*line+16);bounds(g,w,h,full?3:0);}
 cases++;
 }System.out.println("Compact buttons: "+cases+" geometry/state combinations");break;
 case "guards":
 for(int kind=0;kind<15;kind++){
 var b=make(kind,220,48);b.hovered=true;int hover=UiSounds.hovers;
 b.render(null,0,0,0);check(UiSounds.hovers==hover,"null context emitted hover");
 b.visible=false;var hidden=new GuiGraphics();b.render(hidden,0,0,0);check(hidden.fills.isEmpty()&&UiSounds.hovers==hover,"hidden widget emitted output");
 b.visible=true;b.active=false;b.render(new GuiGraphics(),0,0,0);check(UiSounds.hovers==hover,"disabled widget hovered");
 b.active=true;b.render(new GuiGraphics(),0,0,0);b.render(new GuiGraphics(),0,0,0);check(UiSounds.hovers==hover+1,"hover not deduplicated");
 Minecraft.instance.font=null;b.render(new GuiGraphics(),0,0,0);Minecraft.instance=null;b.render(new GuiGraphics(),0,0,0);Minecraft.instance=new Minecraft();
 }
 new DiaryButton(10,20,100,24,null,DiaryButton.Icon.NONE,DiaryButton.Variant.PRIMARY,null).render(new GuiGraphics(),0,0,0);
 UiSounds.fail=true;for(var profile:DiaryButton.SoundProfile.values())new DiaryButton(10,20,100,24,Component.literal("x"),null,null,profile,null).playDownSound(null);UiSounds.fail=false;
 new GreenFluButton(10,20,100,24,null,null,null,null).render(new GuiGraphics(),0,0,0);
 var nullSlim=new SlimButton(10,20,100,24,null,null);check(nullSlim.getMessage()!=null,"null Slim label not normalized");nullSlim.render(new GuiGraphics(),0,0,0);break;
 case "focus":
 for(var icon:SlimButton.Icon.values()){
 var b=new SlimButton(10,20,20,20,Component.literal("x"),null).withIcon(icon);b.setFocused(true);var g=new GuiGraphics();b.render(g,-100,-100,0);bounds(g,20,20,0);
 check(g.fills.stream().anyMatch(f->f.color()==0xFFD0A04A),"keyboard focus invisible");
 }
 MotionPolicy.reduced=false;var b=new SlimButton(10,20,20,20,Component.literal("x"),null);b.mouseClicked(15,25,0);b.active=false;int seals=PaperTexture.seals;b.render(new GuiGraphics(),0,0,0);check(PaperTexture.seals==seals,"disabled button retained seal animation");
 for(int kind:new int[]{4,5}){
 var card=make(kind,220,48);card.mouseClicked(15,25,0);card.active=false;seals=PaperTexture.seals;
 card.render(new GuiGraphics(),-100,-100,1);check(PaperTexture.seals==seals,"disabled card retained seal");
 }break;
 case "all_primary_buttons":
 int combinations=0;
 for(var icon:DiaryButton.Icon.values())for(var variant:DiaryButton.Variant.values())
 for(int w:new int[]{1,20,63,64,100,220})for(int h:new int[]{9,18,24})for(int line:new int[]{9,12}){
  Minecraft.instance.font.lineHeight=line;
  var button=new DiaryButton(10,20,w,h,Component.literal(LONG),icon,variant,null);button.setFocused(true);
  var g=new GuiGraphics();button.render(g,-100,-100,0);bounds(g,w,h,w>=64&&h>=Math.max(18,line+6)?3:0);
  check(g.fills.stream().anyMatch(rect->rect.color()==0xFFD0A04A),"primary keyboard focus missing");
  for(var rect:g.fills)if(rect.color()==0xFFD0A04A)check(rect.x()>=10&&rect.y()>=20&&rect.r()<=10+w&&rect.b()<=20+h,"primary focus escapes hitbox");
  combinations++;
 }
 Minecraft.instance.font.lineHeight=9;var resized=new DiaryButton(10,20,300,80,Component.literal(LONG),null,null,null);
 resized.width=100;resized.height=18;var resizeFrame=new GuiGraphics();resized.render(resizeFrame,0,0,0);bounds(resizeFrame,100,18,3);
 UiSounds.fail=true;var hoverSafe=new DiaryButton(10,20,100,24,Component.literal("safe"),null,null,null);hoverSafe.hovered=true;hoverSafe.render(new GuiGraphics(),0,0,0);UiSounds.fail=false;
 System.out.println("Primary buttons: "+combinations+" icon/variant/font/size combinations");break;
 case "press_clock":
 for(int fps:new int[]{30,60,144,240}){
  var effect=new com.eternalcraft.gripeverde.client.util.ButtonPressFeedback();effect.start(0);
  float previous=-1;
  for(long time=0;time<180_000_000L;time+=1_000_000_000L/fps){
   var frame=effect.sample(time);check(frame.pressed()==(time<110_000_000L),"press duration depends on sample count");
   check(frame.sealProgress()>=previous&&frame.sealProgress()<1,"seal time is nonmonotonic or out of bounds");previous=frame.sealProgress();
  }
  var frame=effect.sample(180_000_000L);check(!frame.pressed()&&frame.sealProgress()<0,"expired seal remains active");
  check(effect.sample(50_000_000L).sealProgress()<0,"expired seal reappears after clock reversal");
  effect.start(200);check(effect.sample(199).sealProgress()<0,"clock reversal poisons seal");
  effect.start(300);effect.reset();check(!effect.sample(300).pressed(),"reset retains pressed state");
  effect.start(400);effect.start(500);check(effect.sample(500).pressed()&&effect.sample(500).sealProgress()==0,"repeated press not restarted");
 }
 for(int kind:new int[]{0,4,6}){
  var button=make(kind,220,48);MotionPolicy.reduced=false;button.mouseClicked(15,25,0);
  button.active=false;int clockSeals=PaperTexture.seals;button.render(new GuiGraphics(),0,0,0);check(PaperTexture.seals==clockSeals,"disabled button emits seal");
  button.active=true;MotionPolicy.reduced=true;button.render(new GuiGraphics(),0,0,0);check(PaperTexture.seals==clockSeals,"reduced mode emits seal");
 }
 break;
 case "fitted_bounds":
 Font font=new Font();int count=0;
 for(boolean left:new boolean[]{false,true})for(int width:new int[]{1,3,6,12,25,80,400})
 for(float minimum:new float[]{Float.NaN,Float.POSITIVE_INFINITY,-1,0,0.1f,0.62f,1,2}){
 var g=new GuiGraphics();int actual=left?DiaryTypography.drawFittedLeft(g,font,LONG,100,20,width,1,minimum):DiaryTypography.drawFitted(g,font,LONG,100,20,width,1,minimum);
 check(actual>=0&&actual<=width,"return width exceeds room");
 for(var t:g.texts){check(t.w()<=width+0.001,"minimum scale allowed overflow");
 check(left?t.x()>=99.999:Math.abs(t.x()+t.w()/2-100)<0.51,"anchor moved");}
 check(g.pose().stack.isEmpty(),"pose leaked");count++;
 }System.out.println("Typography: "+count+" fitted width/scale/anchor combinations");break;
 case "fitted_guards":
 Font f=new Font();
 for(boolean left:new boolean[]{false,true})for(int width:new int[]{-1,0,10}){
 var g=new GuiGraphics();
 check((left?DiaryTypography.drawFittedLeft(g,null,LONG,0,0,width,1,1):DiaryTypography.drawFitted(g,null,LONG,0,0,width,1,1))==0,"null font drew");
 check((left?DiaryTypography.drawFittedLeft(null,f,LONG,0,0,width,1,1):DiaryTypography.drawFitted(null,f,LONG,0,0,width,1,1))==0,"null graphics drew");
 if(width<=0)check((left?DiaryTypography.drawFittedLeft(g,f,LONG,0,0,width,1,1):DiaryTypography.drawFitted(g,f,LONG,0,0,width,1,1))==0&&g.texts.isEmpty(),"nonpositive width drew");
 }break;
 case "pose_failure":
 for(boolean left:new boolean[]{false,true})for(int failure=0;failure<3;failure++){
 var g=new GuiGraphics();g.failDraw=failure==0;g.failTranslate=failure==1;g.failScale=failure==2;
 try{if(left)DiaryTypography.drawFittedLeft(g,new Font(),"Sample",100,20,30,1,0.5f);else DiaryTypography.drawFitted(g,new Font(),"Sample",100,20,30,1,0.5f);throw new AssertionError("injected failure not reached");}
 catch(IllegalStateException expected){}
 check(g.pose().stack.isEmpty()&&g.pose().sx==1&&g.pose().tx==0,"failure leaked pose transform");
 }break;
 default:throw new AssertionError(args[0]);
 }System.out.println(args[0]+": "+checks+" assertions passed");}
}
'''


class CompactButtons(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('javac') or not shutil.which('java'):
            if '--require-java' in sys.argv:
                raise AssertionError('JDK 17 required')
            raise unittest.SkipTest('JDK unavailable; CI must execute real button/typography classes')
        cls.temp = tempfile.TemporaryDirectory(prefix='gripeverde-compact-')
        cls.addClassCleanup(cls.temp.cleanup)
        cls.work = Path(cls.temp.name)
        paths = []
        for name, content in {**STUBS, **SOURCES, 'CompactHarness.java': HARNESS}.items():
            p = cls.work/name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content)
            paths.append(str(p))
        subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', str(cls.work), *paths], check=True, timeout=60)

    def run_case(self, case):
        subprocess.run(['java', '-cp', str(self.work), 'CompactHarness', case], check=True, timeout=45)


for case in ('geometry', 'guards', 'focus', 'fitted_bounds', 'fitted_guards', 'pose_failure', 'all_primary_buttons', 'press_clock'):
    def test(self, name=case):
        self.run_case(name)
    setattr(CompactButtons, 'test_'+case, test)


class Wiring(unittest.TestCase):
    def test_ci_requires_execution(self):
        for path in ('.github/workflows/build.yml', 'tools/ci/build.yml'):
            self.assertIn('python3 tools/test_compact_buttons.py --require-java', (ROOT/path).read_text())


if __name__ == '__main__':
    unittest.main(argv=[arg for arg in sys.argv if arg != '--require-java'])
