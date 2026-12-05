# Mods: ficha de lectura completa

Continuación de las mejoras visibles del menú, sin sustituir el fondo existente,
sin añadir combinaciones de teclas ni dependencias.

## Problemas revisados y cambios

- La descripción dejaba de dibujarse tras un número fijo de líneas. La ficha
  ahora prepara el contenido completo y muestra una ventana desplazable.
- Rueda independiente sobre la ficha: no desplaza la lista mientras se lee.
  Fuera de la ficha se conserva el manejo heredado de Forge.
- Barra de tinta con arrastre, búsqueda de posición al pulsar su carril,
  límites superior/inferior y rango de líneas visible.
- Párrafos conservados, palabras largas divididas sin separar pares Unicode.
- Nombre completo, identificador, versión y autores también están disponibles
  en el cuerpo de lectura; el encabezado mantiene su ancho limitado.
- Mensaje explícito cuando un mod no aporta descripción.
- Una selección o hover que desaparece al filtrar ya no puede alimentar la
  ficha. Sin entradas se indica «Sin mods en esta vista» / «No mods in this view».
- Cambiar de mod reinicia la lectura y cancela el arrastre anterior. Cerrar,
  reinicializar o perder el área visible también cancela la captura del puntero.
- La selección tiene esquinas de tinta aunque el ratón no esté sobre la fila;
  el hover queda limitado a la columna visible, sin invadir márgenes ni ficha.
- La hoja respeta el pie incluso con poca altura; no fuerza una altura mínima
  que dibuje encima de los controles inferiores.
- El texto se recorta dentro del cuerpo, liberando el recorte incluso si falla
  el dibujo. Un cuerpo que no termina de renderizar no queda activo al ratón.

## Validación

`tools/test_mod_details.py --require-java` compila y ejecuta los métodos reales
extraídos del renderer, lectura de metadatos, ajuste de líneas y eventos de
puntero con dobles de GUI. Comprueba **36 combinaciones** de tamaño, idioma y
altura de fuente, con **12 838 aserciones**: último párrafo alcanzable, geometría,
Unicode, carril, arrastre, filtrado vacío/selección obsoleta, falta de descripción,
fallos de dibujo y cancelación. No compila la clase completa contra Forge.

`tools/test_public_candidate.py --require-java` verifica además filas reales,
esquinas seleccionadas y límites del hover; sus cuatro tests siguen pasando.
La nueva prueba de ficha se incorpora a los dos workflows espejo.

Suite completa local: **264 tests, uno omitido**, más **7 de publicación** y
**7 del instalador**, correctos. Tras el último ajuste del límite del hover se
repitieron las dos suites específicas: correctas. El test omitido requiere
PowerShell. La comprobación local no sustituye Minecraft ni una compilación
Forge; no se ha generado ni publicado un JAR nuevo con esta tanda. Sigue
pendiente verificar visualmente y con ratón real dentro del juego.
