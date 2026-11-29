# Música local del menú por enlaces

Función optativa de cliente para Minecraft 1.20.1 / Forge 47.x. No requiere
instalar nada en el servidor y no transmite enlaces ni canciones a otros jugadores.
La banda sonora original sigue siendo el valor predeterminado.

## Build de prueba verificada

Código **bc00339b111cdb53d51a70336880fe13b94ad055**.
[CI 46221503899 aprobada](https://github.com/Santi-PdR/GripeVerde/actions/runs/46221503899):
suites Java de biblioteca/GUI, regresiones previas y compilación Forge completas.
Artefacto **GripeVerde-jar / 15293644292**, ZIP **10746457 bytes** (no es el tamaño
ni el SHA-256 del JAR). No se publicó una release ni se cambió la versión 0.401.0.

```powershell
gh run download 46221503899 --repo Santi-PdR/GripeVerde --name GripeVerde-jar --dir .\candidata-musica
```

Descarga esta ejecución, no la release antigua. Instala con Minecraft cerrado,
conservando los demás mods. Las herramientas de audio se instalan aparte.
La validación local descubrió 159 tests, 35 omitidos por falta de JDK; la
validación Java/Forge se hizo en CI. Descargas reales y escucha quedan pendientes.

## Uso

1. Abre **La casa → Biblioteca** desde las opciones del mod.
2. Pega el enlace HTTPS de **una canción** y pulsa **Añadir** (o Enter en el campo).
3. Acepta la confirmación de descarga. Solo utiliza contenido que tengas permiso
   de descargar y respeta las condiciones del proveedor.
4. Espera a que finalice la descarga/conversión; puedes cancelarla sin cerrar el juego.
   Salir de la pantalla no cancela una importación ya aceptada.
5. Pulsa **Local: sí** o elige la canción para sustituir la música original del menú.
   La pista seleccionada tiene un prefijo `>` mientras se reproduce.
6. `<` / `>` de la fila de transporte cambian de canción; los del pie cambian de página.
   **Parar / Repetir** detienen la pista y la vuelven a reproducir **desde el principio**:
   no son una pausa con búsqueda temporal. Al terminar una canción pasa a la siguiente
   en orden de importación y vuelve al inicio al terminar la lista.
7. **X** pide confirmación antes de eliminar una canción local. Si eliminas todas,
   vuelve la banda sonora original. **Local: no** también vuelve a la original.

Las canciones se escuchan solo en menús, nunca dentro de un mundo ni al pausar
una partida. La opción general Música, el volumen musical de GripeVerde y el
volumen maestro de Minecraft siguen mandando. Igual que la banda sonora original,
el control vanilla «Música» no es el volumen propio del gramófono. El audio pasa
por el motor de Minecraft (stream Ogg); no abre un reproductor externo ni un
segundo mezclador del sistema. El botón Siguiente de Sonidos también avanza la
biblioteca local. No se mezcla con las pistas originales del mod.

## Enlaces admitidos y límites reales

- **YouTube / YouTube Music:** dominios `youtube.com`, `www.youtube.com`,
  `music.youtube.com`, `m.youtube.com` y `youtu.be`.
- **SoundCloud:** `soundcloud.com`, `www.soundcloud.com`, `m.soundcloud.com`
  y enlaces cortos `on.soundcloud.com`.
- **Bandcamp:** `bandcamp.com` y subdominios de artistas.
- Otros dominios se rechazan antes de arrancar el extractor. No es un descargador
  genérico, un navegador ni un buscador de canciones.
- **Spotify NO descarga audio en esta implementación.** Se reconoce el enlace y
  se muestra la limitación. Su URL no es un archivo de audio descargable; no se
  sortean DRM/cuentas ni se busca una grabación alternativa sin consentimiento.
  Usa un enlace autorizado del mismo artista en una fuente compatible.
- La disponibilidad depende de `yt-dlp`, del proveedor, de la región y del contenido.
  Vídeos privados, contenido que requiera cuenta, DRM, directos, restricciones y
  cambios de las webs pueden impedir la importación. No se piden cookies ni claves.
- Una importación solicita **un solo elemento**, no una playlist completa. Para
  evitar ambigüedad utiliza el enlace individual, no el de un álbum o una playlist.
- Máximo **40 pistas**, **20 minutos por pista**, **32 MiB de Ogg por pista** y
  **512 MiB de caché**. El extractor rechaza fuentes anunciadas de más de 64 MiB;
  puede rechazar archivos mayores aunque el Ogg final hubiera cabido.
- El trabajo tiene un plazo de **cinco minutos** y vigilancia del espacio temporal
  (128 MiB) y del log (256 KiB). La vigilancia periódica no es una cuota de disco
  del sistema operativo: puede haber un pico entre comprobaciones. Es preferible
  descargar canciones, no conciertos completos.
- Las canciones importadas funcionan después **sin conexión**. Añadirlas necesita
  conexión a los proveedores desde la máquina del jugador.

## Herramientas necesarias (no incluidas)

El jugador debe instalar **yt-dlp**, **FFmpeg** y **ffprobe** desde fuentes de
confianza. No son mods de Forge. No se descargan ni ejecutan instaladores
silenciosamente; el mod solo ejecuta las herramientas locales al aceptar Añadir.

Fuentes de referencia:

- yt-dlp: https://github.com/yt-dlp/yt-dlp#installation
- Guía de FFmpeg para yt-dlp: https://github.com/yt-dlp/yt-dlp#dependencies
- YouTube y runtime JavaScript/EJS según versión del extractor:
  https://github.com/yt-dlp/yt-dlp/wiki/EJS

Usa versiones actuales, mantenlas actualizadas y comprueba procedencia/hashes.
YouTube puede exigir un runtime JavaScript compatible (por ejemplo Deno en PATH)
y los componentes que documente la versión instalada de yt-dlp. El mod no los
instala automáticamente ni promete que cualquier vídeo vaya a funcionar.

Puedes dejarlas en el **PATH del proceso que abre Minecraft** (reinicia el launcher
si acabas de cambiar PATH), o colocar los ejecutables en esta carpeta de la instancia:

```text
config/gripeverde/music/tools/
  yt-dlp.exe
  ffmpeg.exe
  ffprobe.exe
```

En Linux/macOS: nombres sin `.exe`, con permiso de ejecución. Se prefieren las
herramientas de `tools/`; las ausentes se buscan en PATH. Si pones FFmpeg en
`tools/`, coloca también ffprobe allí. Los argumentos se pasan por separado,
**sin shell**. La configuración y los directorios de plugins automáticos de
`yt-dlp` se desactivan para esta importación. No se leen cookies del navegador.
Un extractor es código de terceros: utiliza solo binarios de confianza.

## Archivos y privacidad

Todo vive bajo **`<instancia>/config/gripeverde/music/`**:

- `library.properties`: identificadores locales, títulos y elección Local sí/no;
  no guarda URLs de origen, credenciales ni cuentas.
- `<UUID>.ogg`: audio convertido, nombrado por el mod, no por el título remoto.
- `import-<número>/`: trabajo temporal y log del extractor; se elimina al terminar,
  fallar o cancelar. Tras un cierre abrupto se limpia al siguiente arranque.
- `tools/`: herramientas que instaló el usuario. El mod no las elimina.

La carpeta está reservada para estos archivos: no guardes documentos personales
en los directorios temporales. Los títulos se acotan y limpian de controles de
formato. Los UUID se validan antes de construir rutas. El índice se sustituye
transaccionalmente, después de confirmar el audio. Si falla la descarga, no se
publica una pista parcial. Si Windows retiene un archivo borrado, se retira del
índice y se avisa; el archivo huérfano se limpia al siguiente arranque.

El enlace sí llega al proveedor y a sus CDN a través del extractor: local **no**
significa anónimo. Un log temporal de error puede incluir el enlace; no se envía
a GitHub ni al servidor. Evita enlaces con datos sensibles. No habilites ni
instales este sistema en el servidor dedicado.

## Comprobaciones

- `tools/test_local_music.py`: ejecuta la biblioteca real con archivos temporales
  y extractor simulado. Validación de URLs/Spotify, argv sin shell, rutas con
  espacios/porcentajes, fallos parciales, tamaño, cancelación con proceso hijo,
  limpieza, persistencia, límites de pistas/caché y borrado. Reproductor real con motor de sonido doble:
  siguiente/anterior, volumen, parar/repetir, entrada al mundo y fallos acotados.
- `tools/test_menu_music.py`: conserva regresiones de la banda sonora original y
  añade cambio original/local, metadatos y siguiente compartido, sin duplicados.
- `tools/test_music_library_screen.py`: clase completa con dobles GUI; 48 tamaños,
  paginación, resize, texto introducido, confirmación, cancelación y retorno.
- CI exige Java 17 en las suites y compila contra Forge real.

**No sustituyen una prueba nativa.** Antes de distribuir, en `test-1`:

- [ ] Sin herramientas: mensaje útil y banda sonora original intacta.
- [ ] Instalar herramientas; importar una pista propia/autorizada de cada fuente.
- [ ] Spotify muestra la limitación, no una descarga ficticia.
- [ ] Cancelar una descarga lenta y volver a intentarlo; sin procesos huérfanos.
- [ ] Elegir canciones, fin natural, anterior/siguiente, parar/repetir, borrar,
      cambiar páginas y redimensionar; foco/Tab/Enter sin acciones dobles.
- [ ] Volumen del mod y maestro a cero; desactivar Música; alternar Local sí/no.
- [ ] Cambiar de menú y entrar/salir del servidor: sin solapamiento ni audio en mundo.
- [ ] Recargar recursos/cambiar dispositivo de audio; quitar o dañar un Ogg:
      no bloquea el juego ni reintenta sin fin. Seleccionar la pista reintenta.
- [ ] Reiniciar sin conexión: conserva lista, elección y audio local.
- [ ] Windows con rutas con espacios y, si corresponde, caracteres no ASCII.

No se validaron aquí descargas de proveedores ni audio real: este entorno no
permite contactar esos servicios ni ejecutar Minecraft.
