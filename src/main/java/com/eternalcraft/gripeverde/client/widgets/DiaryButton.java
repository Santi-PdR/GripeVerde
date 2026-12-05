package com.eternalcraft.gripeverde.client.widgets;

import com.eternalcraft.gripeverde.client.audio.UiSounds;
import com.eternalcraft.gripeverde.client.render.DiaryTheme;
import com.eternalcraft.gripeverde.client.render.PaperTexture;
import com.eternalcraft.gripeverde.client.render.DiaryTypography;
import com.eternalcraft.gripeverde.client.util.EasedValue;
import com.eternalcraft.gripeverde.client.util.MotionPolicy;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.client.gui.narration.NarrationElementOutput;
import net.minecraft.client.sounds.SoundManager;
import net.minecraft.network.chat.Component;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;

/**
 * DiaryButton v3.0 - Extreme Polish
 * Cada estado tiene identidad: normal / hover / pressed / disabled / focus
 * Detalles: sombra expulsada, highlight papel, sombra interna arruga, pinholes, wear, rivets, underline tinta.
 */
@OnlyIn(Dist.CLIENT)
public class DiaryButton extends AbstractButton {

    public enum Variant { PRIMARY, SECONDARY, DANGER }
    public enum SoundProfile { DEFAULT, CLEAN, OPTION_OPEN, BACK, NONE }
    public enum Icon { NONE, HAND, SCROLL, CHART, GEAR, DOOR, PALETTE, SOUND, EYE, CONTROLS, LANGUAGE, CHAT, PACK, ACCESS, ONLINE, CREDITS }

    private final Runnable onClick;
    private final Icon icon;
    private final Variant variant;
    private final SoundProfile soundProfile;
    private boolean allowEllipsis = true;
    private final EasedValue hoverAnim = new EasedValue(4.5f);
    private boolean wasHovered = false;
    // v0.244.0: sello de lacre que se abre al apretar.
    private final com.eternalcraft.gripeverde.client.util.ButtonPressFeedback pressFeedback =
        new com.eternalcraft.gripeverde.client.util.ButtonPressFeedback();
    private final int wearSeed;
    private final int wearX1, wearY1, wearX2, wearY2;
    private final boolean wearVisible1, wearVisible2;

    public DiaryButton(int x, int y, int w, int h, Component label, Icon icon, Variant variant, Runnable onClick) {
        this(x,y,w,h,label,icon,variant,SoundProfile.DEFAULT,onClick);
    }
    public DiaryButton(int x, int y, int w, int h, Component label, Icon icon, Variant variant, SoundProfile sp, Runnable onClick) {
        super(x,y,w,h,label == null ? Component.empty() : label);
        this.icon = icon!=null?icon:Icon.NONE;
        this.variant = variant!=null?variant:Variant.SECONDARY;
        this.soundProfile = sp!=null?sp:SoundProfile.DEFAULT;
        this.onClick = onClick;
        this.wearSeed = (x*31 + y*17 + w*13 + h*7) ^ this.getMessage().getString().hashCode();
        java.util.Random wearPattern = new java.util.Random(wearSeed);
        int wearRangeX = Math.max(1, w - 12);
        int wearRangeY = Math.max(1, h - 8);
        this.wearX1 = wearPattern.nextInt(wearRangeX);
        this.wearY1 = wearPattern.nextInt(wearRangeY);
        this.wearVisible1 = wearPattern.nextInt(100) < 32;
        this.wearX2 = wearPattern.nextInt(wearRangeX);
        this.wearY2 = wearPattern.nextInt(wearRangeY);
        this.wearVisible2 = wearPattern.nextInt(100) < 32;
    }
    public DiaryButton(int x,int y,int w,int h,Component label,Runnable onClick){this(x,y,w,h,label,Icon.NONE,Variant.SECONDARY,onClick);}
    public DiaryButton noEllipsis(){this.allowEllipsis=false;return this;}

