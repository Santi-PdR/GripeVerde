# KNOWN_ISSUES - Eternal Craft: Gripe Verde

La primera seccion describe el estado operativo vigente. Todas las secciones
de versiones anteriores son instantaneas historicas: sus listas de "riesgos
activos" solo conservan lo que se conocia entonces y no reabren un KI salvo
que una seccion posterior lo mencione expresamente.

## ESTADO: DESARROLLO ACTIVO (2026-11-13, rama v0.401.0)

Estado comprobado en la rama `arena/48be547c-gripeverde`:

- **Entrega directa autorizada:** prerelease candidate-87f1d97 publicada con
  el mismo JAR de CI 46315703190 (sin recompilar), asset 810128038, 157429092 bytes,
  SHA-256 822d700e500184e51c3a9304b67a35b681ace706885c5a2771e5f8c997092672.
  Entrega 46317917401 / job 141519049946 aprobada, digest del asset contrastado.
  Versión interna 0.401.0 y release estable intactas; no despliegue al servidor.
  Workflow de entrega exige opt-in manual o marcador explícito en esta rama,
  CI/origen/tamaño/hash correctos, destino prerelease y no sobrescribe assets.
  Dispatch de integración sin permiso (403); activación por push autorizado.
  URL: https://github.com/Santi-PdR/GripeVerde/releases/download/candidate-87f1d97/gripeverde-0.401.0.jar .

- **Pedido de retirar reloj + diez mejoras:** retirados clase/overlay/config
  del reloj y controles Reloj/Esquina. Se mantienen los coleccionables de portada.
  La casa compacta, tres volúmenes en alturas bajas, Portada propia, etiquetas
  accesibles claras, reset solo de audio sin tocar accesibilidad/integración,
  tooltips completos, ayuda por foco, previews persistidos en transiciones y
  porcentajes no finitos saneados. Avisos sin hueco de reloj y registro de capas
  independientes. CI 46315703190 (87f1d97) aprobó Java/Forge, 66 tamaños,
  PowerShell y motor Windows. Helper: artefacto 15331953056, JAR 157429092 bytes,
  SHA-256 822d700e500184e51c3a9304b67a35b681ace706885c5a2771e5f8c997092672.
  Candidata para jugadores (cliente), no desplegada en servidor. Sin bump ni
  sobrescritura de release; publicación y revisión nativa aún pendientes.

- **Navegación de despachos e idiomas:** Tab sin trampa de campos, Enter
  numérico y rueda acotada; captura de tecla sin contaminar texto y cancelada
  al editar/desasignar/reconstruir. Resize preserva ranura, foco, borrador,
  cursor y selección. Hoja adaptada a ventanas compactas. Idiomas usa búsqueda
  monotónica/acotada, Backspace coherente con selección/expiración y filas
  sintéticas seguras; doble clic requiere un primer clic válido. Nuevas
  regresiones de métodos reales/dobles (60 combinaciones) aprobadas en CI
  46310733860 (b42efb4), junto a Forge, PowerShell y motor Windows integrado.
  Helper fijado a artefacto 15329663471, JAR 157434546 bytes, SHA-256
  73da813e70577a36999a585f7734f2b1b0701415fcd870739dac9b7d27e29db1.
  Sin bump/release; sesión nativa visual/escucha/servidor pendiente.

- **Auditoría transversal de controles y sesión:** toggles sincronizan estado
  externo/narración y ajustan valores largos; barras validan geometría/progreso,
  etiqueta y marca final. HUD/avisos usan reloj monotónico (hora civil real
  conservada); caché del reloj sensible al idioma y día negativo coherente.
  LoggingOut limpia solo presentación de sesión, nunca descubrimientos durables.
  Sonidos UI validan ganancia/pitch y no consumen cooldowns estando silenciados.
  Despachos validan ranura/comando y contienen errores al desconectar; límite
  defensivo UTF-16 seguro. Regresiones Java de widgets, reloj, avisos, sonido y
  envío aprobadas en CI 46309145500 (74a411e), junto a Forge, PowerShell y
  motor Windows real. Helper fijado a artefacto 15329730050, JAR 157433620 bytes,
  SHA-256 cc48eefe10f7480c319cea45c5b66690f1be000e251cfb6cb3cbf856de003cb5.
  Sin bump/release; píxeles/escucha/servidor del modpack real siguen pendientes.

- **Recuperación no destructiva de música:** inicio deja de borrar Ogg sin
  registrar. Índice perdido/vacío/incompleto/dañado conserva audio; Más ofrece
  recuperar candidatos UUID/Ogg sin enlaces, hasta 40, manteniendo metadatos
  existentes y sin cambiar modo. Backups de bytes antes de sustituir el índice:
  previous normal y damaged para daño, acotados a 64 KiB; fallo de backup aborta
  la edición/recuperación. Salidas importadas vacías/truncadas rechazadas igual
  que en carga; metadatos con lectura acotada. Guía MUSICA_LOCAL actualizada.
  CI 46303960873 (45b9cb9) aprobó Java/Forge, GUI en 80 tamaños, PowerShell y
  runtime Windows real. Helper fijado a artefacto 15327092182 / JAR 157431683 bytes,
  SHA-256 94890f91470db3bbb263cc266dd6baac21239dea197ae06f8a76ff9dc39bbcd7.
  Sin bump/release; escucha/proveedores/píxeles con el modpack siguen pendientes.

- **Herramientas reactivas y consultas de cola:** Más refresca etiquetas y
  disponibilidad sin recrear widgets, y comprueba la condición al clicar. Rueda,
  Page Up/Down/Home/End y tooltips completos; editor sin doble guardado, cursor
  preservado y Guardar vacío desactivado. Confirmaciones obsoletas no interrumpen
  la pista durante otra operación; localizar pista comprueba que siga presente.
  Caché de cola inmutable invalidada por biblioteca/modo/aleatorio/ciclo y maestro
  no finito tratado como silencio. Regresiones ampliadas en 80 tamaños.
  CI 46296833259 (4612809) aprobó Forge/Java, 80 tamaños GUI, PowerShell y
  runtime Windows real. Helper fijado a artefacto 15324547760, JAR 157429628 bytes,
  SHA-256 92238c78dbb4090d730b3b01cb34872e75105efbc89b65c6e5d76fe14f118678.
  Sin bump ni release, escucha/proveedores/píxeles del modpack pendientes.

- **Tanda solicitada de 20 correcciones + 20 mejoras:** registro completo en
  docs/TANDA_20_20.md. Búsqueda/orden, favoritos, rename transaccional, preferencias
  de aleatorio/repetición en Local/Mezcla, cabecera origen/título/reloj, consumo
  cacheado, exportar títulos, reintento, atajos y diagnósticos sanitizados. Hoja
  Más paginada y editor mantienen geometría compacta. Guardas de filesystem,
  manifiestos/DLLs, interrupción, progreso final, cancelación, ganancias y motion.
  CI 46291038769 (21867e7) aprobó Forge/Java, 80 tamaños, PowerShell y runtime
  Windows real. Helper fijado a artefacto 15322470685 / JAR 157428091 bytes,
  SHA-256 cf5127c8c866f45c7423a7821b6a1f1acce24ea05e7f5791033f5ee005a822b6.
  Audio/proveedores/píxeles en el modpack pendientes; release pública intacta.

- **Auditoría de continuidad — estabilidad de biblioteca y cola:** corregidos
  canales todavía activos tras fallar el decoder y retirada de pistas eliminadas
  incluso con el volumen a cero. Índices con modo inválido conservan canciones
  y recurren a enabled sin reescritura; fallo de limpieza de huérfano no oculta
  las pistas válidas. Enter repetido no cancela una importación en marcha; botón
  Cancelar conserva su función explícita. Regresiones ejecutables ampliadas.
  CI 46289700041 (7ce58a0) aprobó Forge, Java, 80 tamaños GUI, PowerShell y
  runtime real Windows. Helper fijado a artefacto 15321756319, JAR 157410559 bytes,
  SHA-256 337b37f2c522bdf7bf3f85acec98f8fab19ee42516ffc3c177ac3adc64483979.
  Prueba de escucha/proveedores en Minecraft pendiente; release pública intacta.

- **Petición actual: progreso y tres modos musicales:** cabecera con porcentaje
  real del extractor y barra, fases preparando/conectando/convirtiendo/guardando
  sin porcentaje ficticio. Cola de reproducción Mod / Local / Mezcla persistida
  en library.properties (migración de enabled anterior); mezcla distribuye las
  cuatro piezas originales entre las locales, una reproducción a la vez. Local
  vacío queda en silencio; Mezcla vacía vuelve a la lista nativa. CI 46288335157,
  código d5911d3, aprobó biblioteca, parser incremental de progreso, persistencia,
  ambos propietarios reales coordinados, 80 tamaños GUI y Windows nativo. Helper
  de candidata fijado al artefacto 15320858630 y SHA-256 del JAR comprobado en CI.
  Falta importar/escuchar con el modpack real. Sin bump ni release.

- **Corrección de la captura: tipografía y solapamientos:** párrafos de confirmación
  dibujados una sola vez y sin sombra, descripciones de packs con NoShadow/texto
  plano. Separados título/registro/cuerpo/nota/botones; la nota del gabinete no
  invade decisiones y se omite si no cabe. Texto largo con recorte, barra y
  desplazamiento sin aceptar/cancelar. Añadir/Enter importa música directamente,
  sin modal Sí/No adicional; se conserva la confirmación de borrado. CI 46288335157
  (d5911d3) aprobada: 100 combinaciones de diálogo, 80 tamaños de biblioteca,
  Forge/Java, PowerShell y ejecutables Windows del JAR. Guía FUENTES_Y_DIALOGOS;
  validación visual con la fuente/escala del modpack todavía pendiente.

- **Biblioteca y transporte revisados:** rueda sobre la lista y teclas de página
  fuera del campo de enlace, límites sin reconstrucción innecesaria ni saltos de
  foco. Clics rápidos de transporte acumulados, selección pendiente conservada
  al parar, reintento explícito tras fallar todas las pistas y clics obsoletos
  ignorados durante guardado. Avisos de reproducción visibles tras importar y
  limpiados cuando se confirma una pista sana, sin tapar errores de almacenamiento.
  CI 46288335157 (código d5911d3) aprobada: 80 tamaños de GUI, transporte con tres
  pistas, Forge/Java, 28 escenarios PowerShell y ejecutables Windows del JAR.
  Helper de candidata fijado al artefacto 15320858630 y al SHA del recibo Windows;
  `docs/MUSICA_LOCAL.md` y `docs/CANDIDATA_PUBLICA.md` actualizados. Sin release.

- **Corrección de alcance: motor imbuido + botón opcional de Darkest Hours:**
  El jugador ya NO instala herramientas. El JAR contiene yt-dlp 2026.10.26,
  FFmpeg/ffprobe LGPL shared y Deno 2.9.8 para Windows 10/11 x64. Extracción
  offline en worker desde recursos, SHA-256 de archivos/EXE/DLL, caché versionada,
  staging y rutas explícitas (sin PATH ni descargas de código desde el cliente).
  Lock y licencias/fuentes en `tools/music-runtime.lock.json` y
  `docs/THIRD_PARTY_MUSIC.md`; binarios grandes solo bajo build/caché, no en Git.
  Otras plataformas conservan el mod, pero el importador embebido avisa que esta
  build no les incluye runtime. JAR aproximado 150 MiB, no confundir ZIP con JAR.
  Darkest Hours NO se incrusta ni se declara dependencia/version: se inspeccionó
  el JAR deps-v1.0.0 (SHA 1fa02dda...aec44d), modId darkesthours, hook privado
  EternalVolumeHooks.button (dibujo Post y clic Pre manuales). Se recoloca ese
  mismo objeto y se registra solo input/narración, sin clon ni segundo render.
  Fila reservada, viewport de lista reducido y rebind al resize; ausente no hay
  botón ni hueco. Adaptador tolerante si cambia el contrato privado; no garantiza
  nombres/clases arbitrariamente cambiados en futuras actualizaciones.
  Suites Java: importador/GUI/propiedad, 35 layouts del puente opcional, packaging
  y extracción offline/hash/ZIP/caché con fixtures; local 169 tests, 38 skips sin
  JDK/PowerShell. Código d5911d3 / CI 46288335157 success: Forge + Windows nativo con
  PATH recortado, EXE/DLL extraídos, Vorbis y eval JS aprobados; también
  instalador PowerShell 5.1/7 con 14 casos por host (fixtures sin red). Artefacto
  GripeVerde-jar 15320858630 (ZIP 157291540 bytes), JAR 157410481 bytes, SHA256
  fdc3fb4c43e46c1cdbe17ce8be2716c31ab4ae2021914586c8e775626cf93ecf.
  Release v0.401.0 reconsultada intacta (asset 778229607, digest dd37...ee88).
  La primera smoke falló por un comando de test inexistente `deno license`,
  después de pasar versiones y conversión Vorbis; sustituido por eval JS real.
  Sin bump/release. Falta Minecraft real con/sin el mod, descarga de proveedores,
  escucha y revisión de avisos/fuentes antes de publicar. Guías MUSICA_LOCAL y
  COMPAT_MUSICA actualizadas; la candidata anterior sin runtime queda histórica.

- **Biblioteca de música local por enlaces (optativa):** La casa → Biblioteca,
  YouTube/YouTube Music, SoundCloud y Bandcamp mediante yt-dlp + FFmpeg/ffprobe
  (inicialmente externos; reemplazados por el runtime embebido descrito arriba).
  Spotify se reconoce pero NO descarga: no se elude
  DRM ni se sustituye por búsquedas encubiertas. Importación directa en worker al pulsar Añadir/Enter, sin modal extra;
  cancelación de proceso/hijos, límites 40 pistas/20min/32MiB/512MiB, staging e
  índice transaccional. UUID seguros, títulos acotados, sin shell ni cookies ni
  configuración/plugins del extractor. Audio Ogg local por hook Forge sobre
  mezclador Minecraft; ofrece Mod/Local/Mezcla sin duplicar, respeta maestro,
  volumen/interruptor del mod y entrada al mundo. Parar/repetir reinicia la pista,
  no hay seek/pausa temporal. UI paginada y acceso desde el pie de La casa; sin
  credenciales ni URLs en índice. Documentación: `docs/MUSICA_LOCAL.md`.
  Suites de proceso/propiedad con dobles y 80 tamaños GUI, más regresiones del
  reproductor original. Falta descarga real de proveedores, escucha nativa y
  Windows con herramientas instaladas. Código bc00339 / CI 46221503899 aprobada:
  suites Java/GUI y build Forge; artefacto GripeVerde-jar 15293644292 (ZIP 10746457
  bytes, no tamaño JAR). Local 159 tests, 35 skips sin JDK; lint 77 sin avisos y
  8/8 espejos. Sin bump ni publicación; la release anterior sigue intacta.

- **Cierre de navegación/controles (posterior a `dad3c03`):**
  Diario/Versiones vuelven al padre real y conservan posiciones independientes;
  resize conserva la lectura sin repetir efectos de apertura. Barra con agarre
  sin salto, botones de arrastre correctos, clamp/overflow seguro y captura
  limpia al salir/reiniciar. Índice modal: clic/rueda/teclas no actúan sobre el
  fondo; la lupa por ratón conserva/restaura el punto de lectura. Pie separado
  de controles apilados, textos/contadores sin duplicación, título y cabecera
  ajustados, cachés por fuente y flush/finally del cuerpo. La marca de final no
  se escribe encima del último renglón. Streams cerrados también ante error;
  lectura atómica impide mezclar idioma parcial con fallback. Versiones/Índice
  accesibles también en 240px de ancho con la botonera apilada.
  Defunción solo decora DeathScreen vanilla si cabe: restaura texto al encoger,
  ignora subclases ajenas, identifica causa sin confundir puntajes traducidos
  y respeta el primer control visible. Botones de papel con alta transaccional,
  rollback si falla input/narración, estado/texto antes del render, valores
  débiles para evitar retener pantallas y transferencia del foco de teclado.
  Ocultar no-botones no oculta DiaryButton. Ctrl+0 de depuración sigue apagado
  por defecto y no desconecta escribiendo, sin foco, con overlay ni al volver
  con teclas mantenidas. `1313669`/CI 46201353526 aprobado para diario/defunción;
  `236fdf4`/CI 46201667445 aprobado para alta/estado de botones; ampliación
  foco/atajo `3a913e0` aprobada por CI 46201961771. Último seguimiento de
  recursos/controles estrechos `b5d5546` aprobado por CI 46202266245: todas
  las suites Java, regresiones anteriores y build Forge. Artefacto final
  `GripeVerde-jar` ID 15286581389, ZIP 10719103 bytes. La release v0.401.0
  reconsultada sigue intacta (asset 778229607, digest dd37...ee88). Sin SHA nuevo
  del JAR: el host de descarga de artefactos está bloqueado aquí. No confundir
  tamaño ZIP con JAR. Instalar desde ese run, no desde la release anterior. Suites nuevas: 84 tamaños
  de diario/versiones + 120 geometrías de scrollbar, 42 tamaños de defunción,
  registro/estado/foco de botones y guardas del atajo. Dobles, no Minecraft.
  Local: 153 tests, 33 skips sin JDK; mirrors 8/8, lint 73, gate/installer 7+7.
  Sin bump/publicación; falta validación nativa con el modpack del servidor.

- **Auditoría de candidata pública (posterior a `dd89228`):**
  Créditos con cuerpo desplazable/recortado y pie fijo; filas de mods sin límite
  de 160 y recorte fail-closed/flush/finally; reloj/avisos respetan F1, texto al
  ancho real y separación cuando coinciden abajo a la derecha; caché de reloj
  invalidada por identidad débil del mundo; contador de gabinete una vez por
  apertura y causa de muerte conservada al redimensionar. Metadata limitada al
  objetivo compilado Minecraft 1.20.1 / Forge 47.x. Instalador de artefactos no
  retira versiones anteriores hasta verificar copia temporal y destino; exige
  coherencia de nombre, mods.toml y manifiesto. Sin bump/publicación.
  Primera pasada `04aa894` aprobada por CI 46178261490, incluida nueva suite
  Java y build Forge. Seguimiento `408761e` (avisos/defunción/instalador) aprobado por CI
  46178597880. Última ampliación: La casa no superpone toggles/Esquina/ayuda
  en altura compacta; suite con clase completa en 66 tamaños. `eac5bba` detectó
  un doble de slider con Consumer<Double> en vez del DoubleConsumer real;
  corregido en `bb344ae`. CI final 46178980558 aprobó suites Java, regresiones
  anteriores y build Forge. Artefacto `GripeVerde-jar` ID 15277130199, ZIP
  10716925 bytes, para test-1. No se calculó SHA del JAR en este entorno:
  descargar artefactos redirige a un host bloqueado (EOF); no confundir tamaño
  del ZIP con tamaño del JAR. Release v0.401.0 reconsultada intacta (asset
  778229607). No se ejecutó Minecraft/PowerShell. Falta smoke test del modpack. Local: 144 tests, 30 skips sin JDK, mirrors 8/8, lint 73,
  release gate 7, instalador de release 7. Dobles/guardas, no Minecraft nativo
  ni PowerShell ejecutado. Alcance y checklist: `docs/CANDIDATA_PUBLICA.md`.

