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
