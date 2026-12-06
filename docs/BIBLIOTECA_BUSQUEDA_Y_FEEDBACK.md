# Biblioteca: búsqueda inmediata, paginación y mensajes completos

## Investigación antes de modificar

Se revisó `DiaryMusicLibraryScreen`: `init`, `refreshView`, `changePage`, rueda,
actualización de controles, señales de resultado y render del estado. Se usó la
suite que compila la clase completa con dobles GUI/biblioteca, no solo métodos
extraídos.

Hallazgos:
- `tick` aplicaba la búsqueda, pero una navegación entre la escritura y ese tick
  calculaba la nueva página sobre la colección anterior. El rebuild ya leía la
  consulta nueva, por lo que podía mostrar directamente una página posterior.
  El anclaje de resize también podía conservar una fila de la búsqueda anterior.
- Las herramientas ya sonaban al cambiar de página; la biblioteca no.
- La X de filtros permanecía activa sin búsqueda ni favoritos que limpiar.
- Una excepción del audio de resultado salía de `tick` antes de actualizar
  búsqueda, cambios de biblioteca y controles.
- Los mensajes largos se recortaban en la única línea de estado sin forma de
  leer el texto completo allí.

## Comportamiento nuevo

- Una consulta pendiente se aplica a la primera página antes de usar una orden
  de paginación. La rueda tiene la misma protección. Un resize con consulta
  pendiente tampoco conserva el ancla de la colección anterior.
- Se preservan la consulta, su foco/cursor y el borrador/selección del enlace.
- Una vuelta de página efectiva reproduce la señal existente de pestaña, sin
  sonidos al alcanzar un límite, pedir la página actual o sincronizar búsqueda.
  El fallo de ese sonido no revierte la navegación.
- La X solo está activa con texto o filtro de favoritos. Puede limpiar la vista
  durante una descarga sin cancelarla ni cambiar los archivos.
- Las señales de éxito/error quedan aisladas de la lógica de tick. El estado se
  registra antes del intento de sonido, por lo que un fallo no se reintenta en
  cada tick ni al redimensionar.
- El estado completo aparece como tooltip si no cabe y se pasa el ratón sobre
  su franja. El umbral reserva el ancho del icono de éxito/error; el tooltip se
  dibuja al final para que la barra de progreso no lo tape. Un estado que cabe
  no crea un tooltip innecesario.
- La rueda rechaza coordenadas/deltas no finitos y delta cero antes del despacho.

No se cambia la importación directa ni se eliminan confirmaciones de borrado.
No se añaden atajos, assets, lecturas automáticas del portapapeles o fondos.

## Pruebas

`tools/test_music_library_screen.py` conserva las pruebas anteriores y añade
cinco escenarios con **2.425 aserciones** en conjunto:
- búsqueda pendiente: 321; incluye paginación, rueda y resize en 20 tamaños;
- sonido de página/límites y audio fallido: 8;
- estado de limpiar filtros, incluidos favoritos y descarga: 13;
- aislamiento de señales de resultado, sin repeticiones: 12;
- tooltip: 2.071; español/inglés, 15 tamaños, severidades, bordes semiabiertos,
  umbrales de ancho y conexión con render.

Suite completa con Java exigido y decodificación Ogg disponible:
**271 tests OK (uno omitido)**, más **7 de publicación y 7 de instalador**.
Registro local: `.cache/music-library-final-check.log`. Después se amplió el
barrido de consulta pendiente para incluir explícitamente la rueda y se volvió
a ejecutar toda la suite de biblioteca: 3 tests OK, incluidos los 35 escenarios
de experiencia y los 80 layouts existentes. Registro:
`.cache/music-focused-final.log`.

Las pruebas ampliadas ya se ejecutan obligatoriamente en ambos workflows.
Son dobles de Minecraft: no equivalen a una comprobación visual, de narración,
ratón o audio en juego. No se recompiló Forge ni se produjo otro JAR en esta
tanda. La candidata `candidate-ecd167a3eeb7` entregada antes no incluye estos
cambios nuevos.
