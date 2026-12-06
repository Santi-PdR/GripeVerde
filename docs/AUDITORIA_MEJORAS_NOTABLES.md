# Revisión amplia de mejoras visibles y audibles

## Petición y estado real

Objetivo solicitado: 500 mejoras notables, investigadas antes de implementarse.
**No se han implementado ni validado 500 mejoras.** Este documento registra el
primer lote de esta petición, sus hallazgos y las prioridades siguientes. Las
aserciones, combinaciones de tamaños y cambios de una línea NO se contabilizan
como mejoras independientes. Tampoco se garantiza ausencia absoluta de errores.

Se conserva el fondo procedural, la importación directa de música, las
confirmaciones de borrado y la ausencia de nuevas combinaciones de teclas.
No se trabaja en reducción de tamaño ni optimización como objetivo de esta tanda.

## Investigación previa: fuentes del propio proyecto

| Área examinada | Hallazgo reproducible | Decisión |
| --- | --- | --- |
| `KNOWN_ISSUES.md`, documentación de confirmaciones/editor/créditos y suites existentes | Hay mejoras anteriores ya aplicadas y límites de validación pendientes | No venderlas otra vez como nuevas ni confundir pruebas con Minecraft real |
| `DiaryEditServerScreen.canSubmit` frente al mensaje de nombre faltante | `.isEmpty()` permite un nombre de espacios aunque la ayuda lo considera vacío | Validación con `.isBlank()` y feedback compartido |
| `DiaryDirectJoinScreen.updateSelectButton` | Al fallar la sintaxis, el tooltip repetía la acción genérica de conectar | Explicar el dato faltante o el error local |
| Formularios, subtítulos y campos | Subtítulos decorativos y campos vacíos sin ejemplo; en alturas mínimas no cabe el readout inferior | Usar el hueco existente para guía y conservar mensajes completos en tooltips |
| `DiaryChrome.looksLikeAddress` y `addressReadout` | La validación se basa en `ServerAddress`; no prueba DNS ni conectividad | Mantener el validador; no anunciar un servidor como disponible por su sintaxis |
| `DiaryMusicToolsScreen.init/changePage` frente a otras hojas | La hoja de herramientas/renombrado carecía de apertura sonora propia y de feedback al pasar página | Reutilizar sonidos existentes con guardas contra resize y fallos del audio |

La investigación fue del código y sus pruebas, no una auditoría externa del juego
ni de proveedores musicales. No se descargaron canciones ni imágenes nuevas.

## Implementado en este lote

### Formularios de servidor más comprensibles

- Ejemplo de nombre local en el editor y de dirección `play.example.org:25565`
  en ambas pantallas; los ejemplos son hints, nunca valores guardados.
- Guía diferenciada para nombre vacío, dirección vacía, URL pegada, espacios o
  controles dentro de la dirección y sintaxis que requiere revisar host/puerto.
- Cabecera y mensajes inferiores usan la misma fuente de feedback. Se mantienen
  los límites y la distribución de controles, incluso cuando falta sitio.
- El tooltip de la acción explica el problema completo, aunque el texto visible
  se ajuste al ancho. Guardar aclara que no conecta; el formulario directo
  conserva la acción «Entrar a …» para una dirección válida.
- Cabeceras de estado válido aclaran que la conexión no fue probada.
- El editor marca con `*` las etiquetas de campos pendientes y rechaza nombres
  de espacios, sin recortar ni alterar los nombres válidos que ya se guardaban.
- No cambian el parser de direcciones, el historial, los callbacks de confirmación
  ni los límites del formulario. La dirección normalizada sigue validándose
  inmediatamente antes de guardar/conectar.

### Continuidad sonora en herramientas musicales

- Herramientas y renombrado reproducen el papel de apertura una vez por instancia.
- Redimensionar o pasar página no vuelve a abrir sonoramente la hoja.
- Cambiar realmente de página reproduce el efecto de pestaña existente; los
  límites y operaciones sin cambio no suenan.
- Un fallo de apertura o pestaña no bloquea los controles ni la navegación.
- No se añaden archivos de audio, sonidos en bucle ni modificaciones al fondo.

### Hallazgo en las herramientas de validación

La comprobación local completa encontró un falso positivo: el espejo Python
eliminaba `//` dentro de un literal como `"://"` como si fuera un comentario
Java, rompiendo artificialmente el balance de paréntesis/llaves. Se corrigió
para retirar strings, chars y comentarios en una sola pasada léxica. Conserva
posiciones y líneas, y sigue detectando literales numéricos inválidos y llaves
realmente desbalanceadas. No se deshabilitó el chequeo.

## Evidencia de pruebas

- Suite completa local: **261 tests correctos, uno omitido** por falta de
  PowerShell. Gate de release e instalador: **7 + 7 correctos**.
