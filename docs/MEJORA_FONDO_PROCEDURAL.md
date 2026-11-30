# Mejora del fondo procedural existente

## Alcance

Sin ilustraciones, IA, texturas nuevas, atajos ni dependencias de ejecución.
Se conserva la composición actual: ciudad victoriana, cielo, chimeneas, faroles,
lluvia y calle mojada. No se cambian las coordenadas de ventanas interactivas,
chimeneas, gato o puntos de descubrimiento.

## Cambios visibles y de generación

1. **Tejados diferenciados.** Parapetos, mansardas y hastiales escalonados en
   lugar de una sucesión de almenas cada 4/5 píxeles. La elección es determinista
   por fachada; no vuelve a sortearse ni cambia al volver al mismo tamaño.
   Las siluetas se escalan con la fachada y se simplifican en anchos pequeños.
2. **Geometría reutilizada.** `ProceduralRoofline.build` se ejecuta al cambiar
   las dimensiones del layout, no por cuadro. El dibujo recorre arrays planos y
   tiene un límite de cinco rectángulos por fachada, independiente del ancho.
3. **Cielo estable.** Las 60 estrellas usan muestras normalizadas de semilla
   fija. Al redimensionar se escala la misma distribución y se conserva la fase
   de centelleo, en vez de elegir un cielo nuevo para cada ancho/alto.
4. **Calle en perspectiva.** La profundidad de las filas de adoquines sigue una
   progresión cuadrática: filas comprimidas al fondo, piedras mayores cerca.
   Las juntas fuera del borde izquierdo no se envían a dibujar y las filas de
   menos de dos píxeles no generan rectángulos invertidos o sin altura.
5. **Niebla suave.** Cada banco usa dos gradientes, transparente → núcleo →
   transparente. Niebla alta y rasante tienen deriva vertical lenta; el paralaje
   de la capa alta modifica de verdad su posición, en lugar de trasladar una
   banda sólida más ancha que la pantalla sin cambio visible.
6. **Luna y agua coherentes.** La intensidad del reflejo y sus tres destellos
   depende de la fase lunar existente (15% en nueva, 100% en llena).
7. **Planos bien ordenados.** El resplandor industrial y la calima infectada
   se dibujan detrás de los edificios, no encima del primer plano.

## Optimización y límites de la medición

- Los gradientes comunes usan `GuiGraphics.fillGradient`, respetando su buffer
  y estado. Se retira el `begin/end` independiente de Tesselator y el cambio
  manual de blend que antes hacía cada llamada al helper.
- El tick común ignora deltas no finitos/no positivos y limita a 0,1 s los
  saltos grandes, para no avanzar de golpe partículas/eventos al reanudar.
- Se conservan las salidas tempranas con partida activa: el diario dentro de un
  mundo solo aplica su velo fijo; no simula ni pinta la ciudad sobre la partida.
- No se aumentan partículas, edificios o estrellas. La niebla cambia un quad
  plano por dos gradientes: es una mejora de suavidad con ese coste adicional,
  no una supuesta reducción global de draws de niebla. Los quads previos fuera
  del viewport ya eran recortados por la GPU; no se atribuye un ahorro de FPS a
  recortar sus coordenadas.

Conteo ejecutado del **detalle de tejados de fondo y primer plano**, no de toda
la escena, a altura 480 (los cuerpos/cornisas preexistentes no se cuentan):

| Ancho GUI | Antes | Ahora |
| --- | ---: | ---: |
| 180 | 97 | 81 |
| 320 | 164 | 88 |
| 640 | 326 | 88 |
| 854 | 433 | 88 |
| 1920 | 960 | 88 |
| 3440 | 1718 | 88 |

A 854 px son ~80% menos rellenos en esa parte del dibujo. **No es un benchmark
CPU/GPU ni una promesa de 80% más FPS**. El tamaño GUI no equivale necesariamente
a la resolución física del monitor.

## Validación

- `tools/test_procedural_background.py --require-java`: clase real de tejados y
  métodos reales extraídos de los renderizadores, compilados con Java 17/ECJ y
  ejecutados contra un registro de operaciones GUI.
- 24 combinaciones de tamaño para tejados: presupuesto, determinismo al volver
  al tamaño anterior y reutilización de arrays en tamaño constante. También
  tejados mínimos de 1–20 px.
- 48 geometrías de calle: cobertura, continuidad, crecimiento de filas hacia el
  observador y dibujo sin rectángulos invertidos.
- Estrellas: escalado proporcional, fase estable y retorno al tamaño original.
- Niebla: presupuesto, ancho acotado al viewport, deriva/paralaje visibles en
  coordenadas, guardas de tamaño inválido. Reflejo con fase nueva/llena.
- Tick real extraído: entradas inválidas, límite al reanudar, delta normal y
  guardia de mundo activo. Comprobaciones estructurales del orden de capas y
  del uso del gradiente nativo.
- Suite local completa: **235 tests OK, uno omitido** (PowerShell no disponible).
  Las suites adicionales del gate e instalador también pasan. Tras ampliar los
  casos del tick, la suite específica se repitió con éxito.
- Paso añadido al workflow activo y a su plantilla de CI. No se ejecutó una
  compilación Forge nueva ni una prueba visual o medición de FPS en Minecraft
  en esta tanda. Los dobles GUI no sustituyen esas verificaciones.
