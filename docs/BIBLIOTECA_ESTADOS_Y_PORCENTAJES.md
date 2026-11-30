# Biblioteca: estados claros y porcentajes legibles

## Cambios de esta tanda

1. La cabecera reserva espacio a la derecha para la página actual/total. Ya no
   depende del espacio que deje el título o la información de reproducción.
2. Si una búsqueda o el filtro de favoritos no encuentra pistas, aparece un
   botón **Limpiar filtros** en la lista. Limpia ambos filtros, sin borrar audio,
   sin alterar el orden de reproducción y conservando el enlace escrito.
3. Una biblioteca sin canciones ofrece **Añadir canción**: enfoca el campo de
   enlace. No descarga nada por sí sola ni abre un diálogo. La descarga sigue
   requiriendo Añadir o Enter en el campo; se desactiva esta invitación mientras
   la biblioteca está ocupada.
4. La ayuda del selector Mod/Local/Mezcla explica la fuente actual y cuál se
   seleccionará con el siguiente clic.
5. La ayuda de ordenación muestra el criterio actual (importación, título A-Z o
   recientes), no solo una enumeración de los tres criterios posibles.
6. Las ayudas de Añadir/Cancelar y Pausar/Reanudar describen la acción efectiva.
   Las ayudas del modo y la importación solo se reconstruyen al cambiar de
   estado; la del reproductor contempla también si puede localizarse la pista.
7. La barra de importación indeterminada permanece estática con Movimiento
   reducido, incluida la política de un mundo abierto. Los porcentajes reales
   siguen actualizándose: no se fabrica avance durante conexión/conversión.
8. El pintor compartido de los tres sliders conserva el porcentaje numérico al
   abreviar un nombre largo: prima el valor frente al nombre. Si no cabe ni el
   porcentaje completo, no dibuja un número parcial que parezca otro valor.
   No modifica el mensaje completo usado para narración, la altura reservada
   a la fuente, el arrastre ni los callbacks de volumen/guardado.

El recorte especial solo reconoce un sufijo final de dígitos y `%`; los demás
rótulos siguen usando el ajuste normal. El mensaje completo permanece intacto.
No hay canciones nuevas, imágenes, atajos ni cambio del formato de preferencias.

## Pruebas

- Suite local completa: **243 tests OK, uno omitido** por falta de PowerShell;
  verificadores de espejos, lint y gates estáticos también correctos.
- Biblioteca compilada completa contra dobles GUI/audio: los 80 tamaños
  anteriores, más 320 estados vacíos/filtrados bilingües entre 180×160 y 854×480,
  con límites y solapamientos de widgets y cabeceras.
- Estados de controles/ayudas, número de página con 40 combinaciones
  bilingües de tamaño, borradores conservados y acciones sin importación ni
  borrado colaterales. La comparación de primitivas verifica que la barra sin
  porcentaje no se mueve bajo Movimiento reducido.
- Pintor y tres clases reales de sliders: siguen pasando las 10.584 geometrías
  previas; 120 casos adicionales de rótulos estrechos con 0%, 9%, 50%, 100% y
  125%, sin salida de límites ni modificación de la narración.
- Controles negativos: el pintor anterior falla los nuevos casos de porcentaje;
  retirar la política de Movimiento reducido hace fallar la prueba de la barra.
- La ejecución anterior de CI `46509657756` del commit `8f47ac9` terminó con
  build, instalador candidato Windows y runtime incluido Windows correctos.
  Ese resultado no valida los cambios nuevos de este documento.

Son comprobaciones de primitivas y callbacks con dobles, no capturas, escucha
ni mediciones de FPS. Esta tanda todavía requiere la compilación Forge nueva
para verificar su integración, además de una prueba visual en Minecraft.
