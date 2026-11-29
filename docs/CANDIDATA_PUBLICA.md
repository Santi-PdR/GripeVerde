# Candidata pública: revisión previa a distribuir

Fecha: 2026-11-13. Objetivo soportado: **Minecraft 1.20.1, Forge 47.x**.
GripeVerde es de cliente: se distribuye a los jugadores; no hace falta instalarlo
en el servidor. La versión interna sigue siendo 0.401.0; a petición del usuario
se publicó la prerelease candidate-87f1d97 sin sustituir la release estable.
Identificar esta candidata por commit, ejecución CI y SHA-256 del JAR,
no solo por su nombre.

**[Descarga directa del JAR, sin ZIP](https://github.com/Santi-PdR/GripeVerde/releases/download/candidate-87f1d97/gripeverde-0.401.0.jar)**.
Asset 810128038, 157429092 bytes; SHA-256
`822d700e500184e51c3a9304b67a35b681ace706885c5a2771e5f8c997092672`.
Entrega 46317917401 / job 141519049946 aprobada: reutiliza el artefacto ya
validado en CI 46315703190, sin recompilar. Release estable v0.401.0 intacta.

## Estado actual: reloj de partida retirado

Retirados dibujo, registro, configuración y controles de reloj/esquina. No es
solo un interruptor apagado: ya no existe ese HUD. Los coleccionables del reloj
de la portada son independientes y se conservan. Avisos/mapa siguen disponibles
con registro independiente; avisos sin reservar espacio al reloj eliminado.

La casa incorpora diez mejoras (lista completa al inicio de CHANGELOG): hoja
compacta, tres volúmenes también en ventanas bajas, Portada propia, etiquetas
Sin destellos/Menos movimiento, restauración solo de audio sin tocar preferencias
sensibles ni canciones, tooltips completos, ayuda por foco con prioridad del
puntero, persistencia de previews en transiciones y porcentajes no finitos seguros.

CI 46315703190 aprobó Forge/Java, 66 tamaños de la hoja, reset/persistencia,
ausencia del reloj, registros de capas aislados, instalador PowerShell y
runtime Windows incluido. Sigue pendiente la revisión visual/escucha con el
modpack; esta candidata es una prerelease de prueba y no se ha desplegado en un
servidor dedicado. El shell pegado anteriormente fija otra build: para probar
esta hay que usar el helper actualizado de este checkout o su ZIP verificado.

## Navegación y edición incluidas

La ficha de despachos conserva ranura/foco/cursor/selección al redimensionar,
permite llegar a los botones con Tab y deja de cambiar páginas con la rueda
fuera de sus filas. Asignar una tecla no escribe su carácter en el mensaje;
editar/desasignar/reconstruir cancela capturas pendientes. Enter numérico
soportado. Geometría comprobada en 60 combinaciones de ventana/puente opcional.

La búsqueda rápida de idiomas usa reloj monotónico, estado acotado, Backspace
que actualiza la selección y descarta consultas expiradas. Ignora filas sin
idioma y no confunde el primer clic con un doble clic a origen negativo.
Son regresiones con dobles de entrada/GUI, no una sesión nativa de Minecraft.

## Auditoría transversal incluida

Además de conservar las mejoras musicales y la recuperación no destructiva,
esta build corrige los controles compartidos y sus textos/narración, geometría
mínima de barras y marcadores, temporizadores monotónicos de avisos y
limpieza de presentación al desconectar. Valida ganancias/pitch de sonidos UI
sin consumir cooldowns en silencio, y contiene fallos de envío de despachos.

CI ejecutó regresiones de las clases reales con dobles: 28 tamaños de toggle,
245 combinaciones de barra, cambios de idioma y estado externo,
expiración de avisos, desconexión sin perder descubrimientos, silencio/volumen
inválido y límites UTF-16. No son capturas GPU ni pruebas de red/servidor real.

## Candidata actual: motor musical incluido y botón opcional

La build **87f1d97** incluye dentro del JAR el motor musical para **Windows
10/11 x64** (yt-dlp, FFmpeg/ffprobe y Deno). El jugador no instala herramientas
aparte. Sustituye la implementación anterior `bc00339`, que sí las exigía.

Darkest Hours es opcional: en Sonidos se recoloca su botón original **Volumenes
Eternal**, sin duplicar callback/dibujo, sin fijar versión y sin dependencia en
Gradle ni mods.toml. Sin el mod no aparece botón ni hueco extra. Darkest Hours
no se incrusta: el runtime musical y la compatibilidad son cosas independientes.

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
[Instalación verificada en test-1](INSTALAR_CANDIDATA.md): descarga automática o
ZIP manual sin `gh`; el helper fija esta ejecución y este SHA-256.

Esta candidata añade la cancelación temprana sin preparar el motor, el cierre
seguro durante su preparación y procesos con directorio temporal propio, sin
comprobaciones implícitas de actualización de Deno. El instalador conserva
backups no versionados y no confunde el JAR recién instalado con uno anterior
cuando la carpeta usa un alias Windows 8.3. Los 28 escenarios PowerShell
(14 por host, 5.1 y 7) verifican los archivos, no solo el código de salida.

Incluye también navegación de biblioteca con rueda/Page Up/Page Down/Home/End,
80 tamaños de pantalla en regresión y botones de página desactivados en extremos.
El transporte acumula clics rápidos, conserva la selección pendiente al parar,
permite reintentar tras fallar todas las pistas y no interrumpe audio por clics
obsoletos durante un guardado. Se comprueba la prioridad de los avisos de error
sin tapar errores de almacenamiento ni mantener avisos de reproducción antiguos.

Las pruebas de proveedores, escucha, interacción y render Minecraft con el
modpack siguen pendientes, igual que revisar avisos/fuentes antes de publicar.
Las suites nuevas cubren 35 layouts del puente opcional y extracción offline,
además de las regresiones de la biblioteca y las anteriores del mod.
Guías: [Música local](MUSICA_LOCAL.md), [compatibilidad](COMPAT_MUSICA.md) y
[terceros/procedencia](THIRD_PARTY_MUSIC.md). Spotify no se convierte en una
fuente de audio descargable por incluir estas herramientas.

## Fallos corregidos en esta revisión

- **Recuperación no destructiva:** ya no se eliminan audios sin registrar al
  cargar, ni siquiera con índice perdido/vacío/dañado. Más permite recuperar
  candidatos UUID/Ogg sin enlaces, sin red, hasta 40, conservando metadatos
  actuales y modo. Backups exactos previos del índice en previous/damaged;
  fallo al archivar impide el reemplazo. Nuevos avisos y rechazo consistente
  de salidas importadas vacías/truncadas. Probados daño/pérdida, límite,
  idempotencia, copia bloqueada/excesiva y acción GUI en los 80 tamaños.
- **Herramientas reactivas:** Más refresca estado/etiquetas sin reconstruir botones,
  revalida al pulsar y añade rueda, teclado y tooltips completos. Editor con
  cursor conservado, Guardar vacío desactivado y envío único. Borrado obsoleto no
  corta audio; localizar comprueba existencia. Cola inmutable cacheada y maestro
  no finito tratado como silencio. Regresiones de estas rutas en los 80 tamaños,
  incluido cambio de estado entre tick y clic y actualización sin duplicados.
- **Tanda 20 + 20:** [lista numerada y evidencia](TANDA_20_20.md). Búsqueda, orden,
  favoritos, títulos editables, aleatorio/repetición, navegación, reloj y origen,
  estadísticas, exportación de títulos y diagnósticos seguros. Nuevas guardas de
  archivos/enlaces, manifiestos, DLLs no verificadas, interrupción, ganancias y
  animaciones. Hoja Más paginada y editor probados también en los 80 tamaños.
- **Recuperación musical:** fallos del decoder retiran incluso canales todavía
  activos; quitar una pista también cierra su canal con volumen a cero. Un modo
  inválido recurre a enabled sin descartar canciones ni reescribir el índice al
  cargar. Los Ogg sin registrar ahora se conservan para recuperación. Mantener
  Enter sobre el enlace no cancela la importación: Cancelar es acción explícita.
  Regresiones de recuperación y teclado incluidas en esta CI aprobada.
- **Progreso musical y modos:** porcentaje real de descarga, fases separadas de
  preparación/conversión/guardado y barra sin superponer controles. Selector
  persistente Mod / Local / Mezcla, con migración de índices anteriores. Cola
  mixta de originales/locales sin reproducirlas a la vez. Mod conserva su motor
  original; Local vacío queda en silencio y Mezcla vacía usa la banda original.
  Probados los dos propietarios reales juntos, persistencia, valores/fragmentos
  de progreso y barra/modos en los 80 tamaños de biblioteca.
- **Captura de fuentes/confirmación:** texto de diálogos sin la sombra vanilla
  que provocaba apariencia de negrita duplicada; descripciones de packs también
  sin sombra ni estilos heredados. Regiones separadas para título/registro,
  párrafo, nota inferior y botones; texto largo accesible con rueda/teclas y
  recorte propio. 100 combinaciones geométricas de diálogo en regresión.
  **Añadir/Enter importa directamente**, sin confirmación adicional; borrar sí
  mantiene su confirmación. Ver [detalle y límites](FUENTES_Y_DIALOGOS.md).
- **Créditos:** cuerpo con recorte propio, rueda, Page Up/Page Down, Home/End e
  indicador de desplazamiento. Cabecera y botones no se desplazan. El último
  renglón sigue accesible en ventanas bajas; el scroll se limita tras resize.
  Botonera ajustada al ancho y textos limitados al margen del papel.
- **La casa:** cabecera compacta y tamaño real de hitboxes según espacio,
  reservando primero esquina/pie. No superpone toggles de 22px al bajar el paso
  a 18px; oculta solo la franja auxiliar cuando no cabe. Textos al ancho y
  separación del registro/folio. Conserva callbacks de audio y configuración.
- **Lista de mods:** eliminada la barrera de 160 entradas. Se siguen vistiendo
  filas al bajar en modpacks grandes. El recorte no invade la descripción ni
  el pie; si no puede adquirirse no se repinta sin él. `flush` y liberación
  anidada en `finally`, incluso si falla papel/texto. Se descartan referencias
  al buscador antiguo al reconstruir la pantalla.
- **Reloj:** respeta F1, ajusta el texto al ancho real de la tira (también con
  GUI estrecha), invalida inmediatamente su caché al cambiar de mundo y usa
  identidad débil, no hashCode. Horas válidas incluso con tiempo negativo.
- **Aviso de ficha nueva:** respeta F1 sin consumir la cola pendiente; reserva
  espacio por encima del reloj cuando el minimapa lo mueve abajo a la derecha.
  Si no hay reloj en esa esquina, conserva su posición normal.
- **Contador del gabinete:** cuenta una apertura por instancia de pantalla,
  no cada `init` al redimensionar, cambiar escala o volver de una subpantalla.
  El premio de las 25 aperturas no se obtiene redimensionando.
- **Parte de defunción:** conserva la causa ya capturada al reconstruir la
  misma pantalla; una muerte distinta no hereda la causa anterior. Referencia
  débil para no retener la pantalla/el mundo.
- **Compatibilidad declarada:** deja de anunciar soporte para versiones de
  Minecraft posteriores a 1.20.1 o Forge de otra rama sin compilar contra ellas.
- **Instalador de artefactos:** valida identidad/versión del JAR, copia a un
  temporal en el mismo volumen y verifica SHA-256 antes de reemplazar. Solo
  borra otras versiones de GripeVerde después de verificar el destino. Limpia
  el temporal en `finally`; no conserva el aviso obsoleto de versión 0.173.0.

Se mantienen los arreglos anteriores de Mundos, Multijugador, packs, formularios,
pausa, controles, idioma y audio, con sus suites de regresión.

## Segunda ronda: navegación, defunción y controles compartidos

- Diario y Versiones regresan a su padre, no saltan al título del juego. Guardan
  scroll separado; redimensionar no vuelve a la última apertura ni repite el
  salto/efectos de primera lectura. La lupa del ratón conserva y restaura el
  punto de lectura igual que el atajo de teclado.
- La barra del diario comparte geometría de dibujo/entrada; agarrar el tirador
  no lo centra ni salta, solo el botón primario controla el gesto, y salir o
  reconstruir la pantalla limpia la captura. Aritmética long evita overflow.
- Índice modal: fuera se cierra consumiendo el clic; rueda/teclado no mueven el
  diario ni editan una búsqueda tapada. El espacio sobre la primera fila no
  selecciona un día por truncamiento de coordenadas negativas.
- El pie reserva espacio para Versiones/Índice cuando van apilados; en estrecho
  se omite el folio decorativo antes que solaparlo con la lupa. La consulta
  recordada vive en el propio campo, no encima de su contador. Títulos al ancho,
  caché sensible a fuente, cuerpo con flush/finally, recursos con try-with-resources.
  La lectura se confirma solo al terminar: un fallo a mitad de archivo no mezcla
  fragmentos del idioma fallido con el fallback. Versiones/Índice siguen
  accesibles en 240px de ancho mediante la fila apilada.
  El aviso «fin» solo se pinta si hay aire, no encima del último renglón.
- El parte de defunción solo modifica la clase vanilla exacta. Con ventana
  pequeña o botones que no dejan sitio, conserva/restaura los textos nativos.
  La causa se identifica por el campo final de DeathScreen 1.20.1, sin adivinar
  por longitud ni por los prefijos ingleses/españoles del puntaje. No borra
  componentes pertenecientes a subclases de otros mods.
- Los botones compartidos solo sustituyen al original si entran en las listas
  de render, input y narración. Si falla una, se revierte el alta. Se sincronizan
  estado y texto antes de dibujar y se transfiere el foco del original oculto.
  El mapa global usa claves y valores débiles: el callback nativo no retiene
  indirectamente la pantalla abandonada. Ocultar campos no oculta las acciones.
- Ctrl+0 de depuración permanece desactivado por defecto. Aunque se habilite,
  no se sondea en chat/menús, sin foco o con overlay, ni dispara la desconexión
  por una combinación mantenida al regresar: hay que soltar y volver a pulsar.

## Evidencia automatizada

- `tools/test_public_candidate.py`: clases completas de Créditos/La casa/Reloj, métodos
  reales de filas de mods y contador. 36 tamaños de créditos y 66 de La casa, teclado/scroll/resize,
  entradas posteriores a 160, fallos de papel/flush/scissor, F1, cambios rápidos
  entre mundos con igual hash y separación de reloj/aviso.
- `tools/test_death_resize.py`: clase completa, 42 tamaños, 10 reconstrucciones
  por caso compatible, puntaje localizado largo, retorno a vanilla al encoger,
  subclase ajena, botonera sin sitio y causa vacía.
- `tools/test_chronicle_safety.py`: métodos reales con 84 geometrías de
  diario/versiones y 120 de scroll/grab/drag; resize, padre, posiciones por modo,
  búsqueda, índice modal, cambio de fuente y lectura de recursos truncada con
  cierre/fallback sin datos parciales. Guardas estructurales del recorte;
  no ejecuta el render completo del diario.
- `tools/test_paper_buttons.py`: clase completa, fallo en las listas de input,
  narración/render y lista ausente; rollback, foco, etiquetas/estado dinámicos,
  acción nativa una vez, botón especializado intacto y propiedad débil.
- `tools/test_debug_shortcut.py`: decisión real del tick con 7 estados bloqueados
  y retorno con teclas mantenidas; arranque, flancos y fase START.
- `tools/test_discoveries.py`: guardas F1/cola y uso de la posición reservada.
- `tools/test_artifact_installer.py`: guardas estáticas del orden de copia,
  hash, reemplazo y retirada. No ejecuta PowerShell/Windows.
- CI exige ejecutar las suites Java, además del build Forge y regresiones de
  persistencia/JSON existentes. Los dobles no sustituyen el cliente nativo.

Validación local actual: **153 tests, 33 omitidos por falta de JDK**; mirrors
8/8, lint 73 archivos, release gate 7 e instalador de release 7. La ejecución
Java y compilación Forge real final de `bb344ae` fueron aprobadas por
[CI 46178980558](https://github.com/Santi-PdR/GripeVerde/actions/runs/46178980558).
Artefacto **GripeVerde-jar**, ID **15277130199**, ZIP **10716925 bytes**.
La ampliación de La casa detectó primero un doble de slider con firma errónea,
corregido antes de esta CI aprobada. Persisten avisos de APIs deprecadas/Gradle
ya existentes, no fallos de compilación. La descarga dentro de este entorno
redirige a un host de artefactos bloqueado (EOF): no se obtuvo SHA-256 del JAR
ni se ofrece un hash inventado. Descarga por Actions/`gh run download` desde el
equipo del usuario; verificar identidad/copia con `tools/install-artifact.ps1`.
La release v0.401.0 continúa intacta (asset 778229607).

La primera implementación de esta segunda ronda (`1313669`) aprobó
[CI 46201353526](https://github.com/Santi-PdR/GripeVerde/actions/runs/46201353526).
Controles/atajo (`3a913e0`) aprobados por
[CI 46201961771](https://github.com/Santi-PdR/GripeVerde/actions/runs/46201961771).
El seguimiento final de recursos/controles estrechos **b5d5546** aprobó
[CI 46202266245](https://github.com/Santi-PdR/GripeVerde/actions/runs/46202266245),
incluidas las suites Java, regresiones anteriores y compilación Forge.

**Candidata actual:** `GripeVerde-jar`, artefacto **15286581389**, ZIP
**10719103 bytes**. Los artefactos anteriores no incluyen toda esta ronda.

```powershell
gh run download 46202266245 --repo Santi-PdR/GripeVerde --name GripeVerde-jar --dir .\candidata
```

No se obtuvo el JAR en este entorno por la redirección bloqueada del host de
artefactos; no se inventa SHA-256. El instalador calcula/compara origen,
temporal y destino, además de verificar nombre, mods.toml y manifiesto.
Release v0.401.0 reconsultada intacta: asset 778229607, SHA-256
`dd37d443b7307c1b3d0d09fc5befdaee6d1dd887bfca002d6e7bc3670ef0ee88`
correspondiente a **la release anterior**, no a esta candidata.

## Prueba manual obligatoria antes de distribuir

No se puede certificar el resultado visual, audio real o conexión al servidor
sin ejecutar Minecraft. Pendiente en `test-1` con el **modpack real**:

- [ ] Arranque limpio: comprobar `latest.log` sin errores nuevos de GripeVerde.
- [ ] Entrar al servidor, desconectar, reconectar y cambiar de dimensión.
- [ ] Pantalla completa y ventana: 854×480, 1280×720, 1920×1080, escalas GUI
      usadas por los jugadores; Créditos: rueda, Page Up/Down, Home/End y Tab.
- [ ] Mundos/servidores: hover sin selección accidental, filas parciales,
      favicons completos, servidor cerrado, scrollbar con arrastre fuera.
- [ ] Lista de mods: buscar, borrar búsqueda, seleccionar/configurar, recorrer
      más de 160 entradas si el pack las tiene; descripción y botones visibles.
- [ ] Packs: activar/quitar, arrastrar scrollbar, aceptar, recargar recursos.
- [ ] F1/F3: ni reloj ni ficha sobre la interfaz oculta. Con minimapa y aviso
      simultáneos, reloj y ficha separados. Comprobar otras capas del modpack.
- [ ] Diario/Versiones: volver al padre, resize conservando posición, barra sin
      saltos, lupa ratón/teclado, índice sin clics ni scroll detrás.
- [ ] Botón nativo con etiqueta cambiante y foco inicial: texto actualizado,
      Tab/Enter/Espacio sobre el sustituto, sin acciones duplicadas.
- [ ] Muerte/reaparición: causa correcta antes y después de redimensionar;
      botones habilitados en su momento; salir/confirmar conserva lógica nativa.
- [ ] Audio: música/ambiente paran al entrar al mundo, volúmenes y silencio
      funcionan, cambios de pantalla no duplican sonidos.
- [ ] CEDA: con/sin CopyL según el pack; no enviar mientras se escribe ni
      recuperar el foco con una tecla mantenida. Comprobar comandos y mensajes.
- [ ] Cerrar/reabrir juego: opciones, mensajes, descubrimientos y memoria se
      conservan. Repetir tras recarga de idioma/recursos.
- [ ] Instalar con Minecraft cerrado en Windows: SHA de origen/destino igual,
      un único `gripeverde-*.jar`, sin tocar los demás mods.

**Estado:** candidata para prueba; no equivale a «todo el mod libre de errores».
No publicar automáticamente ni sustituir la release vigente hasta completar
esta lista y dar la autorización de publicación.
