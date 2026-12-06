# Selector de idioma: espacio útil y nombres legibles

## Cambios

- Distribución compacta bajo 360 px de ancho o 260 px de alto: márgenes menores,
  cabecera de dos líneas y sin floritura/corners/sello que compitan con la lista.
  En 180×160, el alto de la lista pasa de 16 a 58 px. Ya hay espacio para al menos
  dos filas completas en todos los tamaños probados, sin achicar el paso de 20 px.
- En ventanas amplias se conservan título, subtítulo, frase y decoración originales.
  La selección pendiente, el scroll y la aplicación/cancelación conservan su flujo.
- El indicador temporal de búsqueda o fallo ocupa la segunda línea en compacto,
  ocultando el subtítulo mientras esté visible para que no se superpongan.
- El botón de fuente Unicode se abrevia a `U: ON/OFF` en paneles estrechos y ofrece
  su nombre traducido completo y estado en la ayuda. Listo pierde el icono de
  puerta cuando falta anchura, dejando ese espacio para el rótulo.
- Los nombres largos se ajustan dentro de su columna, sin invadir la bandera ni
  la marca del idioma aplicado. Al pasar el ratón sobre un nombre abreviado se
  muestra el nombre completo; se dibuja la ayuda después de cerrar el render de
  lista y no persiste al sacar el puntero. No cambia la narración completa.
- El código regional opcional solo se dibuja si cabe después del texto realmente
  centrado. Antes se comprobaba contra el comienzo de la columna, pudiendo
  superponer el código con el final del nombre.
- La lengua de la niebla también ajusta su nombre a la columna y deja de pulsar
  con Movimiento reducido (la política compartida incluye los mundos abiertos).
- La caja de «Aplicando idioma» limita su ancho a la ventana y ajusta el mensaje
  antes de centrarlo, en vez de depender de que la fuente siempre sea estrecha.

No hay idiomas eliminados, atajos nuevos, imágenes, cambios de preferencias ni
modificaciones al motor de recarga. Se conserva la identidad procedural del mod.

## Validación

`test_language_layout.py` compila la clase completa contra dobles de GUI, opciones,
recursos, audio y lista. Se incluye con `--require-java` en ambos workflows espejo.
La lista doble reproduce coordenadas básicas, selección y límites del scroll, no
el render/scissor diferido ni la navegación nativa de Minecraft.

- 162 combinaciones bilingües de tamaño, desde 180×160 hasta 854×480, incluidas
  las fronteras 359/360 y 259/260 de la distribución.
- Tres estados de cabecera por tamaño: normal, fallo de recarga y búsqueda
  temporal; comprueba texto dentro de pantalla y sin superposición con la lista.
- Controles dentro del viewport y sin solaparse, ayudas de Unicode y cambio de
  su estado visible, overlay dentro de pantalla, selección pendiente conservada.
- 420 estados de filas con 42 nombres, aplicado/pendiente y cinco anchos; texto
  fuera de las zonas de bandera/marca y sin superponerse al código regional.
- Ayuda del nombre completo y limpieza al salir del área; lengua de la niebla
  estática bajo Movimiento reducido al cambiar el reloj del doble.
- Controles negativos ejecutados: la pantalla anterior falla por altura de lista;
  restituir el cálculo anterior del código regional falla por solapamiento;
  quitar la política de movimiento falla por la pulsación de la lengua oculta.
- Suite local completa: **244 tests OK, uno omitido por falta de PowerShell**.
  Se mantienen los escenarios de recarga/reintento, selección y navegación
  anteriores. Lint sin errores (un aviso preexistente), espejos y gates correctos.

Es evidencia de geometría/primitivas con fuente doble de 9 px y 6 px por carácter,
no una captura ni prueba de todas las fuentes/idiomas/paquetes de recursos. El
resultado de CI Forge de la tanda anterior no valida estos cambios nuevos.
Se envían también las dos tandas pendientes de biblioteca y editor de nombres
para una nueva compilación; no se solicita una release ni se genera un JAR local.
