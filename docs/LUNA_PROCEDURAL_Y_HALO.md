# Luna procedural: escala, superficie y perfiles de halo

## Alcance visible

- La luna conserva su posición, ocho fases, paleta, halos y jirones. No se usa
  ninguna imagen ni se sustituye el fondo existente.
- Su radio toma el menor presupuesto entre ancho/40 y alto/20, con un máximo de
  96 px. En 854×480 mantiene el radio 21; en 3440×480 pasa de 86 a 24 para no
  ocupar tanto cielo solo por usar una ventana ultrapanorámica/baja.
- Los tres pequeños rectángulos fijos de la luna llena se reemplazan por cráteres
  elípticos de tamaño proporcional al disco, con cuenco y labio inferior claros.
  El detalle tiene LOD: sin cráteres bajo radio 3; dos, cuatro o seis a partir de
  radios 3, 8 y 20. Los cráteres permanecen en la misma zona al cambiar de fase.
- La superficie se recorta contra cada intervalo iluminado: también se lee en
  cuartos, crecientes y gibosas, sin pintar encima de la sombra ni fuera del disco.
  La luna nueva conserva solo su indicio tenue, sin cráteres iluminados.
- Los dos cuartos son espejos exactos, incluyendo la columna central; antes el
  cuarto izquierdo omitía esa columna y los extremos del semidisco.

## Geometría y coste

`ProceduralMoon` conserva el terminador de disco desplazado existente para los
crecientes/gibosas, no introduce una simulación orbital ni una fecha astronómica.
Genera franjas enteras de un píxel de alto y caché de ocho fases para un solo
radio acotado. Al cambiar de radio se descartan esas ocho referencias; cambiar de
fase con el mismo radio reutiliza los objetos. El renderer consume sus arrays
como datos de solo lectura, sin crear copias temporales por cuadro.

El detalle **añade rellenos**: a 854×480 una luna llena usa 43 franjas de disco y
24 de superficie (antes 43 + tres rectángulos de cráter). En 3440×480 el disco
baja de 173 a 49 franjas y la superficie nueva usa 30. No se afirma una reducción
global de draws/FPS: son solo los componentes opacos del disco, sin contar halos,
clima, resto del cielo ni GUI. El máximo observado en todo el dominio de radios
1–96 y ocho fases es de 102 franjas de superficie; el test impone un techo de 128.

El pincel blando compartido por halos y humo también cambia internamente:

- caché directa y perezosa de 128 radios, en vez de mapa de claves empaquetadas;
- un perfil de anchuras por radio sirve para franjas de 2, 3 y 4 px;
- sin boxing de claves ni borrado completo al llenar el mapa;
- conserva exactamente las franjas emitidas anteriores en el rango admitido;
- radio limitado a 128 (los llamadores actuales usan como máximo 118 tras el
  límite lunar), y salida segura si el contexto gráfico es nulo;
- máximo de 16.640 enteros de perfiles: 66.560 bytes de datos más referencias y
  cabeceras si se calientan todos los radios. No es una medición de heap/FPS.

## Evidencia

- `test_procedural_moon.py` compila el helper y **AtmosphereRenderer completo**,
  junto con tema, nubes y reflectores reales; GUI, audio y configuración son dobles.
- 768 pares radio/fase comparados píxel a píxel contra un oráculo independiente
  de pertenencia al disco y exclusión de sombra; fases opuestas reflejadas,
  superficie solo sobre píxeles iluminados, límites y reutilización de caché.
- 56 combinaciones de viewport/fase, desde 180×160 a 7680×4320, comprueban la
  conexión con el renderer, el tamaño efectivo y la luna nueva sin superficie.
- El cielo completo no cambia sus primitivas al avanzar ticks con Movimiento
  reducido: el detalle nuevo no añade una animación por reloj de pared.
- 512 pares radio/intensidad del pincel blando comparan exactamente todos los
  rellenos, colores y orden contra el algoritmo de franjas anterior; recorrer
  todos los radios otra vez mantiene la identidad de los perfiles ya calculados.
- Controles negativos: volver al radio dependiente solo del ancho, quitar el
  recorte de un borde del cráter o alterar el muestreo del halo hace fallar las
  comprobaciones correspondientes.
- Suite local completa: **247 tests OK, uno omitido por falta de PowerShell**;
  espejos, lint y gates estáticos correctos. Test nuevo incluido con Java
  obligatorio en el workflow activo y la plantilla.

La ejecución anterior `46538474050`, correspondiente a `f382b01`, terminó bien en
Forge y en los dos controles Windows. Esta tanda tiene cambios nuevos: necesita
su propia CI, además de revisión visual/FPS dentro de Minecraft. No se genera una
release ni se reemplaza el JAR estable; las comparaciones de píxeles son de
geometría/primitivas, no capturas ni una prueba de blending/GPU real.
