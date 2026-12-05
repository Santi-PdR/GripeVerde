package com.eternalcraft.gripeverde.client.screens;

import com.eternalcraft.gripeverde.client.render.PaperButtons;
import com.eternalcraft.gripeverde.client.render.PaperTexture;
import com.eternalcraft.gripeverde.client.render.QuarantineSceneRenderer;
import com.eternalcraft.gripeverde.client.widgets.DiaryButton;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractSelectionList;
import net.minecraft.client.gui.screens.Screen;
import net.minecraftforge.client.gui.ModListScreen;

import java.util.ArrayList;
import java.util.List;

/**
 * v0.244.0: la lista de mods, leida en la casa.
 *
 * Forge trae su propia pantalla de mods -lista oscura, botones de siempre-. No
 * se reescribe: se le cambia el fondo por la escena de la noche, se le visten
 * los botones de papel y se les pone una hoja debajo para que no queden
 * colgando sobre la calle. Todo lo demas -busqueda, configuracion, enlaces- es
 * el de Forge, intacto.
 */
public class DiaryModListScreen extends ModListScreen {

    private final List<DiaryButton> dressed = new ArrayList<>();
    private AbstractSelectionList<?> list;
    private int itemHeight;

    public DiaryModListScreen(Screen parent) {
        super(parent);
    }

    // Forge ensancha init() a public en ModListScreen: el override tiene que
    // mantener ese acceso o el compilador lo rechaza.
    // v0.272.0: la hoja solo suena la primera vez que se abre, no al redimensionar.
    private boolean paperSoundDone = false;

    // v0.302.0: lo que el arsenal dice del mod bajo la mano, y donde empieza
    // el papel de los botones, para no escribir encima de ellos.
    private String hoveredModDesc = "";
    private Object hoveredEntry;
    private int footerTop = -1;
    private Object detailEntry;
    private net.minecraft.client.gui.Font detailFont;
    private String detailSource = "";
    private int detailWidth = -1;
    private final java.util.List<String> detailLines = new java.util.ArrayList<>();
    private int detailScroll, detailLeft, detailRight, detailTop, detailBottom;
    private boolean detailsActive, draggingDetails;
    private double detailsGrab;


    @Override
    public void init() {
        // v0.272.0: la hoja se abre con ruido de papel, una vez por apertura.
        if (!this.paperSoundDone) {
            this.paperSoundDone = true;
            try {
                com.eternalcraft.gripeverde.client.audio.UiSounds.open();
            } catch (Throwable ignored) {
            }
        }
        this.detailsActive = false;
        this.draggingDetails = false;
        super.init();
        // v0.255.0: la lista de Forge tambien pinta su fondo por cuadro; se le
        // apaga para que no tape la escena ni las fichas.
        this.list = findList();
        if (this.list != null) {
            try {
                this.list.setRenderBackground(false);
                this.list.setRenderTopAndBottom(false);
            } catch (Throwable ignored) {
            }
            this.itemHeight = readItemHeight(this.list);
        }
        this.dressed.clear();
        this.dressed.addAll(PaperButtons.dressAll(this));
        dressSearchBox();
    }

    /**
     * v0.266.0: el buscador de Forge pide las cosas a su manera; aca se le pone
     * el texto de la casa cuando esta vacio.
     */
    // v0.362.0: el campo de busqueda de Forge, para darle papel por detras.
    private net.minecraft.client.gui.components.EditBox searchBox;

    private void dressSearchBox() {
        this.searchBox = null;
        boolean en = com.eternalcraft.gripeverde.client.lore.Discoveries.isEnglish();
        String hint = en ? "search a mod" : "buscar un mod";
        try {
            for (var child : this.children()) {
                if (child instanceof net.minecraft.client.gui.components.EditBox box) {
                    box.setSuggestion(hint);
                    // v0.362.0: el buscador de Forge deja su caja negra y pasa a
                    // papel con tinta, como el de Mundos guardados.
                    com.eternalcraft.gripeverde.client.render.DiaryChrome.dressEditBox(box);
                    this.searchBox = box;
                    return;
                }
            }
        } catch (Throwable ignored) {
        }
    }

    /** v0.266.0: cuantas modificaciones lleva cargadas el juego. */
    private String modCount(boolean en) {
        try {
            int count = net.minecraftforge.fml.ModList.get().getMods().size();
            if (count <= 0) return "";
            return en ? count + " modifications loaded" : count + " modificaciones cargadas";
        } catch (Throwable ignored) {
            return "";
        }
    }

