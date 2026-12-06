# Mejoras transversales de interfaz

Continuación de la mejora del mod completo, fuera de la biblioteca musical y
Créditos. Este lote aborda componentes compartidos y cuatro pantallas de
opciones. No declara terminada la revisión del mod entero.

## Problemas investigados

- `DiaryChrome.shorten` recortaba unidades UTF-16 individuales: podía dejar un
  sustituto suelto o separar una letra de su acento, un emoji de su modificador,
  una bandera o una secuencia ZWJ. También solo reconocía el espacio ASCII al
  intentar conservar palabras completas.
- `DiaryToggle` aún usaba `partialTick / 20` como duración de animación, aunque
  ese valor es interpolación y no tiempo de cuadro. No distinguía el foco de
  teclado con un contorno estático y reservaba solo 42 px para cualquier estado
  localizado en el diseño ancho.
- Accesibilidad, Chat, Opciones online y Sonido manejaban la rueda por la
  coordenada vertical, aunque las listas vanilla se extiendan más allá del
  papel. El margen, el límite inferior y los eventos inválidos podían entrar
  en la ruta de interacción nativa.

## Cambios aplicados

### Lectura compartida

El helper de ajuste usa límites de grafemas de Java 17 (`\X`), no índices de
unidades UTF-16. Las etiquetas que lo utilizan conservan emojis compuestos,
modificadores, banderas y acentos combinados al recortarse. Reconoce espacios
Unicode al cortar por palabras y no deja espacios Unicode al final de un
recorte. Conserva la política existente de no añadir puntos suspensivos y el
resultado anterior para los casos ASCII probados.

La segmentación es la del JDK del cliente: no se afirma que resuelva todas las
ligaduras o escrituras complejas ni los fallos de un paquete de fuentes. Los
ajustes locales de texto de otras pantallas no se han reemplazado en bloque.

### Interruptores reutilizables

- Contorno estático de foco por teclado, también en el diseño compacto y sin
  salir de la caja pulsable. No aparece en un control deshabilitado ni confunde
  el puntero sobre el mismo control con el foco aislado de teclado.
- Transición del hover mediante el reloj monotónico de `EasedValue.animate`,
  independiente de `partialTick`. El mundo cargado y la preferencia de movimiento
  reducido mantienen el control estático; deshabilitarlo cancela la transición.
- Placa de estado dimensionada según el texto localizado, con un límite que
  reserva espacio a la etiqueta de la opción.
- Mayor altura útil de placa; con fuentes demasiado altas para esa placa se
  utiliza el diseño compacto antes que dibujar sobre su borde.
- Fallos de feedback de hover/pulsación no impiden renderizar ni usar el ajuste.
- Conservación de la narración completa y de la relectura del estado externo.

Estas mejoras se aplican a los interruptores propios usados en Controles,
Accesibilidad y La casa. No se afirma haber sustituido todos los widgets vanilla.

### Rueda y regiones visibles

En Accesibilidad, Chat, Opciones online y Sonido:

- Solo el cuerpo visible del papel acepta la rueda de la lista.
- Márgenes laterales, cabecera, pie y límite inferior exclusivo no desplazan la
  lista ni generan su sonido.
- Coordenadas no finitas, delta no finito o cero se rechazan antes del despacho.
- El gesto se entrega una sola vez al controlador suave; un rechazo no deriva
  en un segundo intento vanilla.
- Si no se dispone de la lista, los eventos válidos conservan la ruta heredada.
- Un fallo del sonido de desplazamiento no cancela el gesto funcional.

No se altera el fondo, el contenido de las opciones, las confirmaciones de
borrado, los datos de mundos/servidores ni las combinaciones de teclas.

## Validación

- `tools/test_ui_text_and_wheel.py --require-java`: ejecuta el método real de
  recorte y los cuatro métodos reales de rueda, extraídos y compilados con
  dobles de fuente/lista/audio: **21 202 aserciones**. Incluye límites Unicode,
  comparación ASCII, espacios Unicode, bordes, inválidos, sonido fallido y
  despacho único.
- `tools/test_shared_widgets.py --require-java`: compila los widgets reales;
  amplía la prueba con **90 combinaciones de fuente/tamaño**, foco, estado largo,
  animación de menú frente a mundo, ocultación defensiva y fallo de sonido.
- `tools/test_simple_option_screens.py --require-java`: conserva **8428 casos**
  de geometría, renderizado y resize de clases completas.
- `tools/test_option_screen_safety.py --require-java`: conserva **4494 casos**
  de geometría de Accesibilidad y 22 escenarios de ciclo de vida.
- `tools/test_grid_option_screens.py --require-java`: **16 856 casos** de clases
  completas y 1620 ajustes de texto compacto.
- Las pruebas antiguas de botones compactos y la comprobación estructural de
  la placa se actualizaron al contrato de foco y placa adaptable, manteniendo
  sus verificaciones geométricas.
- Nueva prueba de texto/rueda incorporada a ambos workflows espejo.

**Suite completa local: 266 tests correctos, uno omitido por PowerShell; más
7 de publicación y 7 del instalador.** Espejos 8/8; lint de 94 archivos Java sin
errores, con el aviso preexistente de reflexión en `DarkestHoursSoundCompat`.

No se ha compilado Forge, ejecutado Minecraft ni generado/publicado un JAR nuevo
en este lote. Los dobles comprueban lógica y geometría, no el rasterizado de las
fuentes, la salida del narrador o el sonido en un dispositivo real. Quedan la
revisión en juego y el resto de pantallas como trabajo posterior.
