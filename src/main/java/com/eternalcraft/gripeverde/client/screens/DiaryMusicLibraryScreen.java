package com.eternalcraft.gripeverde.client.screens;

import com.eternalcraft.gripeverde.client.audio.LocalMenuMusic;
import com.eternalcraft.gripeverde.client.audio.LocalMusicLibrary;
import com.eternalcraft.gripeverde.client.lore.Discoveries;
import com.eternalcraft.gripeverde.client.render.DiaryChrome;
import com.eternalcraft.gripeverde.client.render.PaperTexture;
import com.eternalcraft.gripeverde.client.render.QuarantineSceneRenderer;
import com.eternalcraft.gripeverde.client.widgets.DiaryButton;
import com.eternalcraft.gripeverde.client.widgets.DiaryTextField;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.List;

/** Paginated local library: no remote images, credentials or network operations in render/tick. */
public final class DiaryMusicLibraryScreen extends Screen {
    private final Screen parent;
    private DiaryTextField link;
    private DiaryButton add;
    private DiaryButton mode;
    private DiaryButton pause;
    private DiaryButton previous;
    private DiaryButton next;
    private DiaryButton pagePrevious;
    private DiaryButton pageNext;
    private final List<DiaryButton> trackButtons = new ArrayList<>();
    private final List<DiaryButton> mutations = new ArrayList<>();
    private List<LocalMusicLibrary.Track> displayed = List.of();
    private int page;
    private int perPage;
    private int x, y, w, h;

    public DiaryMusicLibraryScreen(Screen parent) {
        super(Component.literal("Local music"));
        this.parent = parent;
    }

    private static boolean en() { return Discoveries.isEnglish(); }
    private static String text(String es, String english) { return en() ? english : es; }
    private static Component label(String es, String english) { return Component.literal(text(es, english)); }

    @Override
    protected void init() {
        String savedLink = link == null ? "" : link.getValue();
        boolean focused = link == null || link.isFocused();
        mutations.clear();
        trackButtons.clear();
        w = Math.min(480, Math.max(180, width - 24));
        h = Math.min(360, Math.max(160, height - 16));
        x = (width - w) / 2;
        y = (height - h) / 2;
        var snapshot = LocalMenuMusic.library().snapshot();
        displayed = snapshot.tracks();
        perPage = Math.max(1, (h - 120) / 22);
        page = Math.max(0, Math.min(page, Math.max(0, (displayed.size() - 1) / perPage)));
        link = new DiaryTextField(font, x + 10, y + 36, w - 98, 20, label("Enlace HTTPS", "HTTPS link"));
        link.setMaxLength(2048);
        link.setHint(label("Pega un enlace HTTPS", "Paste an HTTPS link"));
        link.setValue(savedLink);
        addRenderableWidget(link);
        add = button(x + w - 82, y + 36, 72, text("Añadir", "Add"), this::requestImport);
        for (int row = 0; row < perPage && page * perPage + row < displayed.size(); row++) {
            var track = displayed.get(page * perPage + row);
            String title = DiaryChrome.fitText(font, track.title(), w - 72);
            DiaryButton play = button(x + 10, y + 62 + row * 22, w - 52, title, () -> LocalMenuMusic.play(track.id()));
            mutations.add(play);
            trackButtons.add(play);
            DiaryButton remove = button(x + w - 36, y + 62 + row * 22, 26, "X", () -> confirmRemove(track));
            mutations.add(remove);
        }
        int gap = 4;
        int cell = (w - 20 - gap * 3) / 4;
        int controlsY = y + h - 52;
        mode = button(x + 10, controlsY, cell, "", () -> {
            var state = LocalMenuMusic.library().snapshot();
            LocalMenuMusic.library().setMode(state.mode().next());
        });
        pause = button(x + 10 + cell + gap, controlsY, cell, "", LocalMenuMusic::togglePause);
        previous = button(x + 10 + (cell + gap) * 2, controlsY, cell, "<", () -> LocalMenuMusic.skip(-1));
        next = button(x + 10 + (cell + gap) * 3, controlsY, cell, ">", () -> LocalMenuMusic.skip(1));
        button(x + 10, y + h - 26, 52, text("Ayuda", "Help"), this::showHelp);
        button(x + 68, y + h - 26, Math.max(44, w - 138), text("Volver", "Back"), this::onClose);
        pagePrevious = button(x + w - 64, y + h - 26, 24, "<", () -> changePage(-1));
        pageNext = button(x + w - 36, y + h - 26, 26, ">", () -> changePage(1));
        if (focused) setInitialFocus(link);
        updateControls();
    }

