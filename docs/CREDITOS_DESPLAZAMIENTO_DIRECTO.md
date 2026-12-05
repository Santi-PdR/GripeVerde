# Créditos: desplazamiento directo con ratón

La hoja mantiene el registro y los botones existentes, sin cambiar el fondo.
Cuando no cabe todo el texto, la barra ahora tiene una pista de tinta tenue de
principio a fin. El indicador representa la fracción visible del documento y
usa tinta más oscura mientras se arrastra.

## Interacción

- Se puede sujetar el indicador sin que el texto salte al inicio del arrastre.
- Un clic en otra parte de la pista centra el indicador sobre ese punto.
- El arrastre puede continuar fuera de la pista y se limita al principio/final.
- Solo el botón principal inicia y termina el arrastre; un clic secundario no
  lo captura ni una liberación secundaria lo interrumpe.
- Soltar el botón principal, reconstruir/redimensionar la pantalla o retirarla
  termina la captura. No queda un arrastre invisible al regresar.
- Si todo el contenido cabe, no se dibuja una barra ni se captura su zona.
- La rueda sigue funcionando dentro del cuerpo. Fuera del cuerpo, o con delta
  cero/no finito, el evento se delega sin modificar el desplazamiento.

El texto sigue recortado al cuerpo del documento. La cabecera y los dos botones
inferiores no se desplazan ni quedan cubiertos por el registro o la barra. No se
introducen atajos, sonidos, ventanas o botones adicionales.

## Validación

- Suite completa local: 257 tests correctos, uno omitido por falta de PowerShell.
- Gate de release e instalador: 7 + 7 correctos.
- La suite nueva ejecuta los métodos reales de entrada/geometría en 32 tamaños,
  con 772 aserciones: límites, captura/liberación, clic en pista, valores no
  finitos, arrastre fuera de la columna y finalización al retirar la pantalla.
- La suite de candidato ejecuta la clase completa de Créditos en 36 tamaños;
  además de los casos anteriores, verifica la pista visible, el color durante
  el arrastre, el acceso a la última nota y que resize cancele la captura.
- Después de la suite completa se añadió y verificó por separado una guarda
  que exige la prueba nueva con Java en ambos workflows (3 tests correctos en
  la suite nueva, incluidas sus dos pruebas anteriores).
- 8/8 sellos espejo; linter de 92 Java sin errores, un aviso preexistente.

Esto valida el código con dobles de Minecraft, no una revisión visual dentro del
juego. No se ha ejecutado una nueva compilación Forge ni publicado un JAR en esta
tanda. Se conservan los demás cambios previamente presentes en el árbol.