    /** v0.278.0: "Forge 47.4.20", dicho sin adornos. */
    private String forgeLine() {
        try {
            String v = net.minecraftforge.versions.forge.ForgeVersion.getVersion();
            if (v == null || v.isBlank()) return "";
            return "Forge " + v;
        } catch (Throwable ignored) {
            return "";
        }
    }

    private AbstractSelectionList<?> findList() {
        try {
            for (var child : this.children()) {
                if (child instanceof AbstractSelectionList<?> list) return list;
            }
        } catch (Throwable ignored) {
        }
        return null;
    }

    private static int readItemHeight(Object list) {
        // v0.391.0: el alto se mide en la propia lista. Si el campo viene con
        // otro nombre, antes quedaba en 0 y el arsenal se dejaba sin vestir: los
        // nombres de Forge se quedaban en blanco sobre el papel.
        int measured = com.eternalcraft.gripeverde.client.render.DiaryChrome.rowStepOf(list);
        if (measured > 0) return measured;
        try {
            for (Class<?> c = list.getClass(); c != null && c != Object.class; c = c.getSuperclass()) {
                for (java.lang.reflect.Field f : c.getDeclaredFields()) {
                    if (f.getType() != int.class) continue;
                    if (!f.getName().equals("itemHeight") && !f.getName().equals("f_93387_")) continue;
                    f.setAccessible(true);
                    return f.getInt(list);
                }
            }
        } catch (Throwable ignored) {
        }
        return 0;
    }

    /**
     * v0.265.0: el arsenal se lee en tinta. Forge escribe esos nombres en
     * blanco fijo y sobre papel claro no se veian; no se puede cambiar su
     * color, asi que se cubre el renglon con su recorte de papel y se vuelve a
     * escribir el nombre y la version en negro y sepia, en el mismo sitio.
     * Si el dato del mod no se puede leer, la fila se deja como estaba.
     */
    private void paintRowsInk(GuiGraphics g, int mouseX, int mouseY) {
        if (this.list == null || this.itemHeight <= 0) return;
        int left;
        int width;
        int top;
        int bottom;
        int count;
        try {
            left = this.list.getRowLeft();
            width = this.list.getRowWidth();
            top = this.list.getTop();
            bottom = this.list.getBottom();
            count = this.list.children().size();
        } catch (Throwable ignored) {
            return;
        }
        int scroll = 0;
        try {
            scroll = (int) this.list.getScrollAmount();
        } catch (Throwable ignored) {
        }
        Object selected = null;
        try {
            selected = this.list.getSelected();
        } catch (Throwable ignored) {
        }
        net.minecraft.client.gui.Font font = net.minecraft.client.Minecraft.getInstance().font;
        int clipRight = Math.min(left + width + 12, infoPanelLeft() - 6);
        if (clipRight <= left - 12 || bottom <= top) return;
        boolean scissored = false;
        try {
            g.enableScissor(left - 12, top, clipRight, bottom);
            scissored = true;
        } catch (Throwable ignored) {
        }
        // Never repaint without a viewport: the native rows remain usable.
        if (!scissored) return;
        try {
            for (int i = 0; i < count; i++) {
                // v0.391.0: la tira tapa el nombre blanco de Forge; si cae dos
                // pixeles corrida, el blanco asoma por el borde. Se pregunta a la
                // lista donde empieza la fila y, si no contesta, se sigue con la
                // cuenta de siempre.
                int measuredTop = com.eternalcraft.gripeverde.client.render.DiaryChrome
                    .rowTopOf(this.list, i);
                int rowTop = measuredTop != Integer.MIN_VALUE
                    ? measuredTop
                    : top + 2 - scroll + i * this.itemHeight;
                int rowBottom = rowTop + this.itemHeight - 2;
                if (rowBottom <= top) continue;
                if (rowTop >= bottom) break;
                Object entry;
                try {
                    entry = this.list.children().get(i);
                } catch (Throwable ignored) {
                    continue;
                }
                String[] info = modNameAndVersion(entry);
                if (info == null) continue;
                boolean chosen = entry == selected;
                boolean hovered = mouseX >= left && mouseX < left + width
                    && mouseX < infoPanelLeft() - 6
                    && mouseY >= Math.max(rowTop, top) && mouseY < Math.min(rowBottom, bottom);

                // v0.347.0: la tira de cada mod se salia cuatro pixeles por abajo y
                // se encimaba con la del renglon siguiente, dejando bandas mas
                // oscuras. Ahora ocupa exactamente su renglon, con un pixel de aire.
                // v0.378.0: el rectangulo de la lista se metia encima de la ficha
                // del mod. La tira se corta contra el canto de la hoja de la
                // descripcion, nunca mas alla.
                int slipLeft = left - 9;
                int hardRight = infoPanelLeft() - 6;
                int slipW = Math.min(width + 18, hardRight - slipLeft);
                if (slipW <= 0) continue;
                PaperTexture.drawTornSlip(g, slipLeft, rowTop - 1,
                    slipW, this.itemHeight - 1, 0xE6D2A6, 0x422810, chosen ? 255 : 232);
                if (chosen) {
                    g.fill(slipLeft, rowTop, slipLeft + 3, rowBottom, 0xFF8C2A1E);
                    com.eternalcraft.gripeverde.client.render.LedgerRowAccent.draw(g,
                        slipLeft + 4, rowTop, slipLeft + slipW - 1, rowBottom, top, bottom);
                }
                if (hovered) {
                    g.fill(slipLeft, rowTop, slipLeft + slipW, rowBottom, 0x1CF3E7C8);
                }

                if (hovered) {
                    this.hoveredModDesc = modDescription(entry);
                    this.hoveredEntry = entry;
                }
                String name = ellipsizeTo(font, info[0], Math.max(0, Math.min(width - 24, slipW - 18)));
                // v0.306.0: debajo del nombre, la version y el identificador del
                // mod, que es lo que se busca cuando algo falla.
                String id = modId(entry);
                String versionSrc = id.isEmpty() ? info[1] : info[1] + "  \u00b7  " + id;
                String version = ellipsizeTo(font, versionSrc, Math.max(0, Math.min(width - 24, slipW - 18)));
                g.drawString(font, name, left + 3, rowTop + 2, 0xFF1A1108, false);
                g.drawString(font, version, left + 3, rowTop + 2 + font.lineHeight, 0xFF6B5533, false);
            }
        } finally {
            try {
                g.flush();
            } finally {
                g.disableScissor();
            }
        }
    }

