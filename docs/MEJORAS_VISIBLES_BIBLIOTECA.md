# Biblioteca: mejoras visibles de navegación y reproducción

Esta tanda prioriza cambios que se pueden usar, no un recuento de guardas internas.
No cambia el importador, proveedores, archivos musicales, orden persistido ni los
modos Mod/Local/Mezcla. No añade descargas, dependencias ni requisitos al jugador.

## Ocho mejoras de uso

1. **Franja de reproducción con acceso directo.** En paneles de al menos 220 px
   de alto hay una fila separada con estado, origen Mod/Local, tiempo transcurrido
   y título. Pulsarla encuentra la pista local actual aunque esté en otra página
   o fuera de los filtros. No cambia ni reinicia su reproducción. Los títulos
   largos permanecen disponibles completos en la ayuda al pasar el cursor.
   En ventanas bajas no se fuerza una fila adicional: se conserva el espacio de
   la lista y la información está en la ayuda del botón de reproducción.
2. **Búsqueda por varias palabras en cualquier orden.** `café música` encuentra
   `Música del Café`; se siguen ignorando mayúsculas y acentos. Todas las palabras
   deben aparecer en el título; se admiten espacios Unicode. No busca enlaces ni
   IDs internos y no cambia el orden de reproducción.
3. **Salir de una vista vacía en un clic.** El botón X limpia tanto la búsqueda
   como «solo favoritos», conservando el enlace pendiente y el orden elegido.
4. **Control por botones.** Los atajos de la tanda inicial fueron retirados a
   petición del usuario. Busca haciendo clic en el campo y usa X o los botones
   de reproducción/paginación. No hay Ctrl+F, Ctrl+L ni Alt+flechas propios de la
   biblioteca; se conserva la edición de texto nativa y Escape normal para volver.
5. **Contexto conservado al redimensionar.** Se mantiene visible la pista que
   encabezaba la página anterior, incluso si cambia el número de filas o aparece
   la franja nueva. Cursor y ambos extremos de selección se restauran en enlace
   y búsqueda. No se exige que esa pista siga siendo exactamente la primera fila.
6. **Pausa/Reanudar sin ambigüedad.** El botón ya no llama «Parar/Stop» a una pausa.
   La franja y la fila (`||`) mantienen identificable la selección pausada, sin
   inventar un tiempo `0:00` cuando no hay reproducción activa.
7. **Mezcla sin canciones importadas.** Los controles se habilitan según la cola
   real, que puede contener música integrada aunque la lista local esté vacía.
   En modo Mod el transporte local sigue deshabilitado: esa reproducción tiene
   otro propietario y la franja lo explica en vez de atribuirse su estado.
8. **Controles con contexto.** Ayuda de paginación con página actual/total,
   anterior/siguiente por botones, eliminación identificada y filtro de favoritos
   con estado y cantidad. La información de reproducción se actualiza sin
   reconstruir widgets cada tick ni recrear el tooltip si su texto no cambia.

La franja usa el componente DiaryButton y el ajuste de texto existente: no se
promete mostrar un título largo completo dentro de una ventana muy estrecha.
El borrado mantiene su confirmación de seguridad existente; importar sigue siendo
directo al pulsar Añadir/Enter, nunca por escribir o enfocar un campo.

## Corrección posterior: cambios realmente visibles

Ver [fondo original conservado y retirada de atajos](FONDO_VISIBLE_Y_SIN_ATAJOS.md).
Los resultados de CI y el hash de abajo corresponden **a la tanda original**,
no a la retirada de atajos. La ilustración fue retirada a petición del usuario.

## Pruebas de la tanda original

- Se amplió `test_music_library_screen.py`: las **80 geometrías existentes**
  siguen pasando (180–854 px de ancho, 160–480 de alto), con límites, controles
  sin solapamiento, paginación, importación, progreso, confirmación y herramientas.
- Seis flujos nuevos, **31 aserciones**: búsqueda, filtros, atajos/selección,
  reproductor y pausa, anclaje al redimensionar y cola Mezcla sin locales.
- La pantalla y `MusicLibraryView` son las clases reales; biblioteca/GUI/audio son
  dobles de prueba. Las fuentes anteriores fallan los seis flujos (incluida la
  ausencia de la nueva franja); no es prueba de escucha ni captura visual.
- Suite local completa: **233 tests, OK, uno omitido** (fixtures PowerShell).
  Las comprobaciones adicionales del gate/instalador y los 22 Ogg siguen pasando.
  Después del último ajuste de etiquetas/marcador, la suite específica completa
  de biblioteca se repitió con éxito.
- Java 17 + ECJ 3.32.0 locales mediante el adaptador de compilador ya documentado.
  Herramientas en `.cache/` ignorado, no incorporadas al JAR.

## CI completa aprobada

Código `3675c7f62b22116c43bb7b21085e145d8584cfe7`:
[run 46346924967](https://github.com/Santi-PdR/GripeVerde/actions/runs/46346924967).

- Forge/Java 17 y suites obligatorias aprobadas, incluidos los seis nuevos flujos
  de uso y las 80 geometrías de biblioteca.
- Instalador en PowerShell/Windows aprobado.
- Runtime embebido Windows probado desde el JAR real, con conversión offline.
- JAR `gripeverde-0.401.0.jar`: **157424963 bytes**, SHA-256
  `793201113130cbbad71e297ec4b043beb1524e0c03ceec4c608a12d78ac52e71`.
- Artifact `GripeVerde-jar`, ID **15345355616**. No se creó otra release, no se
  sobrescribió la estable y no se cambió el instalador a un candidato nuevo.

Verificación visual y escucha en el modpack real pendientes. La validación
simulada de geometría/estado no sustituye usar fuentes y audio reales en el juego.
