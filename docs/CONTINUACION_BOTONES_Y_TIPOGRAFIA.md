# Continuación: botones compactos y texto ajustado

## Correcciones funcionales

- **Ajuste de texto acotado:** `DiaryTypography.drawFitted` y `drawFittedLeft`
  podían exceder `maxWidth` al alcanzar su escala mínima. Ahora recortan el texto
  antes de escalar si ni a ese mínimo cabe. Se mantienen el anclaje y la política
  existente de cortar por palabras sin añadir puntos suspensivos.
- **Guardas compartidas:** fuente/contexto/texto ausentes o ancho no positivo no
  dibujan. Escalas mínimas no finitas o fuera de rango se normalizan.
- **Transformaciones restauradas:** `popPose` se ejecuta en `finally`, incluso si
  falla la traslación, el escalado o el dibujo. El error sigue propagándose: no se
  oculta, pero no deja una transformación contaminando el resto de la interfaz.
- **SlimButton diminuto:** adornos e iconos solo se dibujan cuando caben sus
  dimensiones reales; no se fabrican rectángulos invertidos ni un ancho de texto
  mínimo de 8 px cuando no existe ese espacio.
- **Guardas de botones:** render nulo, oculto o de dimensiones no positivas se
  omite antes del feedback. Fuente/cliente ausentes ya no provocan NPE.
- **Foco acotado:** los marcos de teclado se pintan dentro del botón para no
  invadir controles contiguos. Siguen siendo estáticos y visibles sin ratón.
- **Estados inactivos:** SlimButton atenúa también sus iconos/texto; ambos botones
  eliminan el sello pendiente al desactivarse. GreenFluButton elimina además el
  desplazamiento de pulsación pendiente.
- **Tarjetas GreenFlu compactas:** si no caben la columna de icono y dos filas,
  se usa una placa sencilla con título y, solo cuando cabe, subtítulo. No se
  dibujan el icono/adornos grandes sobre un botón estrecho.
- **Filas por altura real:** la tarjeta grande calcula la separación de título y
  subtítulo con `lineHeight`; la línea decorativa inferior se separa de ambos.
- **Etiquetas nulas:** constructores normalizan título/etiqueta/subtítulo a
  componentes vacíos para dibujo y narración seguros.

Sin cambios a callbacks, acciones, importador, volúmenes ni recursos de audio.
No añade dependencias al JAR. La contracción/reducción de texto es deliberada:
una frase demasiado larga no puede mantenerse completa en un control diminuto.

## Pruebas y evidencia

`tools/test_compact_buttons.py` compila las clases completas de ambos botones,
`DiaryTypography` y `EasedValue`; ejecuta los métodos reales del borde gastado y
de recorte por palabras. Minecraft/GUI/fuente y pose son dobles instrumentados.

- **6.552 combinaciones** de geometría/estado: cuatro variantes Slim y dos iconos
  GreenFlu, 13 anchos, 14 altos, tres alturas de fuente y activo/inactivo.
  Comprueba rectángulos, límites, texto proyectado tras escalar, separación de
  título/subtítulo y restauración de pose. La sombra exterior de la tarjeta
  grande conserva su margen decorativo de hasta 3 px; el contenido no lo usa.
- **112 combinaciones de ajuste** de ancho, escala mínima y anclaje, incluyendo
  NaN/infinito y escala fuera de rango. No se sustituyó drawFitted por un stub.
- Inyección de fallos de traslación, escalado y dibujo en ambos métodos, con
  comprobación del estado de pose tras propagar el error.
- Guardas, hover deduplicado, foco sin ratón, componentes nulos y cancelación de
  sellos al desactivar. El sello visual se simula, no es una prueba de su raster.
- Los seis grupos ejecutables fallan con las tres fuentes anteriores y pasan
  con las corregidas. Las fuentes de trabajo nunca se reemplazaron durante la
  contraprueba: se compilaron copias temporales.
- Suite local completa: **233 tests, OK, uno omitido** (fixtures PowerShell).
  Siete tests adicionales del gate de publicación y siete estáticos del
  instalador aprobados. Se conserva la decodificación de los 22 Ogg y los
  escenarios de entrada/render de sliders de las tandas anteriores.
- Suite obligatoria añadida en los dos workflows con `--require-java`.

## Herramientas y límites

Local: Java 17 (`jdk4py 17.0.9.2`) + Eclipse ECJ 3.32.0 con adaptador `javac`
local para objetivo 17, no OpenJDK javac. Herramientas en `.cache/` ignorado, nunca
incluidas en el mod. El recorte se prueba con una fuente de métricas simuladas:
**no es una prueba visual de fuentes reales, escalado de GUI ni Minecraft**.

La compilación Forge/Windows se completó después del resultado local, como se
registra abajo. Escucha/OpenAL y servidor no ejecutados. Sin nueva release.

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