    private String ellipsizeTo(net.minecraft.client.gui.Font font, String text, int maxWidth){
        // v0.384.0: sin puntos suspensivos; la politica vive en un solo sitio.
        return com.eternalcraft.gripeverde.client.render.DiaryChrome.shorten(font, text, maxWidth);
    }

    /** Nombre y version del mod de una fila, leidos de la entrada de Forge. */
    private static String[] modNameAndVersion(Object entry) {
        try {
            Object info = entry.getClass().getMethod("getInfo").invoke(entry);
            if (info == null) return null;
            Object nameObj = info.getClass().getMethod("getDisplayName").invoke(info);
            Object verObj = info.getClass().getMethod("getVersion").invoke(info);
            String name = stripCodes(nameObj == null ? "" : nameObj.toString());
            String version = stripCodes(verObj == null ? "" : verObj.toString());
            if (name.isEmpty()) return null;
            return new String[] { name, version };
        } catch (Throwable ignored) {
            return null;
        }
    }

    /**
     * v0.309.0: Forge enseña la ficha del mod elegido en un panel negro con
     * letra blanca, que no es de la casa. Aqui se cubre ese panel con papel y se
     * escribe lo mismo en tinta: nombre, version e identificador, autores y las
     * primeras lineas de la descripcion.
     */
    /** v0.378.0: canto izquierdo de la hoja de la descripcion. */
    private int infoPanelLeft() {
        int fallback = this.width / 2 + 10;
        try {
            if (this.list == null) return fallback;
            int x = this.list.getRowLeft() + this.list.getRowWidth() + 10;
            if (x > this.width - 140) return fallback;
            return Math.max(60, x);
        } catch (Throwable ignored) {
            return fallback;
        }
    }

