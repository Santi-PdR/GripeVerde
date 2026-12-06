# Reducción de tamaño sin quitar el motor musical

## Qué cambia

El peso principal del JAR son las distribuciones nativas de FFmpeg y Deno, no la
interfaz ni las cuatro canciones. Esta tanda mantiene el importador completo y
sin herramientas externas para el jugador.

- Se conserva el lock de versiones y hashes upstream, sin cambiar EXE ni DLL.
- Los ZIP de distribución se reempaquetan como ZIP sin compresión interna y un
  contenedor sólido XZ con filtro x86 + LZMA2 (preset 6). Comprimir los ZIP ya
  comprimidos apenas ayuda; comprimir juntos sus contenidos sí permite eliminar
  más redundancia. No es recompresión de audio ni modificación de ejecutables.
- Se conserva **cada entrada y sus bytes**, incluidos documentos y avisos upstream;
  no se eliminan licencias ni se representa el contenedor nuevo como el ZIP
  upstream byte-idéntico. El original sigue siendo el insumo verificado del build.
- El JAR incluye un decodificador Java pequeño (141.440 bytes), con código fuente
  y SHA upstream fijados, hash del binario revisado y licencia 0BSD conservada.
  Se carga de forma aislada y temporal para no chocar con versiones de otros mods.
- La extracción ocurre en el worker de importación, nunca en render/tick. No hay
  descargas de código nuevo durante Minecraft. Se verifican contenedor, decoder
  y cada ejecutable extraído; límite de memoria del decoder de 64 MiB y de lectura
  expandida de 1 GiB. El decoder temporal se elimina antes de activar la caché.
- La identidad de la caché nativa sigue ligada al lock de ejecutables: una
  extracción anterior que siga pasando hashes se reutiliza. No obliga a duplicar
  todos los ejecutables en disco por cambiar solo su compresión en el JAR.
- Se mantienen lectores de ZIP y raw para compatibilidad. Un build incremental
  retira los ZIP upstream obsoletos del directorio generado, para no empaquetar
  ambas copias. No borra las descargas del caché de Gradle ni música del usuario.

## Medición

El JAR anterior verificado por Windows, commit `9ce7b18`, mide **157.436.874 bytes**
(SHA-256 `c2f0e1a292d08c8beffee3f2d6d58db69542042b69d0f0dca55a3946cc08a69c`).
Fuente: anotación del check `142977865783`, ejecución `46739360759`.

## Resultado real verificado

La CI del commit `542063d` terminó correctamente:
[ejecución 46757372843](https://github.com/Santi-PdR/GripeVerde/actions/runs/46757372843).

| Medida | Antes | Después |
| --- | ---: | ---: |
| JAR completo | 157.436.874 bytes | **120.222.532 bytes** |
| Distribuciones nativas, incluyendo decoder nuevo al final | 146.849.810 bytes | 109.375.336 bytes |

**Ahorro del JAR: 37.214.342 bytes (23,64 %).** En unidades decimales pasa de
157,4 a 120,2 MB; en MiB, de 150,14 a 114,65. Son tamaños medidos de los JAR,
no una estimación basada en fixtures ni el tamaño de los archivos extraídos.

SHA-256 del JAR compacto:
`918bd691548afa3301726e576cf25a8f4e17e729d186643854fcce5555095066`.

La anotación del build (check `143036509365`) coincide en tamaño/hash con la
prueba de extracción nativa Windows (check `143042542124`). Esta última ejecutó
las cuatro herramientas, JavaScript local y conversión/probe Vorbis usando solo
el motor extraído del JAR, sin herramientas de PATH. El instalador transaccional
Windows también pasó. Las descargas de release están bloqueadas en el sandbox,
por eso la medida real y la prueba de los EXE se hicieron en CI.

`compression-report.json` conserva tamaños upstream y empaquetados; el nuevo paso
`report_mod_size.py` mide el **JAR construido**, publica una anotación consultable
por API y rechaza payload real que no reduzca el total original. También rechaza
ZIP upstream retenidos por accidente o un informe que no cuadre con el archivo.

## Pruebas y compromisos

Los tests locales ejecutan el empaquetador real y la clase Java completa con
fixtures inertes, sin ejecutarlas como programas. Comparan todas las entradas
antes/después, comprueban extracción XZ/BCJ offline con el decoder real y ZIP
heredado, hashes, manipulación del decoder, reparación de caché, DLL ajena,
contención de rutas, interrupción y limpieza. Un fixture binario redundante
prueba que el algoritmo comprime, pero no representa el ahorro de una release.
Los tests del informe comprueban tamaño real del ZIP, duplicados y discordancias.

Las canciones y recursos visuales no se transcodifican ni se recortan. Los EXE
instalados siguen ocupando lo mismo: un JAR menor no significa que se achique el
motor descomprimido. La primera preparación usa CPU para XZ; la caché verificada
no vuelve a descomprimirse. La validación nativa Windows con versiones, JavaScript
y conversión a Vorbis sigue siendo obligatoria sobre el JAR final.

No se sustituye la release estable ni se cambia la versión pública en esta tanda.
Suite local completa: **252 tests OK, uno omitido por falta de PowerShell**.
La CI ejecutó además las comprobaciones nativas Windows correctamente. El mod
sigue siendo autocontenido; la release estable no fue reemplazada.

## Segunda reducción: historiales regionales

La siguiente tanda conserva esta compresión nativa y elimina del JAR únicamente
historiales regionales byte-idénticos al documento común. El JAR real pasa de
120.222.532 a **118.626.867 bytes**: otros **1.595.665 bytes menos**, para un ahorro
acumulado de **38.810.007 bytes (24,65 %)** frente al original de 157.436.874 bytes.
CI y Windows verificados, sin publicar release. [Detalles, hashes y pruebas de
compatibilidad regional](HISTORIAL_COMPACTO_Y_PREPARACION.md#resultado-real-de-ci).
