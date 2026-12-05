# Tanda de 30: La casa y lectura de Créditos

Esta tanda continúa la anterior sin volver a contar sus cambios de biblioteca.
Son controles, ayudas y funciones de distinto tamaño. No son 30 pantallas nuevas
ni una garantía de ausencia de errores. No se sustituye el fondo procedural, se
importan canciones como antes y no se añaden combinaciones de teclas.

## La casa: 16 cambios

Acceso desde el botón **…** de la cabecera, también con ventana estrecha. Las
acciones utilizan la hoja de herramientas existente, con su búsqueda y motivos
de disponibilidad. Reutilizar esa hoja no se vuelve a contar como mejora.

1. Acceso a ajustes rápidos desde la cabecera, reservando espacio para que el título no lo invada.
2. Perfil tranquilo: música 18%, ambiente 25%, interfaz 35%; conserva interruptores y efectos.
3. Perfil de lectura cómoda: activa menos movimiento y sin destellos, sin reiniciar ni modificar los canales de audio que ya estaban configurados.
4. Perfil solo ambiente: música apagada y ambiente encendido, conservando ganancias.
5. Perfil solo música: música encendida y ambiente apagado, conservando ganancias.
6. Silenciar música y ambiente sin silenciar botones ni el audio de la partida.
7. Silenciar solo la interfaz sin cambiar música ni ambiente.
8. Deshacer el último perfil: restaura ganancias, interruptores y efectos anteriores; el estado sobrevive al resize dentro de la misma visita.
9. Resumen informativo de ganancias, canales y comodidad visual vigentes.
10. Muestra explícita del sonido de interfaz al volumen configurado.
11. Muestra explícita de aviso.
12. Muestra explícita de paso de página.
13. Muestra explícita de alerta, sin provocar una operación fallida real.
14. Las cuatro muestras se deshabilitan si la interfaz está al 0%, explicando cómo recuperarla; no fuerzan el volumen para hacerse oír.
15. Ayuda «Por qué no suena»: distingue canales, ganancias y controles de Minecraft, sin culpar automáticamente a una descarga o al dispositivo.
16. Ayuda específica de movimiento y destellos: explica el perfil de lectura y su alcance local.

Los perfiles se aplican y guardan al pulsarlos, no requieren confirmación. No
modifican las preferencias de portada/pausa, la biblioteca ni el servidor. No
habilitan efectos que el usuario había reducido, salvo que se restaure mediante
Deshacer su propio estado anterior. Los perfiles de audio conservan esas
preferencias visuales. El perfil tranquilo no enciende canales apagados.

Deshacer conserva una sola instantánea por pantalla: otra aplicación sustituye
la anterior. No es un historial entre sesiones ni deshace cambios externos. Las
muestras siguen sujetas al volumen/categorías y limitadores normales de sonidos;
la prueba no asegura que un dispositivo real vaya a reproducirlas.

## Créditos: 14 cambios

17. Índice accesible desde **…**, sin añadir atajos ni desplazar los botones del pie.
18. Salto a equipo y autoría.
19. Salto a fuentes del cuaderno.
20. Salto a referencias históricas.
21. Salto a literatura y vestuario.
22. Salto a progreso del archivo.
23. Acción pulsable de inicio del documento, deshabilitada en el límite.
24. Acción pulsable de final del documento, deshabilitada en el límite.
25. Navegación al párrafo anterior.
26. Navegación al párrafo siguiente, sin avanzar fuera del documento.
27. Guardar la posición de lectura con un marcador y resultado visible.
28. Volver al marcador tras navegar o cambiar tamaño/idioma: conserva párrafo y fracción, no una coordenada de pantalla obsoleta.
29. Borrar el marcador sin borrar texto ni progreso del archivo.
30. Copiar el documento completo en texto plano, con párrafos y resultado visible; fallo de portapapeles explicado sin afirmar éxito.

Los saltos se limitan al scroll posible. En una ventana alta las últimas
secciones pueden aparecer más abajo de la primera línea, pero dentro del cuerpo
visible. El marcador pertenece a esta visita a Créditos, no se guarda en disco.
Copiar nunca se ejecuta al abrir/renderizar ni abre enlaces. Las herramientas de
lectura regresan a la misma instancia de Créditos conservando sus datos.

## Investigación y validación

Se revisaron los layouts y eventos de `DiaryHouseScreen` y `DiaryCreditsScreen`,
la persistencia y cachés de `MenuMusic`/`MenuAmbience`, los métodos de `UiSounds`
y el contrato de acciones de `DiaryMusicToolsScreen` antes de integrarlos.
Especial cuidado con no volver a iniciar la música al aplicar lectura cómoda,
restaurar ganancias antes de habilitar canales y reservar la cabecera en anchos
pequeños.

- `tools/test_house_credits_tools.py --require-java`: compila ambas clases de
  pantalla reales con dobles de GUI, configuración, audio y hoja de acciones;
  **336 combinaciones de perfil/lectura**, **66 208 aserciones**. Cubre perfiles,
  conservación de otras preferencias, deshacer, secuencias, muestras silenciadas,
  fallos de audio/portapapeles, índice, límites, marcador tras resize/idioma,
  copia y geometría con fuentes de 9/12 px.
- `tools/test_house_layout.py --require-java`: **200 ventanas bilingües**, ambas
  páginas estrechas, persistencia y solapamientos. Sus dobles se actualizaron
  para los nuevos accesos de información y acciones.
- `tools/test_public_candidate.py --require-java`: 4 tests correctos; conserva
  Créditos en 36 tamaños, 48 combinaciones de lectura y Casa en 66 tamaños.
- Nueva prueba incorporada a los dos workflows espejo.
- Suite completa local: **265 tests correctos, uno omitido por PowerShell**,
  más **7 de publicación** y **7 del instalador**. Espejos 8/8 y lint de 94
  archivos Java sin errores; permanece el aviso previo de reflexión en
  `DarkestHoursSoundCompat`.

Las pruebas con dobles no sustituyen una compilación Forge ni una revisión de
píxeles, sonidos y ratón dentro de Minecraft. **No se ha generado ni publicado
un JAR nuevo con esta tanda.** Tampoco se afirma haber completado el objetivo
anterior de unas 500 mejoras.