    private void drawInfoPage(GuiGraphics g) {
        this.detailsActive = false;
        if (this.list == null || this.footerTop <= 40) return;
        Object selected = resolveDetailEntry();
        if (selected != this.detailEntry) this.draggingDetails = false;
        // v0.369.0: el panel de Forge con la ficha del mod (fondo negro, letra
        // blanca) seguia viendose a la izquierda de la hoja, porque la hoja se
        // habia estrechado a 210 px. La lista de mods ocupa su columna fija, de
        // modo que la hoja puede ir del canto de la lista al borde de la
        // ventana sin quitarle nada: asi cubre el panel entero.
        int right = this.width - 8;
        int x = infoPanelLeft();
        int w = right - x;
        if (w < 80) return;
        int y = 24;
        // v0.378.0: el alto ya no depende solo del pie; si el pie esta alto, la
        // hoja baja hasta dejar aire sobre el, y si no, se queda en 320.
        int h = Math.min(320, this.footerTop - y - 8);
        if (h < 70) return;

        // v0.378.0: la hoja de LEDGER no puede ser lo unico que falle: si su
        // dibujo lanza, la ficha se quedaba con el panel negro de Forge detras
        // y sin una sola linea de tinta. Ahora hay relleno de respaldo.
        try {
            com.eternalcraft.gripeverde.client.render.PaperTexture.drawTornSheet(g, x, y, w, h,
                com.eternalcraft.gripeverde.client.render.PaperTexture.PaperKind.LEDGER);
        } catch (Throwable ignored) {
            g.fill(x, y, x + w, y + h, 0xFFE9DDC2);
            g.fill(x, y, x + w, y + 1, 0x2E6B5533);
            g.fill(x, y + h - 1, x + w, y + h, 0x2E6B5533);
        }

        if (selected == null) {
            // v0.378.0: sin mod bajo la mano la hoja sigue ahi, con una linea
            // que invita a elegir, en vez de dejar el panel negro a la vista.
            boolean en = com.eternalcraft.gripeverde.client.lore.Discoveries.isEnglish();
            g.drawString(this.font, ellipsizeTo(this.font,
                en ? "No mods in this view" : "Sin mods en esta vista", w - 20),
                x + 10, y + 10,
                com.eternalcraft.gripeverde.client.render.DiaryChrome.INK_FLAVOR, false);
            return;
        }

        Object info = null;
        try {
            info = selected.getClass().getMethod("getInfo").invoke(selected);
        } catch (Throwable ignored) {
        }
        String name = infoText(info, "getDisplayName");
        if (name.isEmpty()) name = "";
        String version = infoText(info, "getVersion");
        String id = infoText(info, "getModId");
        String authors = stripCodes(infoAuthors(id));
        String desc = stripCodes(infoText(info, "getDescription")).trim();

        int limit = w - 20;
        int ty = y + 10;
        String shownName = ellipsizeTo(this.font, name.isEmpty() ? id : name, limit);
        g.drawString(this.font, shownName, x + 10, ty, 0xFF1A1108, false);
        ty += 12;
        String line2 = version.isEmpty() ? id : (id.isEmpty() ? version : version + "  \u00b7  " + id);
        if (!line2.isEmpty()) {
            g.drawString(this.font, ellipsizeTo(this.font, line2, limit), x + 10, ty, 0xFF6B5533, false);
            ty += 12;
        }
        com.eternalcraft.gripeverde.client.render.DiaryChrome.drawInkDividerBetween(g,
            x + 10, x + w - 10, ty);
        ty += 6;
        int lineStep = this.font.lineHeight + 2;
        this.detailLeft = x + 10;
        this.detailRight = x + w - 10;
        this.detailTop = ty;
        this.detailBottom = y + h - 24;
        if (this.detailBottom - this.detailTop < lineStep) return;
        boolean en = com.eternalcraft.gripeverde.client.lore.Discoveries.isEnglish();
        String source = (name.equals(shownName) ? "" : name + "\n")
            + (id.isEmpty() ? "" : "ID: " + id + "\n")
            + (version.isEmpty() ? "" : (en ? "Version: " : "Versión: ") + version + "\n")
            + (authors.isEmpty() ? "" : (en ? "by " : "por ") + authors + "\n\n")
            + (desc.isEmpty() ? (en ? "No description supplied by this mod." : "Este mod no incluye descripción.") : desc);
        int textWidth = Math.max(1, w - 32);
        if (selected != this.detailEntry || this.detailFont != this.font || this.detailWidth != textWidth
                || !source.equals(this.detailSource)) {
            boolean changedEntry = selected != this.detailEntry;
            this.detailEntry = selected;
            this.detailFont = this.font;
            this.detailWidth = textWidth;
            this.detailSource = source;
            this.detailLines.clear();
            for (String paragraph : source.split("\\R", -1)) {
                if (paragraph.isBlank()) this.detailLines.add("");
                else this.detailLines.addAll(wrapText(this.font, paragraph, textWidth, Integer.MAX_VALUE));
            }
            if (changedEntry) this.detailScroll = 0;
            this.draggingDetails = false;
        }
        this.detailScroll = Math.max(0, Math.min(this.detailScroll, detailMaxScroll()));
        g.flush();
        g.enableScissor(this.detailLeft, this.detailTop, this.detailRight, this.detailBottom);
        try {
            for (int row = 0; row < detailVisibleLines() && row + this.detailScroll < this.detailLines.size(); row++) {
                g.drawString(this.font, this.detailLines.get(row + this.detailScroll), this.detailLeft,
                    this.detailTop + row * lineStep, 0xFF2A1C10, false);
            }
        } finally {
            try { g.flush(); } finally { g.disableScissor(); }
        }
        this.detailsActive = true;
        if (detailMaxScroll() > 0) {
            g.fill(this.detailRight - 3, this.detailTop, this.detailRight, this.detailBottom, 0x306B5533);
            int thumb = detailThumbTop();
            g.fill(this.detailRight - 3, thumb, this.detailRight, thumb + detailThumbHeight(),
                this.draggingDetails ? 0xFF78452D : 0xB06B5533);
        }
        String range = (this.detailLines.isEmpty() ? 0 : this.detailScroll + 1) + "-"
            + Math.min(this.detailLines.size(), this.detailScroll + detailVisibleLines()) + "/" + this.detailLines.size();
        g.drawString(this.font, ellipsizeTo(this.font, range, limit), x + 10,
            y + h - 15, 0xFF6B5533, false);
    }