    private DiaryButton button(int bx, int by, int bw, String title, Runnable action) {
        return addRenderableWidget(new DiaryButton(bx, by, bw, 20, Component.literal(title),
            DiaryButton.Icon.NONE, DiaryButton.Variant.SECONDARY, action));
    }

    private int lastPage() { return Math.max(0, (displayed.size() - 1) / perPage); }

    private void changePage(int direction) {
        int target = (int) Math.max(0L, Math.min((long) page + direction, lastPage()));
        if (target == page) return; // A boundary click must not reset focus/cursor.
        page = target;
        rebuildWidgets();
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double delta) {
        if (mouseX >= x + 10 && mouseX < x + w - 10 && mouseY >= y + 60 && mouseY < y + h - 56
                && Double.isFinite(delta) && delta != 0) {
            changePage(delta > 0 ? -1 : 1);
            return true;
        }
        return super.mouseScrolled(mouseX, mouseY, delta);
    }

    private void requestImport() {
        var library = LocalMenuMusic.library();
        var snapshot = library.snapshot();
        if (snapshot.busy()) {
            if (snapshot.status().equals("importing")) library.cancelImport();
            return;
        }
        // Add/Enter is the explicit download action; do not open another modal.
        library.importLink(link.getValue());
        updateControls();
    }

    private void confirmRemove(LocalMusicLibrary.Track track) {
        minecraft.setScreen(new DiaryConfirmScreen(accepted -> {
            if (accepted) {
                if (track.id().equals(LocalMenuMusic.currentId())) LocalMenuMusic.stop();
                LocalMenuMusic.library().remove(track.id());
            }
            minecraft.setScreen(this);
        }, label("Eliminar audio local", "Remove local audio"), Component.literal(track.title()), this));
    }

    private void showHelp() {
        minecraft.setScreen(new DiaryConfirmScreen(ignored -> minecraft.setScreen(this),
            label("Música por enlaces", "Music from links"),
            label("Mod / Local / Mezcla: cambia el modo con el botón inferior. Mezcla combina ambas listas, sin superponer canciones. Descarga solo contenido autorizado. Motor incluido para Windows 10/11 x64: no instales herramientas. Se prepara localmente al importar. Admite YouTube, SoundCloud y Bandcamp según disponibilidad; no Spotify/DRM. Ver docs/MUSICA_LOCAL.md.",
                "Mod / Local / Mixed: change mode with the bottom button. Mixed combines both lists without overlapping songs. Only download authorized content. Engine included for Windows 10/11 x64: no tools to install. Prepared locally on import. YouTube, SoundCloud and Bandcamp depend on availability; no Spotify/DRM. See docs/MUSICA_LOCAL.md."),
            label("Entendido", "OK"), label("Volver", "Back"), this));
    }

    private void updateControls() {
        var snapshot = LocalMenuMusic.library().snapshot();
        boolean downloading = snapshot.busy() && snapshot.status().equals("importing");
        add.setMessage(label(downloading ? "Cancelar" : "Añadir", downloading ? "Cancel" : "Add"));
        add.active = downloading || (!snapshot.busy() && !link.getValue().isBlank());
        link.setEditable(!snapshot.busy());
        mode.setMessage(switch (snapshot.mode()) {
            case MOD -> label("Mod", "Mod");
            case LOCAL -> label("Local", "Local");
            case MIXED -> label("Mezcla", "Mixed");
        });
        mode.active = !snapshot.busy();
        pause.setMessage(label(LocalMenuMusic.isPaused() ? "Repetir" : "Parar", LocalMenuMusic.isPaused() ? "Play" : "Stop"));
        pause.active = snapshot.enabled() && !snapshot.tracks().isEmpty();
        previous.active = pause.active;
        next.active = pause.active;
        pagePrevious.active = page > 0;
        pageNext.active = page < lastPage();
        for (DiaryButton mutation : mutations) mutation.active = !snapshot.busy();
        for (int i = 0; i < trackButtons.size(); i++) {
            var track = displayed.get(page * perPage + i);
            String prefix = track.id().equals(LocalMenuMusic.currentId()) && LocalMenuMusic.isPlaying() ? "> " : "";
            trackButtons.get(i).setMessage(Component.literal(DiaryChrome.fitText(font, prefix + track.title(), w - 72)));
        }
    }