    @Override public void onPress(){ if(active && visible && onClick!=null) onClick.run(); }
    @Override public void playDownSound(SoundManager sm){
        try { switch(soundProfile){
            case CLEAN -> UiSounds.cleanClick();
            case OPTION_OPEN -> UiSounds.optionOpen();
            case BACK -> UiSounds.back();
            case NONE -> {}
            // v0.249.0: cada clase de boton suena a lo suyo. El peligro suena a
            // lacre que se rompe, el principal a tapa, el resto a pestana chica.
            default -> {
                if(variant==Variant.DANGER) UiSounds.clickDestroy();
                else if(variant==Variant.PRIMARY) UiSounds.playClick();
                else UiSounds.buttonSection();
            }
        } } catch (RuntimeException unavailable) { /* Sound failure must not block the action. */ }
    }
    @Override public boolean mouseClicked(double mx,double my,int btn){
        if(isValidClickButton(btn)&&!MotionPolicy.isReduced()&&active&&visible&&clicked(mx,my)) { pressFeedback.start(); }
        return super.mouseClicked(mx,my,btn);
    }

    @Override
    protected void renderWidget(GuiGraphics g, int mouseX, int mouseY, float partialTick){
        int x=getX(), y=getY(), w=width, h=height;
        if (g == null || !visible || w <= 0 || h <= 0) {
            wasHovered = false;
            pressFeedback.reset();
            hoverAnim.snapTo(false);
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        boolean inWorld = mc != null && mc.level != null;
        boolean motionDisabled = inWorld || MotionPolicy.isReduced();
        boolean hovered = isHoveredOrFocused() && active;
        hoverAnim.animate(hovered, motionDisabled || !active);
        if (motionDisabled || !active) pressFeedback.reset();
        var feedback = pressFeedback.sample();
        boolean pressed = feedback.pressed();
        if (hovered && !wasHovered) {
            try { UiSounds.playHover(); } catch (RuntimeException unavailable) { /* Keep the button visible. */ }
        }
        wasHovered = hovered;
        Font font = mc == null ? null : mc.font;
        if (w < 64 || font == null || font.lineHeight <= 0 || h < Math.max(18, font.lineHeight + 6)) {
            pressFeedback.reset();
            renderCompact(g, font, x, y, w, h);
            drawKeyboardFocus(g, mouseX, mouseY);
            return;
        }
        if (feedback.sealProgress() >= 0) PaperTexture.drawSealRing(g, x, y, w, h, feedback.sealProgress());

        float t = hoverAnim.getEased();

        int pressedOffset = pressed?1:0;
        int yDraw = y+pressedOffset;

        // ── Shadows ──
        if(!active){
            // Disabled: no shadow, flat
        } else if(!pressed){
            int outer = DiaryTheme.withAlpha(DiaryTheme.INK_BLACK, 90);
            int soft = DiaryTheme.withAlpha(DiaryTheme.INK_BLACK, 38);
            g.fill(x+1,yDraw+h,x+w,yDraw+h+1,outer);
            g.fill(x+2,yDraw+h+1,x+w+1,yDraw+h+2,soft);
        } else {
            int outer = DiaryTheme.withAlpha(DiaryTheme.INK_BLACK, 48);
            g.fill(x+1,yDraw+h,x+w-1,yDraw+h+1,outer);
        }

        // ── Background with micro variation ──
        int basePaper = DiaryTheme.PAPER_STAINED;
        // Slight per-instance tint variation from wearSeed to avoid uniform template
        int tintShift = Math.floorMod(wearSeed, 7)-3; // -3..+3
        int bgBase = shiftColor(basePaper, tintShift);
        int bgHover = 0xFFB89A6E;
        int bgPressed = 0xFFA08254;
        int bgDisabled = DiaryTheme.withAlpha(0xFFD8CAB0, 210);
        int bg;
        if(!active) bg = bgDisabled;
        else if(pressed) bg = bgPressed;
        else bg = inWorld ? (hovered ? bgHover : bgBase) : hoverAnim.lerpColor(bgBase, bgHover);
        g.fill(x,yDraw,x+w,yDraw+h,bg);

        // Paper fiber highlight top 1px
        int topHl = DiaryTheme.withAlpha(0x00FFEEDD, active?84:40);
        g.fill(x+1,yDraw+1,x+w-1,yDraw+2,topHl);

        // Inner shadows for depth
        if(active){
            int innerTop = DiaryTheme.withAlpha(DiaryTheme.SEPIA_DARK, pressed?88:58);
            int innerBot = DiaryTheme.withAlpha(DiaryTheme.SEPIA_DARK, pressed?118:88);
            g.fill(x,yDraw,x+w,yDraw+1,innerTop);
            g.fill(x,yDraw+h-2,x+w,yDraw+h-1,innerBot);
            if(pressed){
                // Pressed has stronger inner bevel top
                g.fill(x+1,yDraw+1,x+w-1,yDraw+2,DiaryTheme.withAlpha(DiaryTheme.SEPIA_DARK,68));
            }
        } else {
            // Disabled inner flat
            g.fill(x,yDraw,x+w,yDraw+1,DiaryTheme.withAlpha(DiaryTheme.SEPIA_MID,28));
        }

        // ── Border with variant accent ──
        int accent = getVariantAccent();
        int borderCol;
        if(!active) borderCol = DiaryTheme.withAlpha(DiaryTheme.SEPIA_MID, 90);
        else borderCol = inWorld ? (hovered ? accent : DiaryTheme.SEPIA_DARK)
                : hoverAnim.lerpColor(DiaryTheme.SEPIA_DARK, accent);
        // v0.235.0: el filete se dibuja a mano; el marco recto se fue.
        PaperTexture.drawWornBorder(g, x, yDraw, w, h, borderCol,
            x * 31 + y * 17 + w);

        // Double inner border for primary
        if(variant==Variant.PRIMARY && active){
            int inner = DiaryTheme.withAlpha(accent, pressed?70:45);
            g.fill(x+2,yDraw+2,x+w-2,yDraw+3,inner);
            g.fill(x+2,yDraw+h-3,x+w-2,yDraw+h-2,inner);
        }

        // Rivets / pinholes
        int pin = DiaryTheme.withAlpha(DiaryTheme.SEPIA_DARK, active?88:42);
        g.fill(x+3,yDraw+3,x+5,yDraw+4,pin);
        g.fill(x+w-5,yDraw+3,x+w-3,yDraw+4,pin);
        g.fill(x+3,yDraw+h-4,x+5,yDraw+h-3,pin);
        g.fill(x+w-5,yDraw+h-4,x+w-3,yDraw+h-3,pin);
        // Wear marks are laid out once with the button and reused on every menu draw.
        if(active && !inWorld){
            int wear = DiaryTheme.withAlpha(DiaryTheme.PAPER_DARK, 34);
            if(wearVisible1) g.fill(x+6+Math.floorMod(wearX1, Math.max(1,w-12)),yDraw+4+Math.floorMod(wearY1, Math.max(1,h-8)),x+7+Math.floorMod(wearX1, Math.max(1,w-12)),yDraw+5+Math.floorMod(wearY1, Math.max(1,h-8)),wear);
            if(wearVisible2) g.fill(x+6+Math.floorMod(wearX2, Math.max(1,w-12)),yDraw+4+Math.floorMod(wearY2, Math.max(1,h-8)),x+7+Math.floorMod(wearX2, Math.max(1,w-12)),yDraw+5+Math.floorMod(wearY2, Math.max(1,h-8)),wear);
        }

        drawKeyboardFocus(g, mouseX, mouseY);

        // ── Content ──
        String text = getMessage().getString();
        int textColor = getTextColor(t);
        if(!active) textColor = DiaryTheme.SEPIA_DARK;

        int textStartX, maxTextW, textDrawnW;
        int contentY = yDraw + (h - font.lineHeight)/2;
        if(icon!=Icon.NONE){
            int iconX = x+9;
            int iconY = yDraw + (h-10)/2;
            drawIcon(g,iconX,iconY,textColor);
            textStartX = iconX+12+6;
            maxTextW = Math.max(8, x+w-10-textStartX);
            text = cachedFit(font,text,maxTextW);
            DiaryTypography.draw(g, font, text, textStartX, contentY, textColor);
            textDrawnW = cachedWidth(font, text);
        } else {
            maxTextW = Math.max(8,w-18);
            int fullW = cachedWidth(font, text);
            if (fullW > maxTextW) {
                // v0.186.0: letra mas chica en vez de puntos suspensivos.
                textDrawnW = DiaryTypography.drawFitted(g, font, text, x + w / 2, contentY,
                    maxTextW, textColor, 0.66f);
                textStartX = x + w / 2 - textDrawnW / 2;
            } else {
                // One unshadowed glyph pass keeps the selected game font crisp and
                // avoids a doubled, over-bold look on narrow buttons.
                textStartX = x+(w-fullW)/2;
                DiaryTypography.draw(g, font, text, textStartX, contentY, textColor);
                textDrawnW = fullW;
            }
        }

        // Underline on hover (ink stroke); v0.186.0 en tramos de tres pixeles
        // en vez de uno por pixel (era un fill por letra y por cuadro).
        if(!inWorld && t>0.08f && active && textDrawnW > 0){
            int uy = contentY+font.lineHeight;
            int uAlpha = (int)(t*190);
            int uCol = DiaryTheme.withAlpha(accent, uAlpha);
            int strokeW = Math.max(1, Math.min(textDrawnW, Math.round(textDrawnW * t)));
            for(int i=0;i<strokeW;i+=3){
                int yOff = (i%6==0)?0:1;
                g.fill(textStartX+i, uy+yOff, textStartX+Math.min(strokeW, i+3), uy+yOff+1, uCol);
            }
        }

        // Disabled crosshatch faint
        if(!active && !inWorld){
            int cross = DiaryTheme.withAlpha(DiaryTheme.SEPIA_MID, 22);
            for(int cx=x+4;cx<x+w-4;cx+=8){
                g.fill(cx,yDraw+4,cx+1,yDraw+h-4,cross);
            }
        }
    }

    /** Tiny/short controls trade ornament for bounded, legible text. */
    private void renderCompact(GuiGraphics g, Font font, int x, int y, int w, int h) {
        g.fill(x, y, x + w, y + h, active ? DiaryTheme.PAPER_STAINED : 0xFFD8CAB0);
        PaperTexture.drawWornBorder(g, x, y, w, h, DiaryTheme.SEPIA_DARK, wearSeed);
        if (font != null && font.lineHeight > 0 && h >= font.lineHeight) {
            int room = Math.max(0, w - Math.min(12, w / 2));
            DiaryTypography.drawFitted(g, font, getMessage().getString(), x + w / 2,
                y + (h - font.lineHeight) / 2, room, active ? DiaryTheme.INK : DiaryTheme.SEPIA_DARK, 0.66f);
        }
    }
    private void drawKeyboardFocus(GuiGraphics g, int mouseX, int mouseY) {
        if (!isFocused() || isMouseOver(mouseX, mouseY) || !active) return;
        int x = getX(), y = getY(), w = width, h = height;
        int color = 0xFFD0A04A;
        g.fill(x, y, x + w, y + 1, color);
        g.fill(x, y + h - 1, x + w, y + h, color);
        g.fill(x, y, x + 1, y + h, color);
        g.fill(x + w - 1, y, x + w, y + h, color);
    }

    // v0.193.0: el rotulo recortado y su ancho se calculan una vez por texto,
    // fuente y ancho disponible. Antes se median (y a veces se bisecaban) en
    // cada cuadro, en cada boton de la pantalla.
    private Font cachedFitFont;
    private String cachedFitSource;
    private String cachedFitValue;
    private int cachedFitMaxW = -1;
    private Font cachedLenFont;
    private String cachedLenSource;
    private int cachedLenValue = -1;

    private String cachedFit(Font f, String txt, int maxW) {
        if (this.cachedFitFont == f && this.cachedFitMaxW == maxW
                && this.cachedFitSource != null && this.cachedFitSource.equals(txt)) {
            return this.cachedFitValue;
        }
        String value = fitText(f, txt, maxW);
        this.cachedFitFont = f;
        this.cachedFitSource = txt;
        this.cachedFitMaxW = maxW;
        this.cachedFitValue = value;
        return value;
    }

    private int cachedWidth(Font f, String txt) {
        if (this.cachedLenFont == f && this.cachedLenSource != null
                && this.cachedLenSource.equals(txt)) {
            return this.cachedLenValue;
        }
        int value = DiaryTypography.width(f, txt);
        this.cachedLenFont = f;
        this.cachedLenSource = txt;
        this.cachedLenValue = value;
        return value;
    }

    private String fitText(Font f,String txt,int maxW){
        if(DiaryTypography.width(f,txt)<=maxW) return txt;
        return DiaryTypography.fitString(f, txt, maxW, allowEllipsis);
    }
    private int shiftColor(int col,int shift){
        int a=(col>>>24)&0xFF;
        int r=Math.max(0,Math.min(255,((col>>>16)&0xFF)+shift));
        int g=Math.max(0,Math.min(255,((col>>>8)&0xFF)+shift));
        int b=Math.max(0,Math.min(255,(col&0xFF)+shift));
        return (a<<24)|(r<<16)|(g<<8)|b;
    }
    private int getVariantAccent(){
        return switch(variant){
            case PRIMARY -> DiaryTheme.REDCOAT;
            case DANGER -> DiaryTheme.REDCOAT_DARK;
            default -> DiaryTheme.INK;
        };
    }
    private int getTextColor(float hoverT){
        int base, hov;
        switch(variant){
            case PRIMARY -> { base=DiaryTheme.REDCOAT_DARK; hov=DiaryTheme.REDCOAT_BRIGHT; }
            case DANGER -> { base=DiaryTheme.REDCOAT_DARK; hov=DiaryTheme.REDCOAT; }
            default -> { base=DiaryTheme.INK; hov=DiaryTheme.INK_BLACK; }
        }
        Minecraft mc = Minecraft.getInstance();
        if(mc != null && mc.level != null) return hoverT >= 0.5f ? hov : base;
        return hoverAnim.lerpColor(base,hov);
    }
    // v0.235.0: aqui vivia drawBorder, el marco recto de un pixel. El filete
    // lo dibuja ahora PaperTexture.drawWornBorder.

    private void drawIcon(GuiGraphics g,int x,int y,int col){
        switch(icon){
            case HAND -> drawHand(g,x,y,col);
            case SCROLL -> drawScroll(g,x,y,col);
            case CHART -> drawChart(g,x,y,col);
            case GEAR -> drawGear(g,x,y,col);
            case DOOR -> drawDoor(g,x,y,col);
            case PALETTE -> drawPalette(g,x,y,col);
            case SOUND -> drawSound(g,x,y,col);
            case EYE -> drawEye(g,x,y,col);
            case CONTROLS -> drawControls(g,x,y,col);
            case LANGUAGE -> drawLanguage(g,x,y,col);
            case CHAT -> drawChat(g,x,y,col);
            case PACK -> drawPack(g,x,y,col);
            case ACCESS -> drawAccess(g,x,y,col);
            case ONLINE -> drawOnline(g,x,y,col);
            case CREDITS -> drawCredits(g,x,y,col);
            default -> {}
        }
    }
    private void drawHand(GuiGraphics g,int x,int y,int c){ g.fill(x+4,y+3,x+9,y+8,c); g.fill(x+9,y+4,x+12,y+6,c); g.fill(x+11,y+3,x+12,y+7,c); g.fill(x,y+4,x+4,y+7,c); }
    private void drawScroll(GuiGraphics g,int x,int y,int c){ g.fill(x,y+2,x+2,y+8,c); g.fill(x+1,y+1,x+3,y+9,c); g.fill(x+2,y+3,x+10,y+7,DiaryTheme.withAlpha(c,180)); g.fill(x+3,y+4,x+9,y+5,c); g.fill(x+3,y+6,x+8,y+7,c); g.fill(x+10,y+2,x+12,y+8,c); g.fill(x+9,y+1,x+11,y+9,c); }
    private void drawChart(GuiGraphics g,int x,int y,int c){ g.fill(x+1,y+6,x+3,y+9,c); g.fill(x+4,y+3,x+6,y+9,c); g.fill(x+7,y+5,x+9,y+9,c); g.fill(x+10,y+2,x+12,y+9,c); g.fill(x,y+9,x+12,y+10,c); }
    private void drawGear(GuiGraphics g,int x,int y,int c){ g.fill(x+3,y+2,x+9,y+8,c); g.fill(x+4,y,x+5,y+2,c); g.fill(x+7,y,x+8,y+2,c); g.fill(x+4,y+8,x+5,y+10,c); g.fill(x+7,y+8,x+8,y+10,c); g.fill(x,y+4,x+3,y+5,c); g.fill(x,y+6,x+3,y+7,c); g.fill(x+9,y+4,x+12,y+5,c); g.fill(x+9,y+6,x+12,y+7,c); g.fill(x+5,y+4,x+7,y+6,DiaryTheme.PAPER); }
    private void drawDoor(GuiGraphics g,int x,int y,int c){ g.fill(x+2,y+3,x+10,y+10,c); g.fill(x+3,y+1,x+9,y+3,c); g.fill(x+4,y,x+8,y+1,c); g.fill(x+4,y+4,x+8,y+9,DiaryTheme.withAlpha(c,100)); g.fill(x+8,y+6,x+9,y+7,c); }
    private void drawPalette(GuiGraphics g,int x,int y,int c){ g.fill(x+2,y+2,x+10,y+8,c); g.fill(x+4,y,x+8,y+2,c); g.fill(x+8,y+6,x+12,y+9,c); g.fill(x+4,y+4,x+6,y+6,DiaryTheme.PAPER); }
    private void drawSound(GuiGraphics g,int x,int y,int c){ g.fill(x+1,y+4,x+4,y+7,c); g.fill(x+4,y+2,x+7,y+9,c); g.fill(x+8,y+3,x+9,y+8,c); g.fill(x+10,y+1,x+11,y+10,DiaryTheme.withAlpha(c,150)); }
    private void drawEye(GuiGraphics g,int x,int y,int c){ g.fill(x+1,y+4,x+11,y+6,c); g.fill(x+3,y+2,x+9,y+8,DiaryTheme.withAlpha(c,120)); g.fill(x+5,y+4,x+7,y+6,DiaryTheme.INK_BLACK); }
    private void drawControls(GuiGraphics g,int x,int y,int c){ g.fill(x+1,y+3,x+11,y+8,c); g.fill(x+2,y+2,x+5,y+3,c); g.fill(x+7,y+2,x+10,y+3,c); g.fill(x+3,y+5,x+5,y+7,DiaryTheme.PAPER); g.fill(x+8,y+5,x+10,y+7,DiaryTheme.PAPER); }
    private void drawLanguage(GuiGraphics g,int x,int y,int c){ g.fill(x+1,y+2,x+11,y+9,c); g.fill(x+2,y+3,x+10,y+4,DiaryTheme.PAPER); g.fill(x+3,y+5,x+8,y+6,DiaryTheme.PAPER); g.fill(x+3,y+7,x+9,y+8,DiaryTheme.withAlpha(DiaryTheme.PAPER,180)); }
    private void drawChat(GuiGraphics g,int x,int y,int c){ g.fill(x+1,y+2,x+11,y+8,c); g.fill(x+3,y+8,x+5,y+10,c); g.fill(x+3,y+4,x+9,y+5,DiaryTheme.PAPER); g.fill(x+3,y+6,x+7,y+7,DiaryTheme.PAPER); }
    private void drawPack(GuiGraphics g,int x,int y,int c){ g.fill(x+2,y+2,x+10,y+9,c); g.fill(x+1,y+4,x+9,y+10,DiaryTheme.withAlpha(c,130)); g.fill(x+4,y+3,x+8,y+4,DiaryTheme.PAPER); }
    private void drawAccess(GuiGraphics g,int x,int y,int c){ g.fill(x+5,y+1,x+7,y+3,c); g.fill(x+2,y+4,x+10,y+5,c); g.fill(x+5,y+5,x+7,y+10,c); g.fill(x+3,y+8,x+5,y+10,c); g.fill(x+7,y+8,x+9,y+10,c); }
    private void drawOnline(GuiGraphics g,int x,int y,int c){ g.fill(x+5,y+1,x+7,y+10,c); g.fill(x+1,y+4,x+11,y+6,c); g.fill(x+2,y+2,x+10,y+3,DiaryTheme.withAlpha(c,120)); g.fill(x+2,y+7,x+10,y+8,DiaryTheme.withAlpha(c,120)); }
    private void drawCredits(GuiGraphics g,int x,int y,int c){ g.fill(x+3,y+1,x+9,y+9,c); g.fill(x+2,y+2,x+10,y+8,DiaryTheme.withAlpha(c,100)); g.fill(x+5,y+3,x+7,y+6,DiaryTheme.PAPER); g.fill(x+5,y+7,x+7,y+8,DiaryTheme.PAPER); }

    @Override protected void updateWidgetNarration(NarrationElementOutput out){defaultButtonNarrationText(out);}
}