    /** Never show the last hovered mod after a filter has removed it from this view. */
    private Object resolveDetailEntry() {
        if (this.list == null) return null;
        try {
            var entries = this.list.children();
            Object selected = this.list.getSelected();
            if (entries.contains(selected)) return selected;
            if (entries.contains(this.hoveredEntry)) return this.hoveredEntry;
            return entries.isEmpty() ? null : entries.get(0);
        } catch (RuntimeException unavailable) { return null; }
    }

    private int detailVisibleLines() {
        return Math.max(0, (this.detailBottom - this.detailTop) / (this.font.lineHeight + 2));
    }
    private int detailMaxScroll() { return Math.max(0, this.detailLines.size() - detailVisibleLines()); }
    private int detailThumbHeight() {
        int track = Math.max(0, this.detailBottom - this.detailTop);
        return Math.min(track, Math.max(8, track * detailVisibleLines() / Math.max(1, this.detailLines.size())));
    }
    private int detailThumbTop() {
        int travel = this.detailBottom - this.detailTop - detailThumbHeight();
        return this.detailTop + (detailMaxScroll() == 0 ? 0 : (int) ((long) travel * this.detailScroll / detailMaxScroll()));
    }
    private boolean overDetails(double mouseX, double mouseY) {
        return this.detailsActive && resolveDetailEntry() == this.detailEntry
            && Double.isFinite(mouseX) && Double.isFinite(mouseY)
            && mouseX >= this.detailLeft && mouseX < this.detailRight
            && mouseY >= this.detailTop && mouseY < this.detailBottom;
    }
    private void dragDetailsTo(double mouseY) {
        int travel = this.detailBottom - this.detailTop - detailThumbHeight();
        if (!Double.isFinite(mouseY) || travel <= 0) return;
        double fraction = Math.max(0, Math.min(1, (mouseY - this.detailsGrab - this.detailTop) / travel));
        this.detailScroll = (int) Math.round(fraction * detailMaxScroll());
    }
    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double delta) {
        if (!Double.isFinite(delta) || delta == 0 || !Double.isFinite(mouseX) || !Double.isFinite(mouseY)) return false;
        if (overDetails(mouseX, mouseY) && detailMaxScroll() > 0 && Double.isFinite(delta) && delta != 0) {
            this.detailScroll = (int) Math.max(0L, Math.min((long) this.detailScroll + (delta > 0 ? -3 : 3), detailMaxScroll()));
            return true;
        }
        return super.mouseScrolled(mouseX, mouseY, delta);
    }
    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        if (button == 0) this.draggingDetails = false;
        if (button == 0 && overDetails(mouseX, mouseY) && detailMaxScroll() > 0
                && mouseX >= this.detailRight - 7) {
            int thumb = detailThumbTop();
            this.detailsGrab = mouseY >= thumb && mouseY < thumb + detailThumbHeight()
                ? mouseY - thumb : detailThumbHeight() / 2.0;
            this.draggingDetails = true;
            dragDetailsTo(mouseY);
            return true;
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }
    @Override
    public boolean mouseDragged(double mouseX, double mouseY, int button, double dx, double dy) {
        if (!this.detailsActive || resolveDetailEntry() != this.detailEntry) this.draggingDetails = false;
        if (this.draggingDetails && button == 0 && resolveDetailEntry() == this.detailEntry) {
            dragDetailsTo(mouseY);
            return true;
        }
        return super.mouseDragged(mouseX, mouseY, button, dx, dy);
    }
    @Override
    public boolean mouseReleased(double mouseX, double mouseY, int button) {
        if (this.draggingDetails && button == 0) { this.draggingDetails = false; return true; }
        return super.mouseReleased(mouseX, mouseY, button);
    }
    @Override
    public void removed() {
        this.draggingDetails = false;
        this.detailsActive = false;
        super.removed();
    }

    /**
     * v0.364.0: dobla el texto por palabras al ancho dado, hasta `maxLines`
     * renglones. El ultimo renglon se recorta con puntos suspensivos si aun
     * queda texto por mostrar.
     */
    private java.util.List<String> wrapText(net.minecraft.client.gui.Font font, String text,
                                           int maxWidth, int maxLines) {
        java.util.List<String> out = new java.util.ArrayList<>();
        if (text == null || text.isEmpty() || maxLines <= 0 || maxWidth <= 0) return out;
        String rest = text;
        while (!rest.isEmpty() && out.size() < maxLines) {
            if (font.width(rest) <= maxWidth) {
                out.add(rest);
                return out;
            }
            boolean last = out.size() == maxLines - 1;
            int cut = rest.length();
            while (cut > 0 && font.width(rest.substring(0, cut)) > maxWidth) {
                cut = rest.offsetByCodePoints(cut, -1);
            }
            if (cut <= 0) return out;
            int space = rest.lastIndexOf(' ', cut);
            if (space > 0) cut = space;
            String piece = rest.substring(0, cut).trim();
            rest = rest.substring(Math.min(rest.length(), cut)).trim();
            if (last && !rest.isEmpty()) {
                piece = ellipsizeTo(font, piece + "\u2026", maxWidth);
                rest = "";
            }
            if (!piece.isEmpty()) out.add(piece);
        }
        return out;
    }

    private static String infoText(Object info, String method) {
        if (info == null) return "";
        try {
            Object v = info.getClass().getMethod(method).invoke(info);
            return v == null ? "" : stripCodes(v.toString());
        } catch (Throwable ignored) {
            return "";
        }
    }

    private String infoAuthors(String modId) {
        try {
            if (modId.isEmpty()) return "";
            var container = net.minecraftforge.fml.ModList.get().getModContainerById(modId);
            if (container.isEmpty()) return "";
            var info = container.get().getModInfo();
            Object authors = info.getClass().getMethod("getAuthors").invoke(info);
            return authors == null ? "" : authors.toString();
        } catch (Throwable ignored) {
            return "";
        }
    }

    /** v0.306.0: el identificador del mod, si la entrada lo trae. */
    private static String modId(Object entry) {
        try {
            Object info = entry.getClass().getMethod("getInfo").invoke(entry);
            if (info == null) return "";
            Object id = info.getClass().getMethod("getModId").invoke(info);
            return id == null ? "" : stripCodes(id.toString());
        } catch (Throwable ignored) {
            return "";
        }
    }

    /** v0.302.0: la primera linea de la descripcion del mod, si la trae. */
    private static String modDescription(Object entry) {
        try {
            Object info = entry.getClass().getMethod("getInfo").invoke(entry);
            if (info == null) return "";
            Object desc = info.getClass().getMethod("getDescription").invoke(info);
            if (desc == null) return "";
            String text = stripCodes(desc.toString()).replace('\n', ' ').trim();
            while (text.contains("  ")) text = text.replace("  ", " ");
            return text;
        } catch (Throwable ignored) {
            return "";
        }
    }

    /** Quita los codigos de formato (el caracter 167 y lo que le sigue). */
    private static String stripCodes(String s) {
        if (s == null) return "";
        StringBuilder sb = new StringBuilder(s.length());
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == 167) {
                i++;
                continue;
            }
            sb.append(c);
        }
        return sb.toString();
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partial) {
        try {
            QuarantineSceneRenderer.renderDiaryBackground(g, this.width, this.height);
        } catch (Throwable ignored) {
        }
        drawFooterPaper(g);
        // v0.362.0: el papelito del buscador va antes de que Forge lo dibuje.
        if (this.searchBox != null) {
            try {
                com.eternalcraft.gripeverde.client.render.DiaryChrome
                    .paperBehindEditBox(g, this.searchBox);
            } catch (Throwable ignored) {
            }
        }
        super.render(g, mouseX, mouseY, partial);
        // v0.377.0: Forge rotula el buscador con un "Buscar" en blanco que sobre
        // el papel no se lee. Se limpia la franja alrededor de la caja -despues
        // de que Forge escriba- y se reescribe el rotulo y la caja en tinta.
        if (this.searchBox != null) {
            try {
                int bx = this.searchBox.getX();
                int by = this.searchBox.getY();
                int bw2 = this.searchBox.getWidth();
                int bh2 = this.searchBox.getHeight();
                int x1 = Math.max(0, bx - 74);
                int x2 = Math.min(this.width, bx + bw2 + 4);
                int y1 = Math.max(0, by - 12);
                int y2 = Math.min(this.height, by + bh2 + 3);
                if (x2 - x1 > 40 && y2 - y1 > 10) {
                    g.fill(x1, y1, x2, y2,
                        com.eternalcraft.gripeverde.client.render.DiaryTheme
                            .withAlpha(com.eternalcraft.gripeverde.client.render.PaperTexture
                                .paperColor(com.eternalcraft.gripeverde.client.render.PaperTexture
                                    .PaperKind.OFFICIAL), 250));
                    boolean en = com.eternalcraft.gripeverde.client.lore.Discoveries.isEnglish();
                    g.drawString(this.font, en ? "SEARCH" : "BUSCAR",
                        x1 + 4, by + 2, 0x8A6B45, false);
                    com.eternalcraft.gripeverde.client.render.DiaryChrome
                        .paperBehindEditBox(g, this.searchBox);
                    this.searchBox.render(g, mouseX, mouseY, partial);
                }
            } catch (Throwable ignored) {
            }
        }
        // v0.266.0: el recuento, arriba a la derecha de la hoja.
        try {
            boolean en = com.eternalcraft.gripeverde.client.lore.Discoveries.isEnglish();
            String count = modCount(en);
            if (!count.isEmpty() && this.width >= 420) {
                String cut = ellipsizeTo(this.font, count, Math.max(80, this.width / 3));
                int cw = this.font.width(cut);
                g.drawString(this.font, cut, this.width - 12 - cw, 6,
                    com.eternalcraft.gripeverde.client.render.DiaryChrome.INK_FLAVOR, false);
            }
            // v0.278.0: debajo, sobre que andamio esta montado el arsenal.
            if (this.width >= 420) {
                String forge = forgeLine();
                if (!forge.isEmpty()) {
                    String cut2 = ellipsizeTo(this.font, forge, Math.max(80, this.width / 3));
                    int fw = this.font.width(cut2);
                    g.drawString(this.font, cut2, this.width - 12 - fw, 17,
                        com.eternalcraft.gripeverde.client.render.DiaryChrome.INK_FLAVOR, false);
                }
            }
            // v0.278.0: la chapa del registro, en el margen izquierdo.
            // v0.301.0: la chapa caia sobre los botones A-Z del arsenal; se
            // corre al filo y se queda sola arriba.
            // v0.378.0: la chapa caia sobre el buscador y se iba fuera de la
            // ventana por arriba y por la izquierda. Baja al canto izquierdo.
            // v0.380.0: y, si ahi abajo hay una ficha de la casa, se calla: mas
            // vale una hoja sin chapa que una chapa pisando un boton.
            int tagY = this.height - 40;
            int tagX = 4;
            boolean tagFits = true;
            for (com.eternalcraft.gripeverde.client.widgets.DiaryButton b : this.dressed) {
                if (!b.visible) continue;
                if (b.getX() < tagX + 64 && b.getX() + b.getWidth() > tagX
                        && b.getY() < tagY + 16 && b.getY() + b.getHeight() > tagY) {
                    tagFits = false;
                    break;
                }
            }
            if (tagFits) {
                com.eternalcraft.gripeverde.client.render.DiaryChrome.drawRegistryTagLeft(
                    g, tagX, tagY, "REG. XVII");
            }
            // v0.278.0: el pie de la hoja recuerda como se sale.
            if (this.height >= 200) {
                // v0.301.0: el aviso de salida pisaba el boton de la carpeta de
                // mods; se va al margen derecho del pie.
                // v0.347.0: el aviso se pegaba al canto roto del pie; sube un
                // poco y exige ancho para no meterse en las fichas.
                String hint = en ? "Esc goes back" : "Esc vuelve";
                int hw = this.font.width(hint);
                if (this.width >= 320 && this.width - 12 - hw > 12) {
                    g.drawString(this.font, hint, this.width - 12 - hw, this.height - 16,
                        com.eternalcraft.gripeverde.client.render.DiaryChrome.INK_FLAVOR, false);
                }
            }
        } catch (Throwable ignored) {
        }
        // v0.265.0: la tinta va despues de Forge, para tapar su letra blanca.
        this.hoveredModDesc = "";
        this.hoveredEntry = null;
        paintRowsInk(g, mouseX, mouseY);
        // v0.309.0: la ficha del mod elegido, sobre papel, en vez del panel negro.
        try {
            drawInfoPage(g);
        } catch (Throwable ignored) {
        }
        // v0.302.0: lo que es ese mod, en una linea sobre el papel de los botones.
        try {
            if (!this.hoveredModDesc.isEmpty() && this.footerTop > 40) {
                // v0.368.0: la descripcion del mod bajo la mano va en dos
                // renglones doblados por palabra. Antes se cortaba en uno solo y
                // se perdia la mitad de lo que el mod cuenta de si mismo.
                int limit = Math.max(80, this.width - 80);
                java.util.List<String> lines = wrapText(this.font, this.hoveredModDesc, limit, 2);
                int y = this.footerTop - 12 - (lines.size() - 1) * 10;
                if (y > 16) {
                    for (String line : lines) {
                        int cw = this.font.width(line);
                        g.drawString(this.font, line, (this.width - cw) / 2, y,
                            com.eternalcraft.gripeverde.client.render.DiaryChrome.INK_SUBTITLE, false);
                        y += 10;
                    }
                }
            }
        } catch (Throwable ignored) {
        }
    }

    /** Hoja bajo el grupo de botones, calculada del alto real que les dio Forge. */
    private void drawFooterPaper(GuiGraphics g) {
        if (this.dressed.isEmpty()) return;
        int left = Integer.MAX_VALUE;
        int right = Integer.MIN_VALUE;
        int top = Integer.MAX_VALUE;
        int bottom = Integer.MIN_VALUE;
        for (DiaryButton button : this.dressed) {
            left = Math.min(left, button.getX());
            right = Math.max(right, button.getX() + button.getWidth());
            top = Math.min(top, button.getY());
            bottom = Math.max(bottom, button.getY() + button.getHeight());
        }
        if (right <= left || bottom <= top) return;
        int x = Math.max(-2, left - 10);
        int y = Math.max(0, top - 8);
        int w = Math.min(this.width + 2, right + 10) - x;
        int h = Math.min(this.height + 6, bottom + 10) - y;
        if (w < 24 || h < 16) return;
        this.footerTop = y;
        PaperTexture.drawTornSheet(g, x, y, w, h, PaperTexture.PaperKind.OFFICIAL);
        // v0.278.0: folio del arsenal, en la esquina del pie.
        try {
            if (h >= 24) {
                boolean en = com.eternalcraft.gripeverde.client.lore.Discoveries.isEnglish();
                String folio = en ? "sheet 1" : "hoja 1";
                int fw = this.font.width(folio);
                if (x + w - fw - 8 > x + 4) {
                    // v0.302.0: el folio caia sobre el boton de la carpeta; se
                    // sube al filo superior del papel.
                    g.drawString(this.font, folio, x + w - fw - 8, y + 3,
                        com.eternalcraft.gripeverde.client.render.DiaryChrome.INK_FLAVOR, false);
                }
            }
        } catch (Throwable ignored) {
        }
    }

    @Override
    public void onClose() {
        // v0.268.0: el arsenal tambien se cierra con ruido de puerta.
        try {
            com.eternalcraft.gripeverde.client.audio.UiSounds.back();
        } catch (Throwable ignored) {
        }
        super.onClose();
    }

    @Override
    public void renderBackground(GuiGraphics g) {
        // La escena de la casa hace de fondo.
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
