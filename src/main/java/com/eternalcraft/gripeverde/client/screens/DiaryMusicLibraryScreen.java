package com.eternalcraft.gripeverde.client.screens;

import com.eternalcraft.gripeverde.client.audio.LocalMenuMusic;
import com.eternalcraft.gripeverde.client.audio.LocalMusicLibrary;
import com.eternalcraft.gripeverde.client.audio.MusicLibraryView;
import com.eternalcraft.gripeverde.client.lore.Discoveries;
import com.eternalcraft.gripeverde.client.render.DiaryChrome;
import com.eternalcraft.gripeverde.client.render.PaperTexture;
import com.eternalcraft.gripeverde.client.render.PlaybackSeal;
import com.eternalcraft.gripeverde.client.audio.UiSounds;
import com.eternalcraft.gripeverde.client.render.QuarantineSceneRenderer;
import com.eternalcraft.gripeverde.client.util.MotionPolicy;
import com.eternalcraft.gripeverde.client.widgets.DiaryButton;
import com.eternalcraft.gripeverde.client.widgets.DiaryTextField;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.List;

/** Paginated local library: no remote images, credentials or network operations in render/tick. */
public final class DiaryMusicLibraryScreen extends Screen {
    private final Screen parent;
    private DiaryTextField link;
    private DiaryTextField search;
    private String query = "";
    private boolean favoritesOnly;
    private MusicLibraryView.Sort sort = MusicLibraryView.Sort.IMPORTED;
    private List<LocalMusicLibrary.Track> sourceTracks = List.of();
    private DiaryButton add;
    private DiaryButton paste;
    private DiaryButton clearSearch;
    private String clipboardStatus;
    private int clipboardNoticeTicks;
    private DiaryButton mode;
    private DiaryButton pause;
    private DiaryButton previous;
    private DiaryButton next;
    private DiaryButton pagePrevious;
    private DiaryButton pageNext;
    private DiaryButton nowPlaying;
    private String playbackTooltip = "";
    private String modeTooltip = "";
    private String feedbackStatus;
    private float recordTurns;
    private DiaryButton emptyAction;
    private Boolean cancelImportHint;
    private int rowsTop = 84;
    private int viewWidth, viewHeight;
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
        boolean queryChanged = search != null && !search.getValue().equals(query);
        if (queryChanged) page = 0;
        String anchor = null;
        if (!queryChanged && (width != viewWidth || height != viewHeight) && perPage > 0
                && page * perPage < displayed.size()) anchor = displayed.get(page * perPage).id();
        viewWidth = width;
        viewHeight = height;
        var savedLink = link == null ? null : link.snapshotEditingState();
        var savedSearch = search == null ? null : search.snapshotEditingState();
        boolean focused = link == null || link.isFocused();
        boolean searchFocused = search != null && search.isFocused();
        if (search != null) query = search.getValue();
        mutations.clear();
        trackButtons.clear();
        w = Math.min(480, Math.max(180, width - 24));
        h = Math.min(360, Math.max(160, height - 16));
        x = (width - w) / 2;
        y = (height - h) / 2;
        var snapshot = LocalMenuMusic.library().snapshot();
        sourceTracks = snapshot.tracks();
        if (feedbackStatus == null) feedbackStatus = snapshot.status();
        displayed = MusicLibraryView.select(sourceTracks, query, sort, favoritesOnly);
        rowsTop = h >= 220 ? 108 : 84;
        perPage = Math.max(1, (h - rowsTop - 60) / 22);
        if (anchor != null) {
            for (int i = 0; i < displayed.size(); i++) if (anchor.equals(displayed.get(i).id())) page = i / perPage;
        }
        page = Math.max(0, Math.min(page, Math.max(0, (displayed.size() - 1) / perPage)));
        boolean pasteFits = w >= 260;
        link = new DiaryTextField(font, x + 10, y + 36, w - 98 - (pasteFits ? 48 : 0), 20, label("Enlace HTTPS", "HTTPS link"));
        link.setMaxLength(2048);
        link.setHint(label("Pega un enlace HTTPS", "Paste an HTTPS link"));
        link.restoreEditingState(savedLink);
        addRenderableWidget(link);
        paste = pasteFits ? button(x + w - 130, y + 36, 42, text("Pegar", "Paste"), this::pasteLink) : null;
        if (paste != null) paste.setTooltip(Tooltip.create(label(
            "Pegar un enlace compatible del portapapeles. No inicia la descarga.",
            "Paste a supported link from the clipboard. Does not start a download.")));
        add = button(x + w - 82, y + 36, 72, text("Añadir", "Add"), this::requestImport);
        search = new DiaryTextField(font, x + 10, y + 60, w - 118, 20, label("Buscar canciones", "Search tracks"));
        search.setMaxLength(120);
        search.setHint(label("Buscar…", "Search…"));
        search.setValue(query);
        search.restoreEditingState(savedSearch);
        addRenderableWidget(search);
        clearSearch = button(x + w - 104, y + 60, 24, "X", this::clearFilters);
        clearSearch.setTooltip(Tooltip.create(label("Limpiar búsqueda y favoritos", "Clear search and favorites")));
        var sortButton = button(x + w - 76, y + 60, 36, switch (sort) {
            case IMPORTED -> "1..";
            case TITLE -> "A-Z";
            case RECENT -> "N↓";
        }, () -> { sort = sort.next(); refreshView(); });
        String orderName = switch (sort) {
            case IMPORTED -> text("importación", "imported");
            case TITLE -> text("título A-Z", "title A-Z");
            case RECENT -> text("más recientes primero", "newest first");
        };
        sortButton.setTooltip(Tooltip.create(Component.literal(text("Orden actual: ", "Current sort: ")
            + orderName + text(" · Clic: cambiar orden", " · Click: change sort"))));
        var favorites = button(x + w - 36, y + 60, 26, favoritesOnly ? "★" : "☆", () -> { favoritesOnly = !favoritesOnly; refreshView(); });
        favorites.setTooltip(Tooltip.create(Component.literal(text("Solo favoritos: ", "Favorites only: ")
            + (favoritesOnly ? "ON" : "OFF") + " · " + sourceTracks.stream().filter(LocalMusicLibrary.Track::favorite).count()
            + "/" + sourceTracks.size())));
        nowPlaying = rowsTop > 84 ? button(x + 36, y + 84, w - 46, "", this::focusPlaying) : null;
        playbackTooltip = "";
        modeTooltip = "";
        cancelImportHint = null;
        emptyAction = null;
        if (displayed.isEmpty()) {
            boolean emptyLibrary = sourceTracks.isEmpty();
            emptyAction = button(x + 10, y + rowsTop, w - 20,
                emptyLibrary ? text("Añadir canción", "Add a track") : text("Limpiar filtros", "Clear filters"),
                emptyLibrary ? () -> setInitialFocus(link) : this::clearFilters);
            emptyAction.setTooltip(Tooltip.create(label(
                emptyLibrary ? "Pega un enlace HTTPS arriba y pulsa Añadir. Motor incluido." : "Sin coincidencias: limpiar búsqueda y favoritos, sin borrar canciones.",
                emptyLibrary ? "Paste an HTTPS link above and press Add. Engine included." : "No matches: clear search and favorites without deleting tracks.")));
        }
        for (int row = 0; row < perPage && page * perPage + row < displayed.size(); row++) {
            var track = displayed.get(page * perPage + row);
            String title = DiaryChrome.fitText(font, track.title(), w - 126);
            DiaryButton play = button(x + 10, y + rowsTop + row * 22, w - 112, title, () -> { if (editableTrack(track.id())) LocalMenuMusic.play(track.id()); });
            play.setTooltip(Tooltip.create(Component.literal(track.title())));
            mutations.add(play);
            trackButtons.add(play);
            var star = button(x + w - 96, y + rowsTop + row * 22, 24, track.favorite() ? "★" : "☆", () -> { if (editableTrack(track.id())) LocalMenuMusic.library().toggleFavorite(track.id()); });
            star.setTooltip(Tooltip.create(Component.literal((track.favorite() ? text("Quitar favorito: ", "Unfavorite: ")
                : text("Marcar favorito: ", "Favorite: ")) + track.title())));
            mutations.add(star);
            var rename = button(x + w - 68, y + rowsTop + row * 22, 28, "…", () -> showTrackTools(track.id()));
            rename.setTooltip(Tooltip.create(Component.literal(text("Acciones de pista: ", "Track actions: ") + track.title())));
            mutations.add(rename);
            DiaryButton remove = button(x + w - 36, y + rowsTop + row * 22, 26, "X", () -> confirmRemove(track));
            remove.setTooltip(Tooltip.create(Component.literal(text("Eliminar audio local: ", "Remove local audio: ") + track.title())));
            mutations.add(remove);
        }
        int gap = 4;
        int cell = (w - 20 - gap * 3) / 4;
        int controlsY = y + h - 52;
        mode = button(x + 10, controlsY, cell, "", () -> {
            var state = LocalMenuMusic.library().snapshot();
            LocalMenuMusic.library().setMode(state.mode().next());
        });
        pause = button(x + 10 + cell + gap, controlsY, cell, "", this::togglePlayback);
        previous = button(x + 10 + (cell + gap) * 2, controlsY, cell, "<", () -> skipTrack(-1));
        next = button(x + 10 + (cell + gap) * 3, controlsY, cell, ">", () -> skipTrack(1));
        button(x + 10, y + h - 26, 52, text("Más", "More"), this::showTools);
        button(x + 68, y + h - 26, Math.max(44, w - 138), text("Volver", "Back"), this::onClose);
        pagePrevious = button(x + w - 64, y + h - 26, 24, "<", () -> changePage(-1));
        pageNext = button(x + w - 36, y + h - 26, 26, ">", () -> changePage(1));
        String pages = text("Página ", "Page ") + (page + 1) + "/" + (lastPage() + 1);
        pagePrevious.setTooltip(Tooltip.create(Component.literal(text("Anterior · ", "Previous · ") + pages)));
        pageNext.setTooltip(Tooltip.create(Component.literal(text("Siguiente · ", "Next · ") + pages)));
        previous.setTooltip(Tooltip.create(label("Pista anterior", "Previous track")));
        next.setTooltip(Tooltip.create(label("Pista siguiente", "Next track")));
        if (searchFocused) setInitialFocus(search);
        else if (focused) setInitialFocus(link);
        updateControls();
    }

    private DiaryButton button(int bx, int by, int bw, String title, Runnable action) {
        return addRenderableWidget(new DiaryButton(bx, by, bw, 20, Component.literal(title),
            DiaryButton.Icon.NONE, DiaryButton.Variant.SECONDARY, action));
    }

    private boolean canControlPlayback() {
        return LocalMenuMusic.library().snapshot().enabled() && LocalMenuMusic.trackCount() > 0;
    }

    private boolean isCurrentLocalTrack(String id) {
        return LocalMenuMusic.library().snapshot().enabled()
            && (LocalMenuMusic.isPlaying() || LocalMenuMusic.isPaused())
            && !LocalMenuMusic.currentIsBundled() && id.equals(LocalMenuMusic.currentId());
    }

    private boolean canLocatePlaying() {
        String id = LocalMenuMusic.currentId();
        return id != null && isCurrentLocalTrack(id) && findTrack(id) != null;
    }

    private boolean hasCurrentPlayback() {
        return canLocatePlaying() || (LocalMenuMusic.library().snapshot().mode() == LocalMusicLibrary.Mode.MIXED
            && LocalMenuMusic.currentIsBundled() && (LocalMenuMusic.isPlaying() || LocalMenuMusic.isPaused()));
    }

    private void skipTrack(int direction) {
        if (canControlPlayback()) LocalMenuMusic.skip(direction);
    }

    private void togglePlayback() {
        if (!canControlPlayback()) return;
        if (!LocalMenuMusic.isPlaying() && !LocalMenuMusic.isPaused()) LocalMenuMusic.retryPlayback();
        else LocalMenuMusic.togglePause();
    }

    private void refreshView() { query = search.getValue(); page = 0; rebuildWidgets(); }

    private void clearFilters() {
        favoritesOnly = false;
        search.setValue("");
        refreshView();
    }

    private String nowPlayingText() {
        if (!LocalMenuMusic.library().snapshot().enabled()) {
            return text("Modo Mod · elige Local o Mezcla para controlar la cola", "Mod mode · choose Local or Mixed to control the queue");
        }
        if (!hasCurrentPlayback()) {
            return text("Sin reproducción · ", "Not playing · ") + LocalMenuMusic.trackCount() + text(" en cola", " queued");
        }
        return text(LocalMenuMusic.isPaused() ? "Pausa" : "Suena", LocalMenuMusic.isPaused() ? "Paused" : "Playing")
            + " · " + (LocalMenuMusic.currentIsBundled() ? "Mod" : "Local")
            + (LocalMenuMusic.isPlaying() ? " · " + MusicLibraryView.clock(LocalMenuMusic.elapsedSeconds()) : "")
            + " · " + LocalMenuMusic.currentTitle();
    }

    public void focusPlaying() {
        if (!canLocatePlaying()) return;
        query = "";
        favoritesOnly = false;
        if (search != null) search.setValue("");
        var tracks = MusicLibraryView.select(LocalMenuMusic.library().snapshot().tracks(), "", sort, false);
        page = 0;
        for (int i = 0; i < tracks.size(); i++) if (tracks.get(i).id().equals(LocalMenuMusic.currentId())) page = i / Math.max(1, perPage);
        rebuildWidgets();
    }

    private int lastPage() { return Math.max(0, (displayed.size() - 1) / perPage); }

    private void changePage(int direction) {
        // An edit may arrive between client ticks. Show its first result page
        // before applying navigation based on the old, unfiltered collection.
        if (search != null && !search.getValue().equals(query)) {
            refreshView();
            return;
        }
        int target = (int) Math.max(0L, Math.min((long) page + direction, lastPage()));
        if (target == page) return; // A boundary click must not reset focus/cursor.
        page = target;
        rebuildWidgets();
        try { UiSounds.tab(); }
        catch (RuntimeException unavailable) { /* Feedback cannot undo a page turn. */ }
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double delta) {
        if (!Double.isFinite(mouseX) || !Double.isFinite(mouseY) || !Double.isFinite(delta) || delta == 0) return false;
        if (mouseX >= x + 10 && mouseX < x + w - 10 && mouseY >= y + rowsTop - 2 && mouseY < y + h - 56
                && Double.isFinite(delta) && delta != 0) {
            changePage(delta > 0 ? -1 : 1);
            return true;
        }
        return super.mouseScrolled(mouseX, mouseY, delta);
    }

    private void pasteLink() {
        if (LocalMenuMusic.library().snapshot().busy()) return;
        try {
            // Clipboard is deliberately read only after this explicit button action.
            String raw = minecraft.keyboardHandler.getClipboard();
            if (raw == null || raw.isBlank()) throw new IllegalArgumentException("empty_clipboard");
            if (raw.length() > 2048) throw new IllegalArgumentException("clipboard_too_long");
            var uri = LocalMusicLibrary.validateLink(raw.strip());
            link.setValue(uri.toString());
            setInitialFocus(link);
            clipboardStatus = "link_pasted";
        } catch (IllegalArgumentException invalid) {
            String reason = invalid.getMessage();
            clipboardStatus = List.of("empty_clipboard", "clipboard_too_long", "invalid_link", "spotify", "unsupported")
                .contains(reason == null ? "" : reason) ? reason : "invalid_link";
            UiSounds.error();
        } catch (RuntimeException unavailable) {
            clipboardStatus = "clipboard_unavailable";
            UiSounds.error();
        }
        clipboardNoticeTicks = 60;
        updateControls();
    }

    private void requestImport() {
        clipboardNoticeTicks = 0;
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
            var library = LocalMenuMusic.library();
            if (accepted && !library.snapshot().busy()
                    && library.snapshot().tracks().stream().anyMatch(t -> t.id().equals(track.id()))) {
                if (track.id().equals(LocalMenuMusic.currentId())) LocalMenuMusic.stop();
                LocalMenuMusic.library().remove(track.id());
            }
            minecraft.setScreen(this);
        }, label("Eliminar audio local", "Remove local audio"), Component.literal(track.title()), this, true));
    }

    private LocalMusicLibrary.Track findTrack(String id) {
        return LocalMenuMusic.library().snapshot().tracks().stream().filter(t -> t.id().equals(id)).findFirst().orElse(null);
    }
    private boolean editableTrack(String id) {
        return !LocalMenuMusic.library().snapshot().busy() && findTrack(id) != null;
    }
    private void copyTrackTitle(String id) {
        var track = findTrack(id);
        if (track == null || minecraft == null) return;
        try {
            minecraft.keyboardHandler.setClipboard(MusicLibraryView.exportTitles(List.of(track)));
            clipboardStatus = "title_copied";
        } catch (RuntimeException unavailable) {
            clipboardStatus = "clipboard_unavailable";
        }
        clipboardNoticeTicks = 60;
        minecraft.setScreen(this);
    }
    private void locateTrack(String id) {
        if (id == null || findTrack(id) == null) return;
        query = "";
        favoritesOnly = false;
        if (search != null) search.setValue("");
        var tracks = MusicLibraryView.select(LocalMenuMusic.library().snapshot().tracks(), "", sort, false);
        page = 0;
        for (int i = 0; i < tracks.size(); i++) if (id.equals(tracks.get(i).id())) page = i / Math.max(1, perPage);
        rebuildWidgets();
    }
    private String trackInformation(String id) {
        var track = findTrack(id);
        if (track == null) return text("Esta pista ya no está en la biblioteca.", "This track is no longer in the library.");
        var tracks = LocalMenuMusic.library().snapshot().tracks();
        return text("Título local: ", "Local title: ") + track.title()
            + "\n\nID: " + track.id()
            + "\n" + text("Favorito: ", "Favorite: ") + (track.favorite() ? text("Sí", "Yes") : text("No", "No"))
            + "\n" + text("Posición de importación: ", "Import position: ") + (tracks.indexOf(track) + 1) + "/" + tracks.size()
            + "\n" + text("Reproducción: ", "Playback: ") + (!id.equals(LocalMenuMusic.currentId()) ? text("No es la pista actual", "Not the current track")
                : LocalMenuMusic.isPaused() ? text("En pausa", "Paused") : LocalMenuMusic.isPlaying() ? text("Sonando", "Playing") : text("Detenida", "Stopped"))
            + "\n\n" + text("El nombre es local: no cambia el archivo de audio. Esta ficha no muestra enlaces ni cuentas.",
                "The title is local: it does not rename the audio file. This sheet shows no links or accounts.");
    }
    private void showTrackTools(String id) {
        var track = findTrack(id);
        if (track == null || minecraft == null) return;
        java.util.function.BooleanSupplier present = () -> findTrack(id) != null;
        java.util.function.BooleanSupplier editable = () -> editableTrack(id);
        java.util.function.Supplier<String> reason = () -> findTrack(id) == null
            ? text("La pista ya no está disponible", "Track is no longer available")
            : text("Espera a que termine la operación", "Wait for the current operation");
        minecraft.setScreen(new DiaryMusicToolsScreen(this, Component.literal(track.title()), List.of(
            new DiaryMusicToolsScreen.Action(() -> text("Reproducir esta pista", "Play this track"), editable,
                () -> { LocalMenuMusic.play(id); minecraft.setScreen(this); }, reason,
                () -> text("Reproduce la pista local seleccionada", "Plays the selected local track")),
            new DiaryMusicToolsScreen.Action(() -> text("Cambiar nombre local", "Rename local title"), editable,
                () -> { var current = findTrack(id); if (current != null) minecraft.setScreen(new DiaryMusicToolsScreen(this,
                    label("Nombre de la canción", "Track title"), current.title(), value -> {
                        if (!editableTrack(id)) throw new IllegalStateException("track_unavailable");
                        LocalMenuMusic.library().rename(id, value);
                    })); }, reason,
                () -> text("Edita el título, no el archivo", "Edits the title, not the file")),
            new DiaryMusicToolsScreen.Action(() -> {
                var current = findTrack(id);
                return current != null && current.favorite() ? text("Quitar de favoritos", "Remove favorite") : text("Marcar favorito", "Mark favorite");
            }, editable, () -> LocalMenuMusic.library().toggleFavorite(id), reason,
                () -> text("Actualiza esta pista sin salir de la hoja", "Updates this track without leaving the sheet")),
            new DiaryMusicToolsScreen.Action(() -> text("Copiar título", "Copy title"), present, () -> copyTrackTitle(id), reason,
                () -> text("Solo texto; no copia enlaces ni archivos", "Text only; never copies links or files")),
            new DiaryMusicToolsScreen.Action(() -> text("Encontrar en biblioteca", "Find in library"), present,
                () -> { minecraft.setScreen(this); locateTrack(id); }, reason,
                () -> text("Limpia filtros y muestra su página", "Clears filters and shows its page")),
            new DiaryMusicToolsScreen.Action(() -> text("Ficha de la pista", "Track information"), present,
                () -> minecraft.setScreen(DiaryConfirmScreen.information(label("Ficha de la pista", "Track information"),
                    Component.literal(trackInformation(id)), this)), reason,
                () -> text("Título, favorito, posición y reproducción", "Title, favorite, position and playback"))
        )));
    }
    private void showTools() {
        var library = LocalMenuMusic.library();
        java.util.function.BooleanSupplier idle = () -> !library.snapshot().busy();
        java.util.function.Supplier<String> busyReason = () -> text(
            "Espera a que termine la operación", "Wait for the current operation");
        minecraft.setScreen(new DiaryMusicToolsScreen(this, label("Biblioteca: herramientas", "Library tools"), List.of(
            new DiaryMusicToolsScreen.Action(() -> text("Aleatorio: ", "Shuffle: ") + (library.shuffle() ? text("Sí", "On") : text("No", "Off")), idle,
                () -> library.setPlaybackOptions(!library.shuffle(), library.repeatOne()), busyReason,
                () -> text("Cambia el orden de la cola", "Changes the queue order")),
            new DiaryMusicToolsScreen.Action(() -> text("Repetir pista: ", "Repeat track: ") + (library.repeatOne() ? text("Sí", "On") : text("No", "Off")), idle,
                () -> library.setPlaybackOptions(library.shuffle(), !library.repeatOne()), busyReason,
                () -> text("Repite la pista al terminar", "Repeats the track when it ends")),
            new DiaryMusicToolsScreen.Action(() -> text("Ir a la pista actual", "Find playing track"), this::canLocatePlaying,
                () -> { minecraft.setScreen(this); focusPlaying(); },
                () -> text("No hay una pista local actual", "No current local track"),
                () -> text("Muestra la pista local en la biblioteca", "Shows the local track in the library")),
            new DiaryMusicToolsScreen.Action(() -> text("Copiar títulos de esta vista", "Copy titles in this view"), () -> !displayed.isEmpty(),
                () -> { minecraft.keyboardHandler.setClipboard(MusicLibraryView.exportTitles(displayed)); minecraft.setScreen(this); },
                () -> text("No hay títulos en esta vista", "No titles in this view"),
                () -> text("Copia títulos; nunca enlaces ni archivos", "Copies titles, never links or files")),
            new DiaryMusicToolsScreen.Action(() -> text("Reintentar reproducción", "Retry playback"), this::canControlPlayback,
                () -> { if (canControlPlayback()) { LocalMenuMusic.retryPlayback(); minecraft.setScreen(this); } },
                () -> !library.snapshot().enabled() ? text("Activa el modo Local o Mezcla", "Use Local or Mixed mode")
                    : text("Añade o recupera una pista local", "Add or recover a local track")),
            new DiaryMusicToolsScreen.Action(() -> text("Uso: ", "Used: ") + String.format(java.util.Locale.ROOT, "%.1f / 512 MiB", library.usedBytes() / 1048576.0), () -> true,
                () -> minecraft.setScreen(DiaryConfirmScreen.information(label("Almacenamiento local", "Local storage"),
                    Component.literal(String.format(java.util.Locale.ROOT, text("Audio: %.1f MiB. Límite: 512 MiB / 40 pistas. Motor incluido aparte. Usa Buscar para filtrar, X para limpiar y los botones inferiores para reproducir o cambiar de pista. Solo se copian títulos, nunca enlaces ni cuentas.",
                        "Audio: %.1f MiB. Limit: 512 MiB / 40 tracks. Embedded engine is separate. Use Search to filter, X to clear and the bottom buttons to play or change tracks. Only titles are copied, never links or accounts."), library.usedBytes() / 1048576.0)),
                    this))),
            new DiaryMusicToolsScreen.Action(() -> text("Ayuda y fuentes compatibles", "Help and supported sources"), () -> true, this::showHelp),
            new DiaryMusicToolsScreen.Action(() -> text("Recuperar audios: ", "Recover audio: ") + library.recoverableTracks(),
                () -> !library.snapshot().busy() && library.recoverableTracks() > 0 && library.snapshot().tracks().size() < LocalMusicLibrary.MAX_TRACKS,
                () -> { library.recoverMissingTracks(); minecraft.setScreen(this); },
                () -> library.snapshot().busy() ? busyReason.get()
                    : library.snapshot().tracks().size() >= LocalMusicLibrary.MAX_TRACKS
                        ? text("Biblioteca llena: 40 pistas", "Library full: 40 tracks")
                        : text("No hay audios por recuperar", "No audio to recover")),
            new DiaryMusicToolsScreen.Action(() -> text("Primera página de canciones", "First track page"), () -> page > 0,
                () -> { minecraft.setScreen(this); changePage(Integer.MIN_VALUE); },
                () -> text("Ya estás en la primera página", "Already on the first page"),
                () -> text("Conserva búsqueda y favoritos", "Keeps search and favorites")),
            new DiaryMusicToolsScreen.Action(() -> text("Última página de canciones", "Last track page"), () -> page < lastPage(),
                () -> { minecraft.setScreen(this); changePage(Integer.MAX_VALUE); },
                () -> text("Ya estás en la última página", "Already on the last page"),
                () -> text("Salta al final de esta vista", "Jumps to the end of this view")),
            new DiaryMusicToolsScreen.Action(() -> text("Copiar título actual", "Copy current title"), this::canCopyCurrentTitle,
                this::copyCurrentTitle, () -> text("No hay reproducción actual", "Nothing playing"),
                () -> text("Incluye música del mod y local; solo texto", "Includes mod and local music; text only")),
            new DiaryMusicToolsScreen.Action(() -> text("Resumen de esta vista", "View summary"), () -> true,
                () -> minecraft.setScreen(DiaryConfirmScreen.information(label("Vista de canciones", "Track view"),
                    Component.literal(viewSummary()), this)), () -> "",
                () -> text("Filtros, orden y cantidad, sin modificar la cola", "Filters, sort and count without changing the queue"))
        )));
    }

    private String currentTitleForClipboard() {
        return LocalMenuMusic.currentTitle().replaceAll("[\\p{Cntrl}\\p{Zl}\\p{Zp}]+", " ").strip();
    }
    private boolean canCopyCurrentTitle() {
        return hasCurrentPlayback() && !currentTitleForClipboard().isBlank();
    }
    private void copyCurrentTitle() {
        if (minecraft == null || !canCopyCurrentTitle()) return;
        String title = currentTitleForClipboard();
        if (title.isBlank()) return;
        try {
            minecraft.keyboardHandler.setClipboard(title);
            clipboardStatus = "title_copied";
        } catch (RuntimeException unavailable) { clipboardStatus = "clipboard_unavailable"; }
        clipboardNoticeTicks = 60;
        minecraft.setScreen(this);
    }
    private String viewSummary() {
        String order = switch (sort) {
            case IMPORTED -> text("Importación", "Imported");
            case TITLE -> text("Título A-Z", "Title A-Z");
            case RECENT -> text("Más recientes primero", "Newest first");
        };
        return text("Canciones visibles: ", "Visible tracks: ") + displayed.size() + "/" + sourceTracks.size()
            + "\n" + text("Búsqueda: ", "Search: ") + (query.isBlank() ? text("Sin búsqueda", "None") : query)
            + "\n" + text("Solo favoritos: ", "Favorites only: ") + (favoritesOnly ? text("Sí", "Yes") : text("No", "No"))
            + "\n" + text("Orden: ", "Sort: ") + order
            + "\n" + text("Página: ", "Page: ") + (page + 1) + "/" + (lastPage() + 1)
            + "\n\n" + text("Los filtros y el orden solo cambian la vista, no la cola de reproducción.",
                "Filters and sorting change the view, not the playback queue.");
    }
    private void showHelp() {
        minecraft.setScreen(DiaryConfirmScreen.information(
            label("Música por enlaces", "Music from links"),
            label("Mod / Local / Mezcla: cambia el modo con el botón inferior. Mezcla combina ambas listas, sin superponer canciones. Descarga solo contenido autorizado. Motor incluido para Windows 10/11 x64: no instales herramientas. Se prepara localmente al importar. Admite YouTube, SoundCloud y Bandcamp según disponibilidad; no Spotify/DRM. Ver docs/MUSICA_LOCAL.md.",
                "Mod / Local / Mixed: change mode with the bottom button. Mixed combines both lists without overlapping songs. Only download authorized content. Engine included for Windows 10/11 x64: no tools to install. Prepared locally on import. YouTube, SoundCloud and Bandcamp depend on availability; no Spotify/DRM. See docs/MUSICA_LOCAL.md."),
            this));
    }

    private static String modeName(LocalMusicLibrary.Mode value) {
        return switch (value) {
            case MOD -> text("solo música del mod", "mod music only");
            case LOCAL -> text("solo canciones locales", "local tracks only");
            case MIXED -> text("mod + canciones locales", "mod + local tracks");
        };
    }

    private void updateControls() {
        var snapshot = LocalMenuMusic.library().snapshot();
        clearSearch.active = !search.getValue().isEmpty() || favoritesOnly;
        boolean downloading = snapshot.busy() && snapshot.status().equals("importing");
        add.setMessage(label(downloading ? "Cancelar" : "Añadir", downloading ? "Cancel" : "Add"));
        add.active = downloading || (!snapshot.busy() && !link.getValue().isBlank());
        link.setEditable(!snapshot.busy());
        if (paste != null) paste.active = !snapshot.busy();
        mode.setMessage(switch (snapshot.mode()) {
            case MOD -> label("Mod", "Mod");
            case LOCAL -> label("Local", "Local");
            case MIXED -> label("Mezcla", "Mixed");
        });
        mode.active = !snapshot.busy();
        String modeHelp = text("Fuente: ", "Source: ") + modeName(snapshot.mode())
            + text(" · Clic: ", " · Click: ") + modeName(snapshot.mode().next());
        if (!modeHelp.equals(modeTooltip)) {
            modeTooltip = modeHelp;
            mode.setTooltip(Tooltip.create(Component.literal(modeHelp)));
        }
        if (cancelImportHint == null || cancelImportHint != downloading) {
            cancelImportHint = downloading;
            add.setTooltip(Tooltip.create(label(downloading ? "Cancelar la descarga actual" : "Descargar el enlace HTTPS y añadirlo a la biblioteca",
                downloading ? "Cancel the current download" : "Download the HTTPS link and add it to the library")));
        }
        if (emptyAction != null) emptyAction.active = !sourceTracks.isEmpty() || !snapshot.busy();
        pause.setMessage(LocalMenuMusic.isPaused() ? label("Reanudar", "Resume")
            : LocalMenuMusic.isPlaying() ? label("Pausa", "Pause") : label("Play", "Play"));
        pause.active = canControlPlayback();
        String currentInfo = nowPlayingText();
        boolean canLocate = canLocatePlaying();
        String playerHelp = (LocalMenuMusic.isPaused() ? text("Reanudar", "Resume")
            : LocalMenuMusic.isPlaying() ? text("Pausar", "Pause") : text("Iniciar reproducción", "Start playback"))
            + " · " + currentInfo;
        String transportReason = !snapshot.enabled() ? text("Activa el modo Local o Mezcla", "Use Local or Mixed mode")
            : LocalMenuMusic.trackCount() == 0 ? text("Añade o recupera una pista local", "Add or recover a local track") : "";
        if (!transportReason.isEmpty()) playerHelp = transportReason;
        String queueHelp = text("Cola completa: ", "Full queue: ") + LocalMenuMusic.trackCount()
            + text(" pistas · los filtros no cambian la cola", " tracks · filters do not change the queue");
        previous.setTooltip(Tooltip.create(Component.literal(transportReason.isEmpty()
            ? text("Pista anterior · ", "Previous track · ") + queueHelp : transportReason)));
        next.setTooltip(Tooltip.create(Component.literal(transportReason.isEmpty()
            ? text("Pista siguiente · ", "Next track · ") + queueHelp : transportReason)));
        String helpKey = playerHelp + "|" + canLocate;
        if (!helpKey.equals(playbackTooltip)) {
            playbackTooltip = helpKey;
            pause.setTooltip(Tooltip.create(Component.literal(playerHelp)));
            if (nowPlaying != null) nowPlaying.setTooltip(Tooltip.create(Component.literal(currentInfo
                + (canLocate ? text(" · Clic: encontrar pista local", " · Click: find local track") : ""))));
        }
        if (nowPlaying != null) {
            nowPlaying.setMessage(Component.literal(currentInfo));
            nowPlaying.active = canLocate;
        }
        previous.active = pause.active;
        next.active = pause.active;
        pagePrevious.active = page > 0;
        pageNext.active = page < lastPage();
        for (DiaryButton mutation : mutations) mutation.active = !snapshot.busy();
        for (int i = 0; i < trackButtons.size(); i++) {
            var track = displayed.get(page * perPage + i);
            boolean current = isCurrentLocalTrack(track.id());
            String prefix = current && LocalMenuMusic.isPaused() ? "|| "
                : current && LocalMenuMusic.isPlaying() ? "> " : "";
            trackButtons.get(i).setMessage(Component.literal(DiaryChrome.fitText(font, prefix + track.title(), w - 126)));
            String trackHelp = !current ? text("Reproducir pista local", "Play local track")
                : (LocalMenuMusic.isPaused() ? text("En pausa", "Paused") : text("Sonando", "Playing"))
                    + text(" · Clic: reproducir desde el inicio", " · Click: play from the beginning");
            trackButtons.get(i).setTooltip(Tooltip.create(Component.literal(track.title() + "\n" + trackHelp)));
        }
    }

    @Override
    public void tick() {
        super.tick();
        QuarantineSceneRenderer.tick(1f / 20f);
        link.tick();
        search.tick();
        if (clipboardNoticeTicks > 0) clipboardNoticeTicks--;
        updateFeedback(LocalMenuMusic.library().snapshot());
        if (LocalMenuMusic.isPlaying() && !MotionPolicy.isReduced()) recordTurns = (recordTurns + 0.018f) % 1f;
        if (!search.getValue().equals(query)) refreshView();
        if (!LocalMenuMusic.library().snapshot().tracks().equals(sourceTracks)) rebuildWidgets();
        updateControls();
    }

    private static int statusKind(String code) {
        return switch (code) {
            case "imported", "recovered", "renamed", "favorite_changed", "removed", "link_pasted", "title_copied" -> 1;
            case "invalid_link", "unsupported", "spotify", "unsupported_platform", "runtime_missing",
                 "runtime_error", "missing_tools", "too_large", "timeout", "storage_error", "playback_error",
                 "import_failed", "full", "cache_full", "cleanup_error", "empty_clipboard",
                 "clipboard_too_long", "clipboard_unavailable" -> -1;
            default -> 0;
        };
    }

    private void updateFeedback(LocalMusicLibrary.Snapshot snapshot) {
        if (snapshot.status().equals(feedbackStatus)) return;
        feedbackStatus = snapshot.status();
        if (snapshot.busy()) return;
        // Tick-only, not render/init: resizing and a persistent result never replay a cue.
        try {
            if (List.of("imported", "recovered").contains(feedbackStatus)) UiSounds.success();
            else if (statusKind(feedbackStatus) < 0) UiSounds.error();
        } catch (RuntimeException unavailable) { /* Keep controls and filtering responsive. */ }
    }

    private void drawStatus(GuiGraphics graphics, String code, String message) {
        int kind = statusKind(code);
        int textX = x + 10;
        int color = DiaryChrome.INK_SUBTITLE;
        if (kind != 0) {
            color = kind > 0 ? 0xFF35502B : 0xFF7A3026;
            graphics.fill(x + 8, y + 20, x + w - 8, y + 33, kind > 0 ? 0x18576F3B : 0x187D3525);
            graphics.fill(x + 8, y + 20, x + 10, y + 33, color);
            if (kind > 0) {
                graphics.fill(x + 13, y + 26, x + 15, y + 28, color);
                graphics.fill(x + 15, y + 24, x + 17, y + 26, color);
                graphics.fill(x + 17, y + 22, x + 19, y + 24, color);
            } else {
                graphics.fill(x + 15, y + 22, x + 17, y + 27, color);
                graphics.fill(x + 15, y + 29, x + 17, y + 30, color);
            }
            textX += 12;
        }
        graphics.drawString(font, DiaryChrome.fitText(font, message, x + w - 10 - textX), textX, y + 22, color, false);
    }

    /** The short status line must not hide the reason an import failed. */
    private void drawStatusTooltip(GuiGraphics graphics, String code, String message, int mouseX, int mouseY) {
        int available = w - 20 - (statusKind(code) == 0 ? 0 : 12);
        if (font.width(message) > available
                && mouseX >= x + 8 && mouseX < x + w - 8
                && mouseY >= y + 20 && mouseY < y + 33) {
            graphics.renderTooltip(font, Component.literal(message), mouseX, mouseY);
        }
    }

    @Override
    public boolean keyPressed(int key, int scan, int modifiers) {
        if ((key == GLFW.GLFW_KEY_ENTER || key == GLFW.GLFW_KEY_KP_ENTER) && link.isFocused()) {
            // Held/repeated Enter must not activate the button after it changes
            // from Add to Cancel. Cancelling requires the explicit button action.
            if (add.active && !LocalMenuMusic.library().snapshot().busy()) requestImport();
            return true;
        }
        return super.keyPressed(key, scan, modifiers);
    }

    private static String status(String code) {
        return switch (code) {
            case "title_copied" -> text("Título copiado al portapapeles.", "Title copied to clipboard.");
            case "link_pasted" -> text("Enlace pegado. Pulsa Añadir para descargar.", "Link pasted. Press Add to download.");
            case "empty_clipboard" -> text("El portapapeles está vacío; copia un enlace HTTPS.", "Clipboard is empty; copy an HTTPS link.");
            case "clipboard_too_long" -> text("El texto copiado es demasiado largo. Copia solo el enlace.", "Copied text is too long. Copy only the link.");
            case "clipboard_unavailable" -> text("No se pudo leer el portapapeles. Pega en el campo.", "Could not read the clipboard. Paste into the field.");
            case "recovering" -> text("Recuperando biblioteca…", "Recovering library…");
            case "recoverable" -> text("Hay audios sin registrar. Usa Más → Recuperar audios.", "Unlisted audio found. Use More → Recover audio.");
            case "recovered" -> text("Audios recuperados. Puedes cambiar sus nombres con …", "Audio recovered. Rename tracks with …");
            case "nothing_to_recover" -> text("No hay más audios válidos para recuperar.", "No more valid audio to recover.");
            case "library_warning" -> text("Faltan audios o hay entradas dañadas; se conservan los archivos.", "Missing audio or damaged entries; files have been preserved.");
            case "loading" -> text("Leyendo biblioteca…", "Loading library…");
            case "saving" -> text("Guardando…", "Saving…");
            case "importing" -> text("Preparando motor / descargando…", "Preparing engine / downloading…");
            case "imported" -> text("Añadida. Elige Local, Mezcla o una pista.", "Added. Choose Local, Mixed or a track.");
            case "cleanup_error" -> text("Queda un archivo por limpiar; cierra el juego y revisa permisos.", "A file could not be cleaned up; close the game and check permissions.");
            case "renamed" -> text("Nombre guardado.", "Title saved.");
            case "favorite_changed" -> text("Favoritos actualizados.", "Favorites updated.");
            case "rate_limited" -> text("La fuente limitó las solicitudes. Espera y reintenta.", "Source rate limit. Wait and retry.");
            case "unavailable" -> text("Contenido no disponible o privado.", "Content unavailable or private.");
            case "duration_limit" -> text("Solo canciones de hasta 20 minutos; no directos.", "Tracks up to 20 minutes only; no live streams.");
            case "region_blocked" -> text("El proveedor no permite ese audio en esta región.", "Provider blocked this audio in your region.");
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
            case "checking_runtime" -> text("Comprobando motor: ", "Checking engine: ") + progress.percent() + "%";
            case "extracting_runtime" -> text("Extrayendo motor incluido: ", "Extracting included engine: ") + progress.percent() + "%";
            case "verifying_runtime" -> text("Verificando motor: ", "Verifying engine: ") + progress.percent() + "%";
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
            int offset = MotionPolicy.isReduced() ? (barW - segment) / 2
                : (int) Math.floorMod(System.nanoTime() / 15_000_000L, barW - segment + 1);
            graphics.fill(x + 10 + offset, y + 33, x + 10 + offset + segment, y + 35, 0xFF4A6139);
        }
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        QuarantineSceneRenderer.renderDiaryBackground(graphics, width, height);
        DiaryChrome.drawPanelShadow(graphics, x, y, w, h);
        PaperTexture.drawTornSheet(graphics, x, y, w, h, PaperTexture.PaperKind.OFFICIAL);
        super.render(graphics, mouseX, mouseY, partialTick);
        boolean currentPlayback = hasCurrentPlayback();
        if (nowPlaying != null) PlaybackSeal.draw(graphics, x + 10, y + 84,
            currentPlayback && LocalMenuMusic.isPlaying(), currentPlayback && LocalMenuMusic.isPaused(), recordTurns);
        var snapshot = LocalMenuMusic.library().snapshot();
        String title = text("Música", "Music") + " " + displayed.size() + "/" + snapshot.tracks().size()
            + " · " + (displayed.isEmpty() ? 0 : page * perPage + 1) + "-" + Math.min(displayed.size(), (page + 1) * perPage)
            + (nowPlaying == null && currentPlayback && LocalMenuMusic.isPlaying() ? " · " + (LocalMenuMusic.currentIsBundled() ? "Mod " : "Local ")
                + MusicLibraryView.clock(LocalMenuMusic.elapsedSeconds()) + " " + LocalMenuMusic.currentTitle() : "");
        // Reserve the right side before fitting the title: pagination must not
        // disappear behind a long title/now-playing string in compact windows.
        String pageLabel = (page + 1) + "/" + (lastPage() + 1);
        int pageWidth = font.width(pageLabel);
        graphics.drawString(font, DiaryChrome.fitText(font, title, Math.max(0, w - 28 - pageWidth)),
            x + 10, y + 8, DiaryChrome.INK_TITLE, false);
        graphics.drawString(font, pageLabel, x + w - 10 - pageWidth, y + 8, DiaryChrome.INK_SUBTITLE, false);
        String code = snapshot.status();
        if (!snapshot.busy() && snapshot.enabled() && List.of("ready", "imported", "removed", "cancelled", "renamed", "favorite_changed", "recovered").contains(code)
                && !LocalMenuMusic.playbackStatus().isEmpty()) code = LocalMenuMusic.playbackStatus();
        if (!snapshot.busy() && clipboardNoticeTicks > 0) code = clipboardStatus;
        boolean importing = snapshot.busy() && snapshot.status().equals("importing");
        var progress = LocalMenuMusic.library().progress();
        String statusText = importing ? importStatus(progress) : status(code);
        drawStatus(graphics, importing ? "importing" : code, statusText);
        if (importing) drawImportProgress(graphics, progress);
        drawStatusTooltip(graphics, importing ? "importing" : code, statusText, mouseX, mouseY);
    }

    @Override
    public void onClose() {
        if (minecraft != null) minecraft.setScreen(parent);
    }
}
