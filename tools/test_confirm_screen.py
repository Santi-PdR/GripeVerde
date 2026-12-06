#!/usr/bin/env python3
"""Run full DiaryConfirmScreen with screen/widget/lore/render doubles.

Checks callback safety, keyboard target, delay/rebuild and layout invalidation.
Does not launch Minecraft, render pixels or delete/disconnect anything.
"""
from pathlib import Path
import shutil
import re
import subprocess
import sys
import tempfile
import unittest

from test_language_screen import method

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'com/eternalcraft/gripeverde/'
SOURCE = (ROOT / ('src/main/java/'+PREFIX+'client/screens/DiaryConfirmScreen.java')).read_text()
STUBS = {
    'it/unimi/dsi/fastutil/booleans/BooleanConsumer.java': 'package it.unimi.dsi.fastutil.booleans; public interface BooleanConsumer {void accept(boolean value);}',
    'org/lwjgl/glfw/GLFW.java': 'package org.lwjgl.glfw; public class GLFW {public static final int GLFW_KEY_ENTER=257,GLFW_KEY_KP_ENTER=335,GLFW_KEY_ESCAPE=256,GLFW_KEY_PAGE_UP=266,GLFW_KEY_PAGE_DOWN=267,GLFW_KEY_HOME=268,GLFW_KEY_END=269;}',
    'net/minecraft/network/chat/Component.java': '''package net.minecraft.network.chat;
public record Component(String text) { public static Component literal(String text){return new Component(text);} public static Component translatable(String key){return literal(key);} public String getString(){return text;} }''',
    'net/minecraft/util/FormattedCharSequence.java': 'package net.minecraft.util;public record FormattedCharSequence(String text){}',
    'net/minecraft/client/gui/Font.java': '''package net.minecraft.client.gui;
import java.util.*;import net.minecraft.util.FormattedCharSequence;import net.minecraft.network.chat.Component;
public class Font {public int lineHeight=9;public static int creations,lastWidth;
public int width(String text){return text.length()*6;}public int width(FormattedCharSequence text){return width(text.text());}
public List<FormattedCharSequence> split(Component text,int width){creations++;lastWidth=width;var lines=new ArrayList<FormattedCharSequence>();int chars=Math.max(1,width/6);String s=text.getString();for(int i=0;i<s.length();i+=chars)lines.add(new FormattedCharSequence(s.substring(i,Math.min(s.length(),i+chars))));return lines;}}
''',
    'net/minecraft/client/gui/GuiGraphics.java': '''package net.minecraft.client.gui;
import java.util.*;import net.minecraft.util.FormattedCharSequence;
public class GuiGraphics {public record Text(String text,int x,int y,int width,int height,boolean shadow,int color){}public List<Text> texts=new ArrayList<>();public Deque<int[]> clips=new ArrayDeque<>();
public void drawString(Font f,String text,int x,int y,int color,boolean shadow){texts.add(new Text(text,x,y,f.width(text),f.lineHeight,shadow,color));}
public void drawString(Font f,FormattedCharSequence text,int x,int y,int color,boolean shadow){drawString(f,text.text(),x,y,color,shadow);}
public record Rect(int x,int y,int right,int bottom,int color){}public List<Rect> fills=new ArrayList<>();
public void fill(int x,int y,int r,int b,int color){fills.add(new Rect(x,y,r,b,color));}public void flush(){}
public void enableScissor(int x,int y,int r,int b){clips.push(new int[]{x,y,r,b});}public void disableScissor(){clips.pop();}}
''',
    'net/minecraft/client/Minecraft.java': '''package net.minecraft.client;
import net.minecraft.client.gui.screens.Screen;
public class Minecraft {public Screen screen; public int transitions; public void setScreen(Screen screen){this.screen=screen;transitions++;}}''',
    'net/minecraft/client/gui/components/Renderable.java': '''package net.minecraft.client.gui.components;
public interface Renderable {void render(net.minecraft.client.gui.GuiGraphics g,int x,int y,float tick);}''',
    'net/minecraft/client/gui/components/AbstractWidget.java': '''package net.minecraft.client.gui.components;
import net.minecraft.network.chat.Component;
public class AbstractWidget implements Renderable {
    public boolean active=true,visible=true;public int x,y,width,height;public Component message;
    public AbstractWidget(int x,int y,int w,int h,Component label){this.x=x;this.y=y;width=w;height=h;message=label;}
    public Component getMessage(){return message;}
    public int getX(){return x;}public int getY(){return y;}public int getWidth(){return width;}public int getHeight(){return height;}
    public void render(net.minecraft.client.gui.GuiGraphics g,int x,int y,float tick){}
}''',
    'net/minecraft/client/gui/screens/Screen.java': '''package net.minecraft.client.gui.screens;
import java.util.*;import net.minecraft.client.gui.*;import net.minecraft.client.gui.components.*;import net.minecraft.network.chat.Component;
public class Screen {
    public int width=800,height=600;public Font font=new Font();public Component title;
    public net.minecraft.client.Minecraft minecraft=new net.minecraft.client.Minecraft();
    protected List<Renderable> renderables=new ArrayList<>();private List<AbstractWidget> children=new ArrayList<>();private Object focused;
    public Screen(Component title){this.title=title;}
    protected void init(){}
    public void rebuild(int width,int height){this.width=width;this.height=height;renderables.clear();children.clear();focused=null;init();}
    public void resize(net.minecraft.client.Minecraft mc,int width,int height){rebuild(width,height);}
    public List<AbstractWidget> children(){return children;}
    protected <T extends AbstractWidget>T addRenderableWidget(T child){renderables.add(child);children.add(child);return child;}
    public Object getFocused(){return focused;}public void setFocused(Object focused){this.focused=focused;}
    public boolean mouseScrolled(double x,double y,double delta){return false;}
    public void tick(){}
    public void render(GuiGraphics g,int x,int y,float tick){}
    public void renderBackground(GuiGraphics g){}
    public void onClose(){}
    public boolean keyPressed(int key,int scan,int mods){
        if(key==32&&focused instanceof com.eternalcraft.gripeverde.client.widgets.DiaryButton b&&b.active&&b.visible){b.onPress();return true;}
        return false;
    }
}''',
    'net/minecraft/client/gui/screens/ConfirmScreen.java': '''package net.minecraft.client.gui.screens;
import it.unimi.dsi.fastutil.booleans.BooleanConsumer;import net.minecraft.network.chat.Component;
public class ConfirmScreen extends Screen {
    protected final BooleanConsumer callback;protected Component yesButton,noButton;
    public int vanillaButtons;
    public ConfirmScreen(BooleanConsumer callback,Component title,Component message){this(callback,title,message,Component.literal("yes"),Component.literal("no"));}
    public ConfirmScreen(BooleanConsumer callback,Component title,Component message,Component yes,Component no){super(title);this.callback=callback;yesButton=yes;noButton=no;}
    protected void init(){super.init();addButtons(100);}
    protected void addButtons(int y){vanillaButtons+=2;}
    public void setDelay(int ticks){}
    public boolean keyPressed(int key,int scan,int mods){if(key==256){callback.accept(false);return true;}return super.keyPressed(key,scan,mods);}
}''',
    PREFIX+'client/widgets/DiaryButton.java': '''package com.eternalcraft.gripeverde.client.widgets;
import net.minecraft.client.gui.components.AbstractWidget;import net.minecraft.network.chat.Component;
public class DiaryButton extends AbstractWidget {
    public enum Icon{NONE,DOOR} public enum Variant{PRIMARY,SECONDARY,DANGER}
    public Variant variant;private final Runnable action;
    public DiaryButton(int x,int y,int w,int h,Component label,Icon icon,Variant variant,Runnable action){super(x,y,w,h,label);this.action=action;this.variant=variant;}
    public void onPress(){action.run();}
}''',
    PREFIX+'client/audio/UiSounds.java': '''package com.eternalcraft.gripeverde.client.audio;
public class UiSounds {public static int opens,notifications,backs,custom;
    public static void open(){opens++;}public static void notification(){notifications++;}public static void back(){backs++;}
    public static void playCustom(Object sound,float v,float p){custom++;}}
''',
    PREFIX+'client/audio/ModSounds.java': '''package com.eternalcraft.gripeverde.client.audio;
public class ModSounds {public static Value UI_CLICK_DESTROY=new Value();public static class Value{public Object get(){return this;}}}''',
    PREFIX+'client/lore/ChroniclerMemory.java': '''package com.eternalcraft.gripeverde.client.lore;
public class ChroniclerMemory {public static int destroys;public static int bump(String key){return ++destroys;}public static int counter(String key){return destroys;}}''',
    PREFIX+'client/lore/Discoveries.java': '''package com.eternalcraft.gripeverde.client.lore;
public class Discoveries {public static final String DESTROYER="destroyer";public static int calls;
    public static void discover(String id){calls++;}public static boolean isEnglish(){return true;}
    public static void drawToast(net.minecraft.client.gui.GuiGraphics g,int width){}}
''',
    PREFIX+'client/lore/Marginalia.java': '''package com.eternalcraft.gripeverde.client.lore;
public class Marginalia {public static final String N_DESTROY="destroy";public static int calls;public static void queueOnce(String id){calls++;}}''',
    PREFIX+'client/render/DiaryChrome.java': '''package com.eternalcraft.gripeverde.client.render;
import net.minecraft.client.gui.*;
public class DiaryChrome {
    public static final int INK_TITLE=1,INK_SUBTITLE=2;
    public static void drawPanelShadow(GuiGraphics g,int x,int y,int w,int h){}
    public static void drawCornerOrnaments(GuiGraphics g,int x,int y,int w,int h){}
    public static void drawRegistryTag(GuiGraphics g,int x,int y,int w,int h,String tag){}
    public static void drawInkDivider(GuiGraphics g,int x,int y,int w){}
    public static void drawDivisorLozenge(GuiGraphics g,int x,int y){}
    public static String fitCached(Font font,String text,int w){return text.substring(0,Math.min(text.length(),Math.max(0,w/6)));}
    public static int widthCached(Font font,String text){return font.width(text);}
}''',
    PREFIX+'client/render/PaperTexture.java': '''package com.eternalcraft.gripeverde.client.render;
public class PaperTexture {public enum PaperKind{OFFICIAL}public static void drawTornSheet(net.minecraft.client.gui.GuiGraphics g,int x,int y,int w,int h,PaperKind kind){}}''',
    PREFIX+'client/render/DiaryTheme.java': 'package com.eternalcraft.gripeverde.client.render; public class DiaryTheme {public static int withAlpha(int color,int alpha){return color;}}',
    PREFIX+'client/render/QuarantineSceneRenderer.java': '''package com.eternalcraft.gripeverde.client.render;
public class QuarantineSceneRenderer {public static void tick(float delta){}public static void renderDiaryBackground(net.minecraft.client.gui.GuiGraphics g,int w,int h){}}''',
}
HARNESS = r'''import com.eternalcraft.gripeverde.client.screens.DiaryConfirmScreen;
import com.eternalcraft.gripeverde.client.widgets.DiaryButton;
import com.eternalcraft.gripeverde.client.audio.UiSounds;
import com.eternalcraft.gripeverde.client.lore.*;
import net.minecraft.client.gui.*;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
public class ConfirmHarness {
    static void check(boolean ok,String reason){if(!ok)throw new AssertionError(reason);}
    static DiaryButton yes(DiaryConfirmScreen screen){return (DiaryButton)screen.children().get(0);}
    static DiaryButton no(DiaryConfirmScreen screen){return (DiaryButton)screen.children().get(1);}
    static int number(DiaryConfirmScreen s,String method){try{var m=DiaryConfirmScreen.class.getDeclaredMethod(method);m.setAccessible(true);return (int)m.invoke(s);}catch(Exception e){throw new RuntimeException(e);}}
    static int calls;static boolean decision;
    static void callback(boolean accepted){calls++;decision=accepted;}
    static void cancelled(){check(calls==1&&!decision,"expected one cancellation");check(ChroniclerMemory.destroys==0&&UiSounds.custom==0,"cancel recorded destruction");}
    static void accepted(){check(calls==1&&decision,"expected one acceptance");check(ChroniclerMemory.destroys==1&&UiSounds.custom==1,"acceptance repeated/lost lore");}
    public static void main(String[] args){
        String test=args[0];Screen parent=new Screen(Component.literal("parent"));
        DiaryConfirmScreen screen=new DiaryConfirmScreen(ConfirmHarness::callback,Component.literal("title"),Component.literal("long message"),parent,true);
        screen.minecraft.screen=screen;
        if(test.equals("delay_before_init"))screen.setDelay(2);
        screen.rebuild(800,600);
        switch(test){
            case "two_owned_buttons" -> {check(screen.children().size()==2&&screen.vanillaButtons==0,"hidden duplicate buttons created");}
            case "enter_default", "keypad_default" -> {screen.keyPressed(test.equals("keypad_default")?335:257,0,0);accepted();}
            case "enter_focused_no", "keypad_focused_no", "space_focused_no" -> {
                screen.setFocused(no(screen));screen.keyPressed(test.equals("space_focused_no")?32:test.equals("keypad_focused_no")?335:257,0,0);cancelled();
            }
            case "equal_labels" -> {
                screen=new DiaryConfirmScreen(ConfirmHarness::callback,Component.literal("title"),Component.literal("message"),Component.literal("same"),Component.literal("same"),parent,true);
                screen.rebuild(800,600);screen.setFocused(no(screen));screen.keyPressed(257,0,0);cancelled();
            }
            case "hidden_target", "disabled_target" -> {
                screen.setFocused(no(screen));if(test.equals("hidden_target"))no(screen).visible=false;else no(screen).active=false;
                screen.keyPressed(257,0,0);check(calls==0,"invalid focused No fell through to Yes");
            }
            case "escape", "close", "escape_during_delay" -> {
                if(test.equals("escape_during_delay"))screen.setDelay(10);
                if(test.equals("close"))screen.onClose();else screen.keyPressed(256,0,0);
                cancelled();check(screen.minecraft.screen==parent&&UiSounds.backs==1,"close fallback/back failed");
                screen.onClose();screen.keyPressed(257,0,0);cancelled();
            }
            case "double_accept", "accept_then_close" -> {
                DiaryButton old=yes(screen);old.onPress();
                if(test.equals("accept_then_close"))screen.onClose();else old.onPress();
                screen.keyPressed(335,0,0);accepted();check(!yes(screen).active&&!no(screen).active,"decision did not disable buttons");
            }
            case "double_cancel" -> {DiaryButton old=no(screen);old.onPress();old.onPress();yes(screen).onPress();cancelled();}
            case "reentrant_accept", "reentrant_cancel" -> {
                final DiaryConfirmScreen[] holder={null};
                holder[0]=new DiaryConfirmScreen(value->{callback(value);holder[0].onClose();holder[0].keyPressed(257,0,0);},Component.literal("title"),Component.literal("message"),parent,true);
                holder[0].rebuild(800,600);
                if(test.equals("reentrant_accept")){yes(holder[0]).onPress();accepted();}else{holder[0].onClose();cancelled();}
            }
            case "callback_navigation" -> {
                final DiaryConfirmScreen[] holder={null};Screen destination=new Screen(Component.literal("other"));
                holder[0]=new DiaryConfirmScreen(value->{callback(value);holder[0].minecraft.setScreen(destination);},Component.literal("title"),Component.literal("message"),parent,true);
                holder[0].rebuild(800,600);holder[0].minecraft.screen=holder[0];holder[0].onClose();cancelled();
                check(holder[0].minecraft.screen==destination,"close overwrote callback destination");
            }
            case "callback_throws_once" -> {
                final DiaryConfirmScreen failing=new DiaryConfirmScreen(value->{callback(value);throw new IllegalStateException("callback failed");},Component.literal("title"),Component.literal("message"),parent,true);
                failing.rebuild(800,600);try{yes(failing).onPress();throw new AssertionError("callback failure swallowed");}catch(IllegalStateException expected){}
                yes(failing).onPress();failing.onClose();accepted();
            }
            case "delay_before_init", "delay_after_init" -> {
                if(test.equals("delay_after_init"))screen.setDelay(2);
                check(!yes(screen).active&&no(screen).active,"delay must protect acceptance but keep cancel enabled");
                screen.keyPressed(257,0,0);yes(screen).onPress();check(calls==0,"delay bypassed");
                screen.tick();check(!yes(screen).active,"delay ended one tick early");screen.tick();
                check(yes(screen).active&&no(screen).active,"delay did not expire");screen.keyPressed(257,0,0);accepted();
            }
            case "delay_survives_resize" -> {
                screen.setDelay(3);screen.tick();screen.rebuild(320,180);
                check(!yes(screen).active,"resize bypassed delay");screen.tick();check(!yes(screen).active,"resize shortened delay");screen.tick();
                check(yes(screen).active,"resize restarted delay");
            }
            case "zero_negative_delay" -> {screen.setDelay(4);screen.setDelay(0);check(yes(screen).active,"zero delay did not enable");screen.setDelay(-1);check(no(screen).active,"negative delay stuck");}
            case "resolved_survives_resize" -> {yes(screen).onPress();screen.rebuild(320,180);screen.setDelay(0);check(!yes(screen).active&&!no(screen).active,"resize/delay revived completed decision");yes(screen).onPress();accepted();}
            case "reflow_on_resize" -> {
                GuiGraphics g=new GuiGraphics();screen.render(g,0,0,0);int oldWidth=Font.lastWidth,creates=Font.creations;
                screen.render(g,0,0,0);check(Font.creations==creates,"unchanged message rewrapped each frame");
                screen.rebuild(240,180);screen.render(g,0,0,0);
                check(Font.creations==creates+1&&Font.lastWidth<oldWidth,"message cache survived resize");
            }
            case "resize_focus_no", "resize_focus_yes" -> {
                screen.setFocused(test.endsWith("no")?no(screen):yes(screen));
                screen.resize(screen.minecraft,320,180);
                check(screen.getFocused()==(test.endsWith("no")?no(screen):yes(screen)),"resize lost decision focus");
                screen.keyPressed(257,0,0);if(test.endsWith("no"))cancelled();else accepted();
            }
            case "notification_once" -> {screen.rebuild(320,180);screen.rebuild(800,600);check(UiSounds.opens==1&&UiSounds.notifications==1,"resize repeated opening feedback");}
            case "paragraph_geometry" -> {
                for(int w:new int[]{160,240,320,460,854})for(int h:new int[]{120,150,180,240,480})
                for(int count:new int[]{0,3})for(int lineH:new int[]{9,12}){
                    ChroniclerMemory.destroys=count;
                    var dialog=new DiaryConfirmScreen(ConfirmHarness::callback,Component.literal("Long confirmation title"),Component.literal("read this message ".repeat(100)+"Z".repeat(120)),parent,true);
                    dialog.font.lineHeight=lineH;dialog.rebuild(w,h);GuiGraphics g=new GuiGraphics();g.enableScissor(0,0,w,h);dialog.render(g,0,0,0);
                    check(g.clips.size()==1,"paragraph leaked its clip");
                    for(var text:g.texts){
                        check(!text.shadow(),"paper text has a doubled shadow");
                        check(text.x()>=0&&text.x()+text.width()<=w&&text.y()>=0&&text.y()+text.height()<=h,"text escaped dialog viewport");
                        for(var button:dialog.children())check(!(text.x()<button.x+button.width&&text.x()+text.width()>button.x&&text.y()<button.y+button.height&&text.y()+text.height()>button.y),"text overlaps decision button");
                        if(text.color()==2)check(text.y()>=number(dialog,"messageTop")&&text.y()+text.height()<=number(dialog,"messageBottom"),"paragraph escaped body");
                    }
                    check(!dialog.mouseScrolled(0,0,-1),"dialog stole wheel outside body");
                    check(!dialog.mouseScrolled(w/2,number(dialog,"messageTop")+1,Double.NaN),"invalid wheel accepted");
                    check(dialog.mouseScrolled(w/2,number(dialog,"messageTop")+1,-1),"message wheel did not scroll");
                    dialog.keyPressed(269,0,0);GuiGraphics end=new GuiGraphics();dialog.render(end,0,0,0);
                    check(end.texts.stream().anyMatch(t->t.color()==2&&t.text().startsWith("ZZ")),"last message lines inaccessible");
                    dialog.keyPressed(268,0,0);GuiGraphics top=new GuiGraphics();dialog.render(top,0,0,0);
                    check(top.texts.stream().anyMatch(t->t.color()==2&&t.text().startsWith("read")),"Home did not restore first line");
                    check(calls==0,"scroll accepted/cancelled a decision");
                }
            }
            case "generic_accept", "generic_custom_labels" -> {
                if(test.equals("generic_accept"))screen=new DiaryConfirmScreen(ConfirmHarness::callback,Component.literal("Help"),Component.literal("Information"),parent);
                else screen=new DiaryConfirmScreen(ConfirmHarness::callback,Component.literal("Help"),Component.literal("Information"),Component.literal("OK"),Component.literal("Back"),parent);
                screen.rebuild(320,180);ChroniclerMemory.destroys=3;
                GuiGraphics g=new GuiGraphics();screen.render(g,0,0,0);
                check(g.texts.stream().noneMatch(t->t.text().contains("destroy")),"generic dialog shows destruction lore");
                check(yes(screen).variant==DiaryButton.Variant.PRIMARY,"generic action styled as deletion");
                yes(screen).onPress();check(calls==1&&decision,"generic acceptance lost");
                check(ChroniclerMemory.destroys==3&&UiSounds.custom==0&&Discoveries.calls==0&&Marginalia.calls==0,"help acknowledgement recorded destruction");
            }
            case "danger_style" -> {check(yes(screen).variant==DiaryButton.Variant.DANGER,"deletion not visibly distinguished");}
            case "cancel_during_delay", "enter_no_during_delay", "space_no_during_delay" -> {
                screen.setDelay(100);check(no(screen).active&&!yes(screen).active,"wrong delayed button state");
                if(test.equals("cancel_during_delay"))no(screen).onPress();
                else {screen.setFocused(no(screen));screen.keyPressed(test.startsWith("space")?32:257,0,0);}
                cancelled();screen.tick();yes(screen).onPress();cancelled();
            }
            case "wait_indicator" -> {
                for(int width:new int[]{160,320,800}) {
                    screen.rebuild(width,180);screen.setDelay(4);DiaryButton button=yes(screen);
                    GuiGraphics start=new GuiGraphics();screen.render(start,0,0,0);
                    check(start.fills.stream().anyMatch(r->r.color()==0x406B5533),"wait track missing");
                    check(start.fills.stream().noneMatch(r->r.color()==0xFF8C2A1E),"wait starts complete");
                    screen.tick();screen.tick();GuiGraphics middle=new GuiGraphics();screen.render(middle,0,0,0);
                    var ink=middle.fills.stream().filter(r->r.color()==0xFF8C2A1E).findFirst().orElseThrow();
                    check(ink.x()==button.x+3&&ink.right()-ink.x()==(button.width-6)/2,"wait fill not proportional");
                    check(ink.y()>=button.y&&ink.bottom()<=button.y+button.height,"wait line outside button");
                    screen.resize(screen.minecraft,width,180);GuiGraphics resized=new GuiGraphics();screen.render(resized,0,0,0);
                    check(resized.fills.stream().anyMatch(r->r.color()==0xFF8C2A1E&&r.right()-r.x()==(button.width-6)/2),"resize reset wait ink");
                    screen.tick();screen.tick();GuiGraphics done=new GuiGraphics();screen.render(done,0,0,0);
                    check(done.fills.stream().noneMatch(r->r.color()==0x406B5533||r.color()==0xFF8C2A1E),"wait line remains after unlocking");
                }
                check(calls==0,"render/ticks accepted a decision");
            }
            case "info_button", "info_enter", "info_keypad", "info_space", "info_escape", "info_close" -> {
                int opens=UiSounds.opens,notes=UiSounds.notifications;
                var info=DiaryConfirmScreen.information(Component.literal("Help"),Component.literal("Read only"),parent);
                info.rebuild(480,360);info.minecraft.screen=info;
                check(info.children().size()==1&&info.vanillaButtons==0,"info sheet asks for two decisions");
                check(yes(info).getMessage().getString().equals("gui.done"),"info exit label is not localized");
                check(yes(info).variant==DiaryButton.Variant.PRIMARY,"info exit styled as deletion");
                check(UiSounds.opens==opens+1&&UiSounds.notifications==notes,"info opening sounded like a decision warning");
                info.setDelay(100);check(yes(info).active,"info exit locked by confirmation delay");
                switch(test){
                    case "info_button" -> yes(info).onPress();
                    case "info_enter" -> info.keyPressed(257,0,0);
                    case "info_keypad" -> info.keyPressed(335,0,0);
                    case "info_space" -> {info.setFocused(yes(info));info.keyPressed(32,0,0);}
                    case "info_escape" -> info.keyPressed(256,0,0);
                    default -> info.onClose();
                }
                check(info.minecraft.screen==parent&&info.minecraft.transitions==1,"info exit did not return once");
                check(UiSounds.backs==1&&calls==0&&ChroniclerMemory.destroys==0&&UiSounds.custom==0,"info exit ran a decision or deletion");
                info.onClose();info.keyPressed(257,0,0);yes(info).onPress();
                check(info.minecraft.transitions==1&&UiSounds.backs==1,"info exit repeated");
                info.rebuild(320,180);check(!yes(info).active,"resolved info revived after resize");
            }
            case "info_geometry" -> {
                for(int width:new int[]{160,240,320,480,854})for(int height:new int[]{120,150,180,240,480})for(int lineH:new int[]{9,12}){
                    var info=DiaryConfirmScreen.information(Component.literal("Long information title"),Component.literal("Information paragraph ".repeat(100)+"Z".repeat(120)),parent);
                    info.font.lineHeight=lineH;info.rebuild(width,height);GuiGraphics g=new GuiGraphics();g.enableScissor(0,0,width,height);info.render(g,0,0,0);
                    check(info.children().size()==1&&g.clips.size()==1,"info controls or scissor leaked");
                    var exit=yes(info);check(exit.x>=0&&exit.x+exit.width<=width&&exit.y>=0&&exit.y+exit.height<=height,"info exit outside screen");
                    for(var text:g.texts){
                        check(!text.shadow()&&text.x()>=0&&text.x()+text.width()<=width&&text.y()>=0&&text.y()+text.height()<=height,"info text escaped window");
                        check(!(text.x()<exit.x+exit.width&&text.x()+text.width()>exit.x&&text.y()<exit.y+exit.height&&text.y()+text.height()>exit.y),"info text overlaps exit");
                    }
                    info.keyPressed(269,0,0);GuiGraphics end=new GuiGraphics();info.render(end,0,0,0);
                    check(end.texts.stream().anyMatch(t->t.color()==2&&t.text().startsWith("ZZ")),"info last paragraph unreachable");
                    info.keyPressed(268,0,0);GuiGraphics top=new GuiGraphics();info.render(top,0,0,0);
                    check(top.texts.stream().anyMatch(t->t.color()==2&&t.text().startsWith("Information")),"info first paragraph unreachable");
                    info.setFocused(exit);info.resize(info.minecraft,width,height);check(info.getFocused()==yes(info),"info focus lost on resize");
                }
                check(calls==0,"reading info invoked a callback");
            }
            case "compact_layout" -> {
                screen.rebuild(160,120);DiaryButton a=yes(screen),b=no(screen);
                check(a.x>=0&&a.y>=0&&b.x+b.width<=160&&b.y+b.height<=120,"compact controls left window");
                check(a.x+a.width<b.x,"compact controls overlap");
            }
            default -> throw new AssertionError(test);
        }
    }
}
'''
CASES = ('info_button', 'info_enter', 'info_keypad', 'info_space', 'info_escape', 'info_close', 'info_geometry', 'generic_accept', 'generic_custom_labels', 'danger_style', 'cancel_during_delay', 'enter_no_during_delay', 'space_no_during_delay', 'wait_indicator', 'two_owned_buttons', 'enter_default', 'keypad_default', 'enter_focused_no', 'keypad_focused_no',
         'space_focused_no', 'equal_labels', 'hidden_target', 'disabled_target', 'escape', 'close',
         'escape_during_delay', 'double_accept', 'accept_then_close', 'double_cancel', 'reentrant_accept',
         'reentrant_cancel', 'callback_navigation', 'callback_throws_once', 'delay_before_init',
         'delay_after_init', 'delay_survives_resize', 'zero_negative_delay', 'resolved_survives_resize',
         'reflow_on_resize', 'notification_once', 'paragraph_geometry', 'compact_layout', 'resize_focus_no', 'resize_focus_yes')