    @Override
    public void tick() {
        super.tick();
        QuarantineSceneRenderer.tick(1f / 20f);
        link.tick();
        if (!LocalMenuMusic.library().snapshot().tracks().equals(displayed)) rebuildWidgets();
        updateControls();
    }

    @Override
    public boolean keyPressed(int key, int scan, int modifiers) {
        if ((key == GLFW.GLFW_KEY_ENTER || key == GLFW.GLFW_KEY_KP_ENTER) && link.isFocused()) {
            // Held/repeated Enter must not activate the button after it changes
            // from Add to Cancel. Cancelling requires the explicit button action.
            if (add.active && !LocalMenuMusic.library().snapshot().busy()) requestImport();
            return true;
        }
        if (!link.isFocused() && modifiers == 0) {
            if (key == GLFW.GLFW_KEY_PAGE_UP || key == GLFW.GLFW_KEY_PAGE_DOWN) {
                changePage(key == GLFW.GLFW_KEY_PAGE_UP ? -1 : 1);
                return true;
            }
            if (key == GLFW.GLFW_KEY_HOME || key == GLFW.GLFW_KEY_END) {
                changePage(key == GLFW.GLFW_KEY_HOME ? -page : lastPage() - page);
                return true;
            }
        }
        return super.keyPressed(key, scan, modifiers);
    }

    private static String status(String code) {
        return switch (code) {
            case "loading" -> text("Leyendo biblioteca…", "Loading library…");
            case "saving" -> text("Guardando…", "Saving…");
            case "importing" -> text("Preparando motor / descargando…", "Preparing engine / downloading…");
            case "imported" -> text("Añadida. Elige Local, Mezcla o una pista.", "Added. Choose Local, Mixed or a track.");
            case "cleanup_error" -> text("Queda un archivo por limpiar; cierra el juego y revisa permisos.", "A file could not be cleaned up; close the game and check permissions.");
            case "removed" -> text("Audio eliminado.", "Audio removed.");
            case "invalid_link" -> text("Pega un enlace HTTPS válido, sin credenciales.", "Paste a valid HTTPS link without credentials.");
            case "spotify" -> text("Spotify no ofrece descarga directa. Usa otra fuente autorizada.", "Spotify does not offer direct downloads. Use another authorized source.");
            case "unsupported" -> text("Fuentes: YouTube, SoundCloud y Bandcamp.", "Sources: YouTube, SoundCloud and Bandcamp.");
            case "missing_tools" -> text("No se pudo iniciar el motor incluido; revisa permisos/antivirus.", "Could not start the embedded engine; check permissions/antivirus.");
            case "unsupported_platform" -> text("Motor incluido solo para Windows x64 en esta build.", "This build includes the engine for Windows x64 only.");
            case "runtime_missing" -> text("Build incompleta: falta el motor incluido. Reinstala la candidata.", "Incomplete build: embedded engine missing. Reinstall the candidate.");
            case "runtime_error" -> text("No se pudo preparar/verificar el motor; revisa espacio y permisos.", "Could not prepare/verify the engine; check disk space and permissions.");
            case "full" -> text("Límite: 40 pistas. Elimina alguna antes de añadir.", "Limit: 40 tracks. Remove one before adding more.");
            case "cache_full" -> text("Caché llena (512 MiB). Elimina pistas.", "Cache full (512 MiB). Remove tracks.");
            case "too_large" -> text("Audio demasiado grande; máximo 32 MiB por pista.", "Audio too large; maximum 32 MiB per track.");
            case "timeout" -> text("Descarga detenida: superó cinco minutos.", "Download stopped: exceeded five minutes.");
            case "cancelled" -> text("Descarga cancelada.", "Download cancelled.");
            case "storage_error" -> text("Error de almacenamiento; revisa permisos y espacio libre.", "Storage error; check permissions and free space.");
            case "playback_error" -> text("No se pudo reproducir una pista. Revisa el audio/dispositivo.", "A track could not play. Check the audio/device.");
            case "import_failed" -> text("Falló: revisa enlace/conexión. Sin directos, DRM ni acceso privado.", "Failed: check link/connection. No live, DRM or private access.");
            default -> text("Local al menú · YouTube / SoundCloud / Bandcamp", "Local to menus · YouTube / SoundCloud / Bandcamp");
        };
    }

