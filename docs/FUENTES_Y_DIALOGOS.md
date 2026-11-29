# Texto sobre papel y diálogos

## Corrección solicitada

La captura del usuario muestra el párrafo de «Descargar audio local» con un
contorno oscuro que parece negrita duplicada y la nota «El gabinete recuerda
lo que destruyes» parcialmente tapada por Sí/No. Además, no debe pedirse una
segunda confirmación al añadir una canción.

## Cambios

- `DiaryConfirmScreen` ya no usa `MultiLineLabel.renderCentered`, cuyo camino
  vanilla incluye sombra. Parte el mensaje sin estilos heredados y dibuja cada
  línea con `drawString(..., false)`, igual que los rótulos del resto del mod.
- Las descripciones de packs usan `renderLeftAlignedNoShadow` y texto plano.
  Se conserva su límite de dos líneas, el recorte nativo y la caché acotada.
- La auditoría de los otros `drawString` propios no encontró sobrecargas de cinco
  argumentos con sombra implícita ni llamadas con sombra `true`. Una regresión
  estática protege los caminos de texto de la interfaz propia.
- La tipografía de Minecraft/recurso seleccionado se conserva; no se instala
  otra fuente ni se altera el renderizado de chat, tooltips o mods externos.
- El título, el registro, el cuerpo, la nota inferior y los botones tienen zonas
  separadas. En paneles compactos se omite el registro y, si no cabe, la nota.
- El cuerpo solo dibuja líneas completas dentro de su recorte. El mensaje se
  envuelve de nuevo al redimensionar, con caché entre cuadros. Mensajes largos
  tienen barra y rueda, Page Up/Page Down y Home/End para llegar a ambas puntas.
  Desplazarse no acepta ni cancela el diálogo; Enter/Escape y las protecciones
  de repetición/delay conservan su comportamiento.
- Añadir/Enter en la biblioteca inicia una importación directamente. Pegar un
  enlace, renderizar o abrir la biblioteca no inicia descargas por sí mismo.
  La confirmación de **borrar** una pista permanece; no se retira la protección
  de acciones destructivas de mundos/servidores/packs.

## Validación

- `tools/test_confirm_screen.py`: clase real con dobles GUI, decisiones y audio;
  incluye geometría con textos largos, cinco anchos, cinco altos, dos alturas de
  letra y nota activada/desactivada (**100 combinaciones**), texto sin sombra,
  recorte equilibrado y acceso al principio/final del mensaje.
- `tools/test_music_library_screen.py`: 80 tamaños de biblioteca, importación
  directa por botón/Enter sin cambiar de pantalla, bloqueo durante guardados y
  confirmación/cancelación de borrado.
- Las suites de packs y lint conservan controles de recorte, compatibilidad,
  anclaje de filas y caché, con el camino de texto sin sombra.

Estas suites y Forge/Java pasaron en [CI 46286733937](https://github.com/Santi-PdR/GripeVerde/actions/runs/46286733937),
código `5d05cbfb426febdc78d0c03c010ffb6889482a4d`. La candidata y su SHA-256
están en [CANDIDATA_PUBLICA.md](CANDIDATA_PUBLICA.md); el helper de instalación
se fija al artefacto vigente indicado allí, no a una build sin verificar.

Estas comprobaciones verifican llamadas de render y geometría con dobles. No son
una comparación de píxeles ni una prueba de la fuente/escala del modpack real.
Queda comprobar en Minecraft los diálogos restantes, el aviso del gabinete tras
varios borrados y los textos de packs con la escala GUI y los recursos del usuario.
