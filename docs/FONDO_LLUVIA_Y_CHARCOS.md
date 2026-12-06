# Continuación del fondo: lluvia e impactos en la calle

Se mejora el fondo procedural existente, sin imágenes, IA, controles nuevos ni
atajos. No se modifica el audio ni se incrementa el número de partículas.

## Cambios visibles

- **Tres planos de lluvia.** Las gotas lejanas son cortas, lentas y tenues; las
  cercanas son más largas, rápidas y luminosas. Se conservan 40 gotas simuladas
  y la segunda pasada visual de tormenta, más tenue que la principal.
- **Estelas conectadas.** Dos rectángulos por gota comparten su columna central
  incluso con viento fuerte. La punta termina en la coordenada de impacto; el
  cabezal queda a barlovento, evitando desplazar el impacto al inclinar la gota.
- **Impactos en el suelo.** Cada gota tiene una línea de encuentro dentro de la
  calle (85–96% de la altura). Deja de atravesar la escena hasta salir por debajo
  de la ventana: al alcanzar esa línea, activa una salpicadura en su posición y
  vuelve arriba. Los impactos de la pasada de tormenta usan su desplazamiento.
- **Salpicaduras coherentes.** Se retira su regeneración aleatoria independiente
  de las gotas. Ahora tienen dos pequeños brazos elevados y una huella que se
  expande, con intensidad que aumenta y desaparece suavemente. Las gotas aún
  no han impactado al arrancar: la reserva comienza inactiva.
- **Ondas de charcos.** Cuatro segmentos forman una elipse aplanada en lugar de
  dos rayas paralelas. Se expanden y desvanecen, y son mayores cerca del observador.
  Estas siete ondas ambientales siguen teniendo su ciclo propio; no se presentan
  como una simulación física completa de todas las gotas.

## Coste y optimización

- Se mantienen 40 estados de lluvia, 14 de salpicadura y 7 de onda. Los impactos
  reutilizan una reserva circular de 14 posiciones, también en tormenta. Si se
  llena, se reutiliza el impacto más antiguo; no se crean objetos ni se amplía.
- Las gotas fuera del cielo visible o debajo de su línea de suelo no emiten
  rectángulos. Los segmentos parcialmente visibles se recortan antes de dibujar.
- La geometría compartida en `ProceduralRain` usa solo operaciones escalares,
  sin objetos ni arrays por gota/cuadro. Mantiene un máximo de dos rellenos por
  estela: **80 en calma, 160 en tormenta**, antes de los efectos de superficie.
- El cálculo de posición envolvente se comparte con la interacción ya existente.
  La pasada secundaria ya no queda a apenas 1,1% del ancho de su duplicado:
  usa 37%, envuelto dentro de la pantalla, y también puede seleccionarse donde
  se dibuja. Las gotas invisibles no capturan la entrada.
- Límites explícitos de superficie: hasta 42 rellenos de salpicadura (antes 28)
  y 28 de onda (antes 14). Es una mejora de forma a ese coste adicional; no se
  presenta como una reducción global de draws ni como una mejora de FPS medida.
- Movimiento reducido conserva la salida temprana antes de avanzar lluvia,
  salpicaduras y ondas. Se mantienen las restricciones previas de interacción
  de la portada y no se añade ninguna combinación de teclas.

## Pruebas

`tools/test_background_rain.py --require-java` compila la clase real de geometría
y los métodos reales extraídos del renderizador contra un registro de operaciones
GUI, sin ejecutar Minecraft ni la GPU:

- impactos primarios/secundarios en sus coordenadas, caducidad sin regeneración
  aleatoria y 1.200 ticks con reserva circular de tamaño fijo;
- 120 combinaciones de tamaño, viento y tormenta, rectángulos válidos dentro del
  viewport y presupuestos de 80/160 rellenos de estela;
- conexión entre ambas mitades de cada estela y alineación de su punta con el
  punto de impacto;
- selección de la pasada principal/secundaria envuelta, descarte de gotas bajo
  el suelo, captura y entradas no finitas/fuera de pantalla;
- 54 combinaciones de tamaño/edad de superficie: límites, transparencia al
  principio/final y perspectiva de las elipses;
- guardas de delta inválido y reanudación; comprobaciones estructurales del
  cableado y la salida temprana por movimiento reducido.

Suite local completa: **239 tests OK, uno omitido** por ausencia de PowerShell.
Gate, instalador estático, lint y espejos también pasan. Tras el ajuste final de
la ancla de la estela se repitió la suite específica con éxito. Paso incorporado
al workflow activo y a su plantilla.

Java 17/ECJ con dobles GUI/audio. **Compilación Forge nueva, aspecto real de la
animación y FPS dentro de Minecraft pendientes.** No se publica una release ni
se cambia el instalador en esta tanda.
