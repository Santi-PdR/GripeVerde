# Tanda de 30 cambios: lectura y herramientas musicales

## Investigación y criterio

Antes de editar se revisaron los renderers de Créditos, búsqueda/índice del
cuaderno, paginación de herramientas y acciones musicales, con sus suites de
regresión. Se encontraron recortes permanentes en Créditos, un alto fijo de
169 píxeles que no podía servir para texto multilínea, gestos que movían el
cuaderno detrás de otros controles, y ajustes musicales que cerraban su hoja.

También se revisó `DiaryButton`/`DiaryTypography` para comprobar cómo se ajustan
las etiquetas de los controles pequeños. No se añadieron atajos ni imágenes,
se mantiene el fondo y se reutiliza el sonido de pestaña existente.

Esta es una lista de **30 cambios de interfaz/comportamiento nuevos**, no de
30 pantallas ni de 30 funciones grandes independientes. Los casos y aserciones
de prueba no se cuentan como mejoras. No se incluyen nuevamente las mejoras de
las tandas anteriores.

## Diario y registro de versiones — 12

1. **Sin resultados explícito:** el contador ya no muestra solamente «0»; usa
   «Sin resultados» / «No results», ajustado al espacio disponible.
2. **Pista al abrir una búsqueda vacía:** «Escribe una palabra» / «Type a word»
   permanece visible con el buscador abierto, en vez de dejar un cuadro en blanco.
3. **Final de consulta visible:** una consulta larga desplaza su presentación
   al final mientras se escribe, en lugar de ocultar las últimas letras.
4. **Búsqueda sin depender de tildes:** `musica` encuentra `música`, incluyendo
   acentos compuestos/descompuestos. Se conserva la búsqueda literal, sin regex.
5. **Contador sensible al idioma:** su caché se invalida cuando cambia español/
   inglés, sin necesitar editar la consulta para traducir el estado.
6. **Consulta de espacios neutral:** visualmente se trata como vacía, sin el
   aviso rojo de «sin resultados» por no haber escrito ninguna palabra.
7. **Navegación aislada al buscar:** las teclas de recorrido existentes no
   desplazan el documento por detrás mientras el usuario edita la consulta.
8. **Rueda limitada al cuerpo:** mover la rueda sobre cabecera, pie o fuera del
   papel ya no cambia la posición de lectura.
9. **Rueda limitada al índice:** con el índice modal abierto, solo su área
   desplaza fechas. Fuera de ella se contiene el gesto sin mover índice ni fondo.
10. **Gestos inválidos descartados:** deltas cero/no finitos y coordenadas no
    finitas no producen desplazamientos ni feedback sonoro.
11. **Feedback de recorrido con reloj monotónico:** rueda y teclas comparten
    una base temporal que no depende de cambios de la hora civil del sistema.
12. **Índice modal también ante clic secundario:** un clic no principal ya no
    puede llegar a controles del cuaderno que están detrás de la hoja modal.

El contador dispone de espacio reservado junto a la lupa. El final visible de
la consulta se calcula por puntos de código para no partir caracteres
suplementarios; el cursor mantiene espacio dentro del cuadro.

## Herramientas musicales — 8

13. **Primera página:** nuevo control `|<` para regresar directamente al inicio.
14. **Última página:** nuevo control `>|` para alcanzar el final sin recorrer
    todas las páginas; ambos cuentan con tooltips y límites de disponibilidad.
15. **Rango visible de acciones:** la cabecera indica página y rango/total de
    herramientas, por ejemplo `2/4 · 4-6/10`.
16. **Foco conservado al navegar:** resize mantiene la acción lógica enfocada,
    no solo la página. Al pasar de página con un control de navegación, ese
    control conserva el foco para continuar la navegación nativa.
17. **Aleatorio sin salir:** cambiarlo mantiene abierta la hoja y refresca su
    estado, sin obligar a volver a entrar en Más.
18. **Repetir sin salir:** el ajuste de repetición también se modifica dentro
    de la hoja, independientemente de Aleatorio.
19. **Estados localizados:** ambos ajustes muestran «Sí/No» o «On/Off» según
    idioma, en lugar de los `ON/OFF` fijos.
