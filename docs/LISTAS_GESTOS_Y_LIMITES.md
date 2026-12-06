# Listas de mundos y servidores: gestos y límites

## Investigación previa

Se revisaron los límites pintados, las rutas de rueda y la selección directa de
`DiarySelectWorldScreen` y `DiaryMultiplayerScreen`, junto con `SmoothScroll` y
las pruebas existentes de navegación e interacción.

- Mundos dibuja un registro más ancho que la columna nativa. Su rueda delegaba
  fuera del papel y su comprobación incluía los bordes inferior y derecho.
- El arrastre de la aguja podía seguir activo después de usar la rueda.
- Multijugador conserva deliberadamente un papel de ancho completo; estrechar
  la rueda a las filas habría eliminado una zona útil. Faltaban límites de
  pantalla y guardas ante coordenadas o deltas inválidos.
- El scroll suave aceptaba delta cero y podía adjuntar otra lista sin movimiento.

## Cambios

- Rueda de Mundos restringida al registro visible, con bordes semiabiertos y sin
  actuar sobre widgets superpuestos. Mantiene el mapeo a la columna nativa.
- Una rueda válida toma el control del arrastre; una entrada inválida o fuera
  del registro no roba esa captura.
- Arrastre cancelado cuando la lista desaparece, deja de poder desplazarse o
  colapsa su altura. Se rechazan coordenadas y desplazamientos no finitos.
- Click y consulta de fila de Mundos rechazan coordenadas no finitas antes de
  alcanzar acciones nativas. Se conserva la selección sin apertura accidental,
  las filas deshabilitadas y la protección de iconos/doble click.
- Multijugador admite la rueda en todo el ancho visible de su papel, pero no
  fuera de la pantalla ni en el borde inferior. No reintenta por la ruta nativa
  si la ruta suave rechaza el evento con lista presente.
- Fallos de audio de rueda no cancelan una navegación aceptada.
- Delta cero no modifica ni adjunta listas en `SmoothScroll`, ni borra un
  destino animado pendiente.

No hay nuevos atajos, imágenes, reemplazo de fondo ni cambios de confirmaciones.

## Validación y límites

`tools/test_list_interaction.py` ejecuta los métodos Java extraídos con dobles:
9.702 comprobaciones de barrido de rueda, más casos de widgets superpuestos,
audio no disponible, toma de control, clicks inválidos y listas sin scroll.
Mantiene los 1.560 puntos de selección y los 105 casos geométricos de barra.
`tools/test_smooth_scroll.py` añade dos escenarios de delta cero con destino
pendiente y cambio de lista. Las aserciones no se cuentan como mejoras.

Ejecución completa de `tools/check-local.sh --require-java`: **270 tests,
OK (uno omitido)**, más **7 de publicación y 7 del instalador**. Registro local:
`.cache/list-gestures-check.log`. Las pruebas ampliadas ya son obligatorias en
ambas copias del workflow; no se añade una ruta opcional.

Esto no constituye compilación Forge ni prueba en Minecraft. No se ha generado
un JAR nuevo. Quedan pendientes comprobaciones reales con ratón/trackpad,
filtrado asíncrono de mundos, resize, audio y otras modificaciones instaladas.
