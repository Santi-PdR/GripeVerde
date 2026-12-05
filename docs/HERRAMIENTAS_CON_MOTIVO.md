# Herramientas musicales: motivos visibles de disponibilidad

## Investigación previa

Se revisaron `DiaryMusicToolsScreen.updateControls`, su paginación y las ocho
acciones creadas por `DiaryMusicLibraryScreen.showTools`, junto con las pruebas
existentes de etiquetas reactivas, seguridad al clicar y geometría compacta.

La hoja ya deshabilitaba correctamente las operaciones, pero solo conservaba el
nombre de la acción en el tooltip. No explicaba si había una importación en
curso, una biblioteca llena o ninguna pista local actual. Era la prioridad 3 de
`AUDITORIA_MEJORAS_NOTABLES.md`.

## Cambios visibles

Se reserva una línea de ayuda sobre los controles inferiores de la hoja de
herramientas. La prioridad es puntero sobre una acción, foco de teclado y, en su
ausencia, primera acción deshabilitada de la página. Las acciones deshabilitadas
usan texto en tinta roja, además de describir el motivo con palabras; las
habilitadas muestran su etiqueta. Sin un destino concreto se invita a elegir
una herramienta. La hoja vacía conserva su explicación anterior.

Los motivos configurados en la biblioteca son:

| Acción | Motivo cuando no está disponible |
| --- | --- |
| Aleatorio / repetir pista | Esperar a que termine la operación en curso |
| Ir a la pista actual | No hay una pista local actual, incluida reproducción del mod |
| Copiar títulos de esta vista | No hay títulos en la vista |
| Reintentar reproducción | Activar Local/Mezcla o añadir/recuperar una pista local |
| Recuperar audios | Operación en curso, biblioteca llena (40 pistas), o ningún audio recuperable |

Los tooltips conservan el nombre completo de la acción y agregan el motivo sin
recortarlo manualmente. El texto dentro de la hoja se ajusta a su ancho.
La disponibilidad y su explicación se refrescan con los ticks existentes sin
reconstruir la pantalla ni depender de que cambie la etiqueta.

Para dejar espacio real a la ayuda se muestran menos filas por página en
algunas alturas; se conservan todas las acciones mediante paginación. El resize
mantiene el anclaje lógico existente. La rueda no se captura sobre la línea de
ayuda ni sobre el pie.

No hay ventanas, combinaciones de teclas, sonidos o imágenes nuevos. El editor
de nombres conserva sus mensajes y distribución. La nueva propiedad opcional
`unavailable` de `Action` mantiene un constructor compatible de tres argumentos:
las acciones sin motivo específico continúan mostrando su etiqueta.

## Seguridad

El motivo es informativo y no habilita ninguna operación. Al clicar se sigue
comprobando el predicado actual, incluso si cambia después del último tick. Una
acción deshabilitada no se ejecuta por tener tooltip o estar bajo el puntero.
Mostrar ayuda no importa, elimina ni recupera archivos automáticamente.

## Verificación

- Suite completa local: **261 tests correctos, uno omitido** por falta de
  PowerShell; gate de publicación e instalador: **7 + 7 correctos**.
- Dos escenarios nuevos ejecutados por el harness Java de las clases reales:
  **1400 aserciones** para ayuda/foco/puntero/geometría/estado reactivo y
  **19 aserciones** sobre los motivos de las acciones reales de la biblioteca.
- Matriz de ayuda: español/inglés, cinco anchos y cinco alturas, incluidos
  180 × 160. Se comprueba ausencia de texto fuera de pantalla y de superposición
  con controles, así como prioridad del puntero sobre foco, actualización del
  motivo sin cambiar la etiqueta y retorno a una acción válida.
- Siguen pasando 288 aserciones de anclaje de paginación al resize, 600 de
  cabeceras y contadores, 6300 del editor de nombres, y los casos anteriores de
  etiquetas estables, estado de biblioteca, importación y borrado.
- 8/8 sellos espejo y linter de 93 Java sin errores (un aviso preexistente).

Las pruebas usan dobles de Minecraft: no acreditan píxeles del juego, interacción
real del narrador ni una compilación Forge. No se publicó un nuevo JAR. Este es
otro lote del pedido amplio, no 500 mejoras terminadas.
