# Embedded XZ decoder

`xz-1.10.jar` is an offline Java library resource, **not a Minecraft mod or native
executable**. It is only loaded by a short-lived isolated URLClassLoader while
extracting the music runtime on its existing worker thread. Players do not fetch
it, install it or add it to their mods folder. It is not added to Forge's global
module/class path and cannot conflict with another mod's `org.tukaani.xz` version.

- Upstream: XZ for Java 1.10, commit `0f5ee02ca950b5e7cdadf89f8c314388092ad64c`.
- Exact source archive, source SHA-256, reviewed JAR SHA-256 and byte count:
  `xz-1.10.json`.
- License: 0BSD. Complete COPYING, AUTHORS and 0BSD texts are embedded in the
  JAR's META-INF and copied under `docs/licenses/music/xz-java-*`.
- Source code was not modified. Only `src/org/tukaani/xz/**/*.java` was compiled;
  demos, tests, src9 optimizations and module metadata are excluded.
- Compiler: Eclipse ECJ 3.32.0 on Java 17, options
  `--release 17 -nowarn -encoding UTF-8 -d <classes> <all base Java sources>`.
- Packaging: Python `zipfile`, DEFLATE level 9, class paths in lexical order,
  fixed ZIP timestamp 1980-01-01 00:00:00 for every class and notice. Notices are
  added in lexical order after the classes. No external JAR signing is claimed.

This small generated dependency is intentionally versioned so normal builds and
local extraction tests need no additional Maven repository/network dependency.
Do not update the reviewed binary without checking its source and updating the
JSON hash, notices and native smoke tests. Another Java compiler can produce
semantically equivalent but non-identical class bytes; SHA checks apply to the
reviewed resource actually shipped, not an arbitrary rebuild.
