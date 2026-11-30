# Fondo visible, no más combinaciones

## Qué cambia al abrir el mod

- La portada usa una calle victoriana de cuarentena ilustrada, con faroles ámbar,
  adoquines húmedos, profundidad y bruma azul verdosa. Es arte generado para esta
  interfaz, no una captura del juego ni una textura de otro mod.
- El fondo conserva su proporción: recorta desde el centro en vez de estirar la
  imagen en 4:3, ventanas verticales o ultrapanorámicas. Las capas existentes de
  niebla, lluvia, aire, relámpagos y viñeta permanecen por encima; la calle
  procedural opaca ya no tapa la ilustración. Los adornos ligados a chimeneas de
  la escena antigua solo se dibujan en el respaldo procedural.
- Dos gradientes suaves dan contraste arriba y abajo sin borrar los faroles.
- Las pantallas de papel fuera del mundo comparten la ilustración oscurecida.
  Dentro de una partida no se dibuja: se mantiene el velo fijo sobre el mundo.
- «Mundos» está arriba a la izquierda. En ventanas estrechas pasa a icono con
  tooltip. Sustituye el antiguo acceso oculto Ctrl+S; la fila derecha y el botón
  de música tienen espacio reservado.

## Qué se quita

La biblioteca ya no captura Ctrl+F, Ctrl+L, Alt+flechas, Espacio, Home/End o
PageUp/PageDown para acciones especiales. Tampoco captura Escape para limpiar
filtros antes de volver: el botón X ya hace esa tarea. Las herramientas retiran
su paginación especial por teclado. Siguen disponibles todos los botones y la
rueda, el foco/activación nativos y la edición normal (incluido copiar/pegar).
Enter en el campo de enlace sigue enviándolo, sin cancelar una descarga por
repetición de tecla. No se agregan combinaciones nuevas.

También se retiran el estado cinematográfico muerto y su pista F10, que no tenía
ninguna tecla asociada. La inspección modal existente no pierde sus guardas.

## Tamaño y respaldo

`quarantine_street.png`: 1024×572, **789.162 bytes** (~771 KiB), RGB. La textura
original se redujo antes de incorporarla; no se incluye vídeo ni una dependencia
nueva. `TitleBackdrop` verifica el recurso contra los paquetes actuales sin
conservar una ausencia en caché después de una recarga. Si no existe o no puede
resolverse, se usa la escena procedural previa.

## Evidencia y límites

- `tools/check-local.sh --require-java`: **235 tests OK, uno omitido** por falta
  de PowerShell local. Gate e instalador estáticos adicionales también pasan.
- `test_title_backdrop.py` ejecuta la clase Java real con un registro de blits:
  **64 combinaciones** de anchura/altura (incluyendo 4:3, vertical y ultrawide),
  recorte dentro de textura, proporción con tolerancia de redondeo, gradientes,
  entrada inválida, recurso ausente, recarga y respaldo ante excepción.
- Comprueba también dimensiones/peso del PNG, guardia de partida activa y
  separación horizontal del botón Mundos respecto a música e iconos derechos
  entre 180 y 1600 px. No es una prueba completa de layout de la portada.
- Biblioteca: **80 geometrías** y seis flujos, **36 aserciones** de experiencia.
  El flujo de teclado verifica que las combinaciones retiradas no sean manejadas
  ni cambien reproducción/página, en vez de exigir que sigan funcionando.
- Java 17/ECJ local, dobles de Minecraft/GUI/audio. Sin captura dentro de Minecraft
  ni prueba visual, escucha o ejecución en el modpack. La compilación Forge real
  y las suites Windows se verifican por separado en CI; no se atribuye aquí el
  resultado de una ejecución anterior a estas fuentes.

No se publica una release ni se cambia el enlace del instalador en esta tanda.
