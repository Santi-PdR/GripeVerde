# Herramientas de música y edición de nombres

Esta tanda continúa sobre los cambios de biblioteca, porcentajes y movimiento
reducido. No añade canciones, imágenes ni combinaciones de teclado.

## Interfaz y correcciones

- **Redimensionar conserva la herramienta visible.** Antes se conservaba el
  número de página, aunque cambiara cuántas acciones cabían por página. Eso
  podía saltarse la acción que se estaba viendo. Ahora se conserva su índice
  como ancla y se calcula la nueva página que lo contiene. Un clic de página
  con el mismo tamaño no activa este ajuste.
- **Página con espacio reservado.** El título de herramientas se abrevia antes
  del indicador actual/total, para que este no desaparezca en ventanas estrechas.
  Las flechas tienen ayuda de página anterior/siguiente y el total correspondiente.
- **Estado vacío explicado.** Una hoja sin acciones muestra un mensaje, no una
  superficie de papel sin explicación; Volver sigue disponible.
- **Selección conservada al editar.** El campo de renombrado restaura valor,
  cursor y extremo de selección mediante el estado de edición compartido. Antes
  restauraba solo valor y cursor. Cambiar el tamaño no guarda el nombre.
- **Contador visible del nombre.** El editor muestra la longitud actual sobre
  el límite de 120, reservando espacio independiente del título.
- **Límite Unicode coherente con la biblioteca.** `LocalMusicLibrary.cleanTitle`
  limita a 120 puntos de código, pero EditBox limita unidades UTF-16. Se permite
  espacio para 240 unidades en el campo, suficiente para 120 caracteres del plano
  suplementario (por ejemplo, notas musicales). Se cuentan puntos de código para
  mostrar el límite y decidir si puede guardarse. No se confunde este conteo con
  grafemas: una secuencia de emojis o acentos combinados puede ocupar varios.
- **Sin guardado de nombres demasiado largos.** Si el contenido supera 120 puntos
  de código, el contador cambia a tinta de advertencia, Guardar se desactiva y su
  ayuda explica cómo corregirlo. Tanto el botón como Enter y la llamada interna
  de guardado vuelven a comprobar el límite. No se recorta silenciosamente el
  borrador al enviar; puede acortarse a mano o salirse sin guardar.
- **Menos trabajo repetido por tick.** Las acciones visibles solo reconstruyen
  mensaje y tooltip cuando cambia su texto. La disponibilidad se sigue evaluando
  cada tick y otra vez al clicar, para no ejecutar acciones obsoletas durante
  guardado/importación. La caché solo contiene las etiquetas de la página actual
  y se reinicia al reconstruir; no se deduce de ello una mejora global de FPS.

Se conservan las acciones existentes, borradores, botones de navegación y guardado
único. No se cambia el formato de configuración, la biblioteca en disco ni la
política de confirmaciones existente.

## Pruebas y límites

- Suite completa local: **243 tests OK, uno omitido** por falta de PowerShell;
  además pasan espejos, lint y los gates estáticos de publicación/instalador.
- Se amplía la suite existente de biblioteca, ya ejecutada en CI con Java
  obligatorio. Compila las clases completas de biblioteca y herramientas contra
  dobles GUI/audio; la cifra de tests Python no aumenta por añadir escenarios al
  mismo harness ejecutable.
- 144 transiciones de tamaño/página con 40 acciones verifican el ancla al cambiar
  entre seis alturas. Se mantienen los controles de límites y paginación previos.
- Selección y borrador conservados en cuatro tamaños; ni resize ni Volver guardan.
- Identidad de mensaje/tooltip estable durante 100 ticks, actualización de rótulo
  cuando cambia y comprobación de disponibilidad al clicar incluso antes del tick.
- 100 combinaciones bilingües de tamaño/editor comprueban contador/página visible,
  cabecera sin solapamiento y explicación del estado vacío.
- Nombre válido de 120 caracteres suplementarios (240 unidades UTF-16), contador
  120/120, resize y guardado intacto. Un nombre de 121 caracteres no puede enviarse
  por Enter ni por la acción directa; volver a 120 reactiva Guardar.
- Control negativo: la clase anterior falla los cinco escenarios nuevos (ancla,
  selección, reutilización, indicador y Unicode). Tras simplificar la creación
  inicial de rótulos, se repite la suite de biblioteca y herramientas con éxito.

No es una prueba de glifos, navegación nativa, GPU ni del modpack. Está pendiente
una nueva compilación Forge y revisión visual en Minecraft para esta tanda y la
anterior de biblioteca. No se publica una release ni se genera un JAR nuevo aquí.
