# Tanda de 50 cambios: herramientas y biblioteca musical

Son 50 cambios de experiencia, ayudas y correcciones concretas, de distinto
tamaño; no 50 pantallas nuevas ni una afirmación de ausencia total de errores.
El inventario cuenta solo esta tanda. El fondo procedural, la importación sin
confirmación adicional y la confirmación de borrado se conservan. No se añaden
combinaciones de teclas ni descargas automáticas.

## Herramientas: búsqueda y disponibilidad (1–17)

La barra de búsqueda aparece en hojas con más de ocho acciones, incluida la
hoja principal de biblioteca, que ahora tiene doce. Las hojas cortas mantienen
su acceso directo sin perder espacio en un buscador innecesario.

1. Campo visible para encontrar herramientas por nombre.
2. Coincidencias sin depender de mayúsculas ni tildes.
3. Consultas de varias palabras, en cualquier orden, incluyendo espacios Unicode.
4. Búsqueda también en la descripción de lo que hace una acción.
5. Búsqueda en el motivo de bloqueo para encontrar acciones temporalmente deshabilitadas.
6. Filtro pulsable «Solo disponibles» con su estado explicado en el tooltip.
7. Botón X que limpia conjuntamente consulta y filtro de disponibilidad.
8. El filtro de disponibilidad se actualiza cuando cambia el estado de una operación.
9. Las coincidencias se actualizan si cambia la descripción o el motivo de una herramienta.
10. Mensaje de «Sin coincidencias» distinto de una hoja que no tiene herramientas.
11. El indicador de resultados filtrados conserva también el total original entre paréntesis.
12. La consulta sobrevive a los cambios de página.
13. El cursor y la selección del buscador sobreviven al reconstruir la ventana.
14. El buscador conserva su foco tras reconstruirse, para continuar escribiendo.
15. La rueda sobre el buscador no pasa de página accidentalmente.
16. Cambiar los filtros vuelve a la primera página y evita páginas vacías fuera de rango.
17. El tooltip del filtro indica cuántas herramientas están disponibles del total y se actualiza en vivo.

## Editor de nombres (18–32)

Las ayudas adicionales ceden su espacio en ventanas bajas: restaurar/recortar
requieren una hoja de 196 px; la vista del original, 236 px; los tres botones de
portapapeles/selección, 248 px. El campo, validación, Guardar y Cancelar siguen
disponibles en el diseño compacto.

18. Botón para restaurar el título original sin guardar ni cerrar.
19. Botón para quitar espacios exteriores, incluidos los Unicode, sin alterar espacios interiores.
20. Contador de caracteres todavía disponibles, medido en puntos de código.
21. Aviso visible de espacios en los extremos del borrador.
22. Vista del título original para compararlo con el nuevo; también completo en el tooltip de restauración.
23. Estado «Sin cambios» cuando el borrador coincide con el original.
24. Rechazo de nombres multilínea o con controles invisibles, con explicación junto al campo y en Guardar.
25. Error visible si el callback de guardado falla, en lugar de abandonar la hoja con una excepción.
26. Posibilidad de reintentar tras ese fallo sin perder el borrador ni dejar Guardar bloqueado.
27. El error de guardado se retira al editar de nuevo el borrador.
28. Un nombre inicial nulo abre un editor vacío utilizable, en lugar de provocar un fallo.
29. Salida etiquetada «Cancelar», que distingue descartar de guardar, sin pedir confirmación extra.
30. Botón «Seleccionar» para seleccionar todo el título sin una combinación de teclas.
31. Botón «Pegar» explícito: no lee el portapapeles al abrir/renderizar; rechaza textos excesivos sin truncar ni perder el borrador y explica los fallos de acceso.
32. Botón «Copiar» del título original completo, sin modificar el borrador y con resultado visible.

## Biblioteca y acciones por pista (33–50)

El botón **…** de cada fila abre ahora sus acciones. Para editar el nombre se
elige «Cambiar nombre local». La X de eliminar sigue separada y mantiene su
confirmación destructiva. No se añade eliminación al menú de acciones.

33. Hoja de acciones de pista, identificada por el título de la canción.
34. Acción de reproducir esa pista y regresar a la biblioteca.
35. Acceso a renombrar desde la hoja, tomando el título vigente en ese momento.
36. Favorito con etiqueta actualizada dentro de la hoja, sin salir de ella.
37. Copia individual del título en texto plano, eliminando saltos de línea y sin copiar enlaces ni archivos.
38. Acción para encontrar cualquier pista en la biblioteca, limpiando filtros y mostrando su página.
39. Ficha informativa de una salida: título completo, ID, favorito, posición de importación, estado de reproducción y aclaración sobre los archivos.
40. Tooltip de la estrella que identifica la canción y si se va a marcar o quitar.
41. Tooltip de eliminación que identifica la canción afectada.
42. Tooltip de … que identifica la canción cuyas acciones se abrirán.
43. Revalidación de reproducción al pulsar una fila obsoleta: no actúa si la pista desapareció o hay otra operación.
44. Revalidación equivalente para el cambio de favorito desde una fila obsoleta.
45. El editor de pista revalida su existencia y la operación en curso justo al guardar; no renombra una pista desaparecida ni pierde el borrador ante el rechazo.
46. Aviso de título copiado y de fallo del portapapeles en la biblioteca, sin afirmar éxito si falla.
47. Herramienta «Primera página de canciones», conservando filtros y con motivo visible en el límite.
48. Herramienta «Última página de canciones», conservando filtros y con motivo visible en el límite.
49. Copia del título actual tanto para música local como del mod, disponible también en pausa.
50. Resumen informativo de la vista: cantidad, consulta, favoritos, orden, página y aclaración de que filtrar no cambia la cola.

## Pruebas y límites

`tools/test_music_library_screen.py --require-java` compila las dos clases de
pantalla completas con dobles de Minecraft/GUI/biblioteca. Conserva los
escenarios anteriores y añade cuatro grupos ejecutables:

- `tools_search50`: 50 combinaciones de idioma, ancho y alto; **3440 aserciones**.
- `rename_helpers50`: 40 combinaciones de idioma/tamaño más fallos/reintentos,
  Unicode y portapapeles; **4745 aserciones**.
- `track_tools50`: acciones, datos vigentes, favoritos, errores y pistas obsoletas
  en ambos idiomas; **42 aserciones**.
- `view_tools50`: extremos, copia y resumen en ambos idiomas; **16 aserciones**.

Son **8243 aserciones nuevas**; no se cuentan como mejoras. Las pruebas también
mantienen los controles de solapamientos, límites, importación directa,
confirmación de borrado, edición Unicode y navegación anteriores.

Suite completa local: 264 tests correctos con uno omitido (PowerShell), más
7 de publicación y 7 del instalador. Comprobación de espejos 8/8 y lint de los
94 archivos Java sin errores, con el aviso preexistente de reflexión en
`DarkestHoursSoundCompat`.

**No se ha compilado Forge ni generado/publicado un JAR nuevo.** Los dobles
comprueban comportamiento y geometría, no píxeles, sonido real o interacción
real dentro de Minecraft. Esa revisión sigue pendiente. Esta tanda tampoco
completa por sí sola el objetivo anterior de unas 500 mejoras.