20. **Propósito de acciones habilitadas:** Aleatorio, Repetir, localizar pista y
    copiar títulos explican qué hacen mediante la línea de ayuda y el tooltip.
    Copiar aclara que no incluye enlaces ni archivos.

Las explicaciones de indisponibilidad anteriores siguen teniendo prioridad
cuando una operación no se puede realizar. Los constructores de `Action` de
3 y 4 argumentos siguen siendo compatibles con la descripción opcional nueva.
No cambia la comprobación final de disponibilidad al clicar.

## Créditos — 10

21. **Créditos del equipo completos:** nombres y funciones se reparten en
    varias líneas cuando es necesario, sin recortar permanentemente la frase.
22. **Bibliografía legible completa:** las referencias históricas y literarias
    ya no desaparecen al final de tres renglones ajustados con recorte.
23. **Referencias agrupadas:** historia y literatura/vestuario forman párrafos
    separados con separación visual, manteniendo el contenido existente.
24. **Recorrido medido por contenido real:** la altura del registro y el tamaño
    del indicador se calculan con las líneas resultantes, no con 169 píxeles fijos.
25. **Versión con más contraste:** su tinta pasa de alfa 100 a 160; también
    participa del ajuste multilínea si la fuente o el ancho lo requieren.
26. **Plataforma completa:** Minecraft/Forge se pueden leer en varias líneas;
    la tinta es más legible que la anterior de alfa 90.
27. **Progreso personal completo:** los contadores de fichas y objetos no se
    pierden por recorte horizontal; se reparten en líneas centradas.
28. **Acta oficial completa:** el pie del documento también se reparte en
    líneas y usa tinta más visible, sin invadir los botones fijos.
29. **Porcentaje de lectura:** una marca visible entre cabecera y cuerpo
    muestra el avance del recorrido, terminando en 100% al llegar al final.
30. **Resize conserva el párrafo:** cuando cambia el ajuste de líneas se
    mantiene el párrafo y su posición relativa, con límite al nuevo recorrido,
    en lugar de reutilizar ciegamente el desplazamiento en píxeles.

La altura dinámica sigue usando el mismo recorte del cuerpo: cabecera y botones
no se desplazan. El ajuste de palabras conserva puntos de código completos.
Si todo el documento cabe, el recorrido es cero y el estado indica 100%.

## Validación realizada

- **Suite completa local: 262 tests correctos, uno omitido** por falta de
  PowerShell. Gate de publicación e instalador: **7 + 7 correctos**.
- Búsqueda: **453 aserciones** del helper y del renderer real del cuadro con
  dobles de GUI: idiomas, espacios, ausencia de resultados, cola visible de la
  consulta, contador y límites del cursor.
- Cuaderno: continúan **84 geometrías** y **120 casos de scrollbar**; se añaden
  regresiones de rueda, aislamiento del índice, teclado y búsqueda con tildes.
- Créditos: **36 tamaños** de la clase completa y **48 combinaciones nuevas**
  de ancho/alto/idioma/altura de fuente para contenido completo y altura real.
  También se verifica el anclaje al párrafo y 100% al alcanzar el final.
- Herramientas: **1935 aserciones** nuevas de navegación/geometría/foco y
  **11 aserciones** de preferencias en la propia hoja. Continúan las pruebas de
  renombrado, estados deshabilitados, paginación y resize de las tandas previas.
- Después de la suite completa se amplió la prueba del cuaderno para ejecutar
  también el método real de sonido de teclas y comprobar el mismo reloj que
  la rueda. Su suite específica volvió a pasar (3 tests).
- **8/8 sellos espejo**, linter de **94 Java** sin errores (un aviso preexistente).
- La nueva suite de búsqueda queda exigida con Java en ambos workflows.

## Límites de esta entrega

Pruebas con código real y dobles de Minecraft, no una sesión visual/sonora en el
juego ni una compilación Forge nueva. No se ejecutó GitHub Actions ni se publicó
un JAR de esta tanda. No se promete ausencia absoluta de errores. El mínimo
probado de Créditos en esta tanda es 180 × 180; las herramientas incluyen
180 × 160 y la búsqueda sus geometrías propias de papel compacto.

Se preservaron los cambios anteriores del árbol de trabajo. Los logs y runtimes
de prueba locales permanecen fuera de Git en `.cache`.
