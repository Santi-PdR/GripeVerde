# Reproductor: Mezcla sin locales y estados coherentes

## Investigación previa

Se siguió la ruta completa de los controles de `DiaryMusicLibraryScreen` hacia
`LocalMenuMusic` y la selección del reproductor en `MenuMusic.start/tick`.
También se revisaron las acciones conservadas tras un rebuild, las ayudas de
fila y las suites GUI y de reproducción existentes.

Hallazgos concretos:
- La biblioteca habilitaba controles para una cola Mezcla sin audios locales,
  pero `LocalMenuMusic.selected()` cedía entonces el audio al reproductor Mod
  independiente. Los controles apuntaban a una cola que no poseía el sonido.
- Reintentar en herramientas exigía canciones locales, aunque Mezcla contiene
  también cuatro canciones del mod.
- Localizar una pista que ya no existía limpiaba búsqueda/favoritos igualmente.
- El identificador retenido tras detener reproducción o cambiar a Mod podía
  seguir apareciendo como pista actual en ayudas, cabecera o decoración.
- Los callbacks del transporte confiaban más en el estado del widget que en la
  disponibilidad viva de la cola. Copiar título podía reemplazar el portapapeles
  con un resultado vacío si el estado cambiaba antes de pulsar.

## Cambios de comportamiento

### Música de menús

Mezcla conserva la propiedad de su cola incluso con cero audios locales. Las
cuatro canciones existentes del mod pasan por el mismo reproductor controlado;
no se añade música ni se descarga contenido. Pausa, Anterior, Siguiente y
Reintentar controlan ahora esa reproducción. Quitar la última pista local no
transfiere el sonido a otro reproductor. Mod conserva su ruta independiente y
Local vacío sigue sin introducir canciones del mod.

Se mantiene la mecánica de pausa que ya tenía el proyecto; no se promete una
reanudación con búsqueda al mismo segundo del archivo.

### Controles y lectura

- Transporte y Reintentar comparten disponibilidad: fuente Local/Mezcla y cola
  no vacía. Los callbacks la vuelven a comprobar, incluso si aún no llegó el
  tick que deshabilita el botón. Una descarga no bloquea innecesariamente el
  transporte de una cola válida.
- Reintentar funciona con Mezcla sin locales y no cambia estado ni navegación
  si la cola ya no está disponible.
- El reproductor, la cabecera compacta y el disco grabado dejan de presentar
  una pista eliminada/detenida o de otra fuente como reproducción actual.
- El localizador del reproductor y el de herramientas comparten comprobación.
  Las acciones obsoletas no limpian filtros, borradores ni selecciones.
- Las marcas de fila `>` y `||` respetan fuente y estado actuales. La ayuda
  conserva el título completo y explica que pulsar la pista actual la reproduce
  desde el inicio; no se cambia esa acción a pausa de forma sorpresiva.
- Anterior/Siguiente explican el tamaño de la cola completa y que buscar/filtrar
  no cambia esa cola. Deshabilitados, indican activar Local/Mezcla o añadir una
  pista, en lugar de ofrecer una acción imposible.
- Copiar título actual exige una fuente/pista disponible y texto no vacío tras
  normalizar controles/saltos de línea. Sin título útil no toca el portapapeles
  ni muestra éxito. Sigue admitiendo títulos del mod en Mezcla y títulos locales.

No se cambian fondo, atajos, importación directa ni confirmaciones de borrado.

## Validación

La suite de biblioteca compila la clase completa con dobles GUI y añade siete
escenarios: propiedad de la fuente, callbacks de transporte, localización,
reintento Mezcla, ayudas/marcas de fila, callbacks conservados por ID y copia
segura. Suman **2.675 aserciones** (no se cuentan como mejoras independientes).
Incluyen comprobaciones del render declarado —texto y rectángulos—, no píxeles
ni audio real. Se conservan los 80 layouts y los escenarios anteriores.

`tools/test_local_music.py` compila `LocalMenuMusic` y `MenuMusic` reales con un
motor de sonido doble. Se comprueban cola Mezcla vacía de locales, propiedad,
pausa, vuelta a la pista seleccionada, saltos en ambos sentidos, salto global,
reintento, eliminación de la última local, entrada/salida de mundo y retorno a
Mod. Se exige cero o una instancia activa según el estado, nunca dos.

Validación completa con Java requerido y decodificador Ogg disponible:
**271 tests OK (uno omitido), más 7 de publicación y 7 de instalador**.
Registro: `.cache/transport-full-check.log`. Espejos 8/8 y lint de 95 fuentes
correctos; persiste un aviso previo de reflexión en la compatibilidad opcional.

No se compiló Forge ni se generó otro JAR en esta tanda. La candidata entregada
`candidate-ecd167a3eeb7` no incluye estos cambios ni la tanda posterior de
búsqueda. Sigue pendiente comprobar reproducción, cambios de fuente, textos y
entradas reales dentro de Minecraft.