class Wiring(unittest.TestCase):
    def test_supported_button_hook_no_reflection(self):
        self.assertIn('protected void addButtons(', SOURCE)
        self.assertNotIn('getDeclaredField', SOURCE)
        self.assertNotIn('getMessage().getString().equals', SOURCE)

    def test_latch_precedes_side_effects(self):
        body = method(SOURCE, 'private void finishDecision(')
        self.assertLess(body.index('this.decisionMade = true'), body.index('ChroniclerMemory.bump('))
        self.assertLess(body.index('this.decisionMade = true'), body.index('this.callback.accept('))

    def test_paper_text_has_no_shadowed_paths(self):
        self.assertNotIn('.renderCentered(', SOURCE)
        root = ROOT / 'src/main/java/com/eternalcraft/gripeverde/client'
        for path in root.rglob('*.java'):
            text = path.read_text()
            self.assertFalse(re.search(r'drawString\([^;]*?,\s*true\s*\)', text), str(path))
        pack = (root / 'screens/DiaryPackSelectionScreen.java').read_text()
        self.assertIn('.renderLeftAlignedNoShadow(', pack)
        self.assertNotIn('.renderLeftAligned(', pack)

    def test_only_deletions_opt_in(self):
        screens = ROOT / 'src/main/java/com/eternalcraft/gripeverde/client/screens'
        multi = (screens / 'DiaryMultiplayerScreen.java').read_text()
        music = (screens / 'DiaryMusicLibraryScreen.java').read_text()
        pause = (screens / 'DiaryPauseScreen.java').read_text()
        self.assertIn('this, true)', method(multi, 'private void onDelete('))
        self.assertIn('this, true)', method(music, 'private void confirmRemove('))
        for source, signature in ((music, 'private void showHelp('), (music, 'private void showTools('), (pause, 'private void onLeave(')):
            self.assertNotIn('this, true)', method(source, signature))

    def test_ci_requires_execution(self):
        for path in ('.github/workflows/build.yml', 'tools/ci/build.yml'):
            self.assertIn('python3 tools/test_confirm_screen.py --require-java', (ROOT / path).read_text())


class Executable(unittest.TestCase):
    def test_complete_confirmation_class(self):
        if not shutil.which('javac') or not shutil.which('java'):
            if '--require-java' in sys.argv:
                self.fail('JDK 17 required')
            self.skipTest('JDK unavailable; CI requires executable checks')
        with tempfile.TemporaryDirectory() as tmp:
            sources = dict(STUBS)
            sources[PREFIX+'client/screens/DiaryConfirmScreen.java'] = SOURCE
            sources['ConfirmHarness.java'] = HARNESS
            paths = []
            for name, text in sources.items():
                path = Path(tmp)/name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
                paths.append(str(path))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', tmp, *paths], check=True, timeout=60)
            for case in CASES:
                with self.subTest(case=case):
                    subprocess.run(['java', '-cp', tmp, 'ConfirmHarness', case], check=True, timeout=15)
            print(f'Confirmation: {len(CASES)} executable scenarios passed')


if __name__ == '__main__':
    unittest.main(argv=[arg for arg in sys.argv if arg != '--require-java'])