- Formularios: **59 escenarios Java** de métodos reales, con casos añadidos para
  nombres de espacios, feedback del botón y matriz de mensajes en español/inglés.
- Geometría de las dos clases completas: **101304 casos** con dos idiomas,
  siete anchos, 201 alturas y seis borradores. Se comprueba que los ejemplos
  estén presentes y que textos/controles no se superpongan ni escapen de pantalla.
- Herramientas: nuevas comprobaciones de apertura/cambio de página, resize,
  límites y fallo simulado del motor de sonido; **14 aserciones** en ese escenario.
  Pasan también los casos anteriores de música y renombrado.
- Espejo léxico: tres tests específicos; se exige su ejecución en ambos workflows.
- **8/8 sellos espejo**; linter de **93 Java** sin errores, un aviso preexistente.
- Los pasos nuevos de workflows se añadieron tras la suite completa; su test
  específico se volvió a ejecutar. No se ejecutó GitHub Actions en este lote.

Se usa código real con dobles de Minecraft. **No hay una compilación Forge nueva,
una revisión visual/sonora en el juego ni un JAR publicado de este lote.**
La última validación completa está en `.cache/large-audit-full-check.log` mientras
persista el sandbox; no se versionan cachés ni runtimes descargados para probar.

## Próximas prioridades de investigación (no implementadas)

1. Créditos: las fuentes largas todavía se acortan por línea; investigar lectura
   íntegra a ancho variable antes de cambiar la altura del registro.
2. Formularios compactos: medir legibilidad real con la fuente del modpack;
   superar el test de geometría no garantiza que quepa el significado completo.
3. Herramientas musicales: investigar cómo explicar acciones deshabilitadas sin
   depender solo de tooltips y sin quitar filas útiles en ventanas bajas.
4. Confirmaciones: revisar si las ayudas informativas deberían tener una sola
   acción de salida, sin cambiar los callbacks de los borrados.
5. Sonidos: auditar las demás hojas para detectar efectos ausentes, duplicados
   o repetidos al reconstruir controles; después escuchar con el modpack real.
6. Estados vacíos/error: recorrer listas de packs, mods, idiomas, mundos y
   servidores antes de añadir acciones de recuperación.
7. Fondo y movimiento reducido: revisar transiciones existentes y coherencia
   visual, sin sustituir la escena ni introducir imágenes generadas.
8. Validación de entrega: compilar Forge, ejecutar las pruebas Windows incluidas
   y después comprobar navegación, lectura y audio dentro de Minecraft.

Cada tanda futura necesita un hallazgo, un cambio perceptible y una prueba
apropiada. El número 500 es una meta del pedido, no una cifra alcanzada ni una
excusa para añadir adornos arbitrarios o prometer cero fallos.


## Continuación: disponibilidad de herramientas

Se abordó la prioridad 3 en [Herramientas con motivo](HERRAMIENTAS_CON_MOTIVO.md):
explicaciones visibles por puntero/foco, motivos concretos de las acciones y
espacio reservado con paginación. Suite completa local correcta, 261 tests con
uno omitido; dos escenarios ampliados con 1400 + 19 aserciones nuevas. Las demás
prioridades y la validación Forge/Minecraft permanecen pendientes.


## Continuación: tanda solicitada de 30

Se aplicó una [tanda de 30 cambios de lectura y herramientas](TANDA_30_LECTURA_Y_HERRAMIENTAS.md),
con catálogo numerado y límites de verificación. Aborda la lectura íntegra de
Créditos (prioridad 1), navegación/búsqueda del cuaderno y ajustes musicales sin
salir de la hoja. La suite completa local pasó 262 tests con uno omitido. Sigue
pendiente compilar Forge y revisar el resultado visual/sonoro en Minecraft.
Este lote no equivale a completar el objetivo anterior de 500 mejoras.


## Continuación: información sin decisión Sí/No

Se abordó la prioridad 4 con [hojas informativas de una sola salida](AYUDA_SIN_CONFIRMACIONES.md)
para ayuda y almacenamiento musicales. Las confirmaciones de borrado y
salida del servidor se mantienen. Validación completa local correcta: 262 tests
con uno omitido; suite de diálogo ampliada a 44 escenarios.


## Continuación: lectura completa de fichas de Mods

[Ficha de Mods](FICHA_MODS_LECTURA_COMPLETA.md): descripción completa desplazable,
metadatos accesibles, selección válida tras filtros, vacío explícito y límites
del hover. Suite local de 264 tests con uno omitido; pruebas específicas en 36
combinaciones con 12 838 aserciones. No equivale a completar las 500 mejoras ni
sustituye la compilación Forge y la revisión dentro de Minecraft pendientes.