- **Mundos: arrastre real y filas parciales estables, posterior a `9a6229d`:**
  La aguja de scroll del canto derecho comparte geometría con su hitbox de
  arrastre; antes se dibujaba lejos del carril nativo y el clic se consumía.
  Agarrar el tirador no salta por redondeo, pulsar el carril lo centra, arrastrar
  fuera del panel se limita a extremos y soltar termina el gesto. Init/removed
  y un nuevo clic primario limpian capturas viejas. No selecciona ni abre mundos.
  Se retira la franja opaca que aún cubría el antiguo carril en mitad del papel.
  Altura/posición del tirador comparten helpers y usan aritmética long para
  maxScroll grande. Sin división por cero en viewport mínimo o lista sin scroll.
  Mundos y servidores anclan nombre, detalles, fecha e icono al tope real de
  la fila, no al borde visible: una fila parcial se recorta sin encoger/recolocar
  la foto. El espacio de cuatro píxeles entre filas no recibe tinta. LAN también
  conserva el anclaje. Ambas pasadas adquieren clip antes de pintar y hacen
  flush + liberación en finally; si falla la adquisición no siguen sin recorte.
  `test_list_interaction.py`: añade 105 geometrías del tirador (incluido MAX_INT)
  y secuencias grab/drag/clamp/release/removal. `test_list_row_clipping.py` extrae
  ambos métodos reales con texto diferido: 144 casos viewport/scroll, iconos,
  LAN y fallos de adquisición/datos. Dobles, no píxeles, input SO ni red/IO real.
  Local: 134 tests OK, 28 skips sin JDK; mirrors 8/8, lint 73, release gate 7,
  installer 7 y diff limpio. Métodos Java, suites anteriores, regresiones
  Gradle y compilación real del mod aprobados en `cd47257` por
  [CI 46169596518](https://github.com/Santi-PdR/GripeVerde/actions/runs/46169596518).
  Seguimiento `fbc366c`: el favicon se dibujaba 5 px a la izquierda del clip,
  perdiendo parte de la imagen, y la marca oficial quedaba fuera. Ambos pasan
  al interior; la anchura completa tras recorte queda cubierta por la suite.
  Ajuste de LAN al ancho real disponible. Todo aprobado por
  [CI 46170286210](https://github.com/Santi-PdR/GripeVerde/actions/runs/46170286210).
  Artefacto GripeVerde-jar ID `15273228588` para test-1. Se conserva la segunda
  línea de MOTD que cabe en una fila estándar; números de mundo y lacre del
  puesto oficial tampoco saltan al borde del viewport. Pendiente comprobación
  visual/input dentro de Minecraft. Release v0.401.0 reconsultada intacta:
  asset 778229607, 10855632 bytes, SHA-256
  dd37d443b7307c1b3d0d09fc5befdaee6d1dd887bfca002d6e7bc3670ef0ee88.
  Sin bump ni nueva publicación.

- **Packs: pie separado y recorte de iconos, posterior a `4fb3041`:**
  Las listas y botones vanilla se recolocan antes de vestir los controles:
  columnas adaptadas al ancho, cabecera mínima con poca altura, pie exclusivo
  bajo la botonera y cajones que terminan antes de sus hitboxes. Se elimina
  la nota de folio duplicada y el recuento ya no se pinta detrás de Abrir/Aceptar.
  El pase nativo solo dibuja iconos/flechas dentro de su recorte; nombres y
  descripciones se pintan una vez en tinta con ancho real, también en estrecho.
  Se vacían los buffers antes de soltar cada recorte para que letras de filas
  parciales no reaparezcan encima de cabecera/pie. Barra propia sobre el mismo
  carril de seis píxeles que usa TransferableSelectionList para arrastrar.
  También se desactiva el marco negro/blanco de selección vanilla: el foco
  de teclado lleva una sombra de papel propia. El recuento lee las columnas
  actuales, no los IDs del repositorio que solo cambian al pulsar Aceptar;
  refleja activar/quitar sin aplicar ni recargar recursos por su cuenta.
  No se reemplaza el despacho de ratón/teclado ni el modelo de packs. Aviso de
  incompatibilidad y descripción extendida conservados con guardas anteriores.
  `test_pack_screen.py` compila la clase completa con dobles GUI/modelo/wrappers:
  5.334 tamaños/idiomas con render inicial, scroll fraccionario y resize, callbacks
  de carpeta/Aceptar, fallo de una lista y balance de recortes. Texto diferido
  simulado; sin píxeles, input SO ni aplicación/recarga real de recursos.
  Local: 130 tests OK, 27 skips sin JDK; mirrors 8/8, lint 73, release gate 7,
  installer 7 y diff limpio. Clase completa con dobles, suites anteriores,
  regresiones Gradle y compilación real del mod aprobados en `ca2a5cd` por
  [CI 45825551700](https://github.com/Santi-PdR/GripeVerde/actions/runs/45825551700).
  Artefacto GripeVerde-jar ID `15119957685` para test-1. CI 45825097475 había
  detectado que la mutación de la guarda de incompatibilidad tenía dos blancos
  tras añadir el foco propio; se separaron ambas condiciones sin retirar guardas.
  Pendiente validación visual dentro de Minecraft. Release v0.401.0 reconsultada
  intacta: asset 778229607, 10855632 bytes, SHA-256
  dd37d443b7307c1b3d0d09fc5befdaee6d1dd887bfca002d6e7bc3670ef0ee88.
  Sin bump ni nueva publicación.

- **Listas sin segunda capa visible, posterior a `bb5d018`:**
  A partir de las capturas del usuario se elimina la franja transparente del
  registro de mundos que exponía el fondo/selección vanilla. El pase nativo
  se ejecuta con clip vacío (mantiene carga asíncrona/pings), con flush antes
  de liberar el clip incluso si falla. Solo se ve la capa de papel propia.
  Forge experimental se indica con ! y tooltip propio, sin dejar un hueco.
  Mundos comparte hitbox de hover/clic a todo el ancho visible de la fila,
  excluye huecos, márgenes y carril; hover usa sombra/línea sin seleccionar.
  El clic llama setSelected, nunca WorldListEntry.mouseClicked: ni la foto ni
  repetir clic pueden abrir un mundo. Respeta mundos deshabilitados y conserva
  botones/Enter. Multijugador deja de dibujar el contorno nativo sobre la imagen
  y muestra Consultando/Sin conexión/Incompatible/En línea con latencia; el
  recuento no sustituye al estado ni se conserva cuando el ping falla.
  `test_list_interaction.py` ejecuta métodos reales con dobles: clip anidado
  y fallos, papel sin ranura, hover/huecos, 1.560 posiciones de puntero más
  casos de botones/mundos deshabilitados y 60 estados/idiomas de servidor.
  Guardas lint adaptadas al nuevo modelo con mutaciones negativas. Sin píxeles,
  input SO, pings reales ni carga de mundos. El borde inferior inclusivo de
  vanilla también se consume sin seleccionar una fila invisible.
  CI 45683907743 detectó una aserción vieja del temporizador eliminado en el
  arnés de navegación; se retiró esa aserción, no las pruebas de foco/teclado.
  Java, suites anteriores, regresiones Gradle y compilación real aprobados en
  `454ab68` por [CI 45684306918](https://github.com/Santi-PdR/GripeVerde/actions/runs/45684306918).
  Artefacto GripeVerde-jar ID `15055204588` para instalar en test-1; no confundir
  con el release anterior. Local: 127 tests OK, 26 skips sin JDK; mirrors 8/8,
  lint 73, release gate 7, installer 7 y diff limpio. Pendiente prueba visual
  del usuario en Minecraft. Avisos nuevos: Forge marca isLifecycleExperimental
  como deprecated; se usa para mantener el aviso que antes pintaba vanilla.
  Sin bump ni nueva release: v0.401.0 reconsultada intacta (asset 778229607,
  10855632 bytes, SHA-256 dd37d443b7307c1b3d0d09fc5befdaee6d1dd887bfca002d6e7bc3670ef0ee88).

- **Pausa compacta y salida ligada a sesión, posterior a `4eb96fd`:**
  La pausa usa separadores/rejilla compartidos y cabecera mínima en ventanas
  bajas, conserva los 55 px inferiores y ajusta título/ornamentos al ancho.
  La fecha se oculta en modo compacto; la caché distingue cabecera mínima.
  Con mundo activo, los clics pasan a los widgets sin activar decoraciones
  que el renderer seguro no dibuja. Vela/cuervo ocultos en compacto tampoco
  reciben clics; se elimina la copia de semilla desde una línea ya retirada.
  Salir rechaza confirmaciones duplicadas y reentrada de desconexión; una
  respuesta tardía no puede desconectar otro ClientLevel ni reabrir la pausa.
  `test_pause_safety.py` extrae métodos reales con dobles GUI/sesión: 19 casos
  de input/ciclo de vida y barrido de 5.334 geometrías init/header/render seguro/
  resize más transiciones de caché. No ejecuta clase/render decorativo completo,
  Minecraft, teclado nativo, red, portapapeles o guardado reales. Ambos workflows
  exigen JDK; local: 123 tests OK, 25 skips sin JDK, mirrors 8/8, lint 73,
  release gate 7, installer 7, diff limpio. Métodos Java, suites anteriores,
  regresiones Gradle y compilación real del mod aprobados en `72092f7` por
  [CI 45629730516](https://github.com/Santi-PdR/GripeVerde/actions/runs/45629730516).
  Artefacto GripeVerde-jar ID `15029509867`. Release v0.401.0 reconsultada
  intacta: asset 778229607, 10855632 bytes, SHA-256
  dd37d443b7307c1b3d0d09fc5befdaee6d1dd887bfca002d6e7bc3670ef0ee88.
  Sin bump ni publicación; esta prueba no demuestra resolver clics fantasma.

- **Rejillas compactas y shell local, posterior a `1636030`:** Controles y
  Aspecto ya no fuerzan columnas de 96/110 px fuera de una ventana estrecha.
  Recuperan margen vertical, reducen controles y decoración en paneles bajos y
  separan rejilla, divisores y regreso a 160x120. El badge de atajos oculto no
  intercepta clics. En Aspecto, recuento/modelo/aviso de prendas solo se dibujan
  si caben fuera de la rejilla y del botón; el mapa de botones se vacía al init.
  DiaryToggle tiene texto compacto para ancho menor de 150 o alto menor de 18:
  prioriza el valor ajustado y usa el espacio restante para la etiqueta, sin
  placa mecánica fija de 66 px sobresaliendo; narración completa sin cambios.
  `test_grid_option_screens.py`: dos clases completas con dobles, 16.856 casos
  de init/render/resize, handlers de prendas/mano y labels/guardado, navegación
  de controles/regreso/badge oculto; helper real de texto en 1.620 casos.
  No ejecuta el render completo de DiaryToggle ni Minecraft; fuente/GUI/options/
  lore dobles, sin píxeles, input SO ni E/S real. Ambos workflows exigen Java.
  `tools/check-local.sh` ofrece comprobaciones desde cualquier cwd, fail-fast,
  advertencia de ejecución parcial sin JDK, --require-java y --build opcionales.
  No instala, cambia ramas ni publica. Runner probado con 10 tests de shell y
  ejecutables dobles; ejecución local real: 120 tests OK (24 skips por JDK),
  mirrors 8/8, lint 73 archivos, release gate 7, installer 7 y diff limpios.
  Java, suites anteriores, regresiones Gradle y build aprobados en `c9e326b`
  por [CI 45501891485](https://github.com/Santi-PdR/GripeVerde/actions/runs/45501891485).
  Artefacto GripeVerde-jar ID `14972145652`. Modo --require-java comprobado en
  local: rechaza JDK ausente con exit 1 antes de pruebas. Release v0.401.0
  reconsultada intacta: asset 778229607, 10855632 bytes,
  SHA-256 dd37d443b7307c1b3d0d09fc5befdaee6d1dd887bfca002d6e7bc3670ef0ee88.
  Sin bump/release ni afirmación sobre clics fantasma en Minecraft nativo.

- **Chat/En línea compactos y salto musical seguro, posterior a `0716360`:**
  Chat y En línea reservan una fila vanilla de al menos 25 px sin invadir el
  botón Volver a 160x120; comprimen cabecera y omiten decoración en paneles
  bajos, ajustan el botón al ancho real y ponen el divisor encima de la lista
  también a tamaño normal. Antes Chat forzaba un mínimo que pisaba el pie y
  En línea podía invertir el viewport. Se conservan coordenadas horizontales
  vanilla, opciones, retorno al padre y persistencia al retirar la pantalla.
  El Done vanilla de En línea se reconoce por CommonComponents.GUI_DONE, no
  por una lista cerrada de etiquetas ES/EN, evitando botones extra en otros
  idiomas. Sonido calcula el estado de Siguiente pista con un único helper:
  el segundo setter del render ya no anula la protección de partida activa.
  MenuMusic.skipToNext también rechaza llamadas con mundo activo o sin cliente
  antes de avanzar contadores, iniciar crossfade o disparar la pieza fantasma,
  cubriendo el intervalo anterior al tick que detiene la música al entrar.
  Nueva `test_simple_option_screens.py`: Chat/En línea completos con dobles,
  8.428 casos init/render/resize (7 anchos, alturas 120..420, ES/EN), 12 casos
  de footer traducido, 2 retornos/persistencia y 8 estados del helper de salto.
  Orden de dibujo y posición de divisores comprobados con captura de llamadas,
  no píxeles. Uso del helper de salto en init/render protegido por guarda de
  fuente. Suite MenuMusic completa ampliada de 16 a 18 escenarios de motor
  doble, incluidos salto ordinario/fantasma con mundo antes del siguiente tick.
  Sin audio/render nativo, input SO, Realms ni E/S real de opciones.
  Ambos workflows exigen Java. CI 45496055765 detectó un constructor faltante
  en el doble de SmoothScroll, antes de compilar el mod; corregido en `cda0372`.
  Suite nueva, anteriores, regresiones Gradle y build aprobados por
  [CI 45496159527](https://github.com/Santi-PdR/GripeVerde/actions/runs/45496159527).
  Artefacto GripeVerde-jar ID `14970025223`. Local: 107 tests OK (23 skips sin
  JDK), mirrors 8/8, lint 73 archivos, release gate 7, installer 7 y diff limpios.
  Release v0.401.0 reconsultada intacta: asset 778229607, 10855632 bytes,
  SHA-256 dd37d443b7307c1b3d0d09fc5befdaee6d1dd887bfca002d6e7bc3670ef0ee88.
  Sin bump/release ni afirmación sobre clics fantasma nativos.

- **Accesibilidad mínima y secretos de Sonido, posterior a `b79671d`:**
  Accesibilidad recupera margen vertical en ventanas muy bajas y usa cabecera
  mínima, toggles de 18 px y botón de regreso ajustado al panel. A 160x120
  queda un viewport de al menos 25 px para opciones vanilla, sin invadir los
  tres controles del pie. Subtítulo/sello/ojo decorativo ceden sitio; el ojo
  oculto tampoco intercepta clics. El tamaño normal conserva su composición.
  El diapasón calcula su hitbox desde el slider actual, también antes de
  renderizar y tras resize; no guarda una zona de clic del frame anterior.
  No se dibuja ni produce sonidos/descubrimientos en una partida activa ni
  con slider oculto/inactivo. Cooldown de 700 ms monotónico, sellado antes de
  efectos opcionales: clics repetidos/reentrantes no repiten ni extienden el tono.
  El secreto de silencio usa Util.getMillis y un estado de espera explícito,
  válido también desde tiempo cero o negativo. Recuperar volumen o entrar a
  una partida cancela la espera; volver exige tres segundos completos nuevos.
  Nueva `test_option_screen_safety.py`: 22 escenarios de ciclo/clic/config y
  4.494 casos de init/render/resize de Accesibilidad (clase completa), 7 anchos,
  alturas 120..440, ES/EN. Métodos reales extraídos de Sonido; GUI/config/audio/
  lore/fuente dobles. No prueba audio audible, píxeles nativos ni E/S Forge.
  Ambos workflows exigen Java. Suite nueva, anteriores, regresiones Gradle y
  build aprobados en `7c87e63` por
  [CI 45487663213](https://github.com/Santi-PdR/GripeVerde/actions/runs/45487663213).
  Artefacto GripeVerde-jar ID `14964508868`. Local: 104 tests OK (22 skips por
  ausencia de JDK), mirrors 8/8, lint 73 archivos, release gate 7, installer 7,
  diff limpio. Release v0.401.0 reconsultada intacta tras CI: asset 778229607,
  10855632 bytes, SHA-256 dd37d443b7307c1b3d0d09fc5befdaee6d1dd887bfca002d6e7bc3670ef0ee88.
  Sin bump/release ni afirmación sobre clics fantasma nativos.

- **Navegación y archivos largos en Mundos, posterior a `82dbd86`:**
  Enter/KP Enter respeta el botón del pie enfocado (también los no vestidos),
  sin reemplazar Crear/Editar/Cancelar por Entrar. Supr con foco en un botón
  tampoco dispara la acción global de borrar otro control; controles ocultos
  o inactivos consumen esas teclas sin caer al atajo. Se conserva la prioridad
  del buscador y los atajos de lista cuando no hay un botón enfocado.
  Mostrar una selección por encima del viewport ahora reduce el scroll; antes
  lo aumentaba y alejaba la fila. Filas más altas que el viewport se alinean
  arriba sin oscilar. Mantiene fracción, clamp y coordenadas medidas/cabecera.
  entryAt busca por binaria entre todas las filas medidas, sin el corte de 128
  ni el fallback erróneo sobre huecos/cabecera. Decoración y cinta seleccionada
  ya no desaparecen después de la fila 64: los tres recorridos de dibujo parten
  de la primera fila visible y terminan al salir del viewport; la tinta tampoco
  consulta summaries de cada mundo fuera de pantalla en cada frame.
  Nueva suite `test_world_navigation.py`: 45 escenarios de métodos extraídos,
  72.000 comparaciones de hit test contra oráculo lineal y 360 rangos visibles,
  incluidos scroll fraccionario, cabeceras, huecos y 10.000 entradas. Dobles de
  GUI/lista/sonidos; no carga ni borra mundos, no verifica píxeles ni eventos SO.
  Los helpers y teclado se ejecutan; el uso de los helpers en render tiene
  guardas de código, no ejecución del render completo. Ambos workflows exigen
  Java. Comprobado en `1799987` por
  [CI 45485076143](https://github.com/Santi-PdR/GripeVerde/actions/runs/45485076143):
  suite nueva, anteriores, regresiones Gradle y build aprobados; artefacto
  GripeVerde-jar ID `14963642159`. Local: 101 tests OK (21 skips sin JDK),
  mirrors 8/8, lint 73 archivos, release gate 7, installer 7 y diff limpios.
  Release v0.401.0 reconsultada intacta tras CI (asset 778229607, 10855632 bytes,
  SHA-256 dd37d443b7307c1b3d0d09fc5befdaee6d1dd887bfca002d6e7bc3670ef0ee88).
  Sin bump/release ni afirmación sobre clics fantasma en Minecraft real.

- **Layout de formularios a altura mínima, posterior a `009c22b`:**
  el editor superponía el campo IP (88..106) con botones (90..108) en una hoja
  de 120 px. Por debajo de 144 px de panel usa campos a 32/64, conserva ambos
  rótulos y título, y omite subtítulo/divisor/sello decorativo; controles y
  textos mantienen espacios sin invadir el pie. El aviso de dirección especial
  de conexión directa reemplaza temporalmente el subtítulo, con el mismo fade,
  en vez de dibujarse encima del campo o de la lectura anfitrión/puerto.
  Nueva `test_server_form_layout.py` compila las dos clases completas contra
  dobles y barre 50.652 casos de geometría init/render: 7 anchos, alturas
  120..320 inclusivas, ES/EN, vacío/válido/inválido, aviso activo/resize/fade/
  vencimiento. Fuente doble 6x9; no son píxeles ni input reales de Minecraft.
  Java/build aprobados en `ed7f4dd` por
  [CI 45477354914](https://github.com/Santi-PdR/GripeVerde/actions/runs/45477354914),
  incluidas las suites anteriores y las tareas Gradle. Artefacto GripeVerde-jar
  ID `14960347974`. Local: 97 tests OK (20 skips por JDK ausente), mirrors 8/8,
  lint 73 archivos y diff limpios; Java ejecutado obligatoriamente en CI.
  Release v0.401.0 reconsultada intacta tras el build: asset 778229607,
  10855632 bytes, SHA-256 dd37d443b7307c1b3d0d09fc5befdaee6d1dd887bfca002d6e7bc3670ef0ee88.
  La tanda anterior ya pasó
  [CI 45476286647](https://github.com/Santi-PdR/GripeVerde/actions/runs/45476286647)
  en `009c22b` (57 escenarios de formularios + 70 de campos, suites y build).
  Sin bump ni publicación nueva.

- **Conexión directa y editor de servidores, posterior a `9c06a33`:**
  los handlers finales vuelven a validar y cierran la decisión antes de mutar
  ServerData, guardar recientes/options o entregar callbacks. Un envío válido
  no puede cancelarse después ni repetirse desde callbacks reentrantes;
  cancelar tampoco permite un envío tardío. Botones permanecen inactivos tras
  responders o resize de una decisión ya terminada. Resize conserva el foco
  de Aceptar/Cancelar además de borrador, cursor y selección de los campos.
  Los chips recientes solo aceptan clic si el campo sigue vacío, visible y
  activo; se invalidan también en init, sin esperar al render tras un resize.
  La dirección especial conserva su easter egg sin conectar/guardar y usa
  cooldown de 6 s con Util.getMillis; mantener Enter no repite audio/lore ni
  prolonga el aviso. La siguiente advertencia se permite al vencer el plazo.
  Nueva suite `test_server_forms.py`: 57 escenarios de métodos extraídos con
  dobles de Screen/widgets/parser/clock/lore/historial/options; no comprueba
  conexión real, render ni E/S. Suite text_fields ampliada de 62 a 70 escenarios
  official/SRG, con foco de ambos botones tras varios resize. CI requerido en
  ambos workflows. Java/build aprobados en CI 45476286647 para `009c22b`.
  Sin bump, release ni afirmación sobre clics fantasma en Minecraft nativo.

- **Recarga de idioma y foco de Unicode, posterior a `f9a43a9`:** Enter/KP
  Enter sobre el botón Unicode accionan ese control (si activo/visible), sin
  aplicar otro idioma ni cerrar. El resto conserva Enter para aplicar.
  La recarga usa whenComplete y el executor del cliente tanto en éxito como
  en error. También se maneja fallo síncrono al solicitarla. Se retira el overlay
  al fallar, se muestra aviso ajustado al ancho y Listo puede reintentar aunque
  LanguageManager ya contenga el código solicitado; no queda un bloqueo mudo.
  No es rollback transaccional: se conserva la preferencia ya seleccionada y
  guardada, y se reintenta recargar. Esc posterior al fallo permite salir.
  Una finalización tardía no cambia otra pantalla ni reinicia audio fuera de
  la hoja de idioma. Fallar la recuperación opcional de un canal de audio no
  impide intentar el otro ni cerrar una aplicación de idioma exitosa.
  Nueva `test_language_reload.py`: 23 escenarios de métodos reales extraídos,
  futuros/executor/config/pantalla/audio/render dobles, sin sleeps: éxito/error,
  finalización inmediata, reintentos, navegación ajena, Unicode y aviso ES/EN.
  No ejecuta recarga de packs, fallback de Minecraft, fuentes ni E/S reales.
  CI 45471176983 se detuvo compilando el harness: onClose usa UiSounds
  plenamente cualificado y faltaba el doble de ese paquete (no error del mod).
  Corregido en `c3790ce`: 23 escenarios, 29 de confirmación, regresión real y
  suites anteriores/build aprobados en [CI 45471532731](https://github.com/Santi-PdR/GripeVerde/actions/runs/45471532731).
  Artefacto `GripeVerde-jar` ID `14956687966`. Guardas locales sin JDK.
  La ronda añade 52 escenarios con dobles y 14 checks nuevos con clases reales.
  Release v0.401.0 reconsultada intacta (asset 778229607, 10855632 bytes,
  SHA-256 dd37d443b7307c1b3d0d09fc5befdaee6d1dd887bfca002d6e7bc3670ef0ee88).
  Sin bump/release ni prueba nativa de Minecraft o de clics fantasma.

- **Seguridad de confirmaciones, posterior a `519b08c`:** DiaryConfirmScreen
  usa el hook protegido addButtons del padre, sin botones vanilla ocultos ni
  reflexión sobre una lista privada. Enter/KP Enter activan la decisión enfocada
  por identidad, incluso si ambas etiquetas coinciden; sin foco se conserva Sí
  como valor histórico. Un No oculto/deshabilitado no cae sobre Sí. Resize
  restaura el foco de la decisión y vuelve a envolver el mensaje al nuevo ancho.
  setDelay controla los dos botones propios antes/después de init, sobrevive a
  resize y permite cancelación por Esc durante la espera, como vanilla.
  Un latch se fija antes de efectos/callbacks: solo una decisión por instancia,
  incluso con reentrada, callback fallido, botones antiguos o reconstrucción.
  Esc/onClose notifican false una vez; el fallback al padre solo se usa si el
  callback dejó esta pantalla activa. No se pisa un destino elegido por él.
  El aviso de apertura no se repite al reconstruir; geometría de botones usa
  el panel real, evitando salir por debajo de ventanas compactas de 160x120.
  Nueva suite `test_confirm_screen.py`: clase completa, 29 escenarios con
  pantalla/widgets/motor de lore y render dobles; sin borrar ni desconectar.
  Nueva tarea obligatoria `verifyConfirmationRegression`: 14 comprobaciones
  de hook, retraso y cancelación con ConfirmScreen/DiaryButton reales, sin
  init/render/cliente, y sin ejecutar efectos de aceptación o E/S de memoria.
  El candidato `f9a43a9` pasó los 29 escenarios, la regresión real de 14
  checks y las suites anteriores/build en [CI 45470056873](https://github.com/Santi-PdR/GripeVerde/actions/runs/45470056873).
  Artefacto `GripeVerde-jar` ID `14956557440`. Guardas locales sin JDK.
  Sin bump/release ni prueba nativa de Minecraft; no resuelve clics fantasma.

- **Scroll accesible y animación de botones, posterior a `accb83e`:**
  SmoothScroll consulta MotionPolicy: la preferencia de movimiento reducido
  aplica también a las listas, y al activarla se completa el objetivo pendiente
  sin interpolación. Se conserva scroll inmediato en mundo, límites, arrastre
  externo y easing normal cuando no se reduce movimiento. Su suite compila
  también MotionPolicy real con config doble: 15→21 escenarios (toggle durante
  animación, target explícito, cliente nulo y configuración aún no cargada).
  DiaryButton y GreenFluButton solo arman pulsación/sello si isValidClickButton
  acepta el botón recibido; antes animaban clic derecho/central rechazado por
  el padre. Se respeta una eventual política de botón remapeada, no un 0 fijo.
  Nueva `test_button_input.py`: 20 escenarios de métodos reales extraídos,
  padre/política dobles, para aceptación, remapeo, límites, hidden/disabled y
  movimiento reducido. SliderPointerRegression añade 16 checks de rechazo y
  estado de animación en botones reales con padre vanilla, sin cliente/render.
  El candidato `d25457b` pasó 20 escenarios de botones, 21 de scroll, 62 de
  texto/formularios, las regresiones reales y las suites anteriores/build en
  [CI 45446875578](https://github.com/Santi-PdR/GripeVerde/actions/runs/45446875578).
  Artefacto `GripeVerde-jar` ID `14945779099`. Guardas locales sin JDK.
  La ronda añade 88 escenarios con dobles (62+20+6) y extiende pruebas con
  clases reales. Release v0.401.0 reconsultada intacta (asset 778229607,
  10855632 bytes, SHA-256 dd37d443b7307c1b3d0d09fc5befdaee6d1dd887bfca002d6e7bc3670ef0ee88).
  Esto evita una falsa animación, no confirma la causa global de clics fantasma.
  Sin bump/release ni prueba gráfica, nativa o de accesibilidad con usuario.

- **Campos de texto y formularios de servidor, posterior a `4ffac3c`:** se
  corrigen seis bindings SRG de EditBox 1.20.1 que no correspondían a los campos
  esperados (o apuntaban a miembros inexistentes): highlightPos=f_94102_,
  frame=f_94095_, displayPos=f_94100_, isEditable=f_94098_, hint=f_256828_,
  formatter=f_94091_. Se mantienen nombre oficial primero y validación de tipo;
  no se adivinan campos por tipo ni se añade dependencia de mappings en runtime.
  Se elimina la caché de resultados del formateador: como vanilla, se consulta
  el actual en cada petición, incluso si su estado externo cambió. Null o error
  devuelven texto plano sin bloquear la recuperación del siguiente intento.
  EditingState conserva texto/cursor/selección orientada al reconstruir campos.
  Conexión directa y editor lo restauran tras resize; el editor mantiene foco IP
  si estaba ahí. La API normal limita longitud y extremos y notifica validación.
  Tab/Shift+Tab del editor vuelven a Screen para alcanzar los botones; Enter
  conserva avance nombre→IP y confirmación solo si el formulario es válido.
  Nueva suite `test_text_fields.py`: 62 escenarios con clase completa, nombres
  oficiales y fixture SRG (MCPConfig blob 4434b02cbbed8dd360b320d20b1298045cd4deaa),
  render capturado con dobles y métodos reales de formularios extraídos. No es
  una ejecución del JAR reobfuscado ni del recorrido real de foco de Screen.
  `verifyTextFieldGeometryRegression` amplía 12 a 33 comprobaciones con EditBox
  real (selección, bindings oficiales y formatters), sin rendering/cliente.
  El candidato `accb83e` pasó la suite de 62 escenarios, las 33 comprobaciones
  reales y las suites anteriores/build en [CI 45445809024](https://github.com/Santi-PdR/GripeVerde/actions/runs/45445809024).
  Artefacto `GripeVerde-jar` ID `14945179790`. Guardas locales sin JDK.
  Sin bump/release y sin prueba nativa de Minecraft o causa de clics fantasma.

- **Sonidos de interfaz, posterior a `b8f1739`:** hover y volver ya no
  mezclan reloj de pared con cooldowns monotónicos. Volver reutiliza el límite
  de 140 ms de su familia; hover conserva su puerta global de 55 ms y las
  capas individuales. El primer sonido no presupone un nanoTime positivo.
  La reproducción es best-effort: un fallo del motor no interrumpe la acción
  que pidió feedback; faltar cliente/motor o fallar play no consume el cooldown
  de familia y permite reintento inmediato. Raw/custom conservan su API sin
  cooldown, con volumen UI y guardas ante evento/cliente/motor nulos.
  Nueva suite `tools/test_ui_sounds.py`, clase completa con dobles, 22 escenarios:
  límites exactos y origen negativo, familias independientes, volver/hover,
  fallos/reintentos y supervivencia del callback, volumen, configuración no
  cargada y API raw/custom. Deadlines inyectados, sin sleeps ni cambiar el SO.
  El candidato `361da96` pasó los 22 escenarios nuevos, las suites anteriores
  y build en [CI 45443207870](https://github.com/Santi-PdR/GripeVerde/actions/runs/45443207870).
  Artefacto `GripeVerde-jar` ID `14943469810`. Guardas locales sin JDK.
  La ronda completa añade 61 escenarios: 87 entre UI, ambiente, música y casa.
  Release `v0.401.0` reconsultada intacta: asset `778229607`, 10855632 bytes,
  SHA-256 `dd37d443b7307c1b3d0d09fc5befdaee6d1dd887bfca002d6e7bc3670ef0ee88`.
  No prueba salida de sonido, callback de un widget real ni recarga nativa.
  Sin bump ni release; no confirma la causa global de clics fantasma.

- **Ronda de ciclo de vida del audio, posterior a `36d3e51`:** La casa
  sincroniza sus interruptores con los gestores en ejecución: apagar música
  detiene, encender arranca; ambiente usa setMuted y arranca si corresponde.
  El reset restaura ganancias antes de reactivar y persiste cada interruptor
  una vez, incluso si la caché de mute ya coincidía con el valor por defecto.
  Ambos gestores rechazan start dentro de un mundo. Ambiente limpia estado
  al entrar a un mundo también con volumen cero; cero retira los bucles y
  subirlo permite reconstruirlos. No crea bucles en un arranque a cero.
  El reloj y la respuesta al susurro respetan mute, volumen, actividad y mundo;
  no se premia un susurro inaudible/obsoleto. Stop cancela ventanas transitorias.
  La recuperación tras recursos retira bucles propios antes de reemplazarlos;
  ambas clases marcan instancias terminadas aunque falte cliente o falle stop
  del motor, y siguen limpiando las otras instancias. Música cancela timers.
  Nueva suite `tools/test_menu_ambience.py`: clase completa y 31 escenarios.
  Música amplía 11 a 16 y La casa 15 a 18: 39 escenarios nuevos, 65 en esas
  tres suites. Motor, registros, configuración e instancias de sonido son
  dobles; deadlines se inyectan por reflexión, sin esperas. La casa usa métodos
  extraídos y gestores de ciclo de vida dobles.
  El candidato `b8f1739` pasó esas tres suites, las anteriores y build en
  [CI 45442151263](https://github.com/Santi-PdR/GripeVerde/actions/runs/45442151263),
  artefacto `GripeVerde-jar` ID `14945091139`. Guardas locales sin JDK.
  No prueba audio audible, recarga real, E/S TOML ni GUI. Sin bump/release.

- **Teclas en extremos de volumen, posterior a `a9ec068`:** los tres
  deslizadores consumen Inicio/Fin/flechas/RePág/AvPág sin repetir callbacks,
  guardados o sonidos si el valor ya está en el extremo pedido. La base
  compartida normaliza el valor y cancela el gesto de ratón antes de aplicar.
  Si había una pulsación propia pendiente, sí se confirma una vez, incluso
  con valor igual, para no perder una edición con applyOnDrag=false.
  La suite de entrada añade diez escenarios (155 totales), incluidos teclas
  mantenidas, extremos y ratón diferido seguido de Inicio al mismo valor.
  La tarea Java con padre real comprueba también extremos y edición diferida.
  El candidato `a37fac0` pasó las suites de entrada, la regresión Java con
  clases reales y la compilación en [CI 45438029950](https://github.com/Santi-PdR/GripeVerde/actions/runs/45438029950).
  Artefacto `GripeVerde-jar` ID `14941729162`. Guardas locales sin JDK.
  Release `v0.401.0` verificada intacta por metadatos de API (asset `778229607`,
  10855632 bytes, SHA-256 `dd37d443b7307c1b3d0d09fc5befdaee6d1dd887bfca002d6e7bc3670ef0ee88`).
  Sin medición de latencia/disco ni prueba GUI; sin bump ni release.

- **Volumen de La casa, posterior a `fc85ac8`:** los mandos de música y
  ambiente usan ahora los getters/setters live de sus gestores de audio,
  no escrituras directas al TOML que dejaban intacta la caché de volumen.
  Se previsualiza sin E/S durante el movimiento y el callback final persiste
  mediante setUserVolume; al reconstruir se muestra el estado live actual.
  Restaurar valores también actualiza caché y configuración de ambos canales,
  conservando el reset de interfaz, interruptores y esquina del reloj.
  Nueva suite `tools/test_house_audio.py` obligatoria en ambos workflows:
  fábricas/reset y getters/setters reales extraídos, con slider/config dobles.
  Quince escenarios cubren caché ya cargada, preview sin guardado, commit,
  reconstrucción, extremos, reset tras preview y etiquetas de reset.
  El candidato `a9ec068` compiló y pasó los 15 escenarios nuevos y todas las
  suites anteriores en [CI 45437221199](https://github.com/Santi-PdR/GripeVerde/actions/runs/45437221199).
  Artefacto `GripeVerde-jar` ID `14941972949`. Guardas locales sin JDK.
  No prueba audio audible ni E/S TOML real. Sin bump, formato nuevo ni release.

- **Deslizadores de hasta 8 píxeles, posterior a `2546bd7`:** se usa
  todo el ancho del control para mapear el puntero solo cuando width<=8.
  Vanilla divide por width-8, lo que producía NaN al pulsar el centro de
  un mando de 8px e invertía la dirección al arrastrar uno más estrecho.
  Los tamaños normales siguen usando el método vanilla. Se conserva el
  callback diferido y el commit por gesto propio, sin nuevo guardado al mover.
  La suite Python añade 15 escenarios (145 totales) con anchos 1/4/8/9/12,
  centro y extremos; la regresión Java con padre real cubre los mismos anchos.
  El candidato `e5a7694` compiló y pasó los 145 escenarios, la tarea Java
  con padre/contenedor reales y todas las suites anteriores en
  [CI 45416748767](https://github.com/Santi-PdR/GripeVerde/actions/runs/45416748767).
  Artefacto `GripeVerde-jar` ID `14930979375`. Guardas locales sin JDK.
  No se ha validado el aspecto visual de controles tan estrechos en Minecraft.
  Sin bump ni release; asset/tamaño/digest de v0.401.0 reconsultados intactos.

- **Liberación fuera del deslizador, posterior a `873b650`:** Sonido,
  Opciones y La casa encaminan primero la liberación al DiaryPointerSlider
  enfocado que conserve una pulsación propia. Así el commit final también
  se ejecuta al soltar fuera de su rectángulo o encima de otro control.
  Se limpia el dragging del contenedor antes del callback. Si el deslizador
  se ocultó/desactivó, el gesto se cancela sin caer sobre otro widget; los
  eventos sin dueño o de botón secundario conservan la ruta vanilla.
  La suite Python extrae también los tres métodos de pantalla y añade 75
  escenarios (130 totales), con guardas que detectan nuevas pantallas con
  deslizadores sin captura. La tarea Java real añade ContainerEventHandler
  real y su hit-test, sin cliente: captura, fallback, cancelación y secundario.
  No reproduce foco nativo ni Screen/rendering reales; no confirma la causa
  global de clics fantasma. Los 130 escenarios Python/Java pasaron en
  [CI 45416014268](https://github.com/Santi-PdR/GripeVerde/actions/runs/45416014268),
  pero Gradle falló configurando Forge antes de compilar: `Invalid patcher
  dependency, could not resolve universal: null`. No hubo JAR del candidato
  `2546bd7`; el reintento del run no estuvo habilitado. El siguiente
  candidato `e5a7694` sí compiló y pasó también la tarea Java real de
  contenedor en CI 45416748767 (enlace arriba); el fallo de resolución de
  Forge no se repitió. Guardas locales sin JDK. Sin bump/formato/release.

- **Teclado de deslizadores, posterior a `3242de8`:** los tres mandos
  rechazan teclas si no están activos, visibles y enfocados, antes de ejecutar
  su código propio o delegar en AbstractSliderButton. Esto evita ajustes de
  controles ocultos y el fallback vanilla que aún podía editar un control
  desactivado si retenía canChangeValue. El evento rechazado también cancela
  cualquier gesto de ratón pendiente; al reactivar se puede editar normalmente.
  La suite Python añade nueve escenarios (55 totales) y modela el estado de
  edición retenido del padre. La regresión Java real amplía los casos con
  campos de foco/edición preparados por reflexión, sin cliente ni foco nativo.
  El candidato `cc2dca6` compiló y pasó los 55 escenarios de entrada,
  la regresión con padre vanilla real ampliada y las suites previas en
  [CI 45411620584](https://github.com/Santi-PdR/GripeVerde/actions/runs/45411620584).
  Artefacto `GripeVerde-jar` ID `14927831766`. Guardas locales sin JDK.
  Sin bump ni release; asset/tamaño/digest de v0.401.0 siguen intactos.
  Sin afirmación de clics fantasma resueltos en Minecraft; sigue pendiente
  probar dispatch de Screen y liberación fuera del widget en el cliente.

- **Gestos de deslizadores, posterior a `9e8b10e`:** base compartida
  DiaryPointerSlider para los tres mandos. Solo una pulsación propia habilita
  arrastre y commit; liberaciones ajenas/repetidas o botones secundarios no
  guardan ni suenan. Se cancela al perder foco real, desactivar/ocultar al
  recibir el siguiente evento, o cambiar por teclado. Se conserva el handoff
  false -> true que vanilla hace tras hacer clic incluso en el mismo control.
  Se elimina el clic vanilla duplicado al soltar y la doble previsualización
  durante arrastre de música/ambiente. `applyOnDrag=false` ahora difiere también
  la pulsación inicial, no solo los movimientos posteriores.
  Nueva suite Python obligatoria: 46 escenarios con la base compartida y
  métodos reales de entrada, padres/audio dobles. Nueva tarea obligatoria
  `verifySliderPointerRegression`: DiarySlider y padre vanilla reales, sin
  cliente/rendering/entrada nativa. Baseline pasa a 73 Java principales.
  El candidato `3242de8` compiló y pasó los 46 escenarios nuevos, la tarea
  Java con padre real y todas las suites previas en
  [CI 45410770641](https://github.com/Santi-PdR/GripeVerde/actions/runs/45410770641).
  Artefacto `GripeVerde-jar` ID `14927334748`. Guardas locales sin JDK.
  No prueba dispatch completo de pantalla, foco del SO ni causa de clics
  fantasma en Minecraft. Sin bump ni release.

- **Aperturas de portada, posterior a `46d48a6`:** el contador TOML
  `openCount` satura en su máximo declarado de 999999 en vez de intentar
  guardar 1000000 fuera del rango de Forge. Config y pantalla comparten
  `MAX_OPEN_COUNT`; en el máximo no se solicita un guardado inútil, pero
  siguen evaluándose los hitos de 50/100 aperturas. Se mantiene la guarda
  estática para no contar otra vez al redimensionar o reconstruir portada.
  Nueva suite `tools/test_title_open_count.py` obligatoria en CI: método real
  de registro con config/premios dobles y rango extraído de ClientConfig.
  Diez escenarios cubren umbrales, máximo, reinit y config aún no disponible.
  No simula fallos de disco tras un set exitoso ni prueba el TOML real.
  El candidato `c013800` compiló y pasó los diez escenarios nuevos y todas
  las suites anteriores en
  [CI 45406889147](https://github.com/Santi-PdR/GripeVerde/actions/runs/45406889147).
  Artefacto `GripeVerde-jar` ID `14925562874`. Guardas locales aprobadas sin
  JDK. Sin bump, cambio de formato ni publicación; asset/tamaño/digest de
  v0.401.0 reconsultados sin cambios. Los tres bloques actuales añaden 36
  escenarios Java (10 portada + 11 música + 15 descubrimientos/avisos),
  sin prueba de GUI ni reproducción de audio real.

- **Música: salto durante una pausa, posterior a `ff7b8c4`:** al iniciar
  una pista correctamente se cancela la espera anterior y su temporizador.
  Antes, un salto manual durante el silencio normal o el de la pieza fantasma
  dejaba esa espera armada y podía arrancar otra pista encima, perdiendo la
  referencia de la que ya sonaba. Si el motor o registro falla se conserva
  el reintento con pausa. No cambia la mezcla, duraciones ni premios.
  Nueva suite `tools/test_menu_music.py` obligatoria en ambos workflows:
  MenuMusic completo contra motor/registro/config/instancias dobles, con
  plazos forzados sin sleeps. Once escenarios cubren salto en pausa, fin
  natural de pausa, fallos y reintento, pieza fantasma, crossfade, inactivo,
  stop, entrada al mundo, desactivación y arranque idempotente.
  El candidato `46d48a6` compiló y pasó los 11 escenarios nuevos y todas las
  suites previas en [CI 45406093930](https://github.com/Santi-PdR/GripeVerde/actions/runs/45406093930).
  Artefacto `GripeVerde-jar` ID `14926660347`. Localmente solo guardas sin JDK.
  Sin prueba auditiva ni motor OpenAL real, ni bump/esquema/release.

- **Descubrimientos y avisos, posterior a `74d263d`:** `discover` rechaza
  IDs nulos/blancos antes de memoria, audio y notificaciones. `nameFor(null)`
  y `hintFor(null)` usan el mismo fallback `???` que un ID desconocido, sin
  consultar el cliente. Los IDs desconocidos no blancos siguen admitidos.
  La caché del sello incluye el texto de cabecera completo (con el recuento),
  para no reutilizar cifras antiguas si cambia el total sin cambiar el nombre.
  La cola de avisos en partida rechaza nombres solo blancos; mantiene su
  política existente de cuatro pendientes y descarte del más antiguo.
  Nueva suite `tools/test_discoveries.py` obligatoria en ambos workflows:
  clase Discoveries completa con cliente/fuente/memoria/audio dobles, método
  real de acortado, 15 escenarios de APIs, caché, límites, idiomas y colas.
  La suite real `verifyMemoryDataRegression` también cubre IDs inválidos sin
  inicialización ni E/S. El candidato `ff7b8c4` compiló y pasó los 15
  escenarios nuevos y las suites previas en
  [CI 45405235156](https://github.com/Santi-PdR/GripeVerde/actions/runs/45405235156).
  Artefacto `GripeVerde-jar` ID `14924144815`. Localmente solo guardas sin JDK.
  Sin prueba gráfica/GPU/audio real ni cambio de versión/esquema/release.

- **Sesiones: contadores y fechas, posterior a `36092e6`:** las visitas
  saturan en Long.MAX_VALUE y la racha consecutiva en Integer.MAX_VALUE,
  evitando negativos y pérdida de progreso al volver a cargar. Una última
  visita ausente no genera una falsa ausencia de miles de días; una fecha
  futura tampoco expone días negativos. En ambos casos se informa ausencia
  cero, se conserva la racha y se actualiza la última visita al día actual.
  No se corrige ni borra una primera visita futura. El aniversario sigue
  siendo exacto a los 365 días y el polvo requiere al menos siete días reales.
  `verifyMemoryDataRegression` añade 12 escenarios de fechas fijas usando
  la lógica y archivos reales: primera visita, máximos, mismo día, huecos,
  aniversario, fechas ausentes/futuras y persistencia/consumo de recordatorios.
  Los premios de racha ya están registrados en las fixtures, sin activar
  toasts, audio ni cliente. El candidato `aa0a154` compiló y pasó la suite
  ampliada y todas las previas en
  [CI 45399491030](https://github.com/Santi-PdR/GripeVerde/actions/runs/45399491030).
  Artefacto `GripeVerde-jar` ID `14922627282`. Guardas locales aprobadas sin
  JDK; sin prueba gráfica ni reloj del sistema alterado. Sin bump, esquema
  nuevo ni release; v0.401.0 mantiene asset, tamaño y digest publicados.

- **Cola de notas en ejecución, posterior a `70af1da`:** `queue` y
  `queueOnce` ignoran IDs nulos/vacíos/blancos antes de inicializar memoria.
  La inserción respeta el mismo límite de 256 notas que la carga, sin expulsar
  pendientes ni encolar guardados por duplicados o rechazos. `queueOnce`
  marca la nota solo si se aceptó o ya estaba pendiente (también con cola
  llena); un rechazo por falta de espacio permite reintentar más adelante.
  Se conservan IDs desconocidos no blancos sin trim; no se añade whitelist.
  Ampliada `verifyMemoryDataRegression` con las APIs reales y CONFIGDIR
  temporal: inválidos sin E/S, deduplicación, marcador once, cola llena,
  reintento y persistencia/recarga del orden y marcadores. El candidato
  `52acca0` compiló y pasó la suite ampliada y todas las previas en
  [CI 45063868391](https://github.com/Santi-PdR/GripeVerde/actions/runs/45063868391).
  Artefacto `GripeVerde-jar` ID `14769954904`. Localmente se ejecutaron solo
  comprobaciones estructurales, sin JDK. El reintento requiere otra llamada;
  no se añadió una cola secundaria ni recuperación automática de rechazos.
  Sin cambio de versión/esquema ni release, ni prueba de Minecraft gráfico.

- **Marginalia: distribución y caché, posterior a `c51733d`:** la caché
  incluye la identidad de fuente, texto y límites; nunca rescata líneas de
  otra nota cuando la nueva no cabe. Cada línea se ajusta al ancho, también
  las palabras largas, sin puntos suspensivos. Si no cabe ningún texto, la
  nota activa se difiere en vez de consumir tiempo invisible.
  Nueva suite `tools/test_marginalia_layout.py`: métodos reales de distribución
  y acortado con fuente doble, 16 escenarios más guardas de integración.
  El candidato `14a1727` compiló y pasó los 16 escenarios nuevos y las suites
  previas en [CI 45062755763](https://github.com/Santi-PdR/GripeVerde/actions/runs/45062755763).
  Artefacto `GripeVerde-jar` ID `14770596108`. Localmente solo se ejecutaron
  guardas estructurales (sin JDK). No prueba rendering, recarga de recursos
  sobre la misma instancia de fuente ni temporización real.
  Sin cambio de versión, esquema de memoria ni publicación.

- **Datos nulos y límites de memoria, posterior a `b48903e`:** se retiran
  IDs nulos/vacíos de descubrimientos, objetos y notas; entradas nulas del
  libro de firmas, y claves vacías/valores nulos de contadores. La limpieza
  precede los límites de 256 notas/4096 firmas, para que los huecos no expulsen
  entradas válidas posteriores. Se conservan IDs desconocidos no vacíos y el
  texto de firmas sin trim. Las APIs de memoria ignoran IDs/claves inválidos
  sin crear memoria ni encolar guardados; no se aplica una whitelist nueva.
  `bump` satura en Integer.MAX_VALUE en vez de volver negativo, manteniendo
  valores genéricos con signo; en el máximo no encola un guardado inútil.
  Esquemas <=0 parten de 1 antes del pipeline, evitando recorridos arbitrarios
  desde un entero negativo extremo. No cambia el esquema ni se mide tiempo.
  Nueva tarea obligatoria `verifyMemoryDataRegression`, con biblioteca/Gson/
  archivos reales: limpieza antes de límites, APIs, saturación y migración.
  El candidato `2fb0c67` compiló y pasó las pruebas nuevas de datos y
  todas las suites previas en
  [CI 45061875430](https://github.com/Santi-PdR/GripeVerde/actions/runs/45061875430).
  Artefacto actual `GripeVerde-jar` ID `14770075729`. Sin JDK local ni prueba
  Minecraft/red ni bump/release. La protección de esquemas futuros sigue
  aplicándose antes de interpretar estos campos y sus regresiones pasan.
  Asset v0.401.0 reconsultado tras publish: mismo ID/tamaño/digest.

- **Memoria de esquema futuro, posterior a `0705ed6`:** migrate solo
  evitaba bajar el número de esquema, pero los guardados posteriores podían
  reescribir el JSON con Data y borrar campos desconocidos. Ahora se inspecciona
  version antes de deserializar campos. Si principal, temporal o respaldo usa
  un esquema mayor que 3, se activa solo lectura durante toda la sesión: los
  cambios quedan únicamente en memoria de sesión y se avisa en el log. No se
  interpreta el contenido futuro, migra, renombra como corrupto ni se guarda
  encima. La comprobación se repite antes de escribir para detectar archivos
  nuevos aparecidos tras cargar. Se conservan las migraciones 1/2 -> 3 y la
  recuperación de copias conocidas. Para volver a persistir hace falta
  reiniciar con archivos/mod compatibles; no borrar copias automáticamente.
  Nueva tarea obligatoria check/build `verifyMemorySchemaRegression` con
  biblioteca/Gson/archivos reales: versiones numéricas, en cadena, enormes,
  campos con tipos futuros, las tres copias, guardados y recuperación normal.
  El candidato `f46025a` compiló y pasó las pruebas nuevas de preservación,
  migración y recuperación, junto a todas las suites previas, en
  [CI 45061015824](https://github.com/Santi-PdR/GripeVerde/actions/runs/45061015824).
  Artefacto actual `GripeVerde-jar` ID `14769198919`. Sin JDK local ni prueba
  Minecraft/red. Sin bump/release ni cambio de esquema. Asset v0.401.0
  reconsultado tras publish: mismo ID/tamaño/digest.
  Alcance: metadatos version legibles; no sincroniza ediciones externas
  concurrentes con el reemplazo del archivo ni interpreta formatos futuros
  sin ese metadato.

- **Espera del writer de memoria al cerrar, posterior a `53ba411`:**
  `flushForShutdown` era synchronized y esperaba al executor mientras retenía
  el monitor que `writeNow` necesita. Si había trabajo esperando el monitor,
  el worker no podía terminar hasta agotar los 3 s de espera, y podía quedar
  una escritura redundante. La espera sale del monitor; la comprobación de
  savePending y el intento final siguen sincronizados con el writer. Se
  conserva el presupuesto de espera y el tratamiento de interrupciones.
  Nuevas pruebas: 8 escenarios de métodos reales extraídos, executor real
  vigilado y E/S simulada (incluye ownership del monitor, fallo, timeout,
  interrupción y rechazo), más 3 guardas; ambos workflows exigen JDK 17.
  `verifyMemoryShutdownRegression` añade 12 comprobaciones de la biblioteca,
  executor y JSON reales en CONFIGDIR temporal, requerida por check/build.
  El candidato `02b2b3b` compiló y pasó los 8 escenarios, 3 guardas y
  12 comprobaciones de persistencia real, junto con todas las suites previas,
  en [CI 45059924937](https://github.com/Santi-PdR/GripeVerde/actions/runs/45059924937).
  Artefacto actual `GripeVerde-jar` ID `14769047321`. Sin JDK local. No mide
  tiempos de cierre ni ejecuta Minecraft; no es una garantía de persistencia
  ante corte eléctrico. Asset v0.401.0 reconsultado tras publish: mismo
  ID/tamaño/digest.
  Sin bump/release ni cambios de esquema de memoria.

- **Centro de cabecera Multijugador, posterior a `1874d7f`:** en ventanas
  de hasta 284 px lógicos el recorte mantiene su mínimo de 64 px, pero el
  centro sigue cambiando. La caché de título/subtítulo no tenía ese centro en
  la clave, dejando posiciones viejas al redimensionar. Se incluye el centro
  sin alterar el recorte ni el tamaño de la lista. La suite de cabecera añade
  6 escenarios (centro con recorte fijo, cache hit, fuente, título, subtítulo y
  ancho), total 16 escenarios Java y 3 guardas. El candidato `16b3a9c`
  compiló y pasó las pruebas nuevas y todas las suites anteriores en
  [CI 45059302545](https://github.com/Santi-PdR/GripeVerde/actions/runs/45059302545).
  Artefacto actual `GripeVerde-jar` ID `14768558762`. Son pruebas de métodos
  reales con fuente simulada, no rendering; falta revisar en Minecraft. Sin
  JDK local ni bump/release. Asset v0.401.0 reconsultado tras publish:
  mismo ID/tamaño/digest.

- **Contador de conocidas en Multijugador, posterior a `8c8c2b8`:** la
  caché de cabecera omitía el tamaño del historial reciente. Al volver de una
  conexión directa podía conservar el valor antiguo mientras no cambiaran
  servidores guardados, idioma, fuente o ancho. Se incluye conocidas en la
  clave y se consulta el tamaño de la lista en memoria antes de refrescar.
  La composición y ajuste del texto se extraen a `refreshServerCountCache`
  sin cambiar textos, reglas de espacio ni la lista vanilla. Nueva suite
  `tools/test_server_count.py`: 10 escenarios de método Java real con fuente
  simulada y 3 guardas estructurales; ambos workflows exigen JDK 17.
  El candidato `1874d7f` compiló y pasó los 10 escenarios y suites previas
  en [CI 45059028352](https://github.com/Santi-PdR/GripeVerde/actions/runs/45059028352).
  Sin JDK local ni prueba de render, cliente o red. Sin bump/release ni cambios
  en servers.dat.

- **Historial de servidores recientes, posterior a `f4c89b4`:** devuelve
  instantáneas inmutables (sin exponer la caché mutable), y lee en streaming
  hasta tres entradas únicas, en vez de cargar todo el archivo. `push` rechaza
  controles internos y UTF-16 mal formado para no romper el formato de una
  dirección por línea; conserva Unicode válido e IPv6 sin hacer DNS ni validar
  conexiones. Usa CONFIGDIR de Forge y el mismo nombre/formato de archivo.
  Escribe en temporal vecino y reemplaza atómicamente si el sistema lo admite,
  con fallback no atómico; no trunca el destino antes de escribir. Si falla,
  conserva la visita en memoria y otro push (incluso de la misma dirección)
  vuelve a intentar guardar. Los fallos se registran en vez de silenciarse.
  Nueva tarea `verifyRecentAddressesRegression` obligatoria en check/build:
  biblioteca y archivos reales, orden/límite/duplicados, inmutabilidad,
  Unicode, cola sin leer y fallo/reintento. El candidato `82117d5` compiló
  y pasó las pruebas nuevas y suites previas en
  [CI 45053023880](https://github.com/Santi-PdR/GripeVerde/actions/runs/45053023880),
  artefacto actual `GripeVerde-jar` ID `14765514124`. Sin JDK local ni prueba
  Minecraft/red. Asset v0.401.0 reconsultado tras publish: mismo ID/tamaño/digest.
  No hay garantía de durabilidad ante corte eléctrico, reintento automático ni
  persistencia de cambios pendientes al cerrar el proceso. Sin bump/release.

- **Protección del original ilegible CEDA, posterior a `7884ead`:** si
  falla la lectura del JSON propio, antes de cualquier reemplazo (importación
  CopyL o guardado posterior) se copian sus bytes a un archivo vecino único
  `gripeverde-dispatch.json.corrupt-*.bak`. No se pisan ni borran backups
  anteriores. Si no se puede conservar el original, save devuelve false,
  mantiene cambios en memoria pendientes y no reemplaza el destino. Sin CopyL
  no se escribe nada solo por abrir; el backup se difiere al primer guardado.
  Guardados normales posteriores no crean nuevas copias del mismo original.
  La suite real `verifyDispatchLoadingRegression` añade JSON truncado,
  raíces inválidas y UTF-8 inválido, con/sin CopyL, backups previos, bloqueo
  de recuperación y reintento. Añade un escenario de permisos POSIX que se
  omite explícitamente donde no se puedan aplicar (sin POSIX o proceso root).
  El candidato `6c5fd5a` compiló y pasó las suites en
  [CI 45051992150](https://github.com/Santi-PdR/GripeVerde/actions/runs/45051992150),
  artefacto `GripeVerde-jar` ID `14765723276`. El primer run `45051605076`
  compiló pero falló por timeout al resolver mappings en Maven Forge; no por
  un fallo de compilación o aserción. Sin JDK local. Asset v0.401.0 reconsultado
  tras publish: mismo ID/tamaño/digest. No recupera automáticamente el texto
  del archivo roto; permite rescate manual. No hay
  garantía frente a corte eléctrico ni ediciones externas concurrentes.
  Sin bump/release ni prueba Minecraft.

- **Foco y overlays en atajos CEDA, posterior a `01bea15`:** el sondeo de
  atajos se suspende si la ventana no está activa o hay un overlay de carga.
  Se reinicia el estado de flancos, también sin cliente/ventana, para no
  interpretar una tecla/botón ya mantenido al regresar como pulsación nueva.
  Debe soltarse y pulsarse otra vez. No cambia teclas, options.txt ni el envío
  explícito desde la ficha. Nueva suite `tools/test_dispatch_hotkeys.py` con
  17 escenarios que ejecutan métodos Java reales extraídos usando dobles de
  cliente/GLFW, más 3 guardas estructurales. Se exige JDK 17 en ambos workflows.
  El candidato `0cfc627` compiló y pasó los 17 escenarios, las guardas y
  todas las suites previas en
  [CI 45049746885](https://github.com/Santi-PdR/GripeVerde/actions/runs/45049746885).
  Artefacto actual `GripeVerde-jar` ID `14764659379`. El primer run detectó
  variables locales duplicadas en el switch del harness; corregido solo en
  el test. No es prueba del foco del SO, input nativo, eventos Minecraft ni
  red. Sin JDK local ni prueba en cliente. Sin bump/release: asset v0.401.0
  reconsultado tras publish, mismo ID/tamaño/digest.

- **Atajos duplicados al cargar CEDA, posterior a `042bcf6`:** se aplican
  también al cargar/importar las invariantes del editor: una sola ranura por
  tecla o botón, y la tecla de apertura reservada. En archivos con duplicados
  conserva el atajo de la primera ranura y desasigna los posteriores, sin
  borrar mensajes ni nombres. El archivo propio no se reescribe solo por
  cargar; el siguiente guardado explícito usa los atajos normalizados. CopyL
  sigue siendo de solo lectura. La suite de carga añade archivos propios y
  CopyL con duplicados de teclado/ratón y apertura no predeterminada.
  El candidato `5187caf` compiló y pasó todas las suites en
  [CI 45048410532](https://github.com/Santi-PdR/GripeVerde/actions/runs/45048410532),
  incluido `verifyDispatchLoadingRegression` y las pruebas anteriores de
  persistencia, autoguardado, direcciones y geometría. Artefacto actual
  `GripeVerde-jar` ID `14764642088`. Sin JDK local ni prueba en Minecraft.
  Sin bump/release: asset v0.401.0 reconsultado tras publish con el mismo
  ID/tamaño/digest. Pendiente probar carga/importación y atajos en cliente.

- **Carga parcial de CEDA/CopyL, posterior a `c578e0e`:** valores nulos,
  objetos o arrays donde se esperaba un campo escalar, y ranuras que no son
  objetos, ya no abortan la lectura completa. Solo ese campo/ranura vuelve a
  su valor predeterminado; se conservan los mensajes válidos posteriores y
  un archivo propio legible no dispara reimportación de CopyL. Las teclas se
  convierten de forma exacta: fracciones y enteros fuera de rango no pueden
  convertirse por truncamiento/desbordamiento en un atajo válido. Se admiten
  enteros numéricos o en cadena y se mantiene la compatibilidad wheelKey.
  Nueva tarea `verifyDispatchLoadingRegression`, requerida por check/build,
  usa Gson/biblioteca/archivos reales y carpetas config aisladas, sin cliente.
  El candidato `042bcf6` compiló y pasó todas las suites en
  [CI 45048141199](https://github.com/Santi-PdR/GripeVerde/actions/runs/45048141199),
  artefacto `GripeVerde-jar` ID `14764696211`. Sin JDK local. El primer run
  `45047902634` detectó una constante equivocada solo en el test (Right Alt
  no es Right Shift); se corrigió usando la constante GLFW, no un número.
  Alcance: JSON sintácticamente legible. Un documento totalmente ilegible
  todavía sigue la recuperación histórica desde CopyL; no se afirma recuperar
  archivos truncados ni se añade un sistema de backups. Sin bump/release.

- **Cierre externo de CEDA, posterior a `5e6a5e5`:** `removed()` también
  vacía la cola de guardado al sustituir la pantalla sin pasar por onClose,
  por ejemplo al desconectarse. Respeta el backoff de un intento fallido
  reciente para no duplicarlo. La suite de métodos de pantalla se amplía
  a 14 escenarios (salida externa, cierre fallido seguido de removed y
  salida limpia incluidos). El candidato final `1510bd8` compiló y pasó
  [CI 45045888583](https://github.com/Santi-PdR/GripeVerde/actions/runs/45045888583):
  14 escenarios de pantalla, 3 guardas estructurales y 89 comprobaciones de
  persistencia/Unicode, más las suites anteriores. Artefacto `GripeVerde-jar`
  ID `14763760675`. Sin pruebas Minecraft. Asset v0.401.0 reconsultado tras
  publish, mismo ID/tamaño/digest; no hubo bump ni release nuevo.
  Los cambios que no logren escribirse solo permanecen en memoria: no
  sobreviven al cierre del proceso.

- **Recorte Unicode de CEDA, posterior a `b8004f2`:** los límites de
  256 unidades UTF-16 del mensaje y 24 del nombre podían separar un par
  sustituto después de limpiarlo, dejando una mitad inválida. El recorte
  respeta el límite existente pero retrocede una unidad si cortaría el par.
  Se amplía `verifyDispatchPersistenceRegression` con límites exactos,
  caracteres suplementarios, sustitutos aislados, valores nulos y round trip
  JSON. No cambia los límites ni el EditBox vanilla; no garantiza soporte
  visual de emojis por la fuente. El candidato `5e6a5e5` compiló y pasó
  [CI 45045605899](https://github.com/Santi-PdR/GripeVerde/actions/runs/45045605899),
  incluidas 89 comprobaciones de persistencia/normalización; artefacto
  `GripeVerde-jar` ID `14763387599`. Release v0.401.0 reconsultado intacto.

- **Guardado del Parte/CEDA, posterior a `551329f`:** la edición usa
  `updateMessage` sin E/S y agrupa las pulsaciones durante 700 ms. Se conserva
  la API inmediata `setMessage` y el guardado de atajos. Un fallo mantiene
  los cambios pendientes en la biblioteca (también tras cerrar la pantalla),
  muestra un error localizado y reintenta como máximo cada 3 s en tick;
  cerrar fuerza un intento. Los atajos ya no afirman éxito tras un fallo.
  JSON se escribe en un temporal vecino y luego se reemplaza, atómicamente
  si el sistema lo admite, sin truncar previamente el destino. No equivale
  a garantía de durabilidad ante corte eléctrico; el fallback no es atómico.
  Pruebas añadidas: métodos reales de pantalla con reloj/almacén dobles
  (11 escenarios, más 3 guardas estructurales) y persistencia JSON/archivos
  reales en un directorio aislado de Forge mediante tarea Gradle requerida
  por check/build. El candidato `b8004f2` compiló y pasó las suites en
  [CI 45045285372](https://github.com/Santi-PdR/GripeVerde/actions/runs/45045285372),
  artefacto `GripeVerde-jar` ID `14763590784`. Sin JDK local.
  Son 192 claves en los 25 locales. Sin bump/release ni prueba en Minecraft.
  Asset v0.401.0 reconsultado: ID/tamaño/digest sin cambios.

- **Desfase de edición en DiaryTextField (posterior a `f173ab8`):** el margen
  dibujado de 4 px no coincidía con EditBox sin borde lógico. Se alinea el
  estado lógico con el renderer y se conserva frente a helpers que quitan
  el borde vanilla; los EditBox vanilla no cambian. Test Gradle de 12 casos
  geométricos reales aprobado junto al build de `ae796c7` en CI `45042852283`.
  No ejecuta mouse ni rendering. Asset v0.401.0 sin cambios de ID/tamaño/digest.
  Revisar clic/cursor, selección y desplazamiento de texto en cliente; no se
  afirma corregido el reporte general de clics fantasma. Sin bump/release.

- **Direcciones de servidor (posterior a `a1d58c7`):** la whitelist propia
  rechazaba IPv6 entre corchetes, aceptaba puertos fuera de rango y el readout
  confundía una IPv6 desnuda con host:puerto. Ahora se usa ServerAddress vanilla
  para validar/mostrar (sin DNS), con rechazo de espacios/controles internos.
  Editar servidor normaliza al guardar la IP, como el valor validado. Test
  Gradle nuevo con 38 comprobaciones, aprobado con build de `f173ab8` en
  CI `45042533041`. Prueba de conexión
  real no realizada. Sin cambios de servidores.dat hasta confirmar el formulario.

- **Idiomas, posterior a `d4109ba`:** se corrigen tres fallos identificados en
  código: perder selección pendiente/scroll al reconstruir, cabecera desplazada
  tras redimensionar con panel de ancho máximo y selección de teclado que no
  actualizaba el idioma pendiente. Se conservan Esc para cancelar y Listo para
  aplicar. Tres verificaciones locales y 11 casos de métodos Java reales
  extraídos pasaron en CI `45042270304`, incluido el build de `a1d58c7`.
  Falta prueba en Minecraft, incluido
  cambio de fuente Unicode, redimensión, flechas y cancelación. Sin release.

- **Scroll compartido (posterior a `9f3f9a1`):** el controlador no detectaba
  movimientos de barra/teclado externos a wheel y podía empujar la lista hacia
  su destino anterior en el siguiente tick. Ahora resincroniza ante cambios
  externos o sustitución de lista, sin cancelar la rueda acumulada normal.
  El test Java cubre 15 escenarios con dobles de Minecraft/lista; omitido
  localmente por falta de JDK, obligatorio en CI. El candidato `30d268f`
  compiló y ejecutó los 15 escenarios en CI `45041710607`. Prueba en Minecraft
  pendiente; asset v0.401.0 sin cambios de ID/tamaño/digest. Es un problema
  de desplazamiento identificado en el
  código, no una causa confirmada de los reportes generales de clics fantasma.

- **Ruta defensiva del scissor de Paquetes (posterior a `9dbd0ef`):** antes
  se tragaba un fallo de activación y se seguían dibujando filas sin recorte;
  además había operaciones entre adquirirlo y entrar al try/finally.
  Ahora se prepara la geometría antes y todo el repintado queda protegido
  inmediatamente por finally, sin continuar si activar el recorte falla.
  Guardas estáticas 18/18. El candidato `f152571` compiló y pasó las suites
  en CI `45041210093`. Prueba en Minecraft pendiente. Asset v0.401.0
  reconsultado tras publish: mismo ID, tamaño y digest.
  No se atribuye a esta ruta la causa de los clics fantasma ni un fallo de
  cliente confirmado. Sin cambios de entrada, versión o release.

- **Descripción de packs (candidato posterior a `64261bb`):** el repintado
  reducía la descripción normal a una línea, perdiendo el segundo renglón
  vanilla. Ahora usa Component y MultiLineLabel de hasta dos líneas, con el
  título y la descripción anclados a la geometría vanilla. Añade caché local
  acotada e invalidada por contenido/ancho y ciclo de pantalla. Guardas 16/16;
  candidato `e9e4896` compilado y suites aprobadas en CI `45040439067`.
  Prueba en Minecraft pendiente. Sin publicación ni cambios de entrada; asset
  v0.401.0 conserva ID/tamaño/digest. Revisar saltos de línea, estilos y scroll.

- **Avisos de packs incompatibles (candidato posterior a `d1d4e83`):**
  la banda opaca también borraba el aviso vanilla y siempre repintaba el nombre
  normal. Se repone el título de incompatibilidad y su descripción (dos líneas)
  con las condiciones visuales vanilla de hover/foco/táctil y de pack fijo y
  obligatorio. No modifica clics ni la confirmación de compatibilidad.
  Guardas estáticas: 14/14. El candidato `8708784` compiló y pasó las suites
  en CI `45039859475` tras sustituir el acceso a Entry protegida por la interfaz
  pública GuiEventListener. Prueba en Minecraft pendiente. No publicado como
  release: asset v0.401.0 reconsultado, mismo ID, tamaño y digest.

- **Candidato `4d37582`, posterior a `0aa6a25`:** al hacer scroll, las filas
  parcialmente visibles anclaban el texto a `drawTop`, desplazándolo respecto
  del icono; el umbral de altura visible también ocultaba texto antes de tiempo.
  Ahora texto y separador usan las coordenadas reales de la fila y el scissor
  hace el recorte. Pruebas estáticas de listas: 12/12 (incluido modelo de 4.536
  casos), conectadas al CI. El candidato `4d37582` compiló en CI `45034644163`,
  incluida la suite de listas. Falta prueba en Minecraft; no publicado como
  release. No cambia el despacho de ratón ni confirma resueltos los clics
  fantasma. El asset de v0.401.0 conserva ID, tamaño y hash tras esta CI.

- **Última publicación verificada:** `v0.401.0`, tag dirigido al commit
  `e0f845007681e92e747e04127169f483e159456b`; JAR de 10.855.632 bytes, SHA-256
  `dd37d443b7307c1b3d0d09fc5befdaee6d1dd887bfca002d6e7bc3670ef0ee88`. El CI
  `44997077455` pasó en `build` y `publish`.
- La v0.401.0 alinea el fallback de Mundos con el orden de redondeo de vanilla
  al resolver filas con scroll fraccionario. Es un ajuste puntual, no una
  confirmación de que el reporte general de clics fantasma esté resuelto.
- Revisión estática de Paquetes encontró que el repintado opaco borraba los
  rótulos de ambas columnas y dejaba corta la zona cubierta: el vanilla aloja
  las flechas sobre el icono izquierdo y dibuja 157 px de texto a la derecha.
  El candidato repone las etiquetas, cubre esa franja completa, usa la
  descripción extendida y recorre solo las filas visibles sin cortar la lista
  en 64 elementos. Acota el papel al viewport y conserva la entrada vanilla.
  No se bumpó ni publicó: falta probarlo en Minecraft. Geometría contrastada
  con las clases vanilla 1.20.1: encabezado 13 px, texto en `rowLeft + 34`,
  controles dentro del icono. Las guardas estáticas pasan 9/9 pruebas de regresión.
  La consulta del asset `778229607` confirma el tamaño y digest anteriores;
  no se descargó ni inspeccionó de nuevo el JAR publicado. El candidato
  `1532c19` compiló en CI `44999893206`; tras el job `publish` se comprobó
  que el asset mantiene su ID, tamaño y digest. No sustituye la v0.401.0.
- **Pendiente de confirmación en Minecraft:** Paquetes de recursos, clics
  fantasma e interfaz visual de Un Jugador, además de revisar los clics de
  Mundos. No se afirma que estén corregidos sin prueba en cliente.
- Las correcciones mantienen la lógica vanilla. El CI acredita compilación,
  recursos, localización y espejos, pero no cómo se ve o responde la interfaz.
- El CI (`.github/workflows/build.yml`) corre `verify_mirrors.py`,
  `lint_java.py`, `tools/ci/test_release_gate.py`, `tools/ci/test_installer.py`
  y `./gradlew clean build`. El sandbox no dispone de Java; la compilación
  semántica se confirma en el CI de cada entrega. Los PR nunca publican y el
  job `publish` no sobrescribe un release existente.
- El instalador verificado está en `tools/install-latest.ps1`: resuelve el
  último release, valida tamaño, digest SHA-256 e identidad/versión del JAR,
  instala y vuelve a comprobarlo antes de retirar otros JAR de GripeVerde y la
  carpeta heredada de respaldos. No crea copias. El script no se ha ejecutado
  desde este entorno en la PC del usuario.
- **KI-79 (CEDA Dispatch / CopyL)** sigue fuera de este repositorio: la corrección
  está preparada en `tools/copyl/0001-copyl-3.9.5-one-text-pass.patch` y falta
  publicarla en `Santi-PdR/Lclient`, donde esta sesión no tiene permiso de escritura.
- Licencia: `mods.toml` declara todos los derechos reservados. El README explica
  qué se permite en la práctica (descargar y jugar sí; redistribuir no).
- Documentación: `README.md` es la portada para compartir, `CONTRIBUTING.md` la
  guía de trabajo, `docs/CONTEXTO_MODMENU.md` la tabla de hojas y medidas,
  `REVISION_MOD.md` quedó marcado como documento histórico de la v0.22.0.

Las secciones de versiones anteriores que vienen abajo son instantáneas
históricas: no reabren un KI salvo que una sección posterior lo mencione.


## v0.30.0 - La hoja entera (2026-08-24)

### Cambios cerrados
- **Backup previo**: `/home/user/GripeVerde-backup-pre-v0.30.0-6ac186f.bundle`
  (--all, verificado).
- **Pluma de bitacora entera** (feedback owner: "una parte si otra no
  quedaba rara"): la escritura cubre desde la entrada vigente hasta el
  fin del documento, al ritmo del lector; regla de piso (lo lejano
  arriba de media pantalla ya impreso) — sin huecos al bajar de golpe.
- **Lupa ilegible corregida** (errata propia): papel claro + letra de
  tinta (era tinta sobre tinta).
- **Hovers -40%** (pedido).
- **Solapes de texto corregidos** (reporte owner): mensaje del dia a la
  izquierda de la firma (ya no sobre los botones), firma nunca en la
  franja del gramofo, linea fix de Holloway con clamp sobre la grilla y
  divisor debajo, flavor de sonido omitido si no hay aire sobre los
  sliders; elipsis al ancho del papel en citas largas.

### Riesgos activos / KI nuevos
- **KI-65 (v0.30.0)**: validar en cliente real: (a) la pluma cubre toda
  la bitacora al bajar (entrada a entrada, pareja), nunca huecos al
  bajar rapido con la barra, el click lo cierra todo y la segunda visita
  llega impresa; (b) la lupa se LEE (papel claro/letra tinta) y sigue
  recorriendo con Enter; (c) los hovers suenan percibiblemente mas bajos
  sin desaparecer; (d) los textos del titulo (firma + mensaje del dia en
  fecha especial), del gabinete (sabor + linea fix con Holloway
  descubierto) y de la sala de sonido NUNCA quedan bajo botones ni fuera
  del papel en GUI scale 2/3/4 y minimal; (e) regresion nula: vuelta
  cortes, pluma-gracia, lacre multi-edicion, folio intactos.
- KI-53 a KI-64 siguen abiertos; jar candidato para Agus: **0.30.0**.

## v0.29.0 - La vuelta y la lupa (2026-08-24)

### Cambios cerrados
- **Backup previo** (regla consolidada):
  `/home/user/GripeVerde-backup-pre-v0.29.0-5dee740.bundle` (--all,
  verificado).
- **Transicion de regreso rediseñada** (feedback del owner: la salida
  ceremonial no gustaba): vuelta cortes de 170 ms — velo tenue + banda
  superior que se repliega con filo bronce; salpicaduras/gotas/barrido
  largo quedan solo para AVANZAR. La pila de mesas ya sabia distinguir
  regreso de avance: solo cambio el gesto.
- **Optimizacion del velo**: cache por clase, config una vez por
  apertura, fast path costo cero fuera del efecto.
- **Silencio al tocar** (pedido expreso): `silenceKnock` retirado;
  `answerWhisper` pura. 35/35 sonidos siguen en uso.
- **Lupa de la bitacora**: busqueda por palabra en la cronica (apertura
  `/`, Ctrl+F o toque; Enter/Shift+Enter recorre; Esc olvida). Marcas de
  bronce por renglon, contador, caret (quieto con destellos reducidos),
  folio que se corre si falta sitio.

### Riesgos activos / KI nuevos
- **KI-64 (v0.29.0)**: validar en cliente real: (a) la VUELTA se siente
  breve y correcta en cada combinacion de mesas y en GUI 2/3/4 (banda
  alta, 170 ms, sin gotas), mientras AVANZAR conserva toda la ceremonia;
  (b) tocar el escritorio/titulo en silencio YA NO hace ningun sonido
  (susurro abierto sigue contestando — easter egg intacto); (c) la lupa:
  escribir "cordon" o "campana" salta a las apariciones, el contador
  coincide, Enter/Shift+Enter recorre sin saltarse ninguna, Esc cierra
  sin cerrar la pantalla, y en escala 4 el folio se corre a la izquierda
  sin pisar el cuadro; (d) con reducedMotion no hay vuelta ni ceremonia,
  solo fundido; (e) regresion nula: pluma, folio, lacre multi-edicion,
  gramofo y "sentarse de nuevo" intactos.
- KI-53 a KI-63 siguen abiertos; el jar candidato para Agus pasa a ser
  **0.29.0**.

## v0.28.0 - Las gotas y los folios (2026-08-24)

### Cambios cerrados
- **Backup previo** (regla consolidada):
  `/home/user/GripeVerde-backup-pre-v0.28.0-d40c820.bundle` (--all,
  verificado).
- **Gotas de tinta en el pliegue**: 3 gotas se desprenden del filo (30/55/
  80% del barrido) y resbalan hasta 26 px en el sentido del pliegue con
  rastro fino, 550 ms de vida, alfas ≤ 85/40. Con movimiento reducido:
  fuera.
- **Folio de la bitacora**: marca centrada al pie del papel "folio N · M"
  viva con el scroll; bajo el contenido, dentro del panel, jamas pisa el
  folio escondido del easter egg (ese va por el scrolleo) ni el boton de
  cerrar.
- **Lacre en entradas saltadas**: si `lastSeenVersion` quedo atras mas de
  una edicion, TODAS las cabeceras de version posterior llevan sello NUEVO
  esta visita (triple numerico, parser tolerante); la pluma sigue solo en
  la vigente.
- **Subtitulos del titulo**: pools ampliados 9 → 12 lineas por idioma y
  contexto (hospedajes y arsenales, ES/EN).

### Riesgos activos / KI nuevos
- **KI-63 (v0.28.0)**: validar en cliente real: (a) las gotas resbalan en
  el SENTIDO del pliegue (cae al avanzar, sube al regresar) y no dejan
  marca permanente ni destellan; (b) el folio dice el numero correcto en
  GUI scale 2/3/4, al hacer resize en vivo y con scroll por rueda, teclas
  y arrastre de barra; nunca se monta sobre el boton Cerrar ni el texto;
  (c) instalando encima de una 0.25.x (simular saltando ediciones): todas
  las entradas nuevas llevan lacre y solo la 0.28.0 se escribe a pluma;
  (d) los 12 subtitulos rotan sin salirse de su cajita en ambos idiomas;
  (e) regresion nula: pliegue direccional, pluma, golpe sordo y gramofo
  intactos.
- KI-53 a KI-62 siguen abiertos; el jar candidato para Agus pasa a ser
  **0.28.0**.

## v0.27.0 - El pliegue y la pluma (2026-08-24)

### Cambios cerrados
- **Backup previo** (regla vigente):
  `/home/user/GripeVerde-backup-pre-v0.27.0-aa0ff79.bundle` (--all,
  verificado con `git bundle verify`).
- **Cortina direccional**: la tinta baja al avanzar a una mesa nueva y
  sube al regresar a una ya visitada (pila de mesas en `DiaryTransitions`
  alimentada desde `ScreenEvent.Opening`, con la pantalla nueva leida
  despues del redirect vanilla). Arranque sin historia: siempre baja.
- **Salpicaduras del filo**: 5 gotas diminutas por apertura (semilla
  propia, alfas ≤ 95, cola de 500 ms); con movimiento reducido, fuera.
- **La hoja se acuesta**: sombra interior breve de 450 ms tras el destape
  (solo opacidad, alfa ≤ 20; tambien con movimiento reducido).
- **V4 — la cronica se escribe a pluma**: la entrada de la version recien
  instalada se escribe letra a letra solo en su primera visita (170
  chars/s min, techo 6,5 s), con plumín que sigue el wrap real, rasguño
  quedo por tramos y click que la termina. Movimiento reducido: hoja
  entera. Destellos reducidos: tinta del plumín quieta.

### Riesgos activos / KI nuevos
- **KI-62 (v0.27.0)**: validar en cliente real: (a) el SENTIDO del pliegue
  en toda combinacion de mesas (titulo↔opciones↔cronica↔idiomas↔sonido↔
  hospedajes↔archivo, pausa dentro de mundo, volver por Esc y por boton
  Cerrar): siempre baja al avanzar y sube al volver, jamas al reves; (b)
  las salpicaduras no destellan ni dejan manchas permanentes; (c) la pluma
  se ve bien en GUI scale 2/3/4, el plumín sigue la ultima letra con el
  ancho de panel cambiando (resize en vivo) y el rasguño no machaca la
  musica; (d) la pluma se escribe UNA sola vez por version (segunda
  visita: hoja entera) y un click la completa sin tragarse el gesto
  (sello NUEVO, folio y asteriscos siguen respondiendo); (e) con
  movimiento reducido no hay pluma ni salpicaduras y el fundido sigue;
  (f) regresion nula: la cortina 0.26.0 y el oido 0.26.0 intactos.
- KI-53 a KI-61 siguen abiertos; el jar candidato para Agus pasa a ser
  **0.27.0**.

## v0.26.0 - Las hojas y los faroles (2026-08-24)

### Cambios cerrados
- **Backup previo** (pedido expreso del owner, nueva regla):
  `/home/user/GripeVerde-backup-pre-v0.26.0-18e178d.bundle` (--all,
  verificado con `git bundle verify`).
- **Transicion entre interfaces** ("efectos visuales al cambiar de
  pantalla"): `DiaryTransitions` (nueva) sobre `ScreenEvent.Render.Post`:
  cortina de tinta que revela la hoja nueva de arriba abajo en ~260 ms
  (velo sepia + franja con filo bronce); con movimiento reducido, fundido
  breve sin barrido; solo pantallas del gabinete (paquete
  `client.screens`), jamas vanilla.
- **Faroles reactivos**: la mano del lector (30 px) ensancha el halo x1.5
  y aviva la llama con ease en tick; topes 255 porque `withAlpha` no
  clampea; respeta movimiento reducido y todas las escalas de GUI.
- **Crónicas reescritas** (0.24.1/0.25.0/0.25.1 x25): vocabulario de
  documento de la vida real, sin terminos de taller (hexadecimal,
  crossfade, literal, clic).

### Riesgos activos / KI nuevos
- **KI-61 (v0.26.0)**: validar en cliente real: (a) la transicion se ve al
  abrir TODA pantalla del gabinete (titulo ↔ opciones ↔ cronica ↔
  archivo ↔ sonido ↔ pausa) en GUI scale 2/3/4 y en minimal mode, sin
  velo trabado ni parpadeo raro al encadenar pantallas rapido; (b) con
  movimiento reducido solo fundido; (c) los faroles del titulo respiran
  bajo la mano sin apagarse nunca; (d) las crónicas 0.24.1-0.26.0 se leen
  naturales en ES y EN; (e) regresion nula: entrada a mundo sigue
  silenciando el ambiente; (f) los sonidos recableados (V2-resto): abrir
  multijugador suena distinto a abrir cronica/idiomas o la sala de sonido,
  el boton ">>" del gramofo no suena a pestillo, tocar el escritorio sin
  susurro devuelve un golpe sordo quedo y contenido (no se apila con
  clics rapidos), y volver al titulo desde una subpantalla suena a
  "sentarse de nuevo" (la primera apertura del arranque NO debe sonar).
- KI-53 a KI-60 siguen abiertos; el jar candidato para Agus pasa a ser
  **0.26.0**.

## v0.25.2 - El telegrama no pisa la mesa (2026-08-23)

### Cambios cerrados
- **Cartel del easter egg ilegible en GUI scale 3-4** (reporte owner): los
  clamps de Y se anulaban (uno esquivaba la mesa, el siguiente re-clavaba
  en `safeTop`); reordenados: jamas pisar botones, jamas salir de pantalla,
  y si no hay banda libre el cartel sube sobre la franja del logo. `boxW`
  con techo en el ancho real de pantalla.
- **Sello FRAUDE solapado en escala 3-4**: estaba fijado a 46 px del borde
  inferior del poster del elixir; ahora se estampa DESPUES del texto
  (`cursorY + 6`), nunca encima, con tope dentro del papel y clamp
  horizontal.
- **Docs/tooling**: deploy vigente = comandos PowerShell INLINE (sin .ps1
  nuevos); regla permanente registrada: cada entrega termina con el bloque
  PW inline de actualizar+compilar+desplegar.
- **Espejo Python reconstruido dentro del repo** (`tools/verify_mirrors.py`,
  antes vivia fuera y se perdia entre snapshots). Confesion: el sello 8
  "lint de literales numericos" anunciado en v0.24.1 quedo documentado pero
  NUNCA se escribio — entra en vigor ahora, dentro del repo, con dos
  errores propios ya corregidos (guardas de sufijo donde `"" in "fFdD"` es
  True en Python y F/D finales de literales hex son digitos, no sufijos).
  Auto-test: 25/25 casos (0xD20PL y familia rechazados); 8/8 sellos +
  balance sobre 8741 literales y los 60 Java.

### Riesgos activos / KI nuevos
- **KI-60 (v0.25.2)**: validar en cliente real con GUI scale 2, 3, 4 y
  Auto: (a) disparar un easter egg del titulo (DOCTOR, PEREIRA, sello) y
  comprobar que el telegrama NUNCA toca la mesa de botones ni se sale por
  arriba a cualquier alto de ventana; (b) con `fraude_stamp` activo (tras
  HOLLOWAY), el sello FRAUDE queda dentro del cartel del elixir sin tapar
  sus lineas en todas las escalas; (c) regresion visual nula en escala 2
  (el layout clasico queda igual).
- KI-53/54/55/56/57/58/59 siguen abiertos; el jar candidato para Agus pasa
  a ser **0.25.2**.

## v0.25.1 - El cilindro original (2026-08-23)

### Cambios cerrados
- **Lluvia sintetizada "bugeada" (reporte owner en cliente)**: el loop
  regenerado por sintesis en 0.24.0 no convencio al oido. El owner pidio
  usar "los sonidos que ya existian": se restauran los masters originales
  de lluvia (recuperado del commit 447c290) y viento, amplificados en vez
  de regrabados.
- **Lluvia**: ganancia pura, normalizada a pico ~0.83 conservando la
  cresta (~19); sin limitadores (descartado un soft-knee con NaN y picos
  >1.0; rehecho desde el master). Mezcla del loop 0.30 -> 0.45.
- **Viento**: master original amplificado a RMS ~0.085 (pico 0.80).
- **Costuras**: medidas 0.0076 (lluvia) y 0.0000 (viento): empalmaban
  limpios; no se añadio crossfade; duraciones y nombres intactos (30 s).
- `tools/audio/regenerate_menu_ambience.py` archivado con nota (ya no es
  fuente de esos loops).

### Riesgos activos / KI nuevos
- **KI-59 (v0.25.1)**: validar en cliente real: (a) la lluvia es la
  grabacion original — gotas separadas, sin estatica ni chasquidos, loop
  sin clicks en el empalme; (b) el viento es el original, presente de
  fondo sin silbidos raros; (c) el slider de ambiente mueve ambos en vivo
  y la musica sigue sin ser tapada; (d) en tormenta forzada
  (`STORM_CHANCE = 1.0f` temporal) la lluvia toma protagonismo (x1.8, osea
  0.81 de ganancia) SIN distorsionar; (e) la ciudad, los susurros y los
  pasos (contenido original x3 de 0.24.0) suenan naturales.
- KI-53/54/55/56/57/58 siguen abiertos; el jar candidato para Agus pasa a
  ser **0.25.1**.

## v0.25.0 - El que mira la tormenta (2026-08-23)

### Cambios cerrados
- **Tres easter eggs nuevos** (pedido del owner): `storm_watcher`
  (`LivingAtmosphere.flashCount()` nuevo, incrementado en ambos puntos donde
  nace un destello; la vigilia marca linea base al abrirse en noche de
  tormenta y otorga la ficha al tercero; con destellos reducidos no se
  regala), `drop_catcher` (hit-test `rainDropAt`/`scareDrop` sobre las 40
  gotas en vuelo; plink de aguja; zona de botones excluida para no tragar
  clics) y `code_doctor` (palabra DOCTOR en el telegrafo oculto: susurro +
  campana baja + contador `doctor_signed`). Archivo: 52 fichas; notas
  N_FLASH3/N_DROP/N_DOCTOR; nombres y pistas bilingues en el registry (sin
  claves lang nuevas: 93).
- **Tooling (deploy.ps1)**: el script leia la version de `build.gradle`
  ANTES de sincronizar la rama; cuando la version cambiaba entre local y
  remoto, gradle compilaba el jar nuevo pero la copia buscaba el del release
  anterior (`No se genero gripeverde-0.24.0.jar` tras un BUILD SUCCESSFUL
  al desplegar 0.25.0). Corregido el archivo existente: la version se lee
  despues del reset y el jar se localiza por glob. Sin .ps1 nuevos: el
  owner opera con comandos inline.

### Riesgos activos / KI nuevos
- **KI-58 (v0.25.0)**: validar en cliente real: (a) con tormenta forzada
  (`MenuAmbience.STORM_CHANCE = 1.0f` temporal) quedarse tres relampagos en
  el titulo otorga `storm_watcher` y su nota; que NO se otorgue con
  destellos reducidos; (b) clic sobre una gota en vuelo la devuelve al cielo
  con plink y otorga `drop_catcher`; los clics en botones nunca se tragan;
  (c) escribir DOCTOR en la vigilia otorga `code_doctor` con susurro y
  campana; (d) la Sala de consulta muestra 52 fichas y las tres nuevas
  tienen nombre y pista en ES y EN; (e) los huevos anteriores (sello roto,
  diapason, telegramas) siguen desbloqueandose igual.
- KI-53/54/55/56/57 siguen abiertos. Candidata a distribuir a Agus: la
  **0.25.0**, que incluye el crash fix, el ambiente reparado, lo visible y
  estos tres huevos.

## v0.24.1 - La errata del cronista (2026-08-23)

### Cambios cerrados
- **Build roto en 0.24.0 (errata propia)**: `PaperTexture.java:95` declaro
  `new java.util.Random(0xD20PL)` con una P —no es digito hexadecimal— y
  `compileJava` fallo con `malformed floating-point literal` (3 errores) en
  el primer `deploy.ps1` del owner. El sandbox no tiene JDK y el espejo
  solo verificaba balance de llaves: por eso salio sellada. Semilla corregida
  a `0xCA1DAL`; comportamiento identico (gotas deterministas, otra
  secuencia) y sin ningun otro cambio funcional respecto a 0.24.0.
- **Sello 8 del espejo Python**: nuevo `verifyJavaLiterals` —lint de todos
  los literales numericos de los 60 .java (hex/binario/octal/decimal/
  flotante, sufijos fFdDlL, octales con 8/9, floats hex con sufijo ilegal)
  tras retirar comentarios y cadenas preservando numeros de linea.
  Demostrado: detecta `0xD20PL` y rechaza la errata antes de sellar.

### Riesgos activos / KI nuevos
- **KI-57 (v0.24.1)**: validar en cliente real: (a) `deploy.ps1` compila y
  copia `gripeverde-0.24.1.jar`; (b) el reloj del Title muestra v0.24.1;
  (c) las gotas siguen resbalando por los pergaminos (patron distinto,
  misma densidad) y se aquietan con movimiento reducido; (d) repetir
  INTEGRO el checklist de KI-56, que quedo pendiente porque la 0.24.0
  nunca llego a existir como jar.
- KI-53/KI-54/KI-55/KI-56 siguen abiertos y sin cambios. Para Agus: enviar
  **0.24.1** (incluye el hotfix del crash, el ambiente reparado y todo lo
  visible; la 0.24.0 no compilo jamas).

## v0.24.0 - El viento vuelve a soplar (2026-08-23)

### Cambios cerrados
- **Ambiente mudo (diagnostico)**: no era el motor ni los relojes — eran los
  archivos. `wind_urban_loop.ogg` media RMS 0.0006 (-64 dB; a la ganancia
  0.35 del codigo salia a ~-73 dB, inaudible), `rain_...` 0.026, `city_...`
  0.034, `ambient_occasional` 0.0056, `footsteps_distant_1` 0.0077. Musica,
  UI y raros siempre se oyeron: por eso el sintoma era "sin ambiente" con
  clics y truenos presentes.
- **Activos regenerados** con `tools/audio/regenerate_menu_ambience.py`
  (nuevo; sintesis procedural con semilla fija, idempotente por umbral RMS;
  crossfade de 2.5 s inicio/fin para loops sin chasquido; picos con margen
  para el sobresalto del codificador Vorbis): viento y lluvia sintetizados a
  RMS ~0.12-0.13; ciudad x3; susurro x3; paso 1 x3.
- **V1**: Changelog salta a la entrada de la version instalada la primera
  vez que se abre tras actualizar y la sello de lacre "NUEVO/NEW" la marca
  durante la visita (`ChroniclerMemory.lastSeenVersion`, campo tolerante con
  memorias viejas: null -> "" en accesores).
- **V3**: Noche de tormenta (~14% de sesiones; sorteo por JVM): lluvia
  visual x2 con mas viento y brillo, relampagos cada 3.5-9.5 s, mezcla
  ambiente lluvia x1.8 / viento x1.25 / ciudad x0.8, capa rara cada 14-26 s
  con trueno casi garantizado, velo oscuro en titulo y pergaminos; ficha
  `storm_night` + marginalia. Respeta reduceFlashes y reducedMotion.
- **V5**: 7 gotas (14 en tormenta) resbalan por todos los pergaminos via
  `PaperTexture`; quietas con movimiento reducido.
- **Easter eggs nuevos**: `seal_breaker` (9 toques rapidos al sello ->
  esquirlas de lacre + `ui.paper_fall`, que sale del allowlist del sello de
  uso) y `sound_keeper` (diapason al margen del regulador de ambiente ->
  `ui.success`, segundo evento que sale del allowlist). El archivo pasa a
  50 fichas; `N_MANY_CARDS`/`N_ARCHIVE_COMPLETE` computan la cifra desde
  `Discoveries.ALL.length`.
- **Higiene**: `MenuAmbience.stop()` al entrar a un mundo (los loops ya no
  siguen sonando bajo el gameplay) y `start()` se niega con nivel cargado.

### Riesgos activos / KI nuevos
- **KI-56 (v0.24.0)**: validar en cliente real: (a) el ambiente se oye con
  claridad sin tapar la musica (viento presente, lluvia de fondo, campanas
  de la ciudad), y el slider de ambiente los mueve en vivo; (b) una sesion
  forzada de tormenta (cambiar temporalmente `STORM_CHANCE` a 1.0f en
  pruebas o repetir aperturas) muestra lluvia doble, relampagos frecuentes
  y la ficha `storm_night`; (c) la Cronica se abre en 0.24.0 con sello
  NUEVO solo en la primera visita; (d) las gotas resbalan por los
  pergaminos y se quedan quietas con movimiento reducido; (e) romper el
  sello a golpes suena a papel y suma ficha; el diapason suena y suma
  ficha; (f) al entrar a un mundo la calle calla y al volver reaparece;
  (g) las voces/sliders vanilla de la lista heredada siguen intactos.
- KI-53/KI-54/KI-55 siguen abiertos y sin cambios (cliente real + reenvio
  del jar corregido a Agus, que sigue en 0.22.0: conviene enviarle 0.24.0,
  que incluye el hotfix del crash y el ambiente reparado).

## v0.23.1 - Sellos y relojería (2026-08-23)

### Cambios cerrados
- Nuevo sello `verifyGripeVerdeSubtitles`: toda clave `subtitle` no vacia de
  sounds.json debe existir, no vacia, en los 25 lang.
- Nuevo sello `verifyGripeVerdeSoundUsage`: falla si un SoundEvent
  registrado no aparece en el codigo. Los 10 eventos legacy sin uso
  (censo del informe) quedan en allowlist grandfathered, documentados en
  la javadoc de ModSounds, hasta decidir conexion o retirada; el sello
  avisa si alguno deja de ser legacy.
- ChroniclerMemory: SCHEMA_VERSION + pipeline migrate() documentado (pasos
  N→N+1 idempotentes; esquema mas nuevo se conserva con aviso) y sanitize
  de bounds (contadores negativos, firstVisitDay incoherente, nulls en
  map, caps de listas).
- MenuAmbience migra a reloj monotonico nanoTime junto con el rastreo de
  calle de LivingAtmosphere (coche del sepulturero): sus unicos puntos de
  contacto para `lastBellMs` ya usan el mismo reloj.
- CI: `tools/ci/activar-ci.ps1` confirma 2 vias bloqueadas en sesion (git
  push y API, 403/workflows-permission) y activa la CI con credenciales
  locales del owner en un paso.
- Bump: 0.23.0 -> 0.23.1. Conteos sin cambios: 60 Java, 25 lang (93
  claves), 25 cronicas, 35 eventos, 42 OGG.

### Riesgos activos / KI nuevos
- **KI-55 (v0.23.2)**: validar en cliente real el hotfix del crash del
  easter egg: clic repetido en el sello del titulo con movimiento normal
  (maquina de escribir) ya no produce `ArrayIndexOutOfBoundsException` en
  ningun fotograma; el telegrama aparece y desaparece con normalidad.
  Pendiente operativo: reenviar el jar v0.23.2 al jugador que reporto el
  crash (su instancia sigue en v0.22.0) y confirmar que su sesion arranca.
  El reporte original (2026-08-23): 4 crashes consecutivos en
  `DiaryTitleScreen.drawEasterEggMessage`, Forge 47.4.10, Java 17.0.8.
- **KI-54 (v0.23.1)**: con CI activada (activar-ci.ps1) confirmar build
  verde en la rama y luego en cliente: hearse/cuervos/campana se comportan
  igual tras la migracion a nanoTime; la memoria recuperada sigue
  escribiendose y recuperandose (sanitize/migrate intactos); los 7 sellos
  pasan locales.
- KI-53 sigue abierto para la parte de cliente de v0.23.0 (audio vanilla
  callado, watchdog F3+T, toggle destellos, subtitulos, Ctrl+0 off,
  reemplazos exactos).

---

# HISTORIAL DE VERSIONES E INSTANTANEAS (NO OPERATIVO)

Todo lo que sigue se conserva para trazabilidad. Los estados, riesgos, tags,
rutas y planes llamados "actuales", "activos" o "vigentes" pertenecen a la
version bajo la que fueron escritos; no sustituyen el estado v0.23.1 de la
primera seccion.

## v0.23.0 - El gramófono guarda la palabra (2026-08-23)

## v0.23.0 - El gramófono guarda la palabra (2026-08-23)

Entrega transversal pedida expresamente por el owner tras la revision
tecnica completa del mod (hallazgos en REVISION_MOD.md). Backup externo
previo: `/home/user/GripeVerde-backup-pre-v0.23.0-4ca038d.bundle`.

### Cambios cerrados
- Se elimina el registro manual de `ScreenEventHandler` (doble suscripcion al
  bus FORGE y crash latente en servidores dedicados por carga de clases
  client-only); la clase se autorregistra solo en cliente y el mod queda
  inerte en servidor. `mods.toml` suma `displayTest="IGNORE_ALL_VERSION"` e
  `issueTrackerURL` con la URL real del repo.
- Se suprime la musica vanilla de menu mientras el gabinete esta abierto
  (guardia por tick sobre MusicManager) y se anade un watchdog: si el motor
  de sonido mata la instancia (F3+T, recarga de packs), la playlist se
  reanuda sola en lugar de quedar muda hasta el cambio de pantalla.
- Nueva ayuda de accesibilidad "Destellos reducidos" (fotosensibilidad,
  independiente de Movimiento reducido) y subtitulos reales para los ocho
  eventos ambientales en los 25 idiomas. La etiqueta del slider de ambiente
  deja de estar hardcodeada en castellano.
- Escritura de la memoria del cronista fuera del hilo de render (executor
  monohilo, cierre ordenado con awaitTermination en el shutdown hook) y
  temporizadores con reloj monotonico (nanoTime) en musica, cooldowns UI y
  instancias de sonido.
- El reemplazo de Title/Pause solo ocurre con clase exactamente vanilla
  (otros mods de menu ya no son barridos) y ambos reemplazos tienen apagado
  por config (`integration.*`); el atajo oculto Ctrl+0 pasa a ser opt-in
  (`debug.debugShortcut`, por defecto off).
- Retirados: infraestructura de Mixins vacia (JSON, plugin, annotation
  processor, refmap, entrada mods.toml, repo sponge), namespace GameTest sin
  tests, y los metodos muertos de UiSounds (setHoverSound/setClickSound/
  hover).
- Dos sellos nuevos de build: `verifyGripeVerdeVersionSync` (VERSION ==
  project.version) y `verifyGripeVerdeMusicDurations` (parser Vorbis propio:
  granule/rate real de cada OGG vs TRACK_DURATIONS_MS, tolerancia 1.5 s).
  Conteo de claves lang: 83 -> 93 (10 nuevas: toggle destellos + tooltip +
  8 subtitulos).
- Nueva CI lista para activar en `tools/ci/build.yml`: JDK 17 Temurin +
  Gradle cacheado, `./gradlew clean build` en cada push/PR y el jar publicado
  como artifact. Queda como plantilla porque el token de la sesion no tiene
  permiso `workflows`; se activa moviendola a `.github/workflows/build.yml`.
- Deploy parametrizado en `tools/deploy.ps1` (lee la version de
  build.gradle; documentado en README).
- Conteos: 60 clases Java, 25 lang (93 claves), 25 cronicas, 35 eventos,
  42 OGG. Bump: 0.22.0 -> 0.23.0.

### Riesgos activos / KI nuevos
- **KI-53 (v0.23.0)**: validar en cliente real con Java 17: (a) la musica
  vanilla del menu ya no suena bajo el gramofono (esperar >60 s en Title);
  (b) tras F3+T la musica propia vuelve sola; (c) el toggle Destellos
  reducidos apaga los relampagos sin congelar la lluvia; (d) los subtitulos
  aparecen con los subtitulos de Minecraft activos; (e) Ctrl+0 ya no
  desconecta por defecto; (f) Title/Pause se siguen reemplazando y ceden si
  otro mod los ocupa; (g) la memoria se sigue escribiendo y recuperando bien
  en uso intenso (executor async); (h) el build pasa los cinco sellos.
- El sandbox local sigue sin Java 17: la compilacion semantica queda
  delegada al PC del owner y, cuando se active, a la CI de `tools/ci/`;
  `java-parser` solo valida sintaxis. KI-52 queda absorbido por KI-53 para la parte de cliente;
  el tag/release v0.23.0 (y el pendiente de v0.22.0) siguen bloqueados hasta
  validar en Minecraft real.

---

# HISTORIAL DE VERSIONES E INSTANTANEAS (NO OPERATIVO)

Todo lo que sigue se conserva para trazabilidad. Los estados, riesgos, tags,
rutas y planes llamados "actuales", "activos" o "vigentes" pertenecen a la
version bajo la que fueron escritos; no sustituyen el estado v0.23.0 de la
primera seccion.

## v0.22.0 - La vigilia queda sellada (2026-08-23)

### Cambios cerrados
- Polvo atmosférico trasladado de render por FPS al tick fijo de 20 Hz.
- Música y ambiente consolidados en una única llamada por tick para todas
  las pantallas del gabinete.
- Movimiento reducido expuesto en Accesibilidad y ampliado al cielo, humo,
  clima, partículas, grano y destellos, sin retirar detalles permanentes.
- Toggles con narración de etiqueta y estado.
- Memoria JSON con temporal durable, backup de última versión válida,
  reemplazo atómico, recuperación y preservación del archivo corrupto.
- RNG determinista reutilizado en papel y ventanas; mismo resultado visual
  sin nueve asignaciones de `Random` por render de papel ni una por capa de
  ventanas.
- Verificación de 25 JSON/83 claves/25 changelogs y registro sonoro completo.
- Version bump: 0.21.31 -> 0.22.0. Conteo Java sin cambios: 60 clases.

### Estado de entrega
- Implementacion final: `a1decf304b0c7236d624d4637bd3b5dcaa3961db`,
  publicada en `arena/01a02cee-gripeverde` para revision mediante la PR 14.
- Validacion estatica completada: 60 Java sin errores sintacticos segun
  `java-parser`, 25 locales x 83 claves, 25 changelogs, 35 eventos, 42
  referencias sonoras y 42 OGG.
- `java-parser` no sustituye la compilacion semantica de Gradle/Forge.
- No se creo tag ni release v0.22.0; ambos quedan bloqueados por KI-52.

### Riesgos activos / KI nuevos
- **KI-52 (v0.22.0)**: el sandbox no dispone de JDK/JRE 17, por lo que el
  build Forge y la prueba dentro de Minecraft deben ejecutarse en cliente
  real. Validar Title y subpantallas, escalas GUI 1-4, toggle de Movimiento
  reducido, narración, continuidad de audio y recuperación controlada de
  `gripeverde-memory.json` tanto desde `gripeverde-memory.tmp` como desde
  `gripeverde-memory.backup.json`.
- KI-51 queda absorbido por KI-52; siguen siendo obligatorias la escena
  completa, todos los faroles visibles y la ausencia del kiosco/Heraldo a
  FPS altos y bajos.

---

# HISTORIAL DE VERSIONES E INSTANTANEAS (NO OPERATIVO)

Todo lo que sigue se conserva para trazabilidad. Los estados, riesgos, tags,
rutas y planes llamados "actuales", "activos" o "vigentes" pertenecen a la
version bajo la que fueron escritos; no sustituyen el estado v0.22.0 de la
primera seccion.

## v0.21.31 - La vigilia permanece entera (2026-08-23)

### Cambios cerrados
- Eliminado, no solo desactivado, el modo de pocos FPS y todo su muestreo.
- El Title dibuja siempre niebla, calle completa, faroles, reflejos,
  particulas y utileria; el grano ya no cambia segun los FPS.
- Eliminados los restos del apagado de faroles, su ciclo erratico de
  atenuacion y el debilitamiento persistido de `avenue_darkened`; las llamas,
  reflejos y polillas ya no se omiten.
- Identificado el supuesto canasto como el kiosco del Heraldo y eliminado por
  completo: dibujo, hitbox, click, overlay, clase y ficha de descubrimiento.
- El archivo pasa de 47 a 46 fichas y su contador ignora ids retirados que
  puedan seguir guardados en memorias de versiones anteriores.
- Version bump: 0.21.30 -> 0.21.31. Conteo Java: 61 -> 60 clases.

### Riesgos activos / KI nuevos
- **KI-51 (v0.21.31)**: validar en cliente real el Title con FPS por encima y
  debajo de 30 y escalas GUI 1-4. La escena debe permanecer completa, todos
  los faroles deben seguir encendidos y el kiosco/Heraldo no debe aparecer
  ni responder a clicks.
- KI-50 queda reemplazado por KI-51: ya no existe un umbral low-end que
  comparar.

---

## v0.21.30 - La calle permanece (2026-08-23)

### Cambios cerrados
- Corregido el modo low-end del menu principal: ya no omite toda la capa
  `renderStreetLevel` cuando los FPS bajan de 30.
- En low-end se dibuja siempre la base barata `renderStreet`; solo se
  omiten la utileria y los efectos costosos del nivel de calle.
- Las subpantallas Diary tambien conservan siempre la calle base,
  independientemente del muestreo de FPS.
- Version bump: 0.21.29 -> 0.21.30.

### Riesgos activos / KI nuevos
- **KI-50 (v0.21.30)**: validar en cliente real el Title por encima y por
  debajo de 30 FPS y en las cuatro escalas GUI; la calzada debe permanecer
  visible mientras los efectos costosos cambian segun el modo low-end.

---

## v0.21.24 - Ajustes pedidos en cliente (2026-08-22)

### Cambios cerrados
- Sonido de madera/puerta al abrir Options: eliminado (UiSounds.close).
- Cajon del gabinete (llave amarilla + vitrina) eliminado por completo.
- Easter egg de los tres golpes (knock) eliminado.
- Easter egg del doblado del poster de CUARENTENA eliminado (poster
  estatico).
- Titulo CUARENTENA y sellos de tinta: sin rojo sombreado (tinta normal).
- Libro de visitas de Multiplayer: mas visible y hitbox mayor.
- Creditos: etiquetas en titulo normal; contenido de atribuciones
  pendiente de definicion por el usuario.
- Changelog in-game (25 .md): OMITIDO por R-CHANGELOG-DISCRECIONAL.
- Version bump: 0.21.23 -> 0.21.24.

### Riesgos activos / KI nuevos
- **KI-49 (v0.21.24)**: validar en cliente — gabinete sin cajon ni sonido,
  poster estatico, libro de visitas clicable, creditos legibles.
- **PENDIENTE USUARIO**: textos definitivos de atribuciones (Cronista,
  Director, Planos) y mejoras nuevas (preguntar antes de interfaces).
- KI-48, KI-47, KI-46, KI-45, KI-44, KI-41/43, KI-39/40 pendientes.
  KI-29 (pistas MenuMusic) requiere OGGs del usuario.

---

## v0.21.23 - Se reconstruye desde el registro previo (2026-08-22)

### Cambios cerrados
- Backup localizado: commit `39e4720` (v0.17.2, previo a la alteracion
  v0.19.0). Excluidas v0.19.0/v0.20.0/v0.21.0.
- 17 pantallas Diary restauradas a su forma pre-alteracion (cabeceras
  propias, sin carteles/rails).
- Restaurados: DiaryMusicSlider, DiaryAmbienceSlider, DiaryPackSelectionScreen.
- Eliminada: DiaryVideoSettingsScreen (nacio en la alteracion).
- DiaryChrome: anadidos drawRegistryTag* + STEEL_NEAR/DEEP/EDGE.
- Lang: packs.subtitle restaurada en los 25 idiomas.
- Re-aplicado lore: triggers Title, cadena de fichas Archive, sello
  SIGILLUM + campana.
- Re-eliminados: drawGreeting, drawLedgerDetails/scrollToSection,
  drawRowBands/openTelemetry.
- Lista negra del build ajustada (DiaryMusicSlider/DiaryAmbienceSlider
  fuera, DiaryVideoSettingsScreen dentro).
- Conteos: 61 clases, 25 lang (81 claves), 35 eventos, 42 OGG.
- Changelog in-game (25 .md): OMITIDO por R-CHANGELOG-DISCRECIONAL.
- Version bump: 0.21.22 -> 0.21.23.

### Riesgos activos / KI nuevos
- **KI-48 (v0.21.23)**: validar en cliente — recorrer todas las salas con
  la identidad v0.17.2 + lore v0.21.x (especialmente Options, Sound,
  Multiplayer, Archive con SIGILLUM, Title con fichas).
- KI-47, KI-46, KI-45, KI-44, KI-41/43, KI-39/40 pendientes. KI-29
  (pistas MenuMusic) requiere OGGs del usuario.

---

## v0.21.21 - Se termina la deuda de los no-op (2026-08-22)

### Cambios cerrados
- 30 llamadas no-op a drawInsetCard/drawInnerRail/drawValueRow + 3 a
  drawOptionsGroup eliminadas (11 pantallas).
- DiaryChrome: eliminados los 3 helpers no-op + CARD_BASE/CARD_BORDER.
- Variables/bloques muertos fuera: Language frame*, Controls leftX/railX/
  workW, Options content*, Sound rail*/listFrame*, RAIL_W, STATION_W.
- Changelog: drawRevisionFooter (pie de registro v0.21.0) eliminado.
- Fix scrollbars Chat/Online/Sound -> borde derecho del panel (referencias
  a variables eliminadas).
- 14 imports muertos + newline-final + trailing whitespace.
- Changelog in-game (25 .md): OMITIDO por R-CHANGELOG-DISCRECIONAL.
- Version bump: 0.21.20 -> 0.21.21.

### Riesgos activos / KI nuevos
- **KI-47 (v0.21.21)**: validar en cliente — Chat/Online/Sound con
  scrollbar en el borde derecho y listas intactas.
- KI-46, KI-45, KI-44, KI-41/43, KI-39/40 pendientes. KI-29 (pistas
  MenuMusic) requiere OGGs del usuario.

---

## v0.21.20 - La tinta pesa menos (2026-08-22)

### Cambios cerrados
- `ExpedientHeader`: sobrecarga simple; 16 pantallas migradas; ~150 lineas
  de argumentos muertos eliminadas.
- Metodos muertos fuera: computeControlDiscipline, normalizeFov,
  computeVisibleRatio, getVisualMixLevel, getCrossfadeVisual.
- Variables muertas fuera: rail completo de Options (drawOptionsRail +
  campos), bloques no-op de Online/Chat, headerBottom sin asignacion en
  Language/Multiplayer/Options/Chat, ready (DirectJoin/EditServer), barra
  stillness + highlight + haloC (Pause; se restauro el cierre de metodo),
  lineH/line (Credits), angle (Poster), h3 (Skyline).
- Options gridTop 77 -> 66.
- Changelog in-game (25 .md): OMITIDO por R-CHANGELOG-DISCRECIONAL.
- Version bump: 0.21.19 -> 0.21.20 (build.gradle + GripeVerdeMod.VERSION).

### Riesgos activos / KI nuevos
- **KI-46 (v0.21.20)**: validar en cliente — salas con titulo + contenido
  intactos tras la limpieza (especialmente Pause, Options, Chat y Online).
- KI-42 (deuda): quedan call sites no-op de drawInsetCard/drawInnerRail/
  drawValueRow en varias pantallas (no dibujan, compilan); limpieza total
  en pasada futura.
- KI-45, KI-44, KI-41/43, KI-39/40 pendientes. KI-29 (pistas MenuMusic)
  requiere OGGs del usuario.

---

## v0.21.19 - Se corrigen scrolls y posiciones tras la reversion (2026-08-22)

### Cambios cerrados
- Multiplayer: LIST_TOP_OFFSET 84 -> 52 (lista debajo de la cabecera).
- Sound: listTop 45 -> 58 (la lista ya no tapa el titulo).
- Chat: listTop 88 -> 62. Online: listTop 92 -> 62.
- Controls: gridTop 92 -> 62.
- Archive: campo de busqueda a la esquina superior derecha (panelY+18) y
  contador "N / 47" debajo (panelY+38) — antes pasaba sobre la grilla.
- Changelog in-game (25 .md): OMITIDO por R-CHANGELOG-DISCRECIONAL.
- Version bump: 0.21.18 -> 0.21.19 (build.gradle + GripeVerdeMod.VERSION).

### Riesgos activos / KI nuevos
- **KI-45 (v0.21.19)**: validar en cliente — listas/scrolls y botones
  alineados en Multiplayer, Sound, Chat, Online, Controls y Archive (4
  escalas GUI).
- KI-44 (v0.21.18), KI-42 (deuda no-op), KI-41/43, KI-39/40 pendientes.
  KI-29 (pistas MenuMusic) requiere OGGs del usuario.

---

## v0.21.18 - Se restaura lo que no era de la version revertida (2026-08-22)

### Cambios cerrados
- Pickaxe con historia completa: se fecho cada elemento sacado en
  v0.21.14-v0.21.17.
- Restaurado: `DiaryProgressBar.draw` (cuerpo vivo, v0.12.2), medidores
  Pacing (Video) y registries (Language) v0.21.4, sello SIGILLUM +
  `drawCompletionSeal` (v0.21.13), `drawOfficialFrame` de Credits (v0.14.1).
- Eliminadas las llamadas de medidores v0.18-v0.21.0 (Options, Sound,
  Controls, Video FOV, Accessibility, Pause, Skin) para que no dibujen con
  el cuerpo restaurado.
- Confirmado fuera (v0.18-v0.21.0 o pedido explicito): header completo,
  tarjetas/railes, RECOVERED PAPERS, footer changelog, racks Chat/Online,
  HOSPEDAJE ELEGIDO, saludo Title, ticker Herald.
- Lista negra: quitados SIGILLUM/drawCompletionSeal (vuelven a existir).
- Changelog in-game (25 .md): OMITIDO por R-CHANGELOG-DISCRECIONAL.
- Version bump: 0.21.17 -> 0.21.18 (build.gradle + GripeVerdeMod.VERSION).

### Riesgos activos / KI nuevos
- **KI-44 (v0.21.18)**: validar en cliente — sello al completar 47 fichas,
  medidor Pacing en Video, registros en Lenguas; resto sin carteles.
- KI-42 (deuda): limpiar call sites no-op restantes (drawInsetCard/
  drawInnerRail/drawValueRow).
- KI-41/43, KI-39/40, KI-38... pendientes. KI-29 (pistas MenuMusic)
  requiere OGGs del usuario.

---

## v0.21.17 - Se retiran los medidores y el resto de carteles (2026-08-21)

### Cambios cerrados
- `DiaryProgressBar.draw` -> no-op (medidores con etiqueta fuera en 8
  pantallas; firma intacta).
- Archive: fuera "RECOVERED PAPERS" + divisor, y el sello SIGILLUM
  (v0.21.13) + `drawCompletionSeal`.
- Changelog: fuera `drawLedgerDetails` (footer + sello + referencia).
- Options: `drawOptionsGroup` -> no-op. Credits: `drawOfficialFrame` ->
  no-op.
- Grep global de textos hardcodeados directos = 0.
- Lista negra del build ampliada.
- Changelog in-game (25 .md): OMITIDO por R-CHANGELOG-DISCRECIONAL.
- Version bump: 0.21.16 -> 0.21.17.

### Riesgos activos / KI nuevos
- **KI-41/43 (v0.21.16/17)**: validar en cliente — pantallas con titulo +
  contenido + mandos, sin medidores ni carteles.
- **KI-42 (deuda)**: limpiar los call sites no-op restantes
  (drawInsetCard/drawInnerRail/drawValueRow/DiaryProgressBar/
  drawOptionsGroup/drawOfficialFrame).
- KI-39/40 pendientes; KI-38, KI-37, KI-36, KI-35, KI-34, KI-32/33,
  KI-27/28/30/31 pendientes. KI-29 (pistas MenuMusic) requiere OGGs del
  usuario.

---

## v0.21.16 - Se retiran los carteles de interfaz (2026-08-21)

### Cambios cerrados
- BACKUP: tag `backup-pre-reversion-v0.21.15` (GitHub) + tar local.
- `ExpedientHeader`: solo titulo + divisor (expediente/referencia/subtitulo/
  flavor/estado fuera; firma intacta).
- `DiaryChrome.drawInsetCard`/`drawInnerRail`/`drawValueRow`: no-op (firma
  intacta; llamadas restantes compilan sin dibujar — deuda de limpieza).
- Textos/metodos de cartel eliminados en Chat, Online, Archive, Sound,
  Controls, Language y Skin (lista completa en CONTEXTO.md addendum).
- Conservado: todo lo funcional y el lore v0.16.
- Lista negra del build ampliada.
- Changelog in-game (25 .md): OMITIDO por R-CHANGELOG-DISCRECIONAL.
- Version bump: 0.21.15 -> 0.21.16 (build.gradle + GripeVerdeMod.VERSION).

### Riesgos activos / KI nuevos
- **KI-41 (v0.21.16)**: validar en cliente — las 16 pantallas con titulo
  simple, sin carteles ni solapes; botones/listas intactos.
- **KI-42 (deuda)**: limpiar las llamadas no-op restantes a
  drawInsetCard/drawInnerRail/drawValueRow en las pantallas.
- KI-39/40 (v0.21.14/15) pendientes; KI-38, KI-37, KI-36, KI-35, KI-34,
  KI-32/33, KI-27/28/30/31 pendientes. KI-29 (pistas MenuMusic) requiere
  OGGs del usuario.

---

## v0.21.15 - Se retiran los sellos de estado (2026-08-21)

### Cambios cerrados
- `ExpedientHeader`: pill de estado eliminado en todas las pantallas Diary
  (status conservado en la firma). Flavor a ancho completo con truncado.
- `DiaryOptionsScreen`: pill "FIELD READY / LISTO PARA CAMPO" eliminado.
- `DiaryChrome.drawStatusPill` eliminado (0 usos); lista negra ampliada.
- Confirmado por pickaxe: los sellos/elementos venian de v0.18.0/v0.21.0;
  el unico reciente era el ticker (v0.21.9, revertido).
- Changelog in-game (25 .md): OMITIDO por R-CHANGELOG-DISCRECIONAL.
- Version bump: 0.21.14 -> 0.21.15 (build.gradle + GripeVerdeMod.VERSION).

### Riesgos activos / KI nuevos
- **KI-39 (v0.21.14+15)**: validar en cliente — menu limpio, formularios sin
  sellos ni solapes, lista de servidores debajo de la cabecera, guestbook
  clickeable.
- **KI-40 (pendiente de captura)**: "errores en el gabinete" (Options) sin
  detalle; se quito el sello READY que se solapaba. Si persiste, pedir
  descripcion puntual.
- KI-38, KI-37, KI-36, KI-35, KI-34, KI-32/33, KI-27/28/30/31 pendientes.
  KI-29 (pistas MenuMusic) requiere OGGs del usuario.

---

## v0.21.14 - El gabinete vuelve a respirar (2026-08-21)

### Cambios cerrados
- Title: eliminado el saludo de sesion que solapaba los botones
  (`drawGreeting` + campos + asignaciones; marginalias/descubrimientos
  intactos).
- Multiplayer: `LIST_TOP_OFFSET` 50 -> 84 (el server ya no tapa la
  cabecera); eliminadas la tarjeta HOSPEDAJE ELEGIDO y el ticker del
  Heraldo.
- Confirm: eliminados el cartel ORDER/ORDEN, la mano autorizante y el pill
  PENDIENTE; mensaje de confirmacion en tinta normal.
- ExpedientHeader: flavor truncado con ellipsis antes del pill de estado
  (arregla solapes REGISTRABLE/INCOMPLETO/LISTO/READY).
- Lista negra del build ampliada (`drawGreeting`, `drawSelectionLedger`,
  `drawHeraldTicker`).
- Changelog in-game (25 .md): OMITIDO por R-CHANGELOG-DISCRECIONAL.
- Version bump: 0.21.13 -> 0.21.14 (build.gradle + GripeVerdeMod.VERSION).

### Riesgos activos / KI nuevos
- **KI-39 (v0.21.14)**: validar en cliente — menu limpio, lista de
  servidores debajo de la cabecera, confirmacion sin cartel/orden/mano,
  formularios sin solape de sellos, y el libro de visitas clickeable.
- **KI-40 (pendiente de captura)**: el usuario reporto "el libro de
  visitas dejo de funcionar" y "errores en el gabinete" (Options) sin que
  las capturas llegaran al sandbox. Se limpiaron superposiciones; si
  persiste, pedir captura por otra via o descripcion puntual.
- KI-38, KI-37, KI-36, KI-35, KI-34, KI-32/33, KI-27/28/30/31 pendientes.
  KI-29 (pistas MenuMusic) requiere OGGs del usuario.

---

## v0.21.13 - El expediente se cierra (2026-08-21)

### Cambios cerrados
- Al completar las 47 fichas: footer del Archive cambia a "el archivo esta
  completo" y se dibuja un sello de cera dorado (SIGILLUM) procedural.
- Disparo unico persistente `cabinet_complete` + marginalia final
  `N_ARCHIVE_COMPLETE` + campana grave.
- Changelog in-game (25 .md): SI (manifestacion observable: el archivo se
  sella).
- Version bump: 0.21.12 -> 0.21.13 (build.gradle + GripeVerdeMod.VERSION).

### Riesgos activos / KI nuevos
- **KI-38 (v0.21.13)**: validar en cliente — completar 47/47 (o forzar el
  json de memoria) y ver el sello dorado + marginalia + campana.
- KI-37, KI-36, KI-35, KI-34, KI-32/33, KI-27/28/30/31 pendientes.
  KI-29 (pistas MenuMusic) requiere OGGs del usuario. KI-20/21/24/25 sin
  cambios.

---

## v0.21.12 - El marco de la pausa queda en su sitio (2026-08-21)

### Cambios cerrados
- `DiaryPauseScreen`: metodo privado `drawCornerOrnaments` inline en su
  unico uso y eliminado (marco de oro identico visualmente).
- Audit global: cero campos/metodos privados sin uso en src/main/java.
- Changelog in-game (25 .md): OMITIDO por R-CHANGELOG-DISCRECIONAL.
- Version bump: 0.21.11 -> 0.21.12 (build.gradle + GripeVerdeMod.VERSION).

### Riesgos activos / KI nuevos
- **KI-37 (v0.21.12)**: validar en cliente — marco de oro del diario de
  pausa identico (solo refactor interno).
- KI-36, KI-35, KI-34, KI-32/33, KI-27/28/30/31 pendientes. KI-29 (pistas
  MenuMusic) requiere OGGs del usuario. KI-20/21/24/25 sin cambios.

---

## v0.21.11 - La sala respira bajo la mano (2026-08-21)

### Cambios cerrados
- Micro-animacion de fichas en la Sala de consulta (`EasedValue`: alza 2px
  + aclarado, hover suavizado entre fichas).
- `DiaryProgressBar` ALERT con pulso suave 0.8-1.0 (solo ese estilo).
- `ChroniclerMemory.save()` diferido (1 escritura/2s) + `flushForShutdown()`
  via `Runtime.addShutdownHook` en `GripeVerdeMod`.
- Grano de pelicula low-end: intervalo 90ms -> 300ms cuando FPS < 30.
- Changelog in-game (25 .md): OMITIDO por R-CHANGELOG-DISCRECIONAL.
- Version bump: 0.21.10 -> 0.21.11 (build.gradle + GripeVerdeMod.VERSION).

### Riesgos activos / KI nuevos
- **KI-36 (v0.21.11)**: validar en cliente — alza suave de fichas, pulso
  ALERT sutil, y que la memoria sobreviva al cerrar el juego (flush en
  shutdown).
- KI-35, KI-34, KI-32/33, KI-27/28/30/31 pendientes. KI-29 (pistas
  MenuMusic) requiere OGGs del usuario. KI-20/21/24/25 sin cambios.

---

## v0.21.10 - La estacion parpadea al cambiar (2026-08-21)

### Cambios cerrados
- 15 constantes de color muertas eliminadas (8 de `DiaryTheme`, 7 de
  `DiaryChrome`) tras audit de uso global.
- `DiaryOnlineOptionsScreen`: medidor de alcance con transicion suave
  (interpolacion en tick; antes el valor saltaba al togglear opciones).
- Lista negra de `verifyGripeVerdeNoDeadCode` ampliada (13 simbolos de
  v0.21.7-0.21.9 + 15 constantes de color).
- Changelog in-game (25 .md): OMITIDO por R-CHANGELOG-DISCRECIONAL.
- Version bump: 0.21.9 -> 0.21.10 (build.gradle + GripeVerdeMod.VERSION).

### Riesgos activos / KI nuevos
- **KI-35 (v0.21.10)**: validar en cliente — el medidor de la estacion
  transiciona suave al togglear "avisos"/"listado".
- KI-34 (v0.21.9), KI-32/33, KI-27/28/30/31 pendientes. KI-29 (pistas
  MenuMusic) requiere OGGs del usuario. KI-20/21/24/25 sin cambios.

---

## v0.21.9 - La tinta pesa menos por frame (2026-08-21)

### Cambios cerrados
- `Discoveries.isEnglish()` con cache de 250ms (antes: consulta al
  LanguageManager decenas de veces por frame). El cambio de idioma recarga
  resources y el cache expira solo.
- `DiaryChrome.drawCenteredString` nuevo; eliminados los helpers privados
  duplicados en Archive, HiddenCipher, Herald y PosterRenderer (26
  llamadas unificadas).
- `Herald.headlineToday()` extraido; `DiaryMultiplayerScreen` muestra el
  titular del dia junto al libro de visitas (ticker simetrico).
- Eliminados campos muertos: `BLOOD_RNG`/`STAMP_RNG` (PosterRenderer),
  `PAD_Y` (Changelog), `LOGGER`/`frameLogCounter` (Multiplayer),
  `PANEL_MIN_H`/`MARGIN_BOTTOM_IDEAL`/`ORN_TITLE_TOP`/`ORN_SUBTITLE_TOP`
  (Pause).
- Eliminados metodos muertos: `scrollToSection` (Changelog),
  `drawRowBands`/`drawCornerOrnaments`/`openTelemetry` (Options),
  `drawOrnamentalDivider` (LogoRenderer), `TextureAssets.exists`.
- Nuevo `CONTRIBUTING.md` (reglas branch fija, no gameplay, 4 escalas GUI,
  3 tasks de verificacion).
- Changelog in-game (25 .md): OMITIDO por R-CHANGELOG-DISCRECIONAL.
- Version bump: 0.21.8 -> 0.21.9 (build.gradle + GripeVerdeMod.VERSION).

### Riesgos activos / KI nuevos
- **KI-34 (v0.21.9)**: validar en cliente — ticker del Heraldo en
  Multiplayer (ES/EN, sin pisar el guestbook), y cache de idioma (deberia
  reflejar el cambio al recargar resources).
- KI-32/33 (v0.21.7/8) y KI-27/28/30/31 pendientes de validacion.
  KI-29 (2 pistas MenuMusic) requiere OGGs del usuario. KI-20/21/24/25 sin
  cambios.

---

## v0.21.8 - Una sola mano para el idioma (2026-08-21)

### Cambios cerrados
- 7 pantallas unificadas en `Discoveries.isEnglish()`: eliminadas las
  definiciones privadas de `isEnglish()`/`isEnglishSelected()` en Changelog,
  Credits, Language, Options, Pause, Title y Video (92 llamadas reescritas).
  Sin cambio de comportamiento (todas leen el LanguageManager activo).
- `OrnamentRenderer`: eliminados `drawVictorianFrame`, `drawDoubleBorder`,
  `drawFiligreeCorner` y `drawFleuron` (0 referencias). Quedan
  `drawPaperPanel` y `drawWaxSeal` (PosterRenderer).
- Changelog in-game (25 .md): OMITIDO por R-CHANGELOG-DISCRECIONAL.
- Version bump: 0.21.7 -> 0.21.8 (build.gradle + GripeVerdeMod.VERSION).

### Riesgos activos / KI nuevos
- **KI-33 (v0.21.8)**: validar en cliente — las 7 pantallas en ES y EN
  siguen mostrando el idioma correcto (la unificacion no altero el criterio
  `startsWith("en_")`).
- KI-32 (v0.21.7), KI-27, KI-28, KI-30, KI-31 pendientes de validacion.
  KI-29 (2 pistas MenuMusic) requiere OGGs del usuario. KI-20/21/24/25 sin
  cambios.

---

## v0.21.7 - El gabinete sin peso muerto (2026-08-21)

### Cambios cerrados
- 9 clases eliminadas: `VictorianFrame`, `AbstractDiaryScreen`,
  `DebugCanvasScreen`, `SoundLabScreen`, `DiaryDecorator`, `CandleLight`,
  `InkEffects`, `DiaryMusicSlider`, `DiaryAmbienceSlider` (los dos sliders
  combinados en `DiarySlider` generico con label/callback).
- `DiaryChrome.renderPanelBase` nuevo y aplicado en 14 pantallas; eliminados
  `drawQuillCursor`, `drawVerticalDivider`, `drawDarkLeatherBackground` y
  `LEATHER_BASE` (muertos). Conservadas las decoraciones propias de
  Changelog (encuadernado) y Credits (marco oficial).
- Eliminados metodos muertos: `PaperTexture.getOpenCount`/`drawSolidBlob`,
  `AtmosphereRenderer.getMoonPhaseIndex`, `PosterRenderer.drawVersionPanel`.
- Lang: 57 claves huerfanas eliminadas de los 25 idiomas (137 -> 80);
  nueva clave `gripeverde.options.sound.ambience_slider` en los 25 (slider
  de ambiente localizado, antes hardcodeado en espanol).
- Conteos: 59 clases Java, 25 lang (80 claves), 35 eventos, 42 OGG,
  0 PNG. sounds.json <-> ModSounds <-> OGG consistentes (35/35).
- Changelog in-game (25 .md): OMITIDO por R-CHANGELOG-DISCRECIONAL (hito
  tecnico; unico cambio visible: look unificado del regulador de ambiente).
- Version bump: 0.21.6 -> 0.21.7 (build.gradle + GripeVerdeMod.VERSION).

### Riesgos activos / KI nuevos
- **KI-32 (v0.21.7)**: validar en cliente — sala de sonido con los dos
  reguladores unificados (funcion y aspecto), resto de pantallas Diary sin
  cambios visuales, y que nada referencie las clases eliminadas (el build
  con `verifyGripeVerdeNoDeadCode` no falla).
- KI-27 (v0.21.3), KI-28 (v0.21.4), KI-30 (v0.21.5) y KI-31 (v0.21.6)
  siguen pendientes de validacion en cliente. KI-29 (2 pistas MenuMusic)
  requiere OGGs del usuario. KI-20/21/24/25 sin cambios.

---

## v0.21.6 - El heraldo cuenta la limpieza (2026-08-21)

### Cambios cerrados
- `Herald`: 3 noticias nuevas (limpieza del gabinete, farol del tejado,
  gato del kiosco) en ES/EN + segundas lineas variables (SECOND_ES/EN, 4
  variantes, antes fija). Semilla del dia real intacta.
- `HiddenCipher`: codigo `ARCHIVE` abre la Sala de consulta (patron
  HOLLOWAY). Sin fichas nuevas.
- Version bump: 0.21.5 -> 0.21.6 (build.gradle + GripeVerdeMod.VERSION).

### Riesgos activos / KI nuevos
- **KI-31 (v0.21.6)**: validar en cliente — Heraldo con noticias nuevas
  (cambiar la fecha del sistema para ver variantes) y codigo ARCHIVE.
- KI-27 (v0.21.3), KI-28 (v0.21.4) y KI-30 (v0.21.5) siguen pendientes de
  validacion en cliente. KI-29 (2 pistas MenuMusic) requiere OGGs del
  usuario. KI-20/21/24/25 sin cambios.

---

## v0.21.5 - La sala responde a la consulta (2026-08-21)

### Cambios cerrados
- Sala de consulta: busqueda por nombre/pista/id con `DiaryTextField`
  (contador "N / 47", aviso de sin coincidencias, campo oculto al abrir
  documentos).
- Ficha 47 `BUTTONS_NEVER_PRESSED` ("Los botones que nunca se pulsaron"):
  cadena cuando las 3 confesiones de limpieza de v0.21.3 estan descubiertas.
- Marginalia `N_OPEN_COUNT` (openCount >= 100) y `N_MANY_CARDS`
  (discoveredCount >= 44).
- Ducking de la musica al descubrir (`Discoveries.discover` ->
  `MenuMusic.duckFor(2500L)`).
- Modo low-end en `QuarantineSceneRenderer.isLowEnd()` (FPS < 30, muestreo
  1s, defensivo): omite niebla y faroles en Title y fondos Diary.
- Version bump: 0.21.4 -> 0.21.5 (build.gradle + GripeVerdeMod.VERSION).

### Riesgos activos / KI nuevos
- **KI-30 (v0.21.5)**: validar en cliente real — busqueda en la sala (4
  escalas GUI), cadena de la ficha 47, ducking al hallar, y low-end en
  maquinas lentas (o forzando FPS bajo).
- KI-27 (v0.21.3) y KI-28 (v0.21.4) siguen pendientes de validacion en
  cliente. KI-29 (2 pistas MenuMusic nuevas) requiere OGGs del usuario.
- KI-20, KI-21, KI-24, KI-25 siguen abiertos sin cambios.

---

## v0.21.4 - La tinta se asienta (2026-08-21)

### Cambios cerrados
- Busqueda del manual en `DiaryControlsScreen` (`DiaryTextField` filtra los 6
  puntos de mando por nombre traducido; hint y aviso de "ningun punto coincide";
  oculto en paneles < 220px para no invadir el divisor).
- `DiaryVideoSettingsScreen` reagrupado: secciones RENDER (FOV + Canvas) /
  QUALITY (escala GUI) / PERFORMANCE (medidor de FPS con `minecraft.getFps()`
  defensivo, oculto en paneles < 330px). No toca la logica vanilla.
- `DiaryLanguageScreen`: hover muestra el registro del consulado (136/136 para
  las 25 lenguas del gabinete; 0/136 para lenguas vanilla no soportadas).
- Nuevo evento de sonido `ui.paper_fall` (34 -> 35 eventos) reutilizando
  `ui/scroll1` + `ui/back2` (42 OGG intactos); suena al abrir la Sala de
  consulta.
- Higiene: 54 imports no usados eliminados; task Gradle
  `verifyGripeVerdeNoDeadCode` conectada a `processResources` (falla si
  reaparecen ThemeManager, gripeverde_steel, bg_town, IconButton, etc. fuera
  de comentarios); `.editorconfig` (utf-8, LF, trim trailing whitespace).
- Version bump: 0.21.3 -> 0.21.4 (build.gradle + GripeVerdeMod.VERSION).

### Riesgos activos / KI nuevos
- **KI-27 (v0.21.3)**: sigue pendiente la validacion en cliente de RNG seed
  fija, REDUCED_MOTION y las 3 fichas de limpieza.
- **KI-28 (v0.21.4)**: validar en cliente real — 4 escalas GUI (filtro del
  manual, secciones del aparato, hover de registro, papel en la sala), que el
  filtro no rompa clicks ni el smugglers signal, y que el FPS meter no se vea
  fragil en pantallas pequenas.
- **KI-29 (deuda audio)**: las 2 pistas MenuMusic nuevas del brief requieren
  OGGs reales del usuario (no generables en sandbox). Evento "papel cayendo"
  ya cubierto por `ui.paper_fall` con reuso.
- KI-20, KI-21, KI-24, KI-25 siguen abiertos sin cambios.

---

## v0.21.3 - El gabinete respira mas ligero (2026-08-21)

### Cambios cerrados
- RNG con seed fija en los 3 renderers del Title (`VictorianSkyline`,
  `LivingAtmosphere`, `QuarantineSceneRenderer`): eliminado `Math.random`
  del loop caliente. Escena determinista por sesion.
- `ClientConfig.REDUCED_MOTION` (boolean, seccion `visual`, default false):
  aquieta en `LivingAtmosphere` el farol erratico, las polillas, la rata,
  los papeles, las rafagas y el pulso de niebla. No toca widgets ni
  `EasedValue` (riesgo UI evitado).
- 3 fichas nuevas de la limpieza (43 -> 46): `ARCHIVE_THINNING`
  (openCount >= 50, en `DiaryTitleScreen.init`), `THEME_NEVER_PLAYED`
  (codigo `CLEANSE` en `HiddenCipher` + telegrama), `BG_TOWN_MEMORY`
  (cadena en `DiaryArchiveScreen` con las otras dos). Nombres/pistas ES/EN
  hardcodeados; sin lang keys nuevas.
- `DiaryOptionsScreen`: progreso del archivo con `Discoveries.ALL.length`
  (era `43` fijo).
- Version bump: 0.21.2 -> 0.21.3 (build.gradle + GripeVerdeMod.VERSION).

### Riesgos activos / KI nuevos
- **KI-27 (validacion v0.21.3)**: validar en cliente real — 4 escalas GUI
  (fichas/toast/CLEANSE/REDUCED_MOTION), que la escena con seed fija no se
  sienta repetida tras varias sesiones, y que el toml nuevo (seccion
  `visual`) no rompa configs existentes (Forge agrega la clave con default).
- KI-20, KI-21, KI-24, KI-25 y KI-26 siguen abiertos sin cambios.

---

## v0.21.2 - Limpieza profunda del proyecto (2026-08-21) + hotfix previo v0.21.1

### Cambios cerrados (hotfix)
- Corregido `client/audio/ModSounds.java`: el registro ya no depende
  ciegamente de `SoundEvent.createVariableRangeEvent(...)`, que en el runtime
  real estaba provocando `NoSuchMethodError` durante el arranque del cliente.
- Hotfix sin cambios visuales ni de gameplay. Solo arranque/compat runtime.
- Version bump: 0.21.0 -> 0.21.1.

### Cambios cerrados (limpieza 2026-08-21)
- **Docs históricos eliminados:** `AUDITORIA_PROFESIONAL.md` (17K), `MICRODETALLES_EXTREMO.md` (9K), `VALIDACION_FASE4.md` (9K) — eran referencia de polish v0.14.0 con steel pack, ya revertido y sin uso desde v0.15.0/v0.19.0.
- **Assets sin uso:** `sound-tests/` (wav fuente + README) y `bg_town.png` (2.1M, Title usa render procedural, no textura estática). Directorios vacíos `textures/gui/title` y `textures/gui` eliminados.
- **Código muerto - theme framework:** eliminados `ThemeManager` (inerte, sin themes desde v0.6.0), `GhoulPalette`, `ScreenLayout`, `ScreenTheme`, `AbstractScreenTheme`, `UIComponent`, `UIScale`, `components/*` (BackgroundRenderer, DecorationRenderer, FrameRenderer, SeparatorRenderer, TitleRenderer). Conservados solo `Anchor`, `LayoutRegion`, `Spacing` por uso activo en `DiaryTitleScreen`.
- **Código muerto - widgets:** eliminados `IconButton`, `SilentButton`, `DiarySeparator` (definidos pero nunca instanciados fuera de su archivo).
- **TextureAssets:** eliminado `BG_TOWN` y `hasBgTown()`, solo quedan `ICON_BTN_MP` y `ICON_BTN_MODS` como identificadores lógicos para `GreenFluButton` (dibujo procedural).
- **ScreenEventHandler:** eliminado import y llamada a `ThemeManager.render()` (no-op), simplificado a intercept Title/Pause + feedback sonoro + atajo Ctrl+0.
- **Docs actualizados:** `README.md` (v0.21.1 + nota limpieza + lista docs sin _backups), `CONTEXTO_PARA_IA.md` (reescrito a v0.21.1, 68 clases, 0 PNG, sin steel), `CHANGELOG.md` (añadidos v0.19.0, v0.17.2, v0.17.1, v0.17.0), 25 `changelog/*.md` in-game (entrada v0.21.1 EN/ES), `CONTEXTO.md` (nuevo addendum limpieza + nota ThemeManager).
- **Conteos post-limpieza:** 68 clases Java (vs 83 en v0.17.2), 25 lang, 25 changelog, 42 OGG, 0 PNG contenedores. Working tree limpio.
- **Post-cierre (docs):** `CONTEXTO_PARA_IA.md` retirado por redundancia con `CONTEXTO.md` (habia quedado desincronizado en v0.21.1). `CONTEXTO.md` queda como unica fuente de verdad. Sin impacto en build ni runtime, sin bump.

### Riesgos activos / KI
- **KI-25 (build local del usuario)**: si reaparece un crash distinto al
  iniciar, revisar primero el nuevo jar `gripeverde-0.21.2.jar` y confirmar
  que no quede mezclado con jars viejos del mod en `mods/`.
- **KI-26 (limpieza validación)**: tras eliminar theme framework y widgets muertos, validar en cliente real que `DiaryTitleScreen` sigue anclando bien con `Anchor`/`LayoutRegion`/`Spacing` en 4 escalas GUI. Sin JDK en sandbox, pendiente de validación visual local.

---

## v0.21.0 - Cohesion y cierre de interfaces secundarias

### Cambios cerrados
- `DiaryChatOptionsScreen` deja la logica correcta pero gana cierre visual de
  oficina de correspondencia: casillero, correo del distrito y tablero publico
  mejor separados.
- `DiaryOnlineOptionsScreen` pasa de hoja con opciones a estacion de
  comunicaciones: tablero, rele y trafico del distrito con identidad propia.
- `DiarySkinCustomizationScreen` recibe un polish final y se acerca al estado B
  sin otra reconstruccion completa.
- `DiaryArchiveScreen` gana mejor lectura de catalogo y preview del contenido,
  reforzando la jerarquia de consulta.
- `ChangelogScreen` se acerca a Archive como libro de revisiones archivado,
  con footer y lectura mas consistente.
- `DiaryDirectJoinScreen`, `DiaryEditServerScreen` y `DiaryConfirmScreen`
  reciben refinamiento adicional de formulario/permiso y quedan mas cerca del
  estado B que del D original.
- Version bump: 0.20.0 -> 0.21.0.

### Riesgos activos / KI nuevos
- **KI-20 (runtime GUI scale)**: sigue pendiente validacion real en GUI Scale
  1-4. Esta vez las pantallas afectadas fueron sobre todo Chat, Online,
  Archive, Changelog y formularios.
- **KI-21 (Video + mods externos)**: sin cambios en esta sesion; sigue la
  necesidad de validar `DiaryVideoSettingsScreen` con mods externos.
- **KI-24 (formularios chicos)**: `DirectJoin`, `EditServer` y `Confirm`
  quedaron mas compuestos visualmente; verificar en ventanas pequenas que los
  labels y botones no respiren de menos.

### Reglas nuevas
- **R-SUBSCREEN-CLOSURE**: cuando las pantallas principales ya estan fuertes,
  los siguientes pases deben concentrarse en las salas secundarias para evitar
  que el sistema parezca inconsistente por periferia debil.
- **R-SIMPLIFY-BEFORE-ADDING**: si una pantalla ya esta en B, primero se prueba
  simplificar o reordenar antes de agregar nuevas piezas visuales.

---

## v0.20.0 - Identidad de interfaz / pase de consolidacion

### Cambios cerrados
- Auditoria del pase documental anterior: se conservaron `ExpedientHeader`,
  `DiaryProgressBar` y la linea de railes/cabeceras, pero se refinaron para
  evitar que la UI se convierta en un dashboard de rectangulos.
- `DiaryChrome` evolucionado: tarjetas menos rigidas, capsulas mas sobrias,
  railes incompletos con marcas de registro, scrollbar mas fisica y scaffolds
  con mejor lectura editorial.
- `DiarySlider`, `DiaryMusicSlider` y `DiaryAmbienceSlider` redibujados como
  instrumentos de medicion (regla/aguja/escala) en vez de simples barras.
- `DiaryToggle` rediseñado como placa mecanica con compuerta de estado.
- `DiaryOptionsScreen`, `DiarySoundOptionsScreen`, `DiaryControlsScreen`,
  `DiaryChatOptionsScreen`, `DiaryAccessibilityOptionsScreen`,
  `DiaryLanguageScreen`, `DiaryOnlineOptionsScreen`, `DiaryCreditsScreen`,
  `DiaryMultiplayerScreen`, `DiaryPauseScreen` y `DiaryTitleScreen` recibieron
  nuevo pulido de composicion, menos rigidez de tarjeta y mejor jerarquia.
- `DiaryVideoSettingsScreen` se mantiene como pantalla propia, pero refinada
  dentro del nuevo tono mas editorial.
- Sigue prohibido y ausente todo lo relacionado a resourcepacks. No se
  reintrodujo ningun asset vanilla modificado.
- Version bump: 0.18.0 -> 0.19.0.

### Riesgos activos / KI nuevos
- **KI-20 (runtime GUI scale)**: sigue pendiente validacion real en GUI Scale
  1-4. El pase se penso con clamps y railes mas sobrios, pero sin Java local no
  se pudo probar en cliente.
- **KI-21 (Video + mods externos)**: `DiaryVideoSettingsScreen` preserva la
  lista vanilla por reflection. Hay que verificar en runtime con mods que
  extiendan VideoSettingsScreen.
- **KI-22 (pantallas secundarias)**: `Skin`, `Archive`, `DirectJoin`,
  `EditServer` y `Confirm` mantienen parte de la linea visual anterior. No
  quedaron rotas, pero su refinamiento podria profundizarse en una fase futura.

### Reglas nuevas
- **R-LESS-DASHBOARD**: si una mejora de UI se limita a sumar mas tarjetas,
  railes o capsulas, se reconsidera. La prioridad es composicion editorial,
  profundidad y jerarquia, no cantidad de cajas.
- **R-INSTRUMENT-SLIDER**: sliders propios de Gripe Verde deben leerse como
  instrumentos fisicos de medicion, no como barras modernas de videojuego.
- **R-MECHANICAL-TOGGLE**: toggles propios deben comunicar ON/OFF mediante una
  placa mecanica o documental clara, nunca como switch movil moderno.

---

## v0.18.0 - El gabinete toma forma definitiva (pase mayor de interfaces)

### Cambios cerrados
- Nuevo sistema de cabeceras documentales reutilizable (`ExpedientHeader`) con
  expediente, referencia, estado y flavor, aplicado a Options, Sound, Video,
  Controls, Chat, Accessibility, Language, Online, Credits y Multiplayer.
- `DiaryChrome` ampliado como libreria de interfaz: reveal temporal de panel,
  capsulas de estado, tarjetas laterales, railes internos, scaffolding de
  profundidad y utilidades de color.
- `DiaryProgressBar` ampliado con estilos (`INK`, `PLAGUE`, `ALERT`, `AMBER`,
  `STEEL`) y marca opcional; usado como medidor documental y no solo como
  barra generica.
- Nueva `DiaryVideoSettingsScreen`: el aparato visual deja de abrir la pantalla
  vanilla directa y recibe presentacion tecnica propia sin alterar los widgets.
- `DiaryOptionsScreen` rehecha como mesa central: agrupacion por bloques,
  rail lateral de estado, resumen de idioma/audio/archivo y revelado de panel.
- `DiarySoundOptionsScreen` gana carril acustico, medidores de musica/ambiente,
  lectura de crossfade y estado de sala.
- `DiaryControlsScreen` gana composicion de manual operativo con resumen de
  postura, disciplina y protocolo.
- `DiaryChatOptionsScreen`, `DiaryAccessibilityOptionsScreen`,
  `DiaryLanguageScreen`, `DiaryOnlineOptionsScreen`, `DiaryCreditsScreen` y
  `DiaryMultiplayerScreen` reciben cabeceras, railes, tarjetas y jerarquia
  coherentes con el nuevo sistema.
- `DiaryTitleScreen` gana mazos de mando, franja inferior de estado y mejor
  continuidad visual con el gabinete.
- `DiaryPauseScreen` gana lectura documental de estado y barra de quietud.
- **No se reintrodujo ningun resource pack**. Siguen ausentes:
  `gripeverde_steel`, `tools/steel_pack`, `ResourcePackHandler`,
  `DiaryPackSelectionScreen` y cualquier textura vanilla modificada.
- Version bump: 0.16.0 -> 0.18.0.

### Riesgos activos / KI nuevos
- **KI-20 (runtime GUI scale)**: el sandbox no tiene Java; queda pendiente
  validar en cliente real GUI Scale 1-4, sobre todo en las pantallas que ahora
  usan rail lateral (`Sound`, `Video`, `Chat`, `Accessibility`, `Language`).
- **KI-21 (mods externos en Video)**: `DiaryVideoSettingsScreen` envuelve la
  consola vanilla. Si algun mod inyecta opciones en `VideoSettingsScreen`, la
  logica deberia seguir viva, pero hay que comprobarlo con Embeddium y otros
  mods de video en runtime.
- **KI-22 (timing de reveal)**: el revelado por scissor es puramente visual.
  Si el usuario hace click durante los primeros ~250 ms, puede intentar pulsar
  un control aun parcialmente oculto. Riesgo bajo, pero conviene validarlo.

### Reglas nuevas
- **R-NO-RESOURCEPACK-UI**: todo pase visual de interfaces debe resolverse en
  Java/render/widgets. Prohibido reintroducir resourcepacks para identidad UI.
- **R-DOC-HUB-IDENTITY**: cada pantalla Diary puede compartir sistema visual,
  pero debe tener al menos un bloque propio de composicion (rail, tarjeta,
  resumen o medidor) que la diferencie del resto.
- **R-REVEAL-SCISSOR**: para animar entrada sin romper hitboxes vanilla,
  preferir reveal por scissor antes que trasladar widgets interactivos.

---

## v0.16.0 - La sala de consulta (pase profundo)

### Cambios cerrados
- Sistema de memoria persistente nuevo: `config/gripeverde-memory.json`
  (descubrimientos, objetos, notas pendientes, contadores, libro de
  visitas). Independiente del TOML de audio; tolerante a corrupcion.
- 43 descubrimientos registrados con fichas, pistas y sello de toast.
- Sala de consulta (DiaryArchiveScreen) accesible desde el folio escondido
  del historial y desde el codigo HOLLOWAY.
- Marginalia contextual del cronista (19 notas, todas con causa).
- Telegrafo oculto del Title con 4 codigos (1897, 1152, HOLLOWAY, PEREIRA).
- 7 consecuencias permanentes por contador de memoria (ventana del piso 13,
  sello FRAUDE, cortinas del atico, farol enfermo, sello roto, firma
  ofendida, ojos del retrato).
- Cada pantalla del gabinete recibio al menos una interaccion propia nueva
  (ver CONTEXTO.md ADDENDUM v0.16.0).
- Sin cambios en contenedores, slots, layouts vanilla ni resource packs.
- Sin mixins nuevos (client:[] vacio). Sin assets nuevos (sonidos reusados
  con pitch/volumen).

### Riesgos activos / KI nuevos
- **KI-17 (validacion de build) - CERRADO**: el sandbox del pase no tiene JDK
  ni acceso a maven; el build se ejecuto en la maquina del usuario.
  Primer build: 1 error (duckFor llamado en la clase equivocada, fix
  db61d86). Segundo build: BUILD SUCCESSFUL (57s, solo 4 warnings de
  deprecaciones preexistentes). Deployado a Test como gripeverde-0.16.0.jar.
- **KI-18 (escala 4)**: la Sala de consulta usa panel de 440x404 con
  clamp a pantalla-32; en GUI 4 puede quedar justa de alto. El clamp
  minimo es 280x240; las fichas se dibujan igualmente. Validar.
- **KI-19 (lista de lenguas)**: la lengua de la niebla se inserta via
  `children().add(pos, entry)` en la ObjectSelectionList propia. El
  scrollbar y el smooth scroll usan getMaxScroll, que se recalcula;
  validar que no haya salto al aparecer la entrada.
- El Heraldo dibuja sobre la calle; en modo minimal (altura < 290) el
  kiosco no se dibuja ni se puede tocar (chequeo h < 300).
- El coche del sepulturero solo aparece si el lector esta mirando el
  Title (chequeo de render reciente); en subpantallas no aparece.

### Reglas nuevas
- **R-LORE-DISJOINT**: la memoria narrativa vive en su propio JSON; nunca
  guardar descubrimientos en el TOML de audio.
- **R-CONSEQUENCE-COUNTER**: toda consecuencia permanente se implementa
  como contador entero en memoria leido por el renderer; nunca como flag
  estatica en el renderer (se perderia entre sesiones).
- **E125**: sin javac disponible en el entorno, solo se usan APIs ya
  verificadas en el codigo del repo; nada de firmas recordadas de memoria.

---

## v0.17.0 - Acero de cuarentena (pase de interfaz e identidad visual)

### Cambios cerrados
- Nuevo resource pack built-in `gripeverde_steel` (REQUIRED=true, siempre
  activo): 20 contenedores + 4 fondos creativos + sprites de contenedores
  (hornos, alambique, baliza, yunque, encantamientos, caballos, creativo) +
  widgets vanilla (button/slider/text_field/checkbox/scroller) + boton del
  libro de recetas. Todo 1:1 sobre geometria vanilla (alpha identica,
  slots 18x18 en posiciones vanilla exactas).
- Nuevo `client/ResourcePackHandler.java` (registro via AddPackFindersEvent,
  `Pack.readMetaAndCreate` con required=true — patron v0.13.2, no el de
  Master Steel required=false).
- Nueva task `verifyGripeVerdeThemeAssets` en build.gradle (dimensiones,
  pack_format 15, pack.png 128x128, ausencia de huerfanas dropper/villager2,
  .mcmeta de 9-slices presentes). Dependencia de processResources.
- Nuevo pipeline `tools/steel_pack/` (build_steel_pack.py + steel_pack_lib.py):
  regenera el pack desde vanilla y valida alpha/slots.
- DiaryChrome: esquineros ahora son escuadras de acero con remache (todas
  las pantallas Diary); nueva chapa de registro `drawRegistryTag`
  (REG. I..XV) arriba a la derecha de cada panel; variante izquierda en
  Skin (el espejo ocupa la derecha).
- Nueva `DiaryPackSelectionScreen` (archivador de materiales): envuelve la
  pantalla vanilla de Resource Packs — escena viva + pergamino de archivo +
  marco de acero + sello EC-QV/1897 + chapa REG. XV. Las listas vanilla
  conservan su logica; se les quita el fondo dirt via reflexion acotada
  (mismo patron que DiarySoundOptionsScreen). Scrollbars quedan en acero
  via el pack (widget/scroller.png).
- Nueva clave `gripeverde.options.packs.subtitle` en los 25 lang files.
- Changelogs in-game (25) + CHANGELOG.md raiz con entrada narrativa v0.17.
- Version bump: 0.16.0 -> 0.17.0.

### Riesgos activos / KI nuevos
- **KI-20 (validacion en cliente real) - ABIERTO**: el sandbox no tiene JDK
  ni maven de Forge; no se pudo compilar ni ejecutar. Pendiente en la
  maquina del usuario: build, deploy y revision visual en 4 escalas GUI.
  Puntos de atencion: (1) el pack REQUIRED no aparece para desactivar
  (a proposito); (2) la chapa de registro se omite si panelW<330 (escala 4
  en paneles chicos); (3) la pantalla de paquetes: verificar que las listas
  no dibujen doble fondo si la reflexion falla (fallback = fondo vanilla);
  (4) en pantallas de mods que usan botones vanilla, el pack los estiliza
  en acero (comportamiento esperado).
- **KI-21 (sprites no cubiertos)**: quedan vanilla por no confirmarse en
  1.20.1: sprites de villager (flechas de comercio, barras de experiencia),
  loom (patrones), stonecutter (recetas), cartography (mapas), smithing
  (error). Si en 1.20.1 existen, se ven vanilla sobre el panel de acero;
  extension futura opcional.
- **KI-22 (scrollbars Diary)**: DiaryChrome.drawScrollThumb ya usaba acero
  + bronce (v0.11.x); sin cambios.
- El pack no toca: hotbar (widgets.png), HUD, tooltips, ni contenedores de
  mods (Curios, mochilas) — esos usan sus propias texturas; la estetica de
  slots se hereda del pack solo cuando el container dibuja las de vanilla.

### Reglas nuevas
- **R-STEEL-GEOMETRY**: el resource pack NUNCA puede cambiar dimensiones,
  alpha, posiciones de slots ni proporciones vanilla. Verificado por
  build_steel_pack.py (hash de alpha) y por verifyGripeVerdeThemeAssets.
- **R-PACK-REQUIRED**: el pack de identidad del mod es REQUIRED=true;
  no depende de activacion manual. Si en el futuro se quiere opcional,
  cambiar a required=false y documentar que hay que activarlo en pantalla.

---

## v0.17.1 - Remaches bien puestos (mantenimiento del acero)

### Cambios cerrados
- Parche de mantenimiento sobre el resource pack `gripeverde_steel`. Repaso
  cosmetico de las planchas de acero (remaches, cepillado, juntas) para
  igualar el sello visual entre contenedores. Sin cambios observables para
  el jugador.
- Sin cambios de codigo Java, sin cambios de geometria ni de slots.
- Bump de version: 0.17.0 -> 0.17.1 (build.gradle + GripeVerdeMod.VERSION).
- CHANGELOG.md raiz: entrada narrativa. Changelog in-game OMITIDO
  (R-CHANGELOG-DISCRECIONAL — pulido interno, sin manifestacion observable).

### Riesgos activos / KI
- Ninguno nuevo. No abre ni cierra KIs.
- Refuerza KI-20 (validacion del pack en cliente real sigue pendiente).

### Reglas nuevas
- Ninguna.

---

## v0.17.2 - Las bandejas de la mesa y la moneda del trato (correccion del acero)

### Cambios cerrados
- Pase de correccion geometrica/visual sobre el acero de cuarentena. Todo es
  assets del resource pack; sin cambios de codigo Java.
- Sprite universal `sprites/container/slot.png`: 18px -> 26px (bandeja con
  holgura en lugar de cuadrado estrecho).
- Oficios restaurados al arreglo de acero correcto: telar (loom), cantera
  (stonecutter), cartografia (cartography_table), trato con forasteros
  (villager). Monedas y sellos del trato (trade_arrow, discount_strikethrough,
  experience_bar_*, out_of_stock, scroller*) devueltos al acero.
- Transparencias repasadas una a una (ningun velo se vuelve muro): widgets
  (button/slider/text_field/scroller/checkbox), sprites de contenedores,
  recipe_book.
- Nuevos sellos del archivo de telas (loom: pattern/banner_slot/dye_slot/
  pattern_slot/error/scroller) y de la sala de mapas (cartography: map/
  scaled_map/duplicated_map/locked/error).
- Creative inventory: `tabs.png` (tapa muerta) REMOVIDO. Reemplazado por
  sprites tab_top/tab_bottom_selected/unselected_1..7.
- Task `verifyGripeVerdeThemeAssets`: la lista de huerfanas prohibidas ahora
  incluye `creative_inventory/tabs.png` (ademas de dropper.png, villager2.png,
  inventory_backup.png).
- Bump de version: 0.17.1 -> 0.17.2.
- CHANGELOG.md raiz: entrada narrativa. Changelog in-game OMITIDO
  (R-CHANGELOG-DISCRECIONAL).

### Riesgos activos / KI
- KI-20 (validacion en cliente real) sigue ABIERTO: sin JDK ni maven en el
  sandbox. Validado programaticamente via verifyGripeVerdeThemeAssets
  (dimensiones, alpha, .mcmeta, ausencia de huerfanas). Pendiente build +
  revision visual en la maquina del usuario.
- KI-21 (sprites no cubiertos): muy avanzado en v0.17.2 (loom, cartography,
  stonecutter, villager trading ahora tienen tratamiento de acero). Revisar
  si quedan holes tras validar en cliente real.

### Reglas nuevas
- Ninguna. Refuerza R-STEEL-GEOMETRY (el pack nunca cambia dimensiones/alpha/
  posiciones de slots; solo presentacion) y R-CHANGELOG-DISCRECIONAL.

---

## Estado actual de pulido RC

### Criterios activos
- Sonidos de boton separados por categoria funcional.
- No conservar archivos temporales de traspaso dentro del repo.
- No reintroducir bandejas o sombras que ensucien listas de opciones.
- Mantener layouts vanilla de containers y pantallas densas.
- Revisar cada nuevo recurso contra `sounds.json` antes de compilar.


## v0.15.0 - El oficio vuelve a su madera (retiro del resource pack)

### Cambios cerrados
- Eliminado `src/main/resources/resourcepacks/gripeverde_theme/` completo
  (21 texturas de contenedores, pack.mcmeta, pack.png, COMPATIBILITY.md).
- Eliminado `client/ResourcePackHandler.java` (registro via AddPackFindersEvent).
- Eliminada la task `verifyGripeVerdeThemeAssets` y su dependsOn en
  `processResources` (build.gradle).
- Eliminado `tools/` (pipeline de generacion del pack: kit.py, build_*.py,
  verify.py, vanilla/ y export/).
- Los contenedores del juego vuelven a ser 100% vanilla.
- Version bump: 0.14.4 -> 0.15.0.

### Riesgos activos
- Validar en cliente real que ningun container muestre texturas residuales
  del pack (el zip de prueba in-game debe retirarse de resourcepacks).
- KIs del pack (steel/silver steel/fresadora): CERRADOS. No retomar sin
  instruccion explicita del usuario.


## v0.15.1 - La segunda mano (restos del retiro)

### Cambios cerrados
- Eliminado `client/ContainerOverlayHandler.java`: re-dibujaba los titulos
  de los contenedores con color pergamino y sombra ("letras personalizadas"
  que el usuario seguia viendo). Titulos ahora vanilla puro.
- Agregado slider de campo de vision (FOV) al gabinete de opciones
  (DiaryOptionsScreen, fila 6 del grid, estilo DiarySlider, rango 30-110,
  default 70, vinculado a `options.fov()`). Vanilla lo tiene en OptionsScreen
  y habia quedado fuera del reemplazo victoriano.
- Version bump: 0.15.0 -> 0.15.1.

### v0.15.2 - Fix label del slider FOV
- La clave vanilla `options.fov` es solo "FOV" (sin placeholder %s), por lo
  que `Component.translatable("options.fov", valor)` devolvia "FOV" sin el
  numero. Ahora el label se construye explicitamente: "FOV: N" /
  "Campo de vision: N" (se agrega ": " + numero a la clave traducida).
- Version bump: 0.15.1 -> 0.15.2.

### Riesgos activos
- Validar en cliente real: (1) el FOV se ajusta desde Opciones; (2) los
  titulos de contenedores son blancos vanilla sin sombra pergamino.
- `TooltipEventHandler` sigue recoloreando tooltips (pergamino); si el
  usuario pide vanilla total, revisar tambien.
- `ThemeManager` no dibuja nada (sin themes registrados) - inerte.


## Estado actual para continuidad

### Cerrado en esta linea de trabajo
- Sonidos UI categorizados por uso (`ui.button_main`, `ui.button_section`, `ui.back`).
- `sounds.json` no referencia los OGG rechazados por el usuario.
- Carpeta de pruebas de botones reducida al candidato aceptado y notas de seleccion.

### Riesgos activos
- Validar auditivamente en cliente real que `modal.ogg` funcione bien como sonido de apertura de seccion.
- Si se agregan sonidos nuevos, primero colocarlos en carpeta de prueba y pedir seleccion del usuario antes de conectarlos a `sounds.json`.
- No tocar layouts vanilla de containers salvo paleta/estetica; slots y zonas interactivas deben permanecer familiares.
- Mantener `ContainerOverlayHandler` restringido a pantallas vanilla para no romper mochilas o containers de mods.

### Regla operativa nueva
- Luego de cualquier cambio, entregar PowerShell completo de build/deploy a Test; no entregar solo el hash.


## v0.13.10 - Acero bajo la lluvia

### Cambios cerrados
- Resource pack steel extendido y verificado para containers menores:
  smoker, blast furnace, shulker box, brewing stand, hopper, dispenser,
  dropper, loom, cartography table, stonecutter, smithing, horse y
  villager trading.
- ContainerOverlayHandler agrega sombra a titulos principales y oculta
  labels vanilla conflictivos cuando es posible.
- Enchanting table gana tratamiento arcano: fondo purpura, lineas de
  lectura y particulas discretas.
- Title gana polish atmosferico: polillas, salpicaduras, ondas en charcos,
  reflejos de farol, papeles al viento, rafagas, lluvia diagonal, sombras
  de ramas, relampagos ramificados e icono nuevo del resource pack.
- Nueva task Gradle `verifyGripeVerdeThemeAssets` para detectar assets
  faltantes antes de empaquetar.

### Estado / deuda
- Las pantallas vanilla muy complejas pueden requerir ajustes visuales
  puntuales por idioma o por mods externos que alteren layout.
- La familia de containers queda lista para validacion de Alex antes de
  cerrar un ciclo mayor.

## v0.13.9 - Hotfixes y optimizaciones

Fixes criticos post-v0.13.9:
- **FIX**: MenuAmbience.stop() removido de Title.removed() - ambiente
  persiste al navegar entre pantallas (como musica).
- **FIX**: MenuAmbience.tick() agregado en 13 subpantallas Diary.
- **FIX**: setUserVolume no reconstruye loops (delegado a
  updateLoopVolumes en tick, evita saturacion del SoundManager).
- **FIX**: updateLoopVolumes no reconstruye en primera llamada
  (evita matar loops recien creados por start()).
- **FIX**: renderStreet publico + llamado en 13 subpantallas
  (calle visible sin faroles/esporas/rata).
- **FIX**: Easter egg texto escala adaptativa (1.0x-1.8x segun
  ancho de pantalla).
- **FIX**: Panel sonidos PANEL_H 340->380.
- **PERF**: Subpantallas sin renderFogLow/renderStreetLevel/renderAir.
- **PERF**: Estrellas 60->40, brillantes 15->10.
- **PERF**: Nubes 7->5.
- **PERF**: RAIN_COUNT 80->40, SPORE_COUNT 30->15.
- **PERF**: Humo FG desactivado (solo BG).
- **PERF**: Vignette margin 0.28->0.20, step 2px.
- **PERF**: drawSoftBlob menos steps + alpha threshold.
- **PERF**: Stains/fibers/coffee reducidos en PaperTexture.

## v0.12.1 - Detalles vivos del gabinete

Version con 16 mejoras de UI y atmosfera, distribuidas en 6 bloques
sucesivos de desarrollo. Sin nuevos KIs criticos. Codigo estable.

### Mejoras aplicadas
- **Estrellas parpadeantes** (AtmosphereRenderer): 15 de 60 estrellas
  brillantes 2x2 con borde suave; frecuencia y fase propias por estrella.
- **Ventana animada** (VictorianSkyline): una ventana FG alterna on/off
  con transicion suave cada 8-15s.
- **Farol erratico** (LivingAtmosphere): farol index 2 oscila
  caoticamente 3-5s cada 30-60s.
- **Rata cruzando** (LivingAtmosphere): sprite 8x4 cruza la calle
  cada 40-80s, direccion aleatoria.
- **DiaryButton pressed + hover suave**: offset Y+1 al click, sombra
  reducida, bg mas oscuro; EasedValue de 6->4 para hover organico.
- **DiaryToggle sonido distinto**: clickHeavy en vez de click.
- **Frases del cronista** en LogoRenderer: pool de 12 apuntes ("Dia 47.
  Aun no encuentro respuestas.", etc.) rotando aleatoriamente cada
  30-120s, con Random.nextInt (no incremental).
- **Firma rotativa** en DiaryTitleScreen: pool de 4 nombres (S. Pereira,
  R. Da Rosa, G. Bandeira, A. Focco).
- **Citas rotativas** en DiaryOptionsScreen: pool de 8 frases flavor
  bajo el subtitulo, cambia al abrir la pantalla.
- **Separadores con rombo** en ChangelogScreen: lineas con fade lateral
  y lozenge central 5x5 entre secciones.
- **Capitular decorativa** en ChangelogScreen: primera letra de H1
  escalada 1.6x en tinta oscura.
- **Scroll recordado** en DiaryLanguageScreen y ChangelogScreen (campos
  estaticos lastScrollAmount / lastScrollY).
- **Campanilla en DiaryConfirmScreen** al init: UiSounds.notification().
- **Divisor de Options movido debajo del flavor** (bug fix v0.12.1).
- **Fill negro inicial** en DiaryChat/Controls/Credits/Language/
  Options/Sound: para evitar residuo del framebuffer.

### Bugs identificados y revertidos
- **Fade de transicion** (2 bloques atras): overlay negro 200ms al
  entrar. Revertido por feedback del usuario: se percibia como flash
  no como transicion suave.
- **UiSounds.open() al abrir subpantallas**: revertido por sonar
  "pesimo" segun feedback.
- **Parallax con el mouse**: revertido tras causar 2 bugs criticos
  (piso desaparecia por translate excesivo, y pergamino residual al
  volver de Options por bordes sin cubrir).
- **Fill negro en DiaryTitleScreen**: revertido - oscurecia las
  ventanas amarillas del skyline.
- **YEAR_POOL con romanos** (Anno Domini MDCCCXCVII): revertido por
  feedback, reemplazado por apuntes del cronista.

### Errores catalogados
- **E113**: parallax con `pushPose/translate` en render() causa que
  elementos se desplacen fuera del area visible cuando el mouse esta
  lejos del centro. Ademas rompe el ciclo de framebuffer cuando la
  pantalla cambia. Regla derivada: R-NO-GLOBAL-TRANSLATE-RENDER.
- **E114**: `g.fill(0,0,w,h, 0xFF000000)` al inicio del Title
  oscurece las ventanas iluminadas del skyline aunque teoricamente
  renderSky las tape. Blend issue con capas transparentes. Fix:
  no usar fill negro en el Title, aceptar el residuo minimo.
- **E115**: Cloth Config v11.1.136 + IMPR 3.23.3 tuvieron un crash
  esporadico ("Config IMPConfig has not been registered"). No es
  culpa del mod nuestro. Fix: borrar
  config/iammusicplayer.toml y reiniciar. Documentado por si vuelve.

### Reglas nuevas
- **R-NO-GLOBAL-TRANSLATE-RENDER**: nunca aplicar `pushPose/translate`
  sobre bloques de render que dibujen escena viva. El offset saca
  contenido del framebuffer visible y causa bugs de superposicion
  cuando cambia la pantalla.
- **R-FRAMEBUFFER-CLEAR-TITLE**: NO llamar `g.fill(0,0,w,h, opaco)`
  en el render del Title. Los blends de capas dependen del framebuffer
  base. Si hay residuo del frame anterior, se acepta.
- **R-CONFIG-RESIDUAL-EXTMOD**: cuando otro mod (IMP, Cloth Config,
  etc.) falla al arranque con "Config not registered", la solucion
  primera es borrar su .toml del folder config/ y reiniciar. No es
  bug nuestro.

## v0.12.0 - Cierre del ciclo del gabinete (administrativo)

Version sin cambios de codigo. Solo:
- Reagrupamiento del changelog in-game: se borran las entradas sueltas
  de v0.10.4, v0.11.0, v0.11.1, v0.11.10-13 y v0.11.14. Se reemplazan
  por UNA sola entrada "Version 0.10 - 0.11 - Una casa de papel" que
  narra el ciclo completo del gabinete pergamino.
- Salto de version v0.11.14 -> v0.12.0 para senalar cierre de fase UI
  y arranque de fase de gameplay.

### Errores catalogados durante v0.11.14 -> v0.12.0
- **E111**: Intento de mixin en v0.11.14 sobre MouseSettingsScreen fallo
  4 iteraciones consecutivas (Redirect no matcheaba porque el metodo
  esta heredado de Screen, no definido en la subclase). Fix definitivo:
  mixin sobre Screen con filtro instanceof - postpuesto a hito dedicado.
  Los cambios se revirtieron; v0.11.14 quedo estable con solo banderas.
  Refuerza R-ITER-VISUAL-STRICT: cambio de estrategia obligatorio en
  iteracion 3.

### Reglas nuevas
- **R-MIXIN-INHERITED-METHODS**: @Inject y @Redirect NO funcionan
  directamente sobre metodos heredados. Para interceptar renderBackground
  en una subclase (MouseSettingsScreen) hay que hacer mixin sobre la
  clase que define el metodo (Screen) y filtrar con instanceof.

### KI-12 (sigue ABIERTO)
- Dirt bypass en MouseSettingsScreen, KeyBindsScreen, PackSelectionScreen,
  OnlineOptionsScreen. Ruta correcta identificada (mixin sobre Screen +
  instanceof) pero pendiente hito dedicado. Prioridad baja - no bloquea
  el arranque de gameplay.

---
## v0.12.0 - Cierre del ciclo del gabinete (administrativo)

Version sin cambios de codigo. Solo:
- Reagrupamiento del changelog in-game: se borran las entradas sueltas
  de v0.10.4, v0.11.0, v0.11.1, v0.11.10-13 y v0.11.14. Se reemplazan
  por UNA sola entrada "Version 0.10 - 0.11 - Una casa de papel" que
  narra el ciclo completo del gabinete pergamino.
- Correccion R-DIEGETICO: primera version de la entrada agrupada usaba
  palabras que rompian la ambientacion (panel, cursor, scroll,
  multijugador, pantallas, regulador). Reescrita con vocabulario 100%
  diegetico (despacho, cintas laterales, registro de hospederias,
  clavija, tiradores).
- Salto de version v0.11.14 -> v0.12.0 para senalar cierre de fase UI
  y arranque de fase de gameplay.

### Errores catalogados durante v0.11.14 -> v0.12.0
- **E111**: Intento de mixin en v0.11.14 sobre MouseSettingsScreen fallo
  4 iteraciones consecutivas. Raiz: @Redirect y @Inject NO alcanzan
  metodos heredados; renderBackground esta definido en Screen, no en
  la subclase. Los cambios se revirtieron; v0.11.14 quedo estable con
  solo banderas. Refuerza R-ITER-VISUAL-STRICT.
- **E112**: Primera version de la entrada agrupada in-game contenia
  palabras UI/gaming que violaban R-DIEGETICO: "panel", "cursor",
  "scroll", "multijugador", "pantallas", "regulador", "auxilios". El
  cronista victoriano no conoce esos terminos. Fix: reescritura completa
  con vocabulario de epoca ("despacho", "cintas laterales", "registro
  de hospederias", "clavija", "tiradores", "ayudas a la vista y al
  oido").

### Reglas nuevas
- **R-MIXIN-INHERITED-METHODS**: @Inject y @Redirect NO alcanzan
  metodos heredados por defecto. Para interceptar renderBackground en
  una subclase (MouseSettingsScreen) hay que: (a) mixin sobre la
  clase que define el metodo (Screen) con filtro instanceof; (b)
  @Redirect con owner concreto para interceptar llamada especifica;
  (c) @Inject sobre metodo que la subclase SI overridea.
- **R-DIEGETICO-VOCAB**: Formalizacion de vocabulario prohibido en
  changelog in-game. Rechazadas: pantalla/screen, cursor, scroll,
  panel, boton/button, menu, click, multijugador/multiplayer, ventana,
  interfaz, sistema, mod, version, update, patch, GUI, HUD. Aceptadas:
  papel, pergamino, tinta, despacho, cuaderno, registro, edicto,
  cintas, cinta lateral, clavija, aguja, cronista, mano, palabra,
  renglon, hoja, folio. Verificar con audit automatico antes de
  publicar cada entrada.

### KI-12 (sigue ABIERTO)
- Dirt bypass pendiente. Ruta correcta identificada: mixin sobre
  Screen.renderBackground + filtro instanceof por las 4 pantallas
  target. Postpuesto a hito dedicado. No bloquea el arranque de
  gameplay.

---
## v0.11.14 - Banderas pixel-art (KI-08 CERRADO)

Se agrega bandera 16x11 px a la izquierda de cada entrada en DiaryLanguageScreen.
Idiomas sin bandera mapeada muestran rombo tinta como fallback.

### Cambios
- **Nuevo**: client/render/FlagRenderer.java (~700 lineas). Registro Map<String, int[][]>
  con ~90 codigos de idioma. Helpers hBands, vBands, h2, nordicCross. API publica draw() + has().
- **Modificado**: client/screens/DiaryLanguageScreen.java. FLAG_SLOT=22 reservados a la
  izquierda. Bandera en left+3, y centrada. Texto centrado en zona derecha.

### Cobertura
- Ingles: 7 variantes (US, UK, CA, AU, NZ, Pirate, upside-down).
- Espanol: 22 variantes (todas las hispanas americanas + ES + AN + 419).
- Portugues, Frances, Aleman (3), Italiano, Neerlandes, Belga, Irlandes.
- Nordicos completos, Este europeo, Baltico, Griego, Turco.
- Asia oriental (JA/KO/ZH x3), Sudeste (VI/TH/ID/FIL/MS).
- Israel, Arabia, Iran, Sudafrica, Georgia, Armenia, Azerbaiyan, Kazajistan, Mongolia.
- Regionales: Cataluna, Vasco, Galicia, Wales, Scotland.

### Errores catalogados
- **E108**: PowerShell interactivo pego "pri" suelto + basura "───────" en here-string
  largo. Similar a E39. Fix: pos-limpieza puntual con .Replace().
- **E109**: Ancla asumida "## Version 0.11.13" no existia; el CHANGELOG usa "## v0.11.13"
  (sin la palabra "Version"). El throw dentro de if en PS interactivo no aborta.
  Refuerza R-PS-THROW y R-VERIFY-DISK.
- **E110**: client.jar de 1.20.1 solo trae en_us.json. Los demas idiomas se descargan
  como assets con hash. No se pueden auditar los codigos por bytecode.

### Reglas nuevas
- **R-CHANGELOG-ANCHOR-CONVENTION**: verificar la convencion real del archivo antes de
  asumir el ancla. CHANGELOG usa "## v0.X.Y" para v0.10+ y "## Version 0.X.Y" para v0.9-.
  Preferir IndexOf() con validacion explicita.
- **R-VANILLA-LANGS-1.20**: en Minecraft 1.20+ los idiomas NO estan en el client.jar.
  Solo en_us. Para auditar codigos usar reflection en runtime.

### KI-08 (CERRADO en v0.11.14)
- Banderas pixel-art hardcoded implementadas. Fallback rombo tinta para no mapeados.
- Deuda visual menor resuelta en el mismo release (Uruguay, Mexico, Ecuador, Vasco).
- Cerrada tras 3 iteraciones, respetando R-ITER-VISUAL.

---
## v0.11.10 a v0.11.13 - Cierre del ciclo del gabinete

Cinco versiones cortas encadenadas cierran los ultimos hitos visuales del gabinete pergamino. Se agrupa aqui porque forman un mismo ciclo narrativo.

### v0.11.10 - Polish: fades, scrollbar y multiplayer
- KI-15 (fades inferiores) CERRADO. Helper de fades retirado en RC para evitar velos sobre listas
  aplicado en Accessibility, Chat y Sound. Fade pergamino->transparente en top y
  bottom de la lista suaviza el corte duro.
- KI-16 (scrollbar respirada) CERRADO. drawStyledScrollThumbInPanel ahora
  usa panelRightEdge-18 (antes 14). Ademas la tapa sobre la barra vanilla es
  condicional: solo se dibuja si la barra cae dentro del panel visible, para no
  generar columnas fantasma en paneles anchos.
- Multiplayer: banda sepia detras de los servers atenuada de 0x70 a 0x58 alpha.
  El rojo neon "Offline" se lee mejor sin agredir al pergamino.

### v0.11.11 - DiaryTextField (KI nuevo M-widget)
- Nuevo widget: DiaryTextField extiende EditBox vanilla. Preserva TODA la
  logica de edicion (cursor, seleccion, Ctrl+C/V, filter, responder, formatter,
  hint) y solo overridea renderWidget para dibujar sobre pergamino.
- Fondo PAPER_STAINED con borde tinta que se aviva a rojo victoriano al focus.
  Cursor tinta parpadeante. Seleccion en banda sepia semi. Hint sepia claro
  cuando el campo esta vacio.
- Aplicado en DiaryEditServerScreen y DiaryDirectJoinScreen.
- Reflection defensiva con scan por tipo dentro de EditBox.class (sin herencia)
  para descubrir highlightPos, frame, displayPos, isEditable, hint, formatter.

### v0.11.12 - DiaryToggle
- Nuevo widget: DiaryToggle envuelve un OptionInstance<Boolean>. Persiste
  inmediatamente al cambiar via Options.save().
- Layout: label izquierda + separador + valor derecha + circulillo indicador
  (relleno si ON, hueco si OFF).
- Layout adaptativo: si el texto excede el ancho, primero omite el indicador,
  luego trunca el label con puntos suspensivos.
- Aplicado en DiaryControlsScreen para los 4 toggles booleanos: Sneak (Hold/
  Toggle), Sprint (Hold/Toggle), Auto-Jump (On/Off), Operator Items Tab (On/Off).
- Formatter custom via Function<Boolean, Component>: Sneak/Sprint muestran
  Hold/Toggle en vez de On/Off.

### v0.11.13 - Tooltips estilizados (KI-10 CERRADO)
- KI-10 CERRADO. Fondo pergamino con borde tinta en TODOS los tooltips
  del juego: Chat, Options, Inventario, botones Diary, item tooltips, etc.
- Estrategia final: TooltipEventHandler suscrito a RenderTooltipEvent.Color
  de Forge, con EventPriority.LOWEST para ejecutar despues de otros mods.
- NO usa mixin. Forge expone hook nativo que reemplaza los 4 colores del
  tooltip (backgroundStart, backgroundEnd, borderStart, borderEnd).
- Camino previo (mixin sobre TooltipRenderUtil.renderTooltipBackground)
  fue descartado tras confirmar que ese metodo NO es el que dibuja los
  tooltips reales de Forge en 1.20.1 - lo hace un lambda interno en
  GuiGraphics.renderTooltipInternal.
- Infraestructura mixin queda armada aunque sin mixins activos, lista para
  futuros hitos (ej: KI-12).

### Errores nuevos catalogados

- **E101**: Mixin 0.8.5 rechaza silenciosamente compatibilityLevel JAVA_17.
  Log dice "Compatibility level JAVA_17 specified by X.mixins.json is higher
  than the maximum level supported by this version of mixin (JAVA_13)". El
  config se ignora pero no crashea. Fix: usar JAVA_8 en gripeverde.mixins.json.

- **E102**: Aunque el compatLevel sea JAVA_8, si el .class del mixin se compila
  como Java 17 target (class version 61), Mixin lo rechaza con "Class version
  61 required is higher than the class version supported by the current version
  of Mixin (JAVA_8 supports class version 52)". Requiere compilar el mixin
  aparte con --release 8. Se intento con task mixinCompatibility en build.gradle
  pero se abandono al descubrir la solucion via event bus.

- **E103**: TooltipRenderUtil.renderTooltipBackground NO es el metodo real que
  dibuja tooltips en Forge 1.20.1. GuiGraphics.renderTooltipInternal tiene un
  lambda propio que llama fillGradient con colores tomados del
  RenderTooltipEvent.Color de Forge. Un mixin sobre TooltipRenderUtil se aplica
  sin errores pero no tiene efecto visual.

- **E104**: mods.toml requiere seccion [[mixins]] explicita en Forge 1.20.1
  para que el config sea reconocido por Mixin loader. El atributo MixinConfigs
  en MANIFEST.MF NO alcanza. Sin [[mixins]] en toml, Mixin ni siquiera menciona
  el config en logs.

- **E105**: readField<T> generico con cast implicito puede tirar
  ClassCastException si el field name pega en un field del tipo equivocado
  (ej: FIELD_VALUE "value" mapeo a un Boolean vez de String). Fix: usar
  reflection tipada (findIntField, findBoolField, findObjField con
  expected.isAssignableFrom check).

- **E106**: DiaryToggle iteracion 1 no chequeaba si el texto entraba en la
  caja. Textos largos ("Pestana de administrador: NO") se salian del boton.
  Fix: layout adaptativo de 3 niveles (con indicador -> sin indicador ->
  label truncado con ellipsis).

- **E107**: build.gradle task JavaCompile custom no incluye el output de
  compileJava en su classpath por defecto. Si el mixin importa clases del
  propio mod (DiaryTheme), la task de recompile aislada falla con "package
  does not exist". Fix: eliminar dependencias del mixin al codigo propio
  (hardcodear colores).

### Reglas nuevas

- **R-MIXIN-COMPAT**: Con Mixin 0.8.5 usar SIEMPRE compatibilityLevel JAVA_8.
  Los levels JAVA_16/17 son rechazados. Si el mod usa Java 17 features en el
  resto del codigo, el mixin especificamente debe estar limitado a sintaxis
  Java 8 O compilarse con --release 8.

- **R-MODS-TOML-MIXIN**: En Forge 1.20.1 es OBLIGATORIO declarar el bloque
  [[mixins]] config="X.mixins.json" en META-INF/mods.toml. El atributo
  MixinConfigs del manifest NO alcanza para que Forge se lo pase al Mixin
  subsystem. Sin ese bloque, el config es silenciosamente ignorado.

- **R-FORGE-EVENTS-FIRST**: Antes de escribir un mixin sobre codigo vanilla,
  verificar si Forge expone un evento propio para lo mismo. Los eventos son
  hooks oficiales, no rompen con updates, y no requieren refmap/compat level.
  RenderTooltipEvent.Color es un ejemplo perfecto: retematiza tooltips sin
  tocar bytecode.

- **R-WIDGET-OVERFLOW-3TIER**: Widgets con contenido dinamico (labels, valores,
  iconos) deben tener layout adaptativo de 3 niveles: (1) todo el contenido
  ideal, (2) omitir elementos opcionales si no cabe, (3) truncar texto con
  ellipsis si sigue sin caber. Usar font.plainSubstrByWidth() para truncar.

- **R-REFLECTION-TYPED**: Reflection para leer fields privados debe SIEMPRE
  filtrar por tipo esperado, no solo por nombre. findIntField, findBoolField,
  findObjField con expected.isAssignableFrom check evita colisiones cuando
  distintos fields comparten nombre en la jerarquia.

- **R-MIXIN-SELF-CONTAINED**: Las clases mixin no deben importar codigo del
  propio mod. Hardcodear constantes/colores directamente en la clase. Esto
  permite recompilar el mixin aislado con --release 8 sin arrastrar
  dependencias.

- **R-MIXIN-VERIFY-TARGET**: Antes de escribir un mixin, VERIFICAR con javap
  y grep del bytecode del caller que el metodo target sea realmente el que
  se ejecuta en el path de interes. TooltipRenderUtil existe pero no es
  usado por Forge; GuiGraphics.renderTooltipInternal usa su propio lambda.

### KIs cerrados en este ciclo
- KI-10 (tooltips morados) CERRADO en v0.11.13.
- KI-15 (fade inferior listas) CERRADO en v0.11.10.
- KI-16 (scrollbar respirada) CERRADO en v0.11.10.

### KIs abiertos que siguen
- KI-07 (parcial): sub-hits vanilla restantes (MouseSettings, KeyBinds,
  PackSelection, Online). Cubiertos parcialmente por KI-12.
- KI-08 (banderas pixel-art en Language). No abordado en este ciclo.
- KI-12 (dirt bypass en 4 pantallas de trabajo). Requiere mixin, ahora
  posible con infraestructura preparada.
- KI-13 (server pinneado sin proteccion). Prioridad baja.
- KI-14 (banda multiplayer vs faviconones brillantes). Prioridad baja.

Ultima actualizacion: v0.12.0
Estado: EN DESARROLLO
Version estable actual: v0.12.0
Ultimo tag publicado: v0.11.13

---

# KNOWN_ISSUES - Eternal Craft: Gripe Verde

## v0.11.10 a v0.11.13 - Cierre del ciclo del gabinete

Cinco versiones cortas encadenadas cierran los ultimos hitos visuales del gabinete pergamino. Se agrupa aqui porque forman un mismo ciclo narrativo.

### v0.11.10 - Polish: fades, scrollbar y multiplayer
- KI-15 (fades inferiores) CERRADO. Helper de fades retirado en RC para evitar velos sobre listas
  aplicado en Accessibility, Chat y Sound. Fade pergamino->transparente en top y
  bottom de la lista suaviza el corte duro.
- KI-16 (scrollbar respirada) CERRADO. drawStyledScrollThumbInPanel ahora
  usa panelRightEdge-18 (antes 14). Ademas la tapa sobre la barra vanilla es
  condicional: solo se dibuja si la barra cae dentro del panel visible, para no
  generar columnas fantasma en paneles anchos.
- Multiplayer: banda sepia detras de los servers atenuada de 0x70 a 0x58 alpha.
  El rojo neon "Offline" se lee mejor sin agredir al pergamino.

### v0.11.11 - DiaryTextField (KI nuevo M-widget)
- Nuevo widget: DiaryTextField extiende EditBox vanilla. Preserva TODA la
  logica de edicion (cursor, seleccion, Ctrl+C/V, filter, responder, formatter,
  hint) y solo overridea renderWidget para dibujar sobre pergamino.
- Fondo PAPER_STAINED con borde tinta que se aviva a rojo victoriano al focus.
  Cursor tinta parpadeante. Seleccion en banda sepia semi. Hint sepia claro
  cuando el campo esta vacio.
- Aplicado en DiaryEditServerScreen y DiaryDirectJoinScreen.
- Reflection defensiva con scan por tipo dentro de EditBox.class (sin herencia)
  para descubrir highlightPos, frame, displayPos, isEditable, hint, formatter.

### v0.11.12 - DiaryToggle
- Nuevo widget: DiaryToggle envuelve un OptionInstance<Boolean>. Persiste
  inmediatamente al cambiar via Options.save().
- Layout: label izquierda + separador + valor derecha + circulillo indicador
  (relleno si ON, hueco si OFF).
- Layout adaptativo: si el texto excede el ancho, primero omite el indicador,
  luego trunca el label con puntos suspensivos.
- Aplicado en DiaryControlsScreen para los 4 toggles booleanos: Sneak (Hold/
  Toggle), Sprint (Hold/Toggle), Auto-Jump (On/Off), Operator Items Tab (On/Off).
- Formatter custom via Function<Boolean, Component>: Sneak/Sprint muestran
  Hold/Toggle en vez de On/Off.

### v0.11.13 - Tooltips estilizados (KI-10 CERRADO)
- KI-10 CERRADO. Fondo pergamino con borde tinta en TODOS los tooltips
  del juego: Chat, Options, Inventario, botones Diary, item tooltips, etc.
- Estrategia final: TooltipEventHandler suscrito a RenderTooltipEvent.Color
  de Forge, con EventPriority.LOWEST para ejecutar despues de otros mods.
- NO usa mixin. Forge expone hook nativo que reemplaza los 4 colores del
  tooltip (backgroundStart, backgroundEnd, borderStart, borderEnd).
- Camino previo (mixin sobre TooltipRenderUtil.renderTooltipBackground)
  fue descartado tras confirmar que ese metodo NO es el que dibuja los
  tooltips reales de Forge en 1.20.1 - lo hace un lambda interno en
  GuiGraphics.renderTooltipInternal.
- Infraestructura mixin queda armada aunque sin mixins activos, lista para
  futuros hitos (ej: KI-12).

### Errores nuevos catalogados

- **E101**: Mixin 0.8.5 rechaza silenciosamente compatibilityLevel JAVA_17.
  Log dice "Compatibility level JAVA_17 specified by X.mixins.json is higher
  than the maximum level supported by this version of mixin (JAVA_13)". El
  config se ignora pero no crashea. Fix: usar JAVA_8 en gripeverde.mixins.json.

- **E102**: Aunque el compatLevel sea JAVA_8, si el .class del mixin se compila
  como Java 17 target (class version 61), Mixin lo rechaza con "Class version
  61 required is higher than the class version supported by the current version
  of Mixin (JAVA_8 supports class version 52)". Requiere compilar el mixin
  aparte con --release 8. Se intento con task mixinCompatibility en build.gradle
  pero se abandono al descubrir la solucion via event bus.

- **E103**: TooltipRenderUtil.renderTooltipBackground NO es el metodo real que
  dibuja tooltips en Forge 1.20.1. GuiGraphics.renderTooltipInternal tiene un
  lambda propio que llama fillGradient con colores tomados del
  RenderTooltipEvent.Color de Forge. Un mixin sobre TooltipRenderUtil se aplica
  sin errores pero no tiene efecto visual.

- **E104**: mods.toml requiere seccion [[mixins]] explicita en Forge 1.20.1
  para que el config sea reconocido por Mixin loader. El atributo MixinConfigs
  en MANIFEST.MF NO alcanza. Sin [[mixins]] en toml, Mixin ni siquiera menciona
  el config en logs.

- **E105**: readField<T> generico con cast implicito puede tirar
  ClassCastException si el field name pega en un field del tipo equivocado
  (ej: FIELD_VALUE "value" mapeo a un Boolean vez de String). Fix: usar
  reflection tipada (findIntField, findBoolField, findObjField con
  expected.isAssignableFrom check).

- **E106**: DiaryToggle iteracion 1 no chequeaba si el texto entraba en la
  caja. Textos largos ("Pestana de administrador: NO") se salian del boton.
  Fix: layout adaptativo de 3 niveles (con indicador -> sin indicador ->
  label truncado con ellipsis).

- **E107**: build.gradle task JavaCompile custom no incluye el output de
  compileJava en su classpath por defecto. Si el mixin importa clases del
  propio mod (DiaryTheme), la task de recompile aislada falla con "package
  does not exist". Fix: eliminar dependencias del mixin al codigo propio
  (hardcodear colores).

### Reglas nuevas

- **R-MIXIN-COMPAT**: Con Mixin 0.8.5 usar SIEMPRE compatibilityLevel JAVA_8.
  Los levels JAVA_16/17 son rechazados. Si el mod usa Java 17 features en el
  resto del codigo, el mixin especificamente debe estar limitado a sintaxis
  Java 8 O compilarse con --release 8.

- **R-MODS-TOML-MIXIN**: En Forge 1.20.1 es OBLIGATORIO declarar el bloque
  [[mixins]] config="X.mixins.json" en META-INF/mods.toml. El atributo
  MixinConfigs del manifest NO alcanza para que Forge se lo pase al Mixin
  subsystem. Sin ese bloque, el config es silenciosamente ignorado.

- **R-FORGE-EVENTS-FIRST**: Antes de escribir un mixin sobre codigo vanilla,
  verificar si Forge expone un evento propio para lo mismo. Los eventos son
  hooks oficiales, no rompen con updates, y no requieren refmap/compat level.
  RenderTooltipEvent.Color es un ejemplo perfecto: retematiza tooltips sin
  tocar bytecode.

- **R-WIDGET-OVERFLOW-3TIER**: Widgets con contenido dinamico (labels, valores,
  iconos) deben tener layout adaptativo de 3 niveles: (1) todo el contenido
  ideal, (2) omitir elementos opcionales si no cabe, (3) truncar texto con
  ellipsis si sigue sin caber. Usar font.plainSubstrByWidth() para truncar.

- **R-REFLECTION-TYPED**: Reflection para leer fields privados debe SIEMPRE
  filtrar por tipo esperado, no solo por nombre. findIntField, findBoolField,
  findObjField con expected.isAssignableFrom check evita colisiones cuando
  distintos fields comparten nombre en la jerarquia.

- **R-MIXIN-SELF-CONTAINED**: Las clases mixin no deben importar codigo del
  propio mod. Hardcodear constantes/colores directamente en la clase. Esto
  permite recompilar el mixin aislado con --release 8 sin arrastrar
  dependencias.

- **R-MIXIN-VERIFY-TARGET**: Antes de escribir un mixin, VERIFICAR con javap
  y grep del bytecode del caller que el metodo target sea realmente el que
  se ejecuta en el path de interes. TooltipRenderUtil existe pero no es
  usado por Forge; GuiGraphics.renderTooltipInternal usa su propio lambda.

### KIs cerrados en este ciclo
- KI-10 (tooltips morados) CERRADO en v0.11.13.
- KI-15 (fade inferior listas) CERRADO en v0.11.10.
- KI-16 (scrollbar respirada) CERRADO en v0.11.10.

### KIs abiertos que siguen
- KI-07 (parcial): sub-hits vanilla restantes (MouseSettings, KeyBinds,
  PackSelection, Online). Cubiertos parcialmente por KI-12.
- KI-08 (banderas pixel-art en Language). No abordado en este ciclo.
- KI-12 (dirt bypass en 4 pantallas de trabajo). Requiere mixin, ahora
  posible con infraestructura preparada.
- KI-13 (server pinneado sin proteccion). Prioridad baja.
- KI-14 (banda multiplayer vs faviconones brillantes). Prioridad baja.

Ultima actualizacion: v0.12.0
Estado: EN DESARROLLO
Version estable actual: v0.12.0
Ultimo tag publicado: v0.11.13

---

# KNOWN_ISSUES - Eternal Craft: Gripe Verde

## v0.11.9 - Coherencia del gabinete (KI-11 cerrado)

### Cambios
- MenuMusic.tick() agregado en 6 pantallas Diary que no lo tenian
  (Accessibility, Chat, Language, Skin, Sound, Options). La musica
  ya no se congela al navegar por las subpantallas.
- Clamp adaptativo en 4 paneles hardcoded (Confirm, DirectJoin,
  EditServer, Skin): Math.min(PANEL_MAX_W, this.width - N) evita
  que el pergamino se salga en GuiScale 3/4.
- DiaryLanguageScreen.onClose() ahora CANCELA en vez de aplicar.
  ESC descarta el idioma pendiente, coherente con la distincion
  entre appliedLanguageCode y pendingLanguageCode.
- drawCenteredString reemplazado por drawString(..., false) con
  centrado manual en 5 pantallas (Access, Chat, Controls, Credits,
  Sound). Elimina el doble contorno negro vanilla sobre pergamino.
- 25 lang files normalizados: 9 claves *.subtitle sin guiones
  decorativos ("- valor -" -> "valor"). La decoracion vive en el
  codigo, no en los strings.
- 7 pantallas migradas para envolver el subtitle con "- ... -" a
  la hora de renderizar. Todas las Diary respiran hoy el mismo
  patron de cabecera (title / "- subtitle -" / flavor).
- DiaryLanguageScreen: el fondo interno de la lista de idiomas
  ahora usa PaperTexture.drawClean(). Antes era un fill oscuro
  0x24100804 que se veia como cartulina pegada.
- DiaryMultiplayerScreen: banda tras el server suavizada de
  0xB0281608 (69% marron opaco) a 0x703A2416 (44% sepia claro).
  Contrasta con el texto blanco vanilla sin agredir al pergamino.
- DiaryChrome.drawPanelShadow(): nuevo helper. Sombra proyectada
  del panel abajo-derecha con offset 6px, color sepia oscuro y
  4 capas concentricas. Aplicado en 12 pantallas Diary.
- DiaryButton: fondo diferenciado del panel. Base PAPER_STAINED
  (mas oscuro que el pergamino PAPER del panel), hover ocre sucio,
  sombra externa proyectada, highlight superior. Los botones se
  leen ahora como tiras de papel apoyadas, no como parte del panel.
- DiaryChrome.drawStyledScrollThumbInPanel(): nuevo helper que
  ancla la scrollbar al borde derecho del panel y TAPA la barra
  vanilla (width/2+156) con pergamino antes de dibujar la nuestra.
  Migradas Chat, Accessibility, Sound.

### Errores nuevos catalogados
- E100: return dentro de if en PowerShell interactivo NO aborta
  el script; solo aborta la subexpresion. Combinado con IndexOf
  que devuelve -1, terminamos calculando bodyStart = -1 + longitud
  del string y reemplazamos un rango arbitrario, corrompiendo
  DiaryChrome.java (queda a 1562 bytes de 11627). Fix: restaurar
  con git checkout HEAD -- <archivo> y reinsertar. Refuerza
  R-PS-THROW: usar throw en vez de return, y validar IndexOf con
  guard antes de calcular offsets.

### Reglas reforzadas
- R-PS-THROW: reforzada. Cuando IndexOf/LastIndexOf puede devolver
  -1, chequear con if ($idx -lt 0) { throw "..." } explicito. No
  confiar en return dentro de bloques interactivos.
- R-INSERT-BEFORE-CLOSE: para agregar metodos al final de una
  clase Java, usar $c.LastIndexOf('}') y reemplazar solo el
  ultimo caracter. Robusto contra cualquier EOL/whitespace,
  a diferencia de bloques multilinea que fallan por diferencias
  sutiles de indentacion.

### KI-11 (CERRADO en v0.11.9)
- Slider "Musica del Cronista" ya aplica volumen en tiempo real
  durante el arrastre.
- Causa raiz: no era del slider ni del SoundManager. Era que
  DiarySoundOptionsScreen.tick() NO llamaba MenuMusic.tick(), asi
  que MenuMusic.updateVolumes() nunca corria mientras el slider
  se movia. Un fix de una linea (mas 5 pantallas hermanas que
  tenian el mismo problema silencioso: la musica se congelaba
  al navegar por las subpantallas).

### KI-15 (ABIERTO en v0.11.9)
- Bandas inferiores de las listas vanilla (Accesibilidad, Chat,
  Sonido) recortan el contenido de la ultima fila visible sin
  fade suave, dando efecto de "corte duro". La ausencia de fade
  se notaba menos antes cuando habia doble scrollbar; ahora al
  quedar sola una barra estilizada, el corte es mas visible.
- Solucion futura: fade blur inferior en el area de la lista
  simulando que el contenido se sale de la vista, similar al
  gradient de fade que ya usa DiaryLanguageScreen.
- Prioridad baja. Cosmetico.

### KI-16 (ABIERTO en v0.11.9)
- Barra sepia estilizada esta pegada al MARCO exterior del panel
  en Accesibilidad/Chat/Sonido (0px de margen interno). Podria
  respirar 4-6px hacia adentro.
- Prioridad muy baja. Cosmetico.
## v0.11.8 - Scroll estilizado en OptionsList (KI-09 cerrado)

### Cambios
- DiaryChrome: nuevos helpers publicos getOptionsListScrollbarX() y drawStyledScrollThumbForOptionsList().
- DiaryChrome: thumb minimo aumentado de 20 a 32px.
- DiaryChrome: comentario obsoleto sobre "OptionsList final" corregido.
- DiaryAccessibilityOptionsScreen: panel ampliado a 380px, scroll estilizado activo.
- DiaryChatOptionsScreen: scroll estilizado activo.
- Intento de Hito H (DiaryControlsScreen via router + Controlling compileOnly) revertido por decision de scope. Codigo aprendido queda en backup.

### Errores nuevos catalogados
- E81: Comentario en DiaryChrome afirmaba "OptionsList es final" pero era falso. Verificar con javap antes de aceptar comentarios como verdad.
- E82: renderTooltip NO existe en Screen 1.20.1. Sistema deferred con renderWithTooltip final. Interceptar requiere mixin.
- E83: .Replace multilinea con \r\n explicitos puede fallar por diferencias de EOL sutiles. Fallback: ReadAllLines + Where-Object filter por linea.
- E84: Nombres de artifacts en maven BlameJared son case-sensitive (Searchables con S mayuscula, no searchables).

### Reglas nuevas
- R-DOC-VERIFY: comentarios que documentan limitaciones deben verificarse contra bytecode antes de aceptarse.
- R-VERIFY-JAR-CASE: nombres de artifacts maven case-sensitive; verificar via HTTP GET al maven repo.

### KI-10 (ABIERTO en v0.11.8)
- Tooltips vanilla morados sobre pergamino rompen la estetica.
- En 1.20.1 el sistema deferred (Screen.renderWithTooltip es final) impide override directo desde subclase.
- Solucion futura: mixin sobre Screen.renderWithTooltip o TooltipRenderUtil.
- Aplicaria globalmente a todas las Diary screens con tooltips.
- No bloqueante.

### Hito H (DiaryControlsScreen) - postpuesto
- Estrategia E (router + Controlling compileOnly + wrapper reflection) funciono tecnicamente.
- Revertido antes de validar visual por decision de scope: no depender de Controlling ni siquiera opcionalmente.
- Codigo en `_backups\pre_v0.11.8_20260722_155547\`.
- Retomar en hito futuro con decision de scope tomada de entrada.

### Deuda tecnica actualizada
- Widget "Duracion de las notificaciones" en Accesibilidad sigue con texto cortado. Widget vanilla 150px hardcoded. Panel a 380px alivia pero no resuelve. Limitacion vanilla ya catalogada, no se corrige.
- Tooltips morados vanilla (KI-10).

---

## v0.11.3 - DiaryAccessibilityOptionsScreen + pulido de Chat y Lenguas (KI-07 sigue avanzando)

### Cambios
- Nueva clase DiaryAccessibilityOptionsScreen que hereda de AccessibilityOptionsScreen.
- Chat y Lenguas ganan: subtitulo, flavor text, esquineros dobles, divisores con rombo tipografico central.
- Accesibilidad ampliada a PANEL_H=395 para mostrar las 20 opciones sin scroll.
- Emblemas figurativos (ojo, sobre, fleur, estrella, cruz de Malta) probados y descartados: no leen a escala pixel-art vanilla; se removieron.
- Sombras vanilla de drawCenteredString eliminadas via drawString con dropShadow=false y centrado manual.

### Errores nuevos catalogados
- E66: SimpleOptionsSubScreen.render() pinta fondo dirt + titulo vanilla. Al ambientar hay que hacer bypass: NO llamar super.render(), dibujar this.list.render() manualmente y ocultar footer widgets.
- E67: DiaryButton con Icon+Variant espera Runnable, no Consumer<Button>. Usar this::onClose o () -> ..., no b -> ....
- E68: list.render() tapa cosmeticos previos dibujados en el area de la lista. Los divisores/esquineros deben ir DESPUES de list.render().
- E69: [System.IO.File]::WriteAllText con [System.Text.Encoding]::UTF8 escribe BOM en PowerShell 5. Compilar .java con BOM da error illegal character '\ufeff'. Usar new UTF8Encoding(False).
- E70: drawCenteredString fuerza dropShadow=true de la fuente vanilla. Genera doble contorno feo en subtitulos sobre pergamino claro. Alternativa: drawString(..., dropShadow=false) con centrado manual x - font.width(text)/2.
- E71: PowerShell 5 queda esperando cierre (>>) cuando hay subexpresiones anidadas $(( ... )) con parentesis + comillas dentro de Write-Host multilinea. Calcular en variables antes de interpolar.

### Reglas nuevas
- R-NO-DROPSHADOW-CENTERED: para textos en pergamino, usar drawString(..., dropShadow=false) con centrado manual en vez de drawCenteredString.
- R-EMBLEM-SKIP: no intentar emblemas figurativos (ojo, sobre, flor, estrella) con gfx.fill() a menos de 20px de ancho. A esa escala solo funcionan simbolos geometricos abstractos simples (rombo, cruz, punto).
- R-PS-NOSUBEXPR-MULTILINE: evitar $((...)) anidados en Write-Host cuando el bloque tiene multiples lineas seguidas. Calcular en variables primero.
- R-UTF8-NOBOM: siempre usar New-Object System.Text.UTF8Encoding $false para escribir .java. [System.Text.Encoding]::UTF8 incluye BOM y rompe compilacion.
- R-SUB-SCREEN-STRATEGY: al ambientar una subpantalla vanilla que extiende SimpleOptionsSubScreen, NO llamar super.render(). Dibujar fondo propio, luego this.list.render(), luego cosmeticos superpuestos, luego boton Volver propio. Widgets vanilla del footer (narratorButton, done) se ocultan via visible=false iterando children() en init().
- R-COSMETIC-ORDER: elementos cosmeticos sobre areas donde luego se dibuja una lista vanilla deben renderizarse DESPUES de la lista.

### KI-07 estado
- Sub-pantallas Diary implementadas: Idioma (v0.11.1), Chat (v0.11.2), Accesibilidad (v0.11.3).
- Restantes vanilla: Controles, Mi aspecto, Musica y sonidos, Telemetria, En linea, Paquetes de recursos, Creditos.

### Deuda tecnica
- Barra de scroll vanilla gris en DiaryLanguageScreen rompe estetica pergamino. Reemplazo por thumb tinta victoriana queda para Fase 6 en hito futuro.
- Slider vanilla "Duracion de las notificaciones" en Accesibilidad tiene texto que se corta a la derecha por ancho fijo 150px del widget. Limitacion vanilla. Igual que en Chat (Duracion notificaciones), no se corrige.


## ARCHIVO HISTORICO: INSTANTANEA v0.11.8 (NO VIGENTE)

Los campos siguientes se conservan como evidencia de aquella etapa. No
representan la version, el tag, el estado ni las instrucciones actuales; el
estado operativo vigente esta al comienzo de este documento.

Ultima actualizacion de la instantanea: v0.11.8
Estado archivado: EN DESARROLLO
Version estable de la instantanea: v0.11.8
Ultimo tag conocido en la instantanea: v0.11.8
Hitos recientes de la instantanea: v0.11.0 (DiaryOptionsScreen sobre pergamino con Title vivo detras, KI-06 cerrado extendido, sub-pantallas vanilla integradas); v0.10.4 (bump administrativo, changelog in-game intencionalmente sin entrada); v0.10.1 (persistencia del volumen de musica); v0.10.0 (ChangelogScreen sobre pergamino + reescritura diegetica de las 25 cronicas, KI-06 cerrado); v0.9.2 (fix humo/nubes, KI-05 cerrado); v0.9.1 (faroles reactivados, KI-03 cerrado completo); v0.9.0 hito visual del skyline; sistema de musica (v0.8.x) estable.

---

## 1. Version archivada en esta instantanea

- Proyecto: Eternal Craft: Gripe Verde
- Base: Minecraft Forge 1.20.1
- Version desplegada: 0.11.1
- Tipo: mod de interfaz + audio
- Ambientacion: ciudad victoriana bajo cuarentena, Green Flu
- Estado general: compilando limpio. Sistema de musica del Title con persistencia (v0.10.1). ChangelogScreen sobre pergamino y cronicas diegeticas (v0.10.0). Mejoras visuales previas de v0.9.x estables.

---

## 2. Sistemas activos

### Title / DiaryTitleScreen
Pipeline de fondo (estructura estable desde v0.7.1; ajustes visuales en v0.9.0):
1. AtmosphereRenderer.renderSky
2. VictorianSkyline.renderBackground
3. LivingAtmosphere.renderFogLow
4. VictorianSkyline.renderForeground
5. LivingAtmosphere.renderStreetLevel
6. LivingAtmosphere.renderAir
7. LivingAtmosphere.renderFlash
8. LivingAtmosphere.renderVignette

### MenuMusic (v0.8.3)
- 4 pistas registradas: music_title_1..4 (OGG stream)
- Playback aleatorio (shuffle), sin repeticion hasta completar ciclo
- Crossfade de 4s entre pistas
- Ducking automatico (35% durante 2.5s) al reproducir SFX RARE
- Volumen ajustable en tiempo real via MusicVolumeSlider
- Idempotente: start() no reinicia si ya suena
- Auto-stop al detectar mc.level != null (jugador en mundo)
- Persistencia: sobrevive a apertura de Options y subpantallas
- FadingMusicInstance: soporta volumen dinamico sin recrear el sample

### MenuAmbience
- Sin cambios funcionales; integracion nueva: llama a MenuMusic.duckFor(2500L) al disparar sonidos RARE

### MusicVolumeSlider
- Widget nuevo en client/widgets
- Se inyecta en OptionsScreen via ScreenEventHandler.onScreenInitPost
- Posicion: centrado horizontal, y = screen.height - 25 (pie de pagina, seguro para todas las escalas)

### UiSounds
- Version defensiva con safePlay() que tolera RegistryObject vacio
- Workaround para incompatibilidad con ModernFix RegistryObjectMixin

### LivingAtmosphere
- Sin cambios desde v0.7.0 (calle adaptativa)

### VictorianSkyline
- Sin cambios desde v0.7.1 (postes ocultos)

---

## 3. Problemas conocidos activos

### KI-01 - Freeze al presionar Leave (RESUELTO)
Sintoma original: podia quedar en "Saving world".
Estado: no reproducible en v0.9.x. Se marca como cerrado.
Sospecha historica: entorno, RAM, GPU, Embeddium.

### KI-02 - Crash al hacer screenshots F2 (RESUELTO)
Sintoma original: NVAPI + Embeddium + NVIDIA.
Estado: no reproducible en v0.9.x. Se marca como cerrado.
Buena practica sugerida: usar Windows + Shift + S como alternativa segura.

### KI-03 - Fondo del Title con defectos visuales (RESUELTO COMPLETO en v0.9.1)
- Calle definida: RESUELTO en v0.7.0.
- Postes/faroles flotantes: RESUELTO en v0.9.1 (reactivados con anclaje a la calle, densidad por escala GUI).
- Vacio entre skyline FG y calle: ATENUADO por jerarquia visual de v0.9.0.
- Skyline demasiado poblado / sin jerarquia: RESUELTO en v0.9.0 (BG/FG diferenciados).
- Luna solitaria: contexto atmosferico mas rico alrededor de la luna queda como mejora futura opcional (no es bug).

### KI-04 - Incompatibilidad con ModernFix RegistryObjectMixin
Sintoma: NullPointerException en RegistryObject.get() al hoverear botones.
Causa: mixin de ModernFix sobre net.minecraftforge.registries.RegistryObject.
Workaround: UiSounds.safePlay() tolera excepcion y omite el sonido sin crashear.
Estado: MITIGADO.

### Deuda tecnica activa
- ICON_BTN_MP e ICON_BTN_MODS sin PNG real.
- Framework UI subutilizado (solo Title lo consume).
- ThemeManager sin themes registrados.
- Slider de musica no persiste en disco (se pierde al cerrar juego).

---

## 4. Historial relevante reciente

### v0.7.0 - Sub-hito 1 KI-03
- renderStreet() adaptativo agregado.

### v0.7.1 - Sub-hito 2 KI-03
- getLanternPositions() devuelve int[0][0].

### v0.8.0 - Sistema de musica base
- 4 pistas OGG registradas.
- MenuMusic con playback secuencial shuffle.
- Fix critico: sounds.json corrupto por append incorrecto.
- Fix critico: mod_version hardcodeado en build.gradle (E32).
- Fix critico: UiSounds defensivo contra ModernFix (KI-04).

### v0.8.1 - Slider de volumen
- MusicVolumeSlider widget.
- Inyeccion en OptionsScreen via ScreenEventHandler.
- Reubicado 3 veces por problemas de escala; posicion final: pie de pagina.

### v0.8.2 - Crossfade
- FadingMusicInstance creado.
- MenuMusic reescrito para soportar dos instancias simultaneas.

### v0.8.3 - Ducking + persistencia
- MenuAmbience llama duckFor() en RARE.
- MenuMusic.start() idempotente.
- Auto-stop cuando jugador entra a un mundo.
- Se detecta perdida de instancia al salir de servidor y se reinicia.

---

## 5. Reglas vigentes

### Desarrollo
- UN sistema por version.
- UN cambio visual sensible por bump.
- Validacion visual/auditiva en 4 escalas cuando se toque UI/audio.
- No modificar mas de un renderer por sesion sin plan escrito previo.
- Auditar estado real antes de proponer cambios.
- Java UTF-8 sin BOM (UTF8Encoding false).
- Commit + push tras cada version estable.

### Build y Deploy
- R-BUILD: Build siempre acompanado de deploy.
- R-JAR: Limpiar jars gripeverde-*.jar viejos del deploy path antes de validar.
- R-VER: Validar la version visible en el reloj antes de aprobar o rechazar.
- R-GRADLE-VER: mod_version en build.gradle debe usar project.version.toString(), nunca hardcodear.

### PowerShell
- R-CD: Todo bloque de comandos debe iniciar con Set-Location al repositorio para evitar errores de ruta (E35).
- R-PS: Minimizar cantidad de bloques PowerShell.
- R-PATH: Usar rutas absolutas si no se esta parado en la raiz del repo.
- R-PATH2: gradlew y git tambien requieren estar en la raiz del repo. Si el bloque falla y estamos en system32, Set-Location primero.

### Validacion
- R-CACHE: LivingAtmosphere cachea lanternPositions; reiniciar cliente al cambiar GuiScale si hay duda.
- R-CAP: Capturas pre/post en 4 escalas antes de validar cambios visuales.
- R-JSON: Validar JSON con ConvertFrom-Json tras cualquier append/edit a sounds.json u otros JSONs criticos.

### Java
- R-DUP: Cuando se agregan bloques nuevos que declaran variables locales, verificar que no existan ya en scope superior del metodo.

---

## 6. Errores historicos importantes

### E20 - Escritura con BOM rompio compilacion
Solucion: usar UTF8Encoding(false) al escribir Java desde PowerShell.

### E21/E23 - Parseo ingenuo de .deploy
Solucion: filtrar por DEPLOY_MODS_PATH= y no asumir primera linea.

### E27 - Replaces multi-cambio simultaneos
Regla: un replace por vez, verificacion inmediata.

### E28 - Formulas cross-file
Regla: no crear dependencias silenciosas entre renderers.

### E29 - Sin capturas de referencia
Regla: capturas pre/post en 4 escalas.

### E30 - Extrapolar entre escalas
Regla: validar escala por escala.

### E31 - Sistemas interdependientes en mismo bump
Regla absoluta: un sistema por version.

### E32 - mod_version hardcodeado en build.gradle
Sintoma: jar dice v0.7.1 en el nombre pero mods.toml interno decia v0.6.1.
Causa: build.gradle tenia mod_version: '0.6.1' hardcodeado en vez de project.version.toString().
Solucion: usar project.version.toString() para que Gradle expanda dinamicamente.

### E33 - JSON append rompio sounds.json
Sintoma: WARN Invalid sounds.json, todos los sonidos del mod silenciados.
Causa: append manual con string dejo coma huerfana antes del cierre del JSON.
Solucion: regenerar el JSON completo desde plantilla + validar con ConvertFrom-Json.

### E34 - Redefinicion de variable local en bloque agregado
Sintoma: BUILD FAILED, variable mc is already defined in method tick().
Causa: se agrego "Minecraft mc = Minecraft.getInstance()" al inicio de tick() sin verificar que otro bloque interior ya la definia.
Solucion: R-DUP.

### E35 - PowerShell corriendo desde system32
Sintoma: .\gradlew no se encuentra, git fatal not a git repository.
Causa: bloque no hizo Set-Location al repo antes de comandos de build/git.
Solucion: R-PATH2. Siempre Set-Location $repo al inicio de bloques con gradlew/git.

---

## 7. Plan futuro inmediato

- v0.9.1: COMPLETADO (faroles reactivados).
- v0.9.2: COMPLETADO (humo/nubes con blobs suaves, KI-05 cerrado).
- (Opcional) v0.10.0: Persistencia del volumen en disco / mejoras de calidad de vida del sistema de musica.
- Deuda visual pendiente: contexto atmosferico mas rico alrededor de la luna (nubes, halo mayor).

## 8. Estado tecnico

- Repo local: C:\Users\santi\Desktop\EternalCraft_Mod\GripeVerde
- Remoto: https://github.com/Santi-PdR/GripeVerde
- Deploy: D:\Juegos\Minecraft\Instances\Test\mods
- Ultimo tag: v0.11.4
- Build limpio.
- Working tree esperado: limpio antes de proximas sesiones.

### KI-06 - Menu del Historial de Cambios sin ambientacion victoriana (RESUELTO en v0.10.0)
- ChangelogScreen ya no usa UI vanilla: panel de pergamino, boton al estilo DiaryButton y cronicas reescritas en tono diegetico.

### KI-07 - Subpantallas de Opciones siguen usando UI vanilla (PARCIAL)
- v0.11.3: Idioma cerrado (DiaryLanguageScreen sobre pergamino, con lista limpia, sin fondo dirt ni barra de seleccion vanilla).
- Siguen vanilla: Controles, Chat, Accesibilidad, Mi aspecto, Musica y sonidos, Telemetria, En linea, Paquetes de recursos, Creditos.
- Estado: funcional (se abren y vuelven sin crash), pero rompe la estetica en las que aun no fueron ambientadas.
- Plan: continuar de a una en v0.11.x. Musica y sonidos como proximo candidato natural.

### KI-05 (RESUELTO en v0.9.2)
- Humo de chimeneas, nubes del skyline y nube frente a la luna se dibujaban como rectangulos por g.fill.
- Solucion aplicada: AtmosphereRenderer.drawSoftBlob con 6 anillos concentricos y alpha cuadratico decreciente.
- Nubes reducidas a 2 blobs con radio capado a 20px para evitar gasto excesivo en radios grandes.

---

## E43 - System.IO.File con ruta relativa

Sintoma: [System.IO.File]::ReadAllText / WriteAllText con ruta relativa fallan si el CWD del proceso .NET no coincide con Set-Location de PowerShell (ocurre al abrir nueva instancia PS que arranca en C:\\Users\\<user>).
Solucion: siempre pasar ruta absoluta con $PWD\\... explicito. Cubierto por R-DOTNET-PATH y R-CD.


### KI-08 (ABIERTO)
- Deuda visual: banderas / emojis por idioma en DiaryLanguageScreen.
- La font vanilla de Minecraft no renderiza regional indicators (secuencias tipo U+1F1EA U+1F1F8 = ES) ni emojis a color.
- Force Unicode Font tampoco resuelve: renderiza como cuadros o glifos genericos.
- Solucion futura: font provider propio del mod (assets/gripeverde/font/*.json) mapeando code points custom a PNGs con banderas dibujadas manualmente en pixel-art victoriano (no fotorealistas).
- Alcance estimado: sub-hito propio, no bloqueante.

### KI-09 (CERRADO en v0.11.8)
- Scroll estilizado en pantallas que heredan de SimpleOptionsSubScreen (principalmente Accesibilidad).
- OptionsList vanilla NO puede recibir tratamiento visual completo:
  - OptionsList.Entry es protected y no se puede calificar desde otro paquete
  - En runtime PROD los campos y metodos tienen nombres SRG (f_XXXXX_, m_XXXXX_) que dificultan reflection
- Impacto: Accesibilidad muestra scroll vanilla gris. Funcional, feo.
- Solucion futura: reimplementar OptionsList como widget propio (DiaryOptionsList) que NO herede de vanilla, componga entries manualmente desde OptionInstance<?>.
- Sub-hito propio cuando se planifique (Candidato M).


### Errores post-v0.11.4

- **E72**: HumanoidArm.getName() no existe en 1.20.1. Correcto: getCaption() via OptionEnum.
- **E73**: DiarySkinCustomizationScreen iteracion 1 con super.init() vanilla mostro CycleButtons feos tapando titulo. Fix: reimplementar desde cero.
- **E74**: PowerShell interpreto lineas de Select-String como cmdlets. No es bug de codigo, es ruido de PS. Solucion: capturar output en variable, inspeccionar con .Contains().
- **E75**: renderDecorations() no tapa scroll vanilla (vanilla lo dibuja despues). Fix: override render() completo.
- **E76**: Thumb 3px sobre barra vanilla de 6px dejo lineas grises visibles. Fix: tapar 6px enteros con pergamino primero.
- **E77**: Reflection getDeclaredField("width") falla en runtime porque Forge sirve SRG (f_93388_), no official. Debug via log lo confirmo.
- **E78**: Subclasear OptionsList con extends fallo por OptionsList.Entry protected. Cast (Entry) desde otro paquete no compila.
- **E79**: Refuerzo R-UTF8-NOBOM. UTF8Encoding(False) siempre.
- **E80**: Copy-Item con $jar null tira excepcion. Fix: if ($jar) { Copy-Item }.

### Reglas nuevas post-v0.11.4

- **R-SRG-RUNTIME**: Reflection contra vanilla debe probar nombres official (dev) y SRG (prod) en cascada + fallback siempre + log de resolucion.
- **R-VANILLA-INNER-PROTECTED**: Subclasear vanilla con inner types protected desde otro paquete es problematico. Alternativas: dibujar encima, reimplementar completo, marcar como deuda.
- **R-DEBUG-LOG-FIRST**: Antes de reflection compleja, hacer pasada de debug con LogUtils para descubrir nombres reales en runtime. Ahorra iteraciones.
- **R-ITER-VISUAL-STRICT**: Refuerzo. Si iteracion 3 tampoco resuelve un bloqueo tecnico, revertir sin excepciones. En esta sesion se violo (5+ iteraciones en Accesibilidad scroll) antes de aceptar reversion.


---

## KI-11 (CERRADO en v0.11.9) - Slider del Cronista no aplica en vivo

**Estado**: activo. Impacto menor.

**Sintoma**: al arrastrar el slider "Musica del Cronista" dentro de DiarySoundOptionsScreen, el volumen no cambia audiblemente durante el drag. El cambio se percibe al soltar el mouse (o al proximo tick de MenuMusic, tipicamente <=50ms despues).

**Comportamiento correcto**: el valor SI se persiste inmediatamente en ClientConfig.MUSIC_VOLUME (el override de onDrag llama applyValue en cada frame de arrastre). El bug es solamente que el audible no se sincroniza con el visual.

**Causa probable**:
- AbstractSliderButton.onDrag() llama applyValue() correctamente.
- applyValue() persiste via MenuMusic.setUserVolume().
- MenuMusic.updateVolumes() lee getUserVolume() y aplica al currentInstance via setDynamicVolume().
- Pero updateVolumes() solo se llama desde MenuMusic.tick(), y aunque la screen tiquea MenuMusic (v0.11.8 fix), SoundManager de MC puede estar cacheando el volumen del SoundInstance hasta el proximo audio buffer swap.

**Plan**: sub-hito K3 en v0.11.x. Investigar si hay que forzar refresh del SoundManager o si MenuMusic necesita un pulso adicional en cada frame (no solo en tick).

**No bloqueante**.

## KI-12 (ABIERTO en v0.11.8)

Fondos dirt vanilla persisten en pantallas de trabajo:
- MouseSettingsScreen (Controles -> Mouse)
- KeyBindsScreen (Controles -> Atajos)
- PackSelectionScreen (Options -> Paquetes de recursos)
- OnlineOptionsScreen (Options -> En linea)

Causa: en 1.20.1, estas pantallas pintan renderDirtBackground
DIRECTAMENTE desde su render() sin pasar por el hook renderBackground.
Un override simple en subclase no funciona (ver E89).

Solucion: mixin @Redirect o @Inject sobre esas pantallas.

Plan: v0.11.8 hito mixin dedicado. Investigar previamente por que
fallo el refmap en el intento de v0.11.8 (E90).

No bloqueante. Las pantallas funcionan, solo lucen vanilla.


---
## v0.11.8 (Multiplayer completo)

### KIs abiertos nuevos
- **KI-13**: Server pinneado editable/borrable sin bloqueo visual explicito.
  ensurePinnedServer() lo restaura en el proximo init, pero seria mas
  claro mostrar ConfirmScreen antes de borrarlo o desactivar el boton.
  Prioridad: baja.
- **KI-14**: Banda sepia bajo el server puede verse muy oscura contra
  faviconones brillantes. Adaptacion dinamica de opacidad seria mejor.
  Prioridad: baja.

### KIs que siguen abiertos
- KI-07 (parcial): faltan MouseSettings, KeyBinds, PackSelection, Online
- KI-08: banderas pixel-art
- KI-10: tooltips morados vanilla
- KI-12: 4 pantallas con dirt bypass (Mouse, KeyBinds, PackSelection, Online)
