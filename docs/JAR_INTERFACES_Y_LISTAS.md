# JAR con las mejoras acumuladas de interfaz

## Preparación y revisión

Se preservaron los cambios acumulados del workspace y se integró el historial
remoto de la misma rama `arena/48be547c-gripeverde`, sin cambiar de rama ni
reemplazar el fondo procedural. El JAR de JourneyMap ya presente en el historial
remoto se conserva; no es una nueva dependencia ni se incluye dentro del mod.

La validación local de espejos pasó 8/8 y el lint de 95 archivos Java no detectó
problemas estructurales. Persiste el aviso previo de reflexión de compatibilidad
con Darkest Hours. El entorno local no dispone de Java/Forge ni permite acceder
a sus repositorios Maven, por lo que la compilación se ejecuta en GitHub Actions.

## Diferencias detectadas por las pruebas reales de Gradle

Las suites con dobles habían pasado, pero dos regresiones que Gradle ejecuta con
las clases reales seguían esperando contratos internos antiguos:

1. `ConfirmationRegression` esperaba bloquear también Cancelar durante el
   tiempo de seguridad. Se actualiza para exigir aceptación bloqueada y salida
   disponible. Se añaden cancelaciones por botón y Enter con foco en No,
   intentando aceptar directamente primero y comprobando callback único.
2. `SliderPointerRegression` buscaba `pressAnimTicks`/`pressTicks` y `sealTicks`,
   reemplazados por `ButtonPressFeedback`. Se comprueba el latch real del nuevo
   temporizador y el frame inactivo sin depender de que transcurran milisegundos.
   Se cubren DiaryButton, GreenFluButton y SlimButton, botones secundarios y
   primarios ocultos/deshabilitados, sin invocar el gestor de sonido del cliente.

No se desactiva ninguna tarea de Gradle ni se debilita la protección de borrado.
Los fallos iniciales no se presentan como builds correctos:
- CI 47576669379: detuvo la entrega en `verifyConfirmationRegression`.
- CI 47577885807: confirmaciones corregidas; detuvo la entrega en
  `verifySliderPointerRegression`.

## Entrega

La ruta de candidata requiere un push explícito marcado `[build candidate jar]`
en esta rama y depende de que pasen el build completo, el instalador Windows y
la prueba Windows de las herramientas extraídas del propio JAR. Se verifican CRC
y SHA-256 antes de entregar el mismo artefacto, sin recompilarlo. La descarga es
un JAR directo en una prerelease independiente `candidate-<SHA de fuente>`; nunca
se sustituye un asset ni se marca como versión estable/latest. El job de build
mantiene permisos de solo lectura. Siete pruebas de compuertas y sintaxis pasan.

## Resultado verificado

CI **47578896725** terminó correctamente: build completo, instalador Windows,
herramientas embebidas Windows y entrega de candidata. Fuente exacta:
`ecd167a3eeb7307933cb2bf7773bbf6b0e488153`.

- [JAR directo](https://github.com/Santi-PdR/GripeVerde/releases/download/candidate-ecd167a3eeb7/gripeverde-0.401.0.jar).
- Prerelease: `candidate-ecd167a3eeb7`, no draft, no stable/latest.
- Asset: `838574369`; tamaño exacto **118.672.880 bytes**.
- SHA-256 del contenido, coincidente entre las notas de CI y el digest de GitHub:
  `a8169b481aaca546b9a4cb12d1fcea22c673724e1634989a784e92aaf811e9df`.
- [CI](https://github.com/Santi-PdR/GripeVerde/actions/runs/47578896725).

Aunque mantiene el nombre/versionado `0.401.0`, **no es el JAR anterior** de
`candidate-cdb2649`: incluye las tandas acumuladas y se distingue por el tag,
el commit fuente y el SHA-256 anteriores. No instalar ambos JAR simultáneamente.
No se descarga ni se añade al Git un duplicado de 118 MB: el asset es el mismo
artefacto que pasó las pruebas de Windows, sin recompilación de entrega.
Esto no sustituye una prueba visual, de audio o de entrada dentro de Minecraft.
