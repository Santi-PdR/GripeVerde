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

Código **87f1d97a7003a7969754e22b46ee8fea58b69d09**:
[CI 46315703190 aprobada](https://github.com/Santi-PdR/GripeVerde/actions/runs/46315703190),
incluyendo Java/Forge, puente opcional, instalador en PowerShell 5.1/7 y prueba
Windows de los ejecutables extraídos del JAR (sin herramientas en PATH),
conversión a Vorbis y eval JS.

- Artefacto: **GripeVerde-jar / 15331953056**, ZIP **157309554 bytes**.
- JAR comprobado en Windows: **157429092 bytes**.
- SHA-256 del **JAR**, calculado por la prueba nativa:
  `822d700e500184e51c3a9304b67a35b681ace706885c5a2771e5f8c997092672`.

```powershell
gh run download 46315703190 --repo Santi-PdR/GripeVerde --name GripeVerde-jar --dir .\candidata-musica
```

Cerrar Minecraft antes de instalar. La release anterior no contiene estos cambios.
Descargar desde esta ejecución, no con el instalador de «última release».
Para instalar/verificar en `test-1`, ver [el instalador de candidata](INSTALAR_CANDIDATA.md)
(con descarga automática o ZIP manual sin GitHub CLI).


## Navegación mejorada (nueva compilación en desarrollo)

La siguiente tanda todavía no está en la prerelease `candidate-87f1d97` enlazada
arriba. Ver [alcance y validación](MEJORAS_VISIBLES_BIBLIOTECA.md).

- Franja de reproducción en ventanas con espacio: clic para encontrar la pista
  local actual. En ventanas bajas, consulta la ayuda del botón Play/Pausa.
- Busca `café música` para encontrar `Música del Café`: palabras en cualquier
  orden, todas obligatorias, sin distinguir acentos ni mayúsculas.
- Ctrl+F selecciona la búsqueda; Ctrl+L selecciona el enlace. Pegar/escribir no
  descarga nada hasta pulsar Añadir/Enter.
- El botón X limpia búsqueda **y favoritos**, sin borrar canciones ni el enlace.
  Escape en la búsqueda limpia primero el texto y después el filtro de favoritos.
- Al cambiar el tamaño, se conservan selección de texto y la pista de referencia
  visible. Pausa/Reanudar y el marcador `||` distinguen una pista pausada.
- Mezcla puede controlar la cola integrada aun sin canciones importadas.

## Uso

1. Abre **La casa → Biblioteca** desde las opciones del mod.
2. Pega el enlace HTTPS de **una canción** y pulsa **Añadir** (o Enter en el campo).
3. **Añadir o Enter inicia directamente la importación, sin una confirmación extra.**
   Solo utiliza contenido que tengas permiso de descargar y respeta las condiciones
   del proveedor. Pegar un enlace por sí solo no inicia una descarga.
4. Espera a que finalice la descarga/conversión; puedes cancelarla sin cerrar el juego.
   Salir de la pantalla no cancela una importación que ya iniciaste.
5. El botón inferior alterna **Mod → Local → Mezcla**. Selecciona el modo que
   quieras; se guarda para la siguiente sesión. La pista local activa tiene un
   prefijo `>` mientras se reproduce. Elegir una pista desde Mod activa Local;
   elegirla estando en Mezcla conserva Mezcla.
6. `<` / `>` de la fila de transporte cambian de canción; los del pie cambian de página.
   **Parar / Play** detienen la pista y la vuelven a reproducir **desde el principio**:
   no son una pausa con búsqueda temporal. Al terminar una canción pasa a la siguiente
   en orden de importación y vuelve al inicio al terminar la lista, salvo que
   actives aleatorio o repetir pista desde Más.
7. **X** pide confirmación antes de eliminar una canción local. **Mod** usa solo
   la banda sonora original; **Local** usa solo las importadas; **Mezcla** combina
   ambas bibliotecas en una cola, sin superponer canciones. Si Local queda vacío
   permanece en silencio; Mezcla vacía vuelve a la biblioteca original.

### Buscar, organizar y herramientas

- **Buscar** filtra por título sin distinguir mayúsculas ni tildes. **X** junto
  al buscador lo limpia; `Ctrl+F` lo enfoca y Escape primero limpia su texto.
- **1.. / A-Z / N↓** alterna importación, título y recientes. Ordenar solo afecta
  la vista: no altera la lista de reproducción guardada.
- La estrella de cada fila guarda un favorito; la de la barra filtra favoritos.
  El botón **…** de una fila abre el editor de nombre. Guardar modifica solo el
  título local; Volver descarta el borrador. **X** de la fila sigue siendo borrar
  con confirmación. Los títulos completos se pueden leer en su tooltip.
- La cabecera distingue resultados/total y rango de página, así como origen,
  reloj y título cuando suena la cola Local/Mezcla (se ajusta al ancho disponible).
- **Más** abre una hoja paginada: aleatorio, repetir pista, ir a canción actual,
  copiar títulos de la vista, reintentar reproducción, uso de audio y ayuda.
  Aleatorio/repetir se guardan entre sesiones y afectan Local/Mezcla, no Mod.
- En **Más**, los botones y etiquetas se actualizan al cambiar la biblioteca o
  finalizar un trabajo; no necesitas salir y volver. La rueda dentro de la lista
  y Page Up/Page Down/Home/End cambian sus páginas. Sus tooltips muestran las
  etiquetas completas si no caben en el botón.
- El editor de nombre conserva borrador y cursor al redimensionar. Guardar queda
  desactivado si solo hay espacios, y una repetición de Enter no duplica el guardado.
- **Espacio** reproduce/para y **Alt+izquierda/derecha** cambia de pista solo
  fuera de los campos. Escribir no dispara el transporte.
- La vista favorita o filtrada no limita la cola. «Ir a la pista actual» limpia
  filtros para encontrarla. Copiar títulos no copia enlaces, rutas ni cuentas.
- Los avisos reconocen algunos fallos de proveedor (429, privado/no disponible,
  región y filtro de duración), sin mostrar logs privados. Los demás mantienen
  el mensaje genérico. No se han probado proveedores reales en esta tanda.

Detalle: [20 correcciones + 20 mejoras](TANDA_20_20.md).

### Recuperación de audios sin volver a descargarlos

La biblioteca **ya no borra audios por no figurar en el índice**. Si
`library.properties` desaparece, está vacío/truncado o contiene entradas dañadas,
los Ogg que queden en disco se conservan. La carga muestra un aviso; no cambia
el índice por sí sola.

1. Abre **Más → Recuperar audios: N**. El número se obtiene en el worker al
   cargar/importar/borrar/recuperar, nunca recorriendo archivos al dibujar.
2. Se agregan solo archivos regulares con UUID canónico y cabecera OggS, hasta
   completar 40 pistas. Se ignoran enlaces, nombres ajenos, archivos vacíos y
   cabeceras inválidas, **sin borrarlos**. Esto no garantiza que todo el audio se
   pueda decodificar: el reproductor conserva su manejo de errores.
3. Los títulos/favoritos que ya estaban en la lista se mantienen. Las pistas
   rescatadas sin metadatos reciben un nombre `Recovered audio …`, editable con
   **…**. No se puede reconstruir un título perdido solo a partir del UUID.
4. No descarga nada, no duplica pistas ya listadas ni activa Local/Mezcla por
   sí solo. Si se perdió el índice, el modo inicial sigue siendo Mod.
5. Si copias archivos manualmente, cierra Minecraft antes y vuelve a abrirlo
   para actualizar el número de candidatos. Una biblioteca llena no permite
   recuperar más hasta liberar espacio en la lista.

Antes de sustituir un índice existente, el mod conserva sus bytes (hasta 64 KiB):
**`library.previous.properties`** para el estado anterior normal, o
**`library.damaged.properties`** si detectó daño al cargar. Archivar un índice
dañado no pisa la copia anterior normal. Son dos copias rotatorias, no un
historial ilimitado ni copias del audio. Si no se puede guardar esa copia por
permisos, espacio, enlace inseguro o un índice excesivo, **no se sustituye el
índice ni se publica la edición/recuperación en memoria**. En ese caso cierra el
juego, respalda la carpeta `music` completa y revisa permisos/archivos; no borres
la única copia del índice o de las canciones para forzar la reparación.

Lo que se eliminó físicamente no puede recuperarse con este botón. Si Windows
impidió borrar un Ogg al quitarlo de la lista, el archivo se conserva y se avisa;
puede eliminarse manualmente con el juego cerrado o recuperarse explícitamente.
Solo se limpian automáticamente los temporales de importación abandonados.

### Progreso visible

Mientras se importa, la cabecera muestra la fase y una barra que no invade el
campo del enlace ni las filas:

- **Preparando motor incluido:** extracción/verificación local, sin porcentaje
  inventado. La barra se anima mientras se prepara.
- **Conectando** y **Descargando: N%:** el porcentaje procede de yt-dlp. Si el
  proveedor no da un total, se indica descarga con barra indeterminada.
- **Convirtiendo a Ogg** y **Guardando canción:** fases distintas de la descarga;
  llegar al 100% descargado no se presenta como instalación finalizada.
- Mantener o repetir Enter en el campo no cancela la importación. Para cancelar,
  usa el botón **Cancelar**, que sigue disponible. Salir y volver a la biblioteca conserva el
  trabajo/progreso; renderizar solo consulta datos en memoria, no abre procesos.

El modo Mod conserva la lista original, shuffle y crossfade. En Mezcla se recorre
una cola estable con cada canción una vez por ciclo: las cuatro del mod se
reparten entre las locales (con Aleatorio desactivado). No se reproducen ambas fuentes simultáneamente ni se
busca audio externo al elegir un modo. La selección anterior `enabled=true` se
migra a Local y `false` a Mod; el nuevo valor `mode` conserva Mezcla entre reinicios.

### Navegación y recuperación

- La rueda sobre la lista cambia de página; fuera de la lista no intercepta el
  desplazamiento. Los botones de página se desactivan al llegar a cada extremo.
- Con los campos de enlace y búsqueda sin foco, **Page Up / Page Down** cambian de página y
  **Home / End** van al principio/final. No captura esas teclas mientras editas
  el enlace, la búsqueda ni las combinaciones con modificadores.
- Los clics rápidos en anterior/siguiente se acumulan sobre la selección pendiente,
  sin esperar al próximo tick. Anterior antes de iniciar selecciona la última pista.
- Parar antes de que arranque una pista conserva la selección pendiente. Play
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
cola seleccionada: locales en Local, originales y locales en Mezcla. En Mod
se conserva el transporte original del gramófono.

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

- `library.properties`: identificadores locales, títulos, favoritos, modo Mod /
  Local / Mezcla y preferencias aleatorio/repetir; no guarda URLs de origen,
  credenciales ni cuentas.
- `library.previous.properties` y `library.damaged.properties`: copias rotatorias
  del índice antes de sustituirlo, no del audio. No se ejecutan ni se envían.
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
transaccionalmente, después de confirmar el audio. Un modo inválido conserva las
pistas válidas y usa el valor anterior `enabled` con aviso; no reescribe el índice
al cargar. Si falla la descarga o la salida está vacía/truncada, no se publica
una pista parcial. El audio sin registrar se conserva para recuperación explícita,
no se elimina al siguiente arranque. El índice previo se archiva antes de cambiarlo.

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
  Además ejecuta MenuMusic y LocalMenuMusic reales juntos: ciclo mixto con las
  cuatro originales y tres locales, cambio de modos sin duplicados, índices
  anteriores, persistencia de Mezcla y progreso fragmentado/porcentajes inválidos.
- `tools/test_menu_music.py`: conserva regresiones de la banda sonora original y
  añade cambio original/local, metadatos y siguiente compartido, sin duplicados.
- `tools/test_music_library_screen.py`: clase completa con dobles GUI; 80 tamaños,
  paginación, resize, texto introducido, importación directa sin modal,
  confirmación de borrado, cancelación y retorno; selector de modos y barra
  determinada/indeterminada sin invadir las cajas de los controles.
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
