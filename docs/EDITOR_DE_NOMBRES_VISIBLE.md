# Editor de nombres: validación visible

La hoja de renombrado de música muestra el estado debajo del botón de guardar,
sin depender de que el usuario encuentre el tooltip de un control deshabilitado:

- «Escribe un nombre» cuando el campo está vacío o solo contiene espacios.
- «Sobran N caracteres» cuando supera los 120 puntos de código admitidos.
- «Listo para guardar» cuando el nombre es válido.

El texto usa tinta roja para los errores y verde para el estado válido. El
significado también se expresa con palabras, no solo mediante el color. El
contador existente sigue mostrando longitud / 120. Los caracteres suplementarios,
como los emojis musicales, siguen contando como un punto de código, no como dos
unidades UTF-16.

El botón de guardar usa ahora la variante primaria de DiaryButton. Volver y las
herramientas conservan su estilo secundario. Una segunda línea aclara «Solo cambia
el título local»: editar un nombre no renombra el archivo original ni vuelve a
descargar el audio. No se modifica la política de guardado ni se añade una nueva
confirmación, atajo, espera o efecto sonoro.

Los mensajes se ajustan al ancho de la hoja sin sombra y se mantienen separados
del campo y los botones. Se conserva el borrador y la selección al redimensionar;
Volver sigue sin guardar.

## Comprobaciones

- 255 tests locales correctos, uno omitido por falta de PowerShell.
- Gate de release e instalador: 7 + 7 correctos.
- Nueva matriz Java: 6300 aserciones, combinando dos idiomas, cinco anchos, cinco
  alturas y seis borradores (vacío, espacios, válido, 120 emojis y dos excesos).
- Comprueba contenido de los avisos, estado/estilo de Guardar, límites de pantalla,
  ausencia de superposiciones con controles y que renderizar no guarde nada.
- Continúan pasando los escenarios de selección, resize y guardado Unicode.
- 8/8 sellos espejo; linter de 92 Java sin errores, un aviso preexistente.

Las pruebas ejecutan el código real con dobles de Minecraft. No se ha realizado
una revisión visual en el juego ni una nueva compilación Forge de esta tanda.
No se ha publicado ni reemplazado ningún JAR.
