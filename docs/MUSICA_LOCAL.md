# Música local del menú por enlaces

Función optativa de cliente para Minecraft 1.20.1 / Forge 47.x. No requiere
instalar nada en el servidor y no transmite enlaces ni canciones a otros jugadores.
La banda sonora original sigue siendo el valor predeterminado.

## Nueva build autocontenida

La revisión anterior `bc00339`/CI 46221503899 exigía herramientas aparte y queda
como evidencia histórica, **no** como candidata para la petición actual.
La nueva build incluye el motor dentro del JAR para **Windows 10/11 x64**; no
necesita instalar yt-dlp, FFmpeg, ffprobe ni Deno, ni modificar PATH.
No se cambia la versión 0.401.0 ni se publica una release automáticamente.

Código **5d05cbfb426febdc78d0c03c010ffb6889482a4d**:
[CI 46286733937 aprobada](https://github.com/Santi-PdR/GripeVerde/actions/runs/46286733937),
incluyendo Java/Forge, puente opcional, instalador en PowerShell 5.1/7 y prueba
Windows de los ejecutables extraídos del JAR (sin herramientas en PATH),
conversión a Vorbis y eval JS.

- Artefacto: **GripeVerde-jar / 15320656039**, ZIP **157284148 bytes**.
- JAR comprobado en Windows: **157401866 bytes**.
- SHA-256 del **JAR**, calculado por la prueba nativa:
  `da5e3ae41c5ec822e1496c78b5c9d606064fcef4f0f22d141a5fc48ab8b6127b`.

```powershell
gh run download 46286733937 --repo Santi-PdR/GripeVerde --name GripeVerde-jar --dir .\candidata-musica
```

Cerrar Minecraft antes de instalar. La release anterior no contiene estos cambios.
Descargar desde esta ejecución, no con el instalador de «última release».
Para instalar/verificar en `test-1`, ver [el instalador de candidata](INSTALAR_CANDIDATA.md)
(con descarga automática o ZIP manual sin GitHub CLI).


## Uso

1. Abre **La casa → Biblioteca** desde las opciones del mod.
2. Pega el enlace HTTPS de **una canción** y pulsa **Añadir** (o Enter en el campo).
3. **Añadir o Enter inicia directamente la importación, sin una confirmación extra.**
   Solo utiliza contenido que tengas permiso de descargar y respeta las condiciones
   del proveedor. Pegar un enlace por sí solo no inicia una descarga.
4. Espera a que finalice la descarga/conversión; puedes cancelarla sin cerrar el juego.
   Salir de la pantalla no cancela una importación que ya iniciaste.
5. Pulsa **Local: sí** o elige la canción para sustituir la música original del menú.
   La pista seleccionada tiene un prefijo `>` mientras se reproduce.
6. `<` / `>` de la fila de transporte cambian de canción; los del pie cambian de página.
   **Parar / Repetir** detienen la pista y la vuelven a reproducir **desde el principio**:
   no son una pausa con búsqueda temporal. Al terminar una canción pasa a la siguiente
   en orden de importación y vuelve al inicio al terminar la lista.
7. **X** pide confirmación antes de eliminar una canción local. Si eliminas todas,
   vuelve la banda sonora original. **Local: no** también vuelve a la original.

### Navegación y recuperación

- La rueda sobre la lista cambia de página; fuera de la lista no intercepta el
  desplazamiento. Los botones de página se desactivan al llegar a cada extremo.
- Con el campo de enlace sin foco, **Page Up / Page Down** cambian de página y
  **Home / End** van al principio/final. No captura esas teclas mientras editas
  el enlace ni las combinaciones con modificadores.
- Los clics rápidos en anterior/siguiente se acumulan sobre la selección pendiente,
  sin esperar al próximo tick. Anterior antes de iniciar selecciona la última pista.
- Parar antes de que arranque una pista conserva la selección pendiente. Repetir
  permite reintentar también si todas las pistas habían fallado: no queda un
  bloqueo permanente ni un bucle automático infinito de reintentos.
- Un error de reproducción no queda tapado por un aviso anterior de «añadida» o
  «eliminada». Los errores de almacenamiento/importación conservan prioridad.
  Al confirmar actividad de una pista sana se limpia el aviso de reproducción;
  desactivar el modo local no conserva ese error en la pantalla.
- Un clic a una pista ya inexistente o durante una operación de guardado no
  interrumpe la pista actual ni activa el modo local accidentalmente.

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

## Motor incluido: sin instalaciones del jugador

El JAR contiene yt-dlp, FFmpeg/ffprobe (con sus DLL compartidas) y Deno para
**Windows 10/11 x86-64**, plataforma de `test-1`. El jugador solo instala el mod.
La primera importación iniciada extrae estas copias en un worker, sin descargar
programas ni abrir instaladores. El resto de plataformas conserva el mod normal,
pero esta build informa que su importador embebido no está disponible: no se
prometen paquetes para Linux, macOS o ARM que no se hayan incluido/probado.

- SHA-256 fijo tanto de los archivos empaquetados como de cada EXE/DLL extraído.
- Reutiliza una extracción válida; un ejecutable modificado no se reutiliza y
  se intenta reconstruir desde los recursos del JAR.
- Usa rutas explícitas al extractor, FFmpeg y Deno. No busca programas en PATH,
  no lee configuración/plugins del extractor ni cookies del navegador.
- El JAR crece aproximadamente 150 MiB y necesita varios cientos de MiB libres
  para extracción, temporales y biblioteca. Cambiar el motor exige actualizar
  los archivos bloqueados del build, no bajar código mutable desde el juego.
- Las distribuciones originales, licencias y procedencia se conservan dentro
  del JAR: [avisos de terceros](THIRD_PARTY_MUSIC.md).

Para desarrolladores: `prepareEmbeddedMusicRuntime` descarga solo en el build,
verifica `tools/music-runtime.lock.json`, conserva caché en Gradle y genera
recursos bajo `build/`. No guardar binarios grandes en Git. La CI ejecuta los
EXE extraídos del JAR en Windows con PATH recortado y convierte un tono a Vorbis
sin contactar proveedores. Revisar licencias/fuentes antes de redistribuir.

## Botón opcional de Darkest Hours

Si Darkest Hours está instalado, Sonidos reserva una fila para su botón
**Volumenes Eternal**, conservando el mismo objeto, dibujo y acción. No se
incorpora Darkest Hours en este JAR, no es dependencia y no se crea ese botón
cuando falta. No se fija la versión del mod externo.
[Detalles de compatibilidad](COMPAT_MUSICA.md).

## Archivos y privacidad

Todo vive bajo **`<instancia>/config/gripeverde/music/`**:

- `library.properties`: identificadores locales, títulos y elección Local sí/no;
  no guarda URLs de origen, credenciales ni cuentas.
- `<UUID>.ogg`: audio convertido, nombrado por el mod, no por el título remoto.
- `import-<número>/`: trabajo temporal y log del extractor; se elimina al terminar,
  fallar o cancelar. Tras un cierre abrupto se limpia al siguiente arranque.
- `runtime/<identificador>/`: EXE y DLL incluidos, extraídos/verificados desde el JAR.
- `runtime/invalid-<UUID>/`: copia de una extracción alterada que no se ejecutará;
  se puede eliminar con el juego cerrado. Las carpetas antiguas `tools/` no se
  borran pero ya no se usan como requisito ni como fuente automática de programas.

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

- `tools/test_optional_sound_button.py`: adaptador real y geometría en 35 tamaños,
  identidad del botón/callback y ausencia sin dependencia.
- `tools/test_bundled_music_tools.py`: empaquetado/extracción con fixtures inertes,
  hash, caché alterada, plataforma y rutas ZIP contenidas.
- `tools/test_embedded_runtime_windows.py`: EXE/DLL reales del JAR, versiones,
  conversión Vorbis, FFprobe y eval JavaScript, sin PATH externo ni proveedores.
- `tools/test_local_music.py`: ejecuta la biblioteca real con archivos temporales
  y extractor simulado. Validación de URLs/Spotify, argv sin shell, rutas con
  espacios/porcentajes, fallos parciales, tamaño, cancelación con proceso hijo,
  limpieza, persistencia, límites de pistas/caché y borrado. Reproductor real con motor de sonido doble:
  siguiente/anterior, volumen, parar/repetir, entrada al mundo y fallos acotados.
- `tools/test_menu_music.py`: conserva regresiones de la banda sonora original y
  añade cambio original/local, metadatos y siguiente compartido, sin duplicados.
- `tools/test_music_library_screen.py`: clase completa con dobles GUI; 80 tamaños,
  paginación, resize, texto introducido, importación directa sin modal,
  confirmación de borrado, cancelación y retorno.
- CI exige Java 17 en las suites y compila contra Forge real.

**No sustituyen una prueba dentro de Minecraft.** Antes de distribuir, en `test-1`:

- [ ] Windows x64 limpio, sin herramientas en PATH: importar una pista propia/autorizada.
- [ ] Primera extracción, poco espacio/antivirus, cancelación y reapertura sin red.
- [ ] Sin/con Darkest Hours: botón ausente/presente, clic único y retorno a Sonidos.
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
- [ ] Revisar procedencia, licencias y disponibilidad de fuentes antes de publicar.

No se validaron aquí descargas de proveedores ni audio real: este entorno no
permite contactar esos servicios ni ejecutar Minecraft.
