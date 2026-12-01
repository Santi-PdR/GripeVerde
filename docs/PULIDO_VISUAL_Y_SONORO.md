# Pulido visual y sonoro del gabinete

Esta tanda responde al pedido de **mejoras de interfaz, efectos y sonidos**, no
reduce el contenido ni modifica el empaquetado del mod.

## Botones

- Los tres estilos compartidos —Diary, tarjetas Green Flu y botones compactos—
  hacen la transición de hover con tiempo transcurrido, en vez de tratar el
  `partialTick` de Minecraft como duración de un frame. El tacto visual no se
  acelera por dibujar más cuadros por segundo.
- El subrayado de los botones Diary se escribe progresivamente de izquierda a
  derecha, conservando los pequeños cortes de tinta del estilo existente.
- Con Movimiento reducido o un mundo abierto, los controles siguen resolviendo
  el hover sin animación. No se cambia el hitbox, el clic ni la navegación.
- Esta tanda no cambia la duración de los sellos de pulsación existentes.

## Fondo procedural existente

Los faroles de gas ahora proyectan un haz cálido que se abre hacia el pavimento,
con bordes suaves y una deriva tenue en el aire húmedo. La intensidad acompaña
la llama y la respuesta al puntero ya existentes. El hierro se pinta por encima
del haz, y el cristal lleva dos reflejos pequeños sin tapar sus travesaños.

Se conserva la ciudad, la lluvia, las nubes, la luna y la composición original.
No hay una imagen de IA ni un fondo sustituto. En ventanas bajas no se añade el
haz; con Movimiento reducido se congela junto al tiempo atmosférico. El fondo
de una partida activa sigue siendo únicamente el velo fijo del diario.

## Biblioteca musical

- Medallón de disco grabado junto a «Suena»: gira durante la reproducción,
  se detiene al pausar y muestra símbolos distintos de pausa y detención.
  Tiene su columna propia, sin pisar el nombre ni los controles de las pistas.
- Movimiento reducido mantiene el disco quieto. Es un indicador del transporte,
  **no** un analizador de audio ni una animación que afirme seguir el ritmo.
- Resultados correctos con banda verde y marca; errores con banda rojiza y signo
  de exclamación. La información no depende solo del color ni de una fuente
  que disponga de símbolos especiales. El mensaje mantiene una sola pasada de
  texto y se ajusta al espacio restante.
- Al completar una importación o recuperación suena el evento de éxito ya
  incluido, distinto del clic. Los errores nuevos tienen aviso discreto.
  No se repiten al renderizar, redimensionar o abrir un error antiguo; cancelar
  no se interpreta como error. Se respetan volumen Interfaz, Maestro y cooldowns.
- El evento compartido de éxito también diferencia la aplicación de idioma de
  un simple clic de navegación. No se añaden atajos ni se toca la confirmación
  de importación.

## Pruebas y límites

Se ejecuta Java real con dobles de Minecraft para comprobar interpolación a
30/60/120/240 FPS, reloj monotónico con origen negativo, pausa de la aplicación,
Movimiento reducido, geometría recortada de los haces, reserva de columna del
disco, estados de reproducción y avisos sin repetición. Se mantienen las pruebas
existentes de layouts y navegación. Estas pruebas **no** equivalen a escuchar
el resultado en un dispositivo ni a una inspección visual dentro de Minecraft.

Resultado local: **253 tests correctos, uno omitido** por falta de PowerShell.
8/8 sellos espejo, linter de 90 Java sin errores (un aviso preexistente), y las
suites del instalador y gate de release correctas (7 + 7). Entre los escenarios
ampliados: 180 estados de haz recortado, 40 de farol completo, 80 layouts de la
biblioteca, 688 aserciones del disco/pausa y 37 casos del gestor de sonidos.

La [CI del commit `3c2ce72`](https://github.com/Santi-PdR/GripeVerde/actions/runs/46770716000)
terminó correctamente: compilación completa, suites Java, instalador Windows y
herramientas musicales incluidas con conversión Vorbis real. El paso de publicar
release quedó omitido por el marcador desactivado. La validación visual y auditiva
dentro de Minecraft sigue pendiente; no se presenta el test de audio nativo como
una escucha de los efectos de interfaz.
