#!/usr/bin/env python3
"""Compile actual House/Credits classes; exercise new actions with GUI/audio doubles.
No Minecraft launch, real sound playback, clipboard access or config disk writes.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_public_candidate import STUBS as PUBLIC, P, HOUSE, CREDITS

ROOT = Path(__file__).resolve().parents[1]
HARNESS = r'''import java.util.*;
import net.minecraft.client.*;import net.minecraft.client.gui.*;import net.minecraft.client.gui.screens.*;
import net.minecraft.client.gui.components.*;
import com.eternalcraft.gripeverde.client.screens.*;
import com.eternalcraft.gripeverde.client.audio.*;
import com.eternalcraft.gripeverde.client.lore.Discoveries;
import com.eternalcraft.gripeverde.config.ClientConfig;
public class HouseCreditsToolsHarness {
 static int checks,layouts;
 static void check(boolean b,String why){checks++;if(!b)throw new AssertionError(why);}
 static void near(double a,double b){check(Math.abs(a-b)<0.00001,a+" != "+b);}
 static Object field(Object s,String name)throws Exception{var f=s.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(s);}
 static void set(Object s,String name,Object value)throws Exception{var f=s.getClass().getDeclaredField(name);f.setAccessible(true);f.set(s,value);}
 static Object call(Object s,String name,Object...args)throws Exception{var m=Arrays.stream(s.getClass().getDeclaredMethods()).filter(v->v.getName().equals(name)).findFirst().orElseThrow();m.setAccessible(true);return m.invoke(s,args);}
 static double position(DiaryCreditsScreen s)throws Exception{return (double)field(s,"registryScroll");}
 static void baseline(){
  MenuMusic.volume=.63f;MenuAmbience.volume=.72f;MenuMusic.starts=MenuMusic.stops=MenuAmbience.starts=0;
  ClientConfig.MUSIC_VOLUME.set(.63);ClientConfig.AMBIENCE_VOLUME.set(.72);ClientConfig.UI_VOLUME.set(.81);
  ClientConfig.MENU_MUSIC_ENABLED.set(true);ClientConfig.AMBIENCE_ENABLED.set(true);
  ClientConfig.REDUCED_MOTION.set(false);ClientConfig.REDUCE_FLASHES.set(false);
  ClientConfig.REPLACE_TITLE.set(false);ClientConfig.REPLACE_PAUSE.set(false);
 }
 static void unchangedOther(){check(!ClientConfig.REPLACE_TITLE.get()&&!ClientConfig.REPLACE_PAUSE.get(),"profile changes screen replacements");}
 static void initialValues(){near(MenuMusic.volume,.63);near(MenuAmbience.volume,.72);near(ClientConfig.UI_VOLUME.get(),.81);
  check(ClientConfig.MENU_MUSIC_ENABLED.get()&&ClientConfig.AMBIENCE_ENABLED.get(),"undo lost switches");
  check(!ClientConfig.REDUCED_MOTION.get()&&!ClientConfig.REDUCE_FLASHES.get(),"undo lost visual preferences");unchangedOther();}
 static void geometry(Screen s)throws Exception{
  GuiGraphics g=new GuiGraphics();s.render(g,-100,-100,0);g.flush();
  for(var r:s.renderables){var a=(AbstractWidget)r;
   check(a.x>=0&&a.y>=0&&a.width>0&&a.height>0&&a.x+a.width<=s.width&&a.y+a.height<=s.height,"widget outside viewport");
   for(var other:s.renderables)if(other!=r){var b=(AbstractWidget)other;
    check(!(a.x<b.x+b.width&&a.x+a.width>b.x&&a.y<b.y+b.height&&a.y+a.height>b.y),"overlapping controls");}
   for(var t:g.texts)check(!(t.x()<a.x+a.width&&t.x()+t.width()>a.x&&t.y()<a.y+a.height&&t.y()+t.height()>a.y),"header/status under widget");
  }
  for(var t:g.texts)check(t.x()>=0&&t.y()>=0&&t.x()+t.width()<=s.width&&t.y()+t.height()<=s.height,"text outside viewport");
 }
 static void house()throws Exception{
  for(boolean english:new boolean[]{false,true})for(int width:new int[]{180,240,320,854})for(int height:new int[]{180,240,480})for(int lineHeight:new int[]{9,12}){
   Discoveries.english=english;
   for(int profile=0;profile<6;profile++){
    baseline();var h=new DiaryHouseScreen(null);h.font.lineHeight=lineHeight;h.rebuild(width,height);geometry(h);
    int starts=MenuMusic.starts;
    call(h,"showQuickSettings");var sheet=(DiaryMusicToolsScreen)Minecraft.instance.screen;
    check(sheet.parent==h&&sheet.actions.size()==14,"quick sheet missing actions or parent");
    check(!sheet.actions.get(6).enabled().getAsBoolean(),"undo enabled before profile");
    sheet.actions.get(profile).run().run();unchangedOther();
    check(sheet.actions.get(6).enabled().getAsBoolean(),"profile lacks undo");
    check(Minecraft.instance.screen==sheet,"profile unexpectedly leaves sheet");
    if(profile==0){near(MenuMusic.volume,.18);near(MenuAmbience.volume,.25);near(ClientConfig.UI_VOLUME.get(),.35);}
    else{near(MenuMusic.volume,.63);near(MenuAmbience.volume,.72);near(ClientConfig.UI_VOLUME.get(),profile==5?0:.81);}
    check(ClientConfig.MENU_MUSIC_ENABLED.get()==(profile!=2&&profile!=4),"profile music switch wrong");
    check(ClientConfig.AMBIENCE_ENABLED.get()==(profile!=3&&profile!=4),"profile ambience switch wrong");
    check(ClientConfig.REDUCED_MOTION.get()==(profile==1)&&ClientConfig.REDUCE_FLASHES.get()==(profile==1),"profile changes wrong visual settings");
    if(profile==1)check(MenuMusic.starts==starts&&MenuMusic.stops==0,"reading profile interrupts music");
    for(int i=8;i<12;i++)check(sheet.actions.get(i).enabled().getAsBoolean()==(profile!=5),"sound sample enabled while interface muted");
    int sounds=UiSounds.samples;for(int i=0;i<4;i++)call(h,"previewHouseSound",i);
    check(UiSounds.samples==sounds+(profile==5?0:4),"sample ignores interface gain or missing samples");
    UiSounds.fail=true;call(h,"previewHouseSound",0);UiSounds.fail=false;
    sheet.actions.get(6).run().run();initialValues();check(!sheet.actions.get(6).enabled().getAsBoolean(),"undo not single use");
    h.rebuild(width,height);check(field(h,"beforeQuickChange")==null,"rebuild reinstates undo");
    sheet.actions.get(7).run().run();var info=(DiaryConfirmScreen)Minecraft.instance.screen;
    check(info.parent==h&&info.detail.contains("63%")&&info.detail.contains("72%")&&info.detail.contains("81%"),"summary is stale");
    for(int i=12;i<14;i++){sheet.actions.get(i).run().run();info=(DiaryConfirmScreen)Minecraft.instance.screen;check(info.parent==h&&!info.detail.isBlank(),"help is not a readable information sheet");}
    layouts++;
   }
  }
  baseline();var h=new DiaryHouseScreen(null);h.rebuild(480,360);call(h,"applyQuickProfile",0);
  h.rebuild(240,180);call(h,"undoQuickProfile");initialValues();
  call(h,"applyQuickProfile",1);call(h,"applyQuickProfile",4);call(h,"undoQuickProfile");
  check(ClientConfig.REDUCED_MOTION.get()&&ClientConfig.REDUCE_FLASHES.get()&&ClientConfig.MENU_MUSIC_ENABLED.get(),"undo restores wrong profile in sequence");
  var before=call(h,"captureHouse");call(h,"applyQuickProfile",-1);call(h,"applyQuickProfile",6);check(before.equals(call(h,"captureHouse")),"invalid profile changes preferences");
 }
 @SuppressWarnings("unchecked") static List<Integer> offsets(DiaryCreditsScreen s)throws Exception{return (List<Integer>)field(s,"paragraphOffsets");}
 static void credits()throws Exception{
  for(boolean english:new boolean[]{false,true})for(int width:new int[]{180,240,320,854})for(int height:new int[]{180,240,480})for(int lineHeight:new int[]{9,12}){
   Discoveries.english=english;var s=new DiaryCreditsScreen(null);s.font.lineHeight=lineHeight;s.rebuild(width,height);geometry(s);
   call(s,"showRegistryIndex");var sheet=(DiaryMusicToolsScreen)Minecraft.instance.screen;
   check(sheet.parent==s&&sheet.actions.size()==13,"credits index incomplete");
   check(!sheet.actions.get(10).enabled().getAsBoolean()&&!sheet.actions.get(11).enabled().getAsBoolean(),"unsaved bookmark enabled");
   int[] targets={0,5,6,7,11};
   for(int i=0;i<targets.length;i++){
    sheet.actions.get(i).run().run();near(position(s),Math.min((int)call(s,"maxRegistryScroll"),offsets(s).get(targets[i])));
    check(Minecraft.instance.screen==s,"section jump does not return to document");
   }
   sheet.actions.get(5).run().run();near(position(s),0);check(!sheet.actions.get(5).enabled().getAsBoolean(),"document start remains active");
   sheet.actions.get(8).run().run();check(position(s)>0,"next paragraph did not move");
   sheet.actions.get(7).run().run();near(position(s),0);
   sheet.actions.get(6).run().run();near(position(s),(int)call(s,"maxRegistryScroll"));
   check(!sheet.actions.get(6).enabled().getAsBoolean()&&!sheet.actions.get(8).enabled().getAsBoolean(),"document end still advances");
   call(s,"jumpRegistryParagraph",6);sheet.actions.get(9).run().run();
   int bookmark=(int)field(s,"registryBookmark");double fraction=(double)field(s,"bookmarkFraction");
   check(sheet.actions.get(10).enabled().getAsBoolean()&&sheet.actions.get(11).enabled().getAsBoolean(),"saved bookmark unavailable");
   s.rebuild(240,240);Discoveries.english=!english;s.font.lineHeight=12;call(s,"ensureRegistry");
   call(s,"jumpRegistryParagraph",0);sheet.actions.get(10).run().run();
   int start=offsets(s).get(bookmark),end=bookmark+1<offsets(s).size()?offsets(s).get(bookmark+1):(int)field(s,"registryHeight");
   near(position(s),Math.min((int)call(s,"maxRegistryScroll"),start+fraction*(end-start)));
   geometry(s);
   sheet.actions.get(11).run().run();check((int)field(s,"registryBookmark")==-1&&!sheet.actions.get(10).enabled().getAsBoolean(),"clear bookmark ineffective");
   String plain=(String)call(s,"registryPlainText");
   check(plain.contains("S. Pereira")&&plain.contains("1897")&&plain.contains("Minecraft 1.20.1")&&plain.contains("\n\n"),"copy omits complete content or paragraphs");
   int writes=Minecraft.instance.keyboardHandler.writes;s.tick();s.render(new GuiGraphics(),0,0,0);
   check(Minecraft.instance.keyboardHandler.writes==writes,"clipboard written without explicit action");
   sheet.actions.get(12).run().run();check(Minecraft.instance.keyboardHandler.clipboard.equals(plain)&&Minecraft.instance.screen==s,"copy incomplete or fails return");
   Minecraft.instance.keyboardHandler.fail=true;call(s,"copyRegistry");Minecraft.instance.keyboardHandler.fail=false;
   check(((String)field(s,"registryNotice")).contains("Portapapeles")||((String)field(s,"registryNotice")).contains("Clipboard"),"clipboard failure claims success");
   geometry(s);layouts++;
  }
 }
 public static void main(String[] args)throws Exception{house();credits();System.out.println("House/Credits tools: "+layouts+" profile/reading layouts, "+checks+" assertions passed");}
}
'''


class HouseCreditsTools(unittest.TestCase):
    def test_actual_screens(self):
        if not shutil.which('javac') or not shutil.which('java'):
            if '--require-java' in sys.argv:
                self.fail('JDK required')
            self.skipTest('JDK unavailable')
        files = dict(PUBLIC)
        files[P+'client/screens/DiaryCreditsScreen.java'] = CREDITS
        files[P+'client/screens/DiaryHouseScreen.java'] = HOUSE
        files['HouseCreditsToolsHarness.java'] = HARNESS
        files['net/minecraft/client/Minecraft.java'] = files['net/minecraft/client/Minecraft.java'].replace(
            'public static Minecraft instance=', 'public Keyboard keyboardHandler=new Keyboard();public static class Keyboard{public String clipboard="";public int writes;public boolean fail;public void setClipboard(String s){if(fail)throw new IllegalStateException("clipboard");writes++;clipboard=s;}}public static Minecraft instance=')
        files[P+'client/audio/UiSounds.java'] = '''package com.eternalcraft.gripeverde.client.audio;public class UiSounds{
public static int samples;public static boolean fail;public static void open(){}public static void back(){}
public static void testSound(){samples++;if(fail)throw new IllegalStateException("audio");}
public static void notification(){testSound();}public static void tab(){testSound();}public static void error(){testSound();}}'''
        for audio, config in [('MenuMusic', 'MUSIC'), ('MenuAmbience', 'AMBIENCE')]:
            switch = 'MENU_MUSIC_ENABLED' if audio == 'MenuMusic' else 'AMBIENCE_ENABLED'
            files[P+f'client/audio/{audio}.java'] = f'''package com.eternalcraft.gripeverde.client.audio;
import com.eternalcraft.gripeverde.config.ClientConfig;
public class {audio}{{public static float volume;public static int starts,stops;
public static float getUserVolume(){{return volume;}}public static void setUserVolume(float v){{volume=v;ClientConfig.{config}_VOLUME.set((double)v);ClientConfig.{config}_VOLUME.save();}}
public static void setUserVolumeLive(float v){{volume=v;}}public static void start(){{starts++;}}public static void stop(){{stops++;}}
public static void setMuted(boolean m){{ClientConfig.{switch}.set(!m);ClientConfig.{switch}.save();}}}}'''
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for name, text in files.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                paths.append(str(path))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', tmp, *paths], check=True, timeout=60)
            subprocess.run(['java', '-cp', tmp, 'HouseCreditsToolsHarness'], check=True, timeout=60)


if __name__ == '__main__':
    unittest.main(argv=[a for a in sys.argv if a != '--require-java'])