    private static String importStatus(LocalMusicLibrary.ImportProgress progress) {
        return switch (progress.stage()) {
            case "downloading" -> text("Descargando", "Downloading")
                + (progress.percent() >= 0 ? ": " + progress.percent() + "%" : "…");
            case "connecting" -> text("Conectando con la fuente…", "Connecting to source…");
            case "converting" -> text("Convirtiendo a Ogg…", "Converting to Ogg…");
            case "saving" -> text("Guardando canción…", "Saving track…");
            case "cancelling" -> text("Cancelando…", "Cancelling…");
            default -> text("Preparando motor incluido…", "Preparing included engine…");
        };
    }

    private void drawImportProgress(GuiGraphics graphics, LocalMusicLibrary.ImportProgress progress) {
        int barW = w - 20;
        graphics.fill(x + 10, y + 33, x + 10 + barW, y + 35, 0x506B5533);
        if (progress.percent() >= 0) {
            graphics.fill(x + 10, y + 33, x + 10 + barW * progress.percent() / 100, y + 35, 0xFF4A6139);
        } else {
            int segment = Math.max(8, barW / 4);
            int offset = (int) Math.floorMod(System.nanoTime() / 15_000_000L, barW - segment + 1);
            graphics.fill(x + 10 + offset, y + 33, x + 10 + offset + segment, y + 35, 0xFF4A6139);
        }
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        QuarantineSceneRenderer.renderDiaryBackground(graphics, width, height);
        DiaryChrome.drawPanelShadow(graphics, x, y, w, h);
        PaperTexture.drawTornSheet(graphics, x, y, w, h, PaperTexture.PaperKind.OFFICIAL);
        super.render(graphics, mouseX, mouseY, partialTick);
        var snapshot = LocalMenuMusic.library().snapshot();
        String title = text("Música", "Music") + "  " + snapshot.tracks().size() + "/40"
            + "  " + (page + 1) + "/" + Math.max(1, (displayed.size() + perPage - 1) / perPage);
        graphics.drawString(font, DiaryChrome.fitText(font, title, w - 20), x + 10, y + 8, DiaryChrome.INK_TITLE, false);
        String code = snapshot.status();
        if (!snapshot.busy() && snapshot.enabled() && List.of("ready", "imported", "removed", "cancelled").contains(code)
                && !LocalMenuMusic.playbackStatus().isEmpty()) code = LocalMenuMusic.playbackStatus();
        boolean importing = snapshot.busy() && snapshot.status().equals("importing");
        var progress = LocalMenuMusic.library().progress();
        String statusText = importing ? importStatus(progress) : status(code);
        graphics.drawString(font, DiaryChrome.fitText(font, statusText, w - 20), x + 10, y + 22, DiaryChrome.INK_SUBTITLE, false);
        if (importing) drawImportProgress(graphics, progress);
        if (displayed.isEmpty()) {
            graphics.drawString(font, DiaryChrome.fitText(font, text("Añade una canción con su enlace. Motor incluido.",
                "Add a song using its link. Engine included."), w - 20), x + 10, y + 66, DiaryChrome.INK_SUBTITLE, false);
        }
    }

    @Override
    public void onClose() {
        if (minecraft != null) minecraft.setScreen(parent);
    }
}
