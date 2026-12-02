# Registros: selección y estados de red

Tanda de interfaz posterior al JAR `candidate-cdb2649`. No cambia el fondo,
las canciones, la conexión a servidores ni los datos de los mundos.

## Selección y hover

- Mundos y servidores seleccionados llevan esquinas de tinta, además de sus
  marcas anteriores. Una selección sigue siendo reconocible sin el puntero.
- Las esquinas pertenecen a la fila lógica: al hacer scroll no saltan al borde
  del viewport. El adorno se recorta al área visible y no invade otras filas.
- El hover de servidores usa una sombra de papel y un filete inferior más claro
  de identificar; no dibuja las esquinas de selección. Solo aparece dentro de
  la columna de la fila, no sobre sus márgenes externos.
- Se mantiene la seguridad del selector de mundos: un clic selecciona, no abre
  mundos mediante las viejas zonas nativas invisibles. No se añaden atajos.

## Servidores

Un indicador de 12 × 9 píxeles acompaña al estado textual cuando hay espacio:

- Tres puntos: consulta pendiente, sin animación de parpadeo.
- Cruz: sin conexión.
- Exclamación: protocolo incompatible.
- Una a cuatro barras: respuesta de 600 ms o más, menos de 600 ms, menos de
  300 ms o menos de 150 ms, respectivamente.

Los símbolos usan el ping ya obtenido por Minecraft; no hacen consultas nuevas.
En filas estrechas se omite el icono antes de quitar espacio al nombre. Las
formas y las etiquetas evitan depender solo del color.

El estado prueba formas legibles antes de recortar: primero texto completo,
después recuento + latencia y finalmente el resultado de conexión. Una cifra de
jugadores nunca desplaza el aviso de incompatibilidad. Las formas cortas son
«Consulta», «Sin red», «Incomp.» o la latencia en milisegundos; en columnas
extremadamente estrechas se conserva el ajuste de texto existente.

## Sonido

La apertura de Multijugador suena una vez por instancia de pantalla, no cada
vez que Minecraft reconstruye sus controles al redimensionar. Un fallo del motor
de sonido no bloquea la pantalla ni provoca reintentos sonoros en cada resize.
Una apertura nueva sí conserva el feedback habitual.

## Validación

254 tests locales correctos, uno omitido por falta de PowerShell; 8/8 sellos
espejo y linter de 92 Java sin errores (un aviso preexistente). También pasan
las suites del gate de release y del instalador (7 + 7).

Las pruebas ejecutan los renderers reales con dobles de GUI: 48 estados de señal,
24 recortes de selección, 144 casos de filas/scroll y 1560 posiciones de puntero,
además de márgenes de hover, columnas reservadas, prioridad del texto de error y
apertura sonora con fallo simulado. No sustituyen una prueba visual dentro de
Minecraft, una conexión de red real ni una escucha de los efectos.

El JAR compartido anteriormente no se sobrescribe ni se actualiza a escondidas:
esta tanda necesita su propia compilación y entrega para estar en otro JAR.

## Compilación completa

La primera [CI 46790707525](https://github.com/Santi-PdR/GripeVerde/actions/runs/46790707525)
pasó las suites Java y la prueba Windows del instalador, pero no produjo JAR:
el repositorio Maven de Forge agotó el tiempo de lectura al resolver
`net.minecraftforge:mergetool:1.1.5` para `compileClasspath`. No fue un diagnóstico
de error Java. Se solicita una compilación nueva sin modificar el código del mod;
la entrega anterior permanece intacta mientras se completa esa verificación.

El reintento terminó correctamente: [CI 46791881007](https://github.com/Santi-PdR/GripeVerde/actions/runs/46791881007),
fuente `d07388dfce1f14a8fac6f2fcb67e8d35bd2e49c5`. Compilación Forge y prueba
Windows de los ejecutables embebidos/conversión Vorbis correctas, igual que las
transacciones Windows del instalador. Artifact `GripeVerde-jar` ID `15560744687`
(ZIP de 118503096 bytes; no es el tamaño del JAR). El gate no publicó una release:
el JAR público anterior sigue siendo el anterior. Sigue pendiente la revisión
visual y sonora dentro del cliente Minecraft.
