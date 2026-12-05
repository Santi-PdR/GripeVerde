# Botones y pulsaciones consistentes

Continuación transversal: botones usados por menús y hojas del mod. No se
sustituye el fondo, no se añaden atajos y no se cambian acciones ni datos de
mundos/servidores/biblioteca.

## Investigación

Se revisaron `DiaryButton`, `SlimButton`, `GreenFluButton`, el contrato de
aceptación de clics de `AbstractButton`, los helpers de texto y las pruebas de
geometría existentes. Las duraciones de pulsación/sello se reducían un contador
por render: a más FPS, menos tiempo visible. El botón principal tampoco tenía
la salida compacta de los otros dos: adornos, iconos y texto podían desbordar
botones estrechos/bajos, y el foco se extendía fuera de su caja.

## Cambios

- Temporizador monotónico compartido `ButtonPressFeedback`: hundimiento de
  110 ms y sello de 180 ms, en vez de 7/9 cuadros. Mismo tiempo lógico sin
  depender de cuántas veces se dibuja el control.
- Aplicado a los tres tipos de botón; reapretar reinicia el efecto. Un reloj
  que retrocede cancela el efecto en lugar de prolongarlo o dar progreso
  inválido. Al terminar no reaparece por muestrear después un tiempo anterior.
- Movimiento reducido, controles deshabilitados y rutas compactas cancelan los
  efectos que no corresponden. La política compartida conserva estáticos los
  controles dentro de una partida.
- El botón principal simplifica su dibujo si tiene menos de 64 px de ancho o
  no hay altura para la fuente y el adorno. Prioriza la etiqueta ajustada,
  evita offsets fijos del icono y no dibuja un sello fuera de un control mínimo.
- Foco de teclado del botón principal dentro de su caja, sin resplandor que
  invada un botón vecino; también en la ruta compacta.
- Etiqueta inicial nula normalizada a vacía; falta de cliente/fuente/contexto o
  dimensiones no positivas manejada sin intentar dibujar texto inválido.
- Marcas decorativas de desgaste del botón principal adaptadas a sus dimensiones
  actuales tras un resize, no solo al tamaño del constructor.
- Fallos de sonido de pulsación del botón principal no cancelan la acción;
  fallos de hover no interrumpen el render de ninguno de los tres tipos.
- Se conserva la política propia de botón válido, las acciones protegidas de
  controles ocultos/deshabilitados y los perfiles de sonido, incluido NONE.

Los efectos descritos corresponden a pulsaciones con puntero aceptadas. No se
ha añadido una animación nueva para activaciones de teclado. Los botones
compactos pueden mostrar su etiqueta en lugar del icono ornamental; la narración
y acción no cambian. Sombras/sellos de botones grandes mantienen su alcance
ornamental previsto; no se afirma que toda decoración esté dentro del hitbox.

## Pruebas

`tools/test_compact_buttons.py --require-java` compila las clases completas de
los tres botones, tipografía y temporizador reales con dobles de Minecraft/GUI.
Ahora incluye:

- **16 380 combinaciones** de geometría/estado; **248 485 aserciones** en ese grupo.
- **1728 combinaciones** adicionales de todos los iconos, las tres variantes,
  ancho, alto y fuente del botón principal; **83 509 aserciones**, incluyendo
  foco dentro del hitbox, resize y hover con sonido fallido.
- Temporizador con muestras a intervalos equivalentes a **30/60/144/240 FPS**,
  límites de tiempo, reinicio, reset, reloj invertido, controles deshabilitados
  y movimiento reducido: **200 aserciones**. No son medidas de FPS reales.
- Conserva casos de tipografía, falta de contexto/fuente, restauración del pose
  ante fallos y foco de botones compactos.

`tools/test_button_input.py --require-java` conserva los 20 escenarios de
aceptación de clic, incluidos botones remapeados, y los de acciones directas.
Sus dobles verifican ahora el inicio del temporizador en vez de contadores de
cuadros eliminados.

**Suite local completa: 268 tests correctos, uno omitido por PowerShell; más
7 de publicación y 7 del instalador.** No se han generado assets ni dependencias
nuevas. La nueva clase es código Java pequeño, no un runtime adicional.

Pendiente compilar Forge y comprobar píxeles, efecto percibido, sonido y ratón
real en Minecraft. Esta validación usa dobles, no un cliente nativo. No se ha
generado/publicado un JAR nuevo ni se declara terminada la mejora del mod entero.