## Continuación: tanda de 50 de herramientas y biblioteca

[Inventario numerado](TANDA_50_MUSICA_Y_HERRAMIENTAS.md): 17 cambios de búsqueda y
disponibilidad, 15 del editor y 18 de biblioteca/acciones. Son cambios de tamaño
distinto, no 50 pantallas ni 50 correcciones supuestamente verificadas en juego.
La prueba ejecutable compila ambas clases de pantalla con dobles e incorpora
8243 aserciones nuevas. Se conservan importación directa, borrado protegido,
fondo y ausencia de combinaciones añadidas. Pendientes build Forge y revisión
en Minecraft; sin JAR nuevo ni afirmación de haber completado las 500 mejoras.


## Continuación: 30 de Casa y Créditos

[Catálogo numerado](TANDA_30_CASA_Y_CREDITOS.md): 16 funciones/ayudas de ajustes
rápidos y 14 accesos/funciones de lectura. Perfiles con una instantánea para
deshacer, muestras sin forzar volumen y marcador semántico por visita.
La prueba nueva ejecuta clases reales con dobles en 336 combinaciones y
66 208 aserciones. Se preservan las preferencias de portada/pausa y biblioteca;
pendientes build Forge y verificación visual/sonora en Minecraft.


## Continuación: base común del mod

[Lectura e interacción compartidas](MEJORAS_TRANSVERSALES_INTERFAZ.md): texto
Unicode, foco de interruptores, estados traducidos, animación por reloj y rueda
contenida en cuatro pantallas de opciones. Esta tanda sale del ámbito de música
y Créditos, sin afirmar haber completado el mod entero. Validación completa
local de 266 tests con uno omitido; nueva prueba de 21 202 aserciones. Siguen
pendientes compilación Forge, revisión dentro del juego y otras pantallas.


## Continuación: botones y sus efectos

[Botones y pulsaciones consistentes](BOTONES_Y_PULSACIONES_CONSISTENTES.md): reloj
monotónico compartido en los tres tipos de botón, ruta compacta del botón
principal, foco acotado y feedback tolerante a fallo sonoro. Pruebas ampliadas
a todos sus iconos/variantes y muestreos equivalentes a 30/60/144/240 FPS.
Suite local completa de 268 tests con uno omitido; pendientes build Forge y
revisión perceptual dentro de Minecraft. No se ha generado un JAR nuevo.

## Continuación: gestos de mundos y servidores

Investigación de límites pintados y despacho nativo antes de modificar la rueda,
la prioridad de arrastre y las guardas de entrada. Se mantiene el ancho completo
del papel de servidores y la selección segura de mundos. Detalle en
[LISTAS_GESTOS_Y_LIMITES.md](LISTAS_GESTOS_Y_LIMITES.md).

Suite local: 270 tests OK (uno omitido), más 7 de publicación y 7 de instalador.
Incluye 9.702 comprobaciones de rueda; no representan mejoras independientes.
Sin validación en Minecraft, build Forge ni JAR nuevo.

## Continuación: búsqueda inmediata y feedback de biblioteca

Revisadas las rutas de consulta/tick/rebuild/paginación, los estados de filtros
y los mensajes de resultado. Corregido el salto de primera página con consulta
pendiente; añadidos feedback de página, X contextual y acceso al estado completo.
Los fallos de audio no interrumpen el tick de la biblioteca. Detalle y límites:
[BIBLIOTECA_BUSQUEDA_Y_FEEDBACK.md](BIBLIOTECA_BUSQUEDA_Y_FEEDBACK.md).

Suite local: 271 tests OK (uno omitido), más 7 y 7. Los cinco escenarios nuevos
suman 2.425 aserciones; no se contabilizan como mejoras independientes. Sin nuevo
JAR ni validación dentro de Minecraft para estos cambios posteriores a la entrega.

## Continuación: propiedad de reproducción y modo Mezcla

El seguimiento biblioteca → LocalMenuMusic → MenuMusic detectó que Mezcla sin
locales cedía el audio a otra ruta, aunque sus botones seguían activos. Se
mantiene la propiedad de esa cola y se prueban controles/entrada a mundo/retorno
a Mod con ambos propietarios reales y un motor de sonido doble. Se unifican
predicados de transporte, reintento y localización; las ayudas y el render dejan
de presentar selecciones obsoletas. Copia segura del título actual.

[REPRODUCTOR_MEZCLA_Y_ESTADOS.md](REPRODUCTOR_MEZCLA_Y_ESTADOS.md) detalla alcance,
2.675 aserciones nuevas de GUI y ampliación de escenarios de reproducción.
Suite: 271 tests OK (uno omitido), más 7 y 7. Las aserciones no equivalen a mejoras
independientes. No hay otro JAR ni validación en Minecraft para esta tanda.
