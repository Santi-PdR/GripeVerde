# Confirmaciones: intención, salida y espera visible

## Interfaz y sonido

- Las eliminaciones de servidor guardado y de audio local usan el estilo
  `DANGER` del botón de aceptar: tinta roja en vez de la acción principal normal.
- Las confirmaciones genéricas conservan el estilo primario. Aceptar la ayuda,
  consultar el almacenamiento o confirmar la salida del servidor ya no reproduce
  el efecto de destrucción, incrementa su contador ni desbloquea sus recuerdos.
- La nota sobre el gabinete y lo destruido solo aparece en confirmaciones
  explícitamente destructivas, nunca en las ventanas de ayuda.
- Las pantallas siguen teniendo exactamente dos botones. No se añaden atajos,
  nuevos sonidos, imágenes ni confirmaciones al importar música.

## Espera de seguridad

`setDelay(ticks)` protege exclusivamente la aceptación. Cancelar permanece
habilitado con ratón, Espacio o Enter cuando tiene el foco, además de Escape.
Sin foco en Cancelar, Enter sigue bloqueado durante la espera y no acepta nada.

Un filete de tinta de un píxel crece dentro del borde inferior del botón de
aceptación mientras espera. No tapa la etiqueta, no parpadea, no añade movimiento
perpetuo ni continúa cuando el botón está listo. Usa los ticks existentes; no
introduce un temporizador nuevo. El progreso y el tiempo restante sobreviven al
redimensionado. No se agrega ninguna espera a pantallas que antes no la tenían.

La protección contra callbacks repetidos y reentrantes se conserva. Después de
resolver la decisión, ambos botones permanecen bloqueados incluso al reconstruir
la pantalla.

## API interna

Los constructores existentes de `DiaryConfirmScreen` pasan a ser genéricos y no
destructivos. Para un borrado real se usa el overload con el último argumento
`boolean destructive`, establecido a `true`. No se infiere la intención a partir
de etiquetas traducidas. Las dos llamadas de borrado del mod declaran esa
intención; ayuda, almacenamiento y desconexión no lo hacen.

## Comprobaciones realizadas

- Suite completa local: **255 tests correctos, uno omitido** por falta de
  PowerShell. Gate de publicación e instalador: 7 + 7 correctos.
- Confirmaciones: **37 escenarios Java ejecutados**, incluidos los 30 anteriores,
  intención genérica, etiquetas personalizadas, estilo de peligro, cancelación
  durante la espera y geometría del filete en tres anchos con resize.
- Biblioteca musical: 80 layouts y escenarios de borrado; mantiene la
  confirmación de seguridad y comprueba la intención destructiva explícita.
- Pausa: 19 escenarios de ciclo de vida/entrada y 5334 geometrías correctos.
- Validación de espejos y linter incluidas en `tools/check-local.sh`.

Las pruebas usan dobles de Minecraft y el código real de las pantallas. No son
una revisión visual/sonora en Minecraft ni una compilación Forge completa. Esta
tanda no publica ni reemplaza ningún JAR. Se preservó el resto de cambios que ya
estaban presentes en el árbol de trabajo al comenzar.
