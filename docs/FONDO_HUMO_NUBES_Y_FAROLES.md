# Continuación: humo, nubes y faroles procedurales

Sin cambiar el fondo por imágenes, sin IA, sin atajos ni dependencias de ejecución.
Se conservan la composición de la ciudad y los avances anteriores de tejados,
estrellas, adoquines y niebla.

## Correcciones y mejoras

### Humo que sube en lugar de reiniciarse continuamente

El tick anterior restaba `0.3 * deltaTime * 60` a una altura normalizada, con
reciclaje al cruzar `-0.15`. Con el tick habitual de 0,05 s eso restaba 0,9:
los penachos podían reciclarse en cada tick, sin un ascenso legible.

Ahora la velocidad es de 0,022–0,030 alturas de pantalla por segundo, según el
penacho. La vida completa ronda 5–7 segundos. La simulación:

- distribuye los tres penachos por la columna desde el inicio, también cuando
  se abre con movimiento reducido;
- desvanece al salir de la boca y antes de reciclar en la parte superior;
- expande gradualmente el penacho al subir, manteniendo el tono oscuro existente;
- conserva las anclas de chimeneas y su geometría ya cacheada;
- descarta humo completamente fuera de pantalla también por los laterales;
- simula **45 partículas en lugar de 120**: tres por cada una de las quince
  chimeneas. Antes se actualizaban ocho aunque solo se dibujaban tres.

Esto elimina 75 actualizaciones de partículas por tick (62,5% en ese bucle).
No implica esa mejora en FPS: corregir el humo hace que ahora permanezca visible
más tiempo y, por tanto, llegue más a menudo al dibujo.

### Nubes sin saltos al completar el recorrido

El reinicio anterior usaba desplazamientos fijos `400 → -300` píxeles. Dependiendo
del ancho GUI y de la posición de la nube, el salto podía ocurrir a la vista.

Ahora cada nube recorre una ruta normalizada que incluye su ancho completo y un
margen fuera de ambos bordes. El reinicio se produce cuando las dos masas que
forman la nube ya están fuera del viewport. La velocidad sigue siendo lenta y
varía por sesión; se conserva la fase al redimensionar.

`ProceduralClouds` reutiliza seis perfiles elípticos (3–8 bandas): **33 raíces
cuadradas al inicializar**, ninguna raíz ni asignación de arrays en su método de
dibujo. Se omiten masas fuera del viewport y se recortan las bandas antes de
enviarlas a la GUI. Se actualizan cinco desplazamientos en lugar de siete; los
dos adicionales no tenían nube asociada.

El borde plateado ya respeta la iluminación de la fase lunar, como el reflejo
de la calle añadido en la tanda anterior.

### Faroles: luz alrededor de la llama y reflejo sobre el suelo

El halo anterior era un rectángulo plano centrado en el pie del poste. Ahora:

- dos gradientes verticales colocan el halo detrás del cabezal, antes de dibujar
  su estructura y sus vidrios;
- tres bandas de reflejo sobre el suelo se ensanchan hacia el observador y se
  desvanecen, en lugar de una sola losa horizontal;
- se conservan los límites de intensidad, el mínimo de llama encendida y la
  respuesta al cursor existentes;
- no se añaden partículas ni recursos gráficos.

Es una mejora de aspecto con coste explícito: **cinco quads de gradiente por
farol en lugar de dos rellenos planos**. No se presenta como ahorro de draws.
Los gradientes son verticales, no un halo radial nuevo ni un shader.

## Pruebas y límites

`tools/test_background_motion.py --require-java` compila la clase real de perfiles
de nubes y los métodos reales extraídos de humo/nubes/faroles con dobles GUI:

- 600 ticks de humo (30 s), cuatro reciclajes del primer penacho en ese intervalo,
  opacidad de nacimiento/final, presupuesto de 45 partículas, entradas inválidas
  y descarte lateral;
- 800 estados de tamaño/recorrido de nubes: reinicio invisible, rectángulos
  válidos dentro del viewport y presupuesto máximo de 85 rellenos, incluido
  el borde lunar;
- 40 estados de tamaño/tiempo/hover de faroles: halo detrás del cabezal,
  reflejo ensanchado y con transparencia, llama positiva y cinco gradientes;
- comprobaciones estructurales de las salidas tempranas por movimiento reducido;
- control negativo: sustituir únicamente el tick de humo por el anterior hace
  fallar el test con `smoke rises too fast`.

Suite local completa: **237 tests OK, uno omitido** por falta de PowerShell local.
Gate, instalador estático, lint y espejos también pasan. Los pasos de CI se añaden
al workflow activo y a la plantilla, sin retirar los de la tanda anterior.

Java 17/ECJ y dobles de GUI/audio: **no hay compilación Forge nueva, captura de
Minecraft, prueba visual de animación ni benchmark de FPS en esta tanda**. No se
publica una release ni se altera el instalador.
