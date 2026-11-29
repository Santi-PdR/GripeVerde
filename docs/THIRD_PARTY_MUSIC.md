# Embedded music runtime — notices and provenance

The optional menu-music importer ships independent, unmodified third-party
programs inside the GripeVerde JAR. They are not Minecraft mods and do not make
Darkest Hours or any other mod a dependency. Minecraft extracts them locally on
first accepted import; it does not download executable code at runtime.

## Exact distributions

See `tools/music-runtime.lock.json` (also included as `provenance.json` beside
the embedded archives) for release URLs and SHA-256. Never replace a binary
without updating the lock and reviewing its notices/source availability.

- **yt-dlp 2026.10.26**, Windows standalone executable.
  Source: https://github.com/yt-dlp/yt-dlp/tree/2026.10.26
  Project code: Unlicense; the standalone executable contains additional
  components with their own licenses, including GPLv3+ components. It is NOT
  accurately described as an Unlicense-only binary.
  The complete upstream `LICENSE` and `THIRD_PARTY_LICENSES.txt` are included
  under `licenses/` in this resource directory and in `docs/licenses/music/`.
  Build recipes: https://github.com/yt-dlp/yt-dlp/tree/2026.10.26/bundle
- **FFmpeg n8.1.3-27-g8dca1586f4**, LGPL **shared** Windows x64 distribution
  from BtbN/FFmpeg-Builds, release `autobuild-2026-10-31-12-59`.
  Original distribution is retained intact, including its notices and documents.
  Sources: https://github.com/FFmpeg/FFmpeg/tree/8dca1586f4
  Builder and dependency recipes:
  https://github.com/BtbN/FFmpeg-Builds/tree/autobuild-2026-10-31-12-59
  FFmpeg license details, LGPLv2.1, LGPLv3 and GPLv3 texts are also included in
  `licenses/`. Shared DLLs remain separate files, not linked into Java classes.
- **Deno 2.9.8**, Windows x64 distribution, for yt-dlp's JavaScript challenges.
  Source and dependencies: https://github.com/denoland/deno/tree/v2.9.8
  Deno project MIT license is included in `licenses/` and the original ZIP is
  retained intact in the JAR. Its dependency sources are pinned by the upstream
  release and lockfiles. The MIT project notice alone must not be represented
  as the license of every third-party dependency: review their attribution and
  redistribution requirements before a public release.

These programs remain governed by their respective licenses. GripeVerde does
not relicense them. Attribution and source links must accompany redistribution;
retaining these files is not permission to remove upstream notices. Review the
upstream binary notices and corresponding-source obligations before publishing
or mirroring the candidate publicly, including any dependencies of those tools.
Do not label the entire runtime as MIT/Unlicense or strip the license resources.

## Platform and footprint

The bundled build currently targets **Windows 10/11 x86-64**, matching the
`test-1` instance used for this project. Other platforms keep the ordinary mod
working, but this embedded importer reports an unsupported-platform message;
it does not silently install packages or depend on PATH. macOS/Linux/ARM runtime
bundles are not claimed to be included. Adding them requires locked distributions,
notices, extraction tests and a native smoke test for each platform.

The JAR grows significantly (roughly 150 MiB of native distributions in addition
to the mod), and first use requires several hundred MiB of free disk for the
verified extraction and its temporary archives. Downloading a track still
requires internet access and permission to use the content. No embedded runtime
can make DRM-protected Spotify links into downloadable audio.
