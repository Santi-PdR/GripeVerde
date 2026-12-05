# Campos legibles y pegado con ratón

Nueva tanda de interfaz, sin modificar canciones, motor musical ni empaquetado.

## Campos de texto del diario

- El foco se señala con una línea de tinta que crece desde el centro, dentro
  del campo. Usa tiempo transcurrido; Movimiento reducido o una partida activa
  resuelven el foco sin transición.
- Las indicaciones de campos vacíos siguen visibles cuando reciben el foco
  inicial. El placeholder deja espacio al cursor y se recorta al ancho interno.
  Al escribir, desaparece sin pintar texto dos veces.
- Selección verde apagada con un borde fino color tinta, para distinguirla del
  pergamino y de un texto simplemente enfocado.
- Los campos de solo lectura conservan selección/copia pero no simulan un
  cursor de inserción parpadeando. No se cambian reglas de edición de EditBox.

## Biblioteca: botón Pegar

- En ventanas con espacio, Pegar queda entre el enlace y Añadir. En las estrechas
  se conserva el campo completo y los controles anteriores, sin amontonarlos.
- Se lee el portapapeles **solo al pulsar Pegar**, nunca al abrir, dibujar,
  redimensionar ni durante ticks. El contenido no se registra ni aparece en avisos.
- Solo reemplaza el borrador con un enlace que pase la allowlist existente de
  HTTPS y proveedores. No importa automáticamente: el usuario pulsa Añadir.
- Portapapeles vacío, enlaces no compatibles, textos excesivos y fallos de lectura
  dejan intactos el borrador y la selección. Se muestra un aviso temporal legible
  y se respeta el volumen de interfaz al señalar el error.
- Durante una operación de biblioteca, Pegar está deshabilitado y su acción
  vuelve a comprobar el estado antes de leer nada. Se mantiene la importación
  directa, sin confirmaciones nuevas ni combinaciones de teclas.

## Pruebas

Las suites compilan el campo real con los nombres oficiales y SRG de EditBox.
Incluyen prompt enfocado, límites horizontales, ocultación al escribir, ausencia
de cursor editable en solo lectura y conservación de selección/formatter.

La suite de biblioteca ejecuta el validador real de enlaces y comprueba que el
botón no importa por sí solo, no consulta el portapapeles pasivamente, conserva
borrador/selección al fallar, respeta el estado ocupado y sobrevive al resize.
También se mantienen los 80 layouts y los estados compactos existentes.

No sustituye una inspección de píxeles ni una prueba manual dentro de Minecraft.

Validación local: **253 tests correctos, uno omitido** (PowerShell no disponible),
8/8 sellos espejo y linter sin errores. El campo pasa 74 escenarios ejecutables
entre nombres oficiales y SRG; el flujo Pegar añade 24 aserciones de interacción.
Las suites de seguridad del release y del instalador pasan (7 + 7).

## JAR verificado para la siguiente entrega

La [ejecución 46781523939](https://github.com/Santi-PdR/GripeVerde/actions/runs/46781523939)
del commit `cdb26498d7dc06d13c3da66018decf5ef64affc2` terminó correctamente:
compilación completa, pruebas Java, instalador Windows y ejecutables del motor
incluido con conversión Vorbis real. No se publicó release.

- Archivo del mod: `gripeverde-0.401.0.jar` (Forge 1.20.1).
- Tamaño del JAR original: **118.632.728 bytes**.
- SHA-256: `4b65ba8b0b7e1b4d87d0a28ee95e07addf66c6c6292a99f692326fb28db6d1da`.
- Artefacto CI `GripeVerde-jar`, ID `15558760088` (no confundir el ZIP de transporte
  de Actions con el JAR original; sus tamaños y hashes son diferentes).
- Evidencia independiente de Windows: check `143125983930`, anotación
  `Verified candidate JAR`. El build es el check `143120669463`.

La candidata incorpora también el pulido anterior de faroles, botones, disco
animado y avisos sonoros. Estos checks no sustituyen una inspección visual dentro
de Minecraft. El marcador de release estable sigue desactivado.

## Entrega solicitada: JAR directo

La [entrega 46788972185](https://github.com/Santi-PdR/GripeVerde/actions/runs/46788972185)
reutilizó el artefacto anterior, **sin recompilarlo**, y terminó correctamente.
Se alojó como candidata independiente `candidate-cdb2649`, apuntando exactamente
al commit fuente verificado. No se reemplazó la release estable ni se cambió el
marcador de publicación automática.

[Descargar el JAR directamente](https://github.com/Santi-PdR/GripeVerde/releases/download/candidate-cdb2649/gripeverde-0.401.0.jar)

GitHub confirma el asset `820115877` en estado `uploaded`, con los mismos
118.632.728 bytes y digest SHA-256 indicado arriba. La entrega exige origen CI
correcto, artefacto no expirado, hash/tamaño originales y destino prerelease;
rechaza sobrescribir assets existentes. Pasan los seis tests del guard de entrega
y los siete del gate de publicación. La validación de Windows corresponde al
binario original, no a un build nuevo del commit de entrega.
