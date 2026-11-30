# Continuación: etiquetas y geometría de los tres sliders

## Problemas comprobados en código anterior

- El slider genérico partía la etiqueta para dejar espacio a una aguja vertical.
  En el centro del recorrido podía dividir el texto y, si la segunda mitad no
  cabía, omitirla por completo. El recorte no dependía únicamente del ancho del
  control, sino también de la posición de la aguja.
- Los sliders de música y ambiente dibujaban carriles con límites invertidos en
  tamaños muy pequeños/negativos y accedían directamente a `Minecraft.font`.
- En llamadas directas de render de música/ambiente, un contexto gráfico nulo
  producía NPE. Los tres podían dibujar al estar ocultos si se llamaba directamente
  a `renderWidget` (la ruta vanilla normal sí comprueba visibilidad).

## Cambios

1. `DiarySliderRenderer` centraliza el dibujo del slider genérico, música y
   ambiente. No cambia valores, callbacks ni persistencia.
2. Se reserva una fila de etiqueta y se dibuja el carril/mando debajo, teniendo
   en cuenta `Font.lineHeight`, también cuando no es 9 px.
3. La etiqueta se dibuja una sola vez, sin partirla alrededor de la aguja. El
   recorte por ancho sigue existiendo; no se promete mostrar una frase larga
   completa en un control demasiado estrecho. Narración/mensaje original intactos.
4. Si no caben etiqueta y carril, se reduce/omite el carril antes que solapar la
   letra. En dimensiones mínimas queda una placa acotada, sin marco invertido.
5. Geometría común dentro de los límites, sin la sombra externa del genérico.
   Se conserva el borde procedimental gastado y el color de papel de cada control.
6. El mando usa el mismo intervalo 4..ancho-4 que la entrada vanilla de los
   sliders de ancho normal, en vez del intervalo visual diferente de música y
   ambiente. Los gestos estrechos conservan sus reglas de entrada anteriores.
7. Render nulo, oculto o con dimensiones no positivas no dibuja ni emite hover.
   Cliente/fuente ausentes omiten la etiqueta y permiten dibujar el control.
8. El pintor acota valores no finitos/fuera de rango para el dibujo sin escribir
   nuevas preferencias. Hover y foco siguen compartiendo feedback deduplicado.

## Pruebas ejecutadas

`tools/test_slider_render.py` compila las **tres clases completas**, su padre de
captura real y el pintor nuevo. Usa dobles de GUI/padre vanilla/fuente; el borde
`PaperTexture.drawWornBorder` y su `mix` se extraen del código real y se ejecutan.
No hay capturas de pantalla ni Minecraft nativo.

- **10.584 combinaciones de render**, no 10.584 tests independientes: tres
  sliders × 12 anchos × 14 altos × tres alturas de fuente × siete valores.
- Comprobaciones de rectángulos no invertidos y acotados, texto dentro del
  control y ausencia de intersección entre texto y piezas móviles. Se distingue
  el borde estático del papel de las piezas móviles.
- Siete posiciones de mando por control verifican una etiqueta corta intacta,
  dibujada una sola vez, con el mensaje narrable sin alterar.
- Guardas de visibilidad/contexto/fuente/mensaje nulos y hover sin duplicados.
- Las fuentes anteriores fallan en siete subcasos (los tres de geometría, el de
  etiqueta genérica y los tres de guardas); las nuevas pasan. Las copias de
  contraprueba se compilaron en temporales, sin reemplazar fuentes de trabajo.
- CI configurada para exigir esta suite con `--require-java` en ambos workflows.
- Suite local completa posterior: **226 tests, OK, uno omitido** (fixtures
  PowerShell). También pasan siete tests del gate de release y siete estáticos
  del instalador, los **194 escenarios de entrada**, los 36 de audio UI y la
  decodificación/hash/headroom de los 22 Ogg.
- Espejos/traducciones, lint de 82 fuentes Java y `git diff --check` aprobados.

### Límites

Compilación local con **ECJ 3.32.0 y runtime Java 17**, mediante el mismo adaptador
local documentado en `CONTINUACION_CONTROLES_Y_SCROLL.md`. No OpenJDK javac ni
compilación Forge. Herramientas en `.cache/` ignorado: no se incorporan al mod.

La ampliación se validó después con Forge (registro abajo). Falta verificar
visualmente fuentes reales, escalado y glyphs dentro de Minecraft. No se realizó escucha/OpenAL, prueba de
servidor ni publicación de otro JAR; la CI de la tanda de audio anterior no valida
estos cambios posteriores. Sin cambios a música/importador ni a volúmenes.

## Actualización: validación completa en CI

Las tres continuaciones (gestos/scroll, render de sliders y botones/tipografía)
quedaron compiladas y aprobadas sobre
`6b17a021571dbefd7ebea872758775de88733df3` en
[CI 46343895102](https://github.com/Santi-PdR/GripeVerde/actions/runs/46343895102).

- Java 17/OpenJDK javac y compilación Forge, incluidas las regresiones contra la
  jerarquía real de sliders de Minecraft.
- Suites nuevas de botones/tipografía, render completo de sliders, scroll y
  entrada; decodificación real de los 22 Ogg.
- Fixtures del instalador en PowerShell/Windows y conversión Vorbis offline con
  los ejecutables embebidos reales en Windows.
- JAR `gripeverde-0.401.0.jar`: **157422960 bytes**, SHA-256
  `451941c635615507b545f8ef1a5d6265b35fa99564a6c64576ebca0fee6d15fe`.
  Artifact `GripeVerde-jar`, ID `15342884370` (no se creó otra release).

Esto resuelve la compilación Forge/Windows pendiente de los registros locales
anteriores. **No sustituye la prueba visual/escucha dentro del modpack del usuario**.
No hubo despliegue de servidor ni sobrescritura de la release estable/prerelease.
