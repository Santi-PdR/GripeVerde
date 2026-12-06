# Ayuda y almacenamiento: información sin decisiones falsas

## Hallazgo previo

`showHelp()` y la acción de almacenamiento de la biblioteca usaban una
`DiaryConfirmScreen` con «Entendido» y «Volver». Ambos botones terminaban en la
misma pantalla. No había ninguna decisión real, aunque el diálogo conservaba
la apertura de notificación propia de una confirmación.

Se revisaron el constructor, el hook de botones, el cierre y las pruebas del
diálogo antes de cambiar esas dos llamadas. Las confirmaciones destructivas y
la desconexión no se convierten en hojas informativas.

## Cambios

- Las dos vistas usan una variante informativa explícita de la hoja de papel.
- Una sola salida centrada con la traducción estándar `gui.done`, en lugar de
  dos botones que hacen lo mismo. El control utiliza icono de puerta y estilo
  primario, no el estilo de peligro.
- Más espacio de lectura cuando cabe: hasta 420 × 280 en lugar del máximo
  340 × 180 del diálogo de decisión. Las confirmaciones mantienen su tamaño.
- El cuerpo conserva texto plano sin sombra, ajuste de líneas, recorte y
  desplazamiento para las ventanas compactas.
- Apertura de papel una vez por instancia, sin la notificación de decisión.
  Al salir conserva el sonido de vuelta.
- Ratón, Enter, Enter numérico, Espacio con foco y Escape vuelven al origen.
  El foco del único control se conserva al redimensionar.
- Las hojas informativas no introducen una espera: su salida no queda bloqueada
  si se llama a `setDelay`. La espera de aceptación de los borrados no cambia.
- El cierre se resuelve una sola vez. Los clics repetidos o reconstruir una hoja
  ya cerrada no repiten navegación, sonido, lore ni callbacks.
- Se conservan íntegros los mensajes de compatibilidad y límites de audio.

No hay nuevas confirmaciones al importar, atajos, imágenes, archivos sonoros ni
cambios en el fondo. Los borrados de servidor/audio conservan sus dos decisiones,
estilo de peligro, espera si la hay y protección contra callbacks repetidos.

## Implementación

`DiaryConfirmScreen.information(title, message, parent)` configura la intención
antes de inicializar la pantalla. El modo informativo no ejecuta el callback
Sí/No: cierra directamente hacia su padre. Los constructores de confirmación
existentes mantienen su comportamiento.

La prueba de Enter sin foco detectó un caso nuevo: comparar el foco nulo con el
botón No ausente elegía una acción nula. Se corrigió exigiendo que el botón No
exista antes de usarlo como destino del teclado.

## Validación

- Suite completa local: **262 tests correctos, uno omitido** por falta de
  PowerShell. Gate de publicación e instalador: **7 + 7 correctos**.
- Confirmaciones: **44 escenarios Java** de la clase real (37 anteriores y
  siete nuevos). Cubren seis vías de salida y una matriz de 50 combinaciones de
  ancho/alto/altura de fuente para la hoja informativa, desde 160 × 120.
- Se comprueban el único control, texto dentro de ventana sin tocar el botón,
  primer/último párrafo accesibles, foco tras resize, ausencia de efecto de
  borrado y cierre no repetido.
- Biblioteca: **9 aserciones nuevas** comprueban que ayuda y almacenamiento
  abran el modo informativo en español/inglés y conserven los datos de
  compatibilidad/límites, sin importar, eliminar o recuperar audio.
- Las suites anteriores de importación directa y confirmación de borrado pasan.

Las pruebas usan dobles de Minecraft. No acreditan renderizado o escucha dentro
del juego ni una nueva compilación Forge. No se publicó ni sustituyó ningún JAR.
