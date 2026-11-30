# Tanda transversal: configuración, reflectores y reproducción

## Interfaz y configuración: La casa

- Panel con márgenes menores en ventanas bajas, cabecera decorativa abreviada y
  carriles de volumen de al menos 16 px en el rango probado (180×160 a 854×480).
  Antes la compresión podía dejar los sliders con 12–14 px de alto.
- Bajo 316 px de ancho de pantalla, usa una sola columna. Dos botones visibles
  **Audio / Pantalla** separan cinco mandos de audio de cuatro interruptores de
  accesibilidad/pantallas. No hay combinaciones de teclado nuevas.
- En ventanas anchas conserva los seis interruptores y tres sliders juntos.
- Biblioteca, restauración de audio y Volver permanecen disponibles en ambas
  páginas. En estrecho se abrevia el rótulo del pie y se retira su icono para
  dejar espacio al texto; las ayudas completas siguen presentes.
- Cambiar de página persiste los preajustes de volumen pendientes antes de
  reconstruir widgets. Redimensionar conserva la página y no guarda otra vez
  los valores sin cambios. No cambia el esquema TOML ni borra preferencias.
- Se conserva el reset solo de audio: no toca la accesibilidad ni la biblioteca.

## Fondo: reflectores conectados y caché acotada

El generador anterior unía los extremos X de cada tramo, pero su rectángulo Y
solo rodeaba el extremo actual. En ángulos pronunciados o haces largos podía
quedar una separación vertical entre tramos. Ahora se cubren ambos extremos en
ambos ejes, manteniendo 22 segmentos por haz y su desvanecimiento existente.

`SearchlightGeometry` reemplaza el mapa anterior:

- 64 conjuntos × 4 vías, como máximo 256 buffers reutilizables;
- comparación exacta de ángulo cuantizado, longitud, ancho e intensidad, no
  igualdad de un hash plegado como si fuera la clave completa;
- como máximo cuatro posiciones consultadas por búsqueda;
- sin boxing de claves, copia temporal del resultado ni borrado completo de la
  caché al llenarse;
- cada buffer tiene 111 enteros: índice final válido más 22 tuplas de cinco;
  si una intensidad baja genera menos tramos, los datos viejos quedan fuera de
  ese índice y no se dibujan;
- almacenamiento prestado para dibujo inmediato, no un snapshot inmutable.

El límite de buffers es memoria de cliente, no texturas nuevas ni tamaño del JAR.
Los haces más conectados cubren más área que los antiguos tramos separados;
no se afirma que reduzcan los draws ni que mejoren un porcentaje global de FPS.

## Música: evitar una repetición entre ciclos

La lista integrada se barajaba sin repetir dentro de una vuelta, pero el primer
tema de la vuelta siguiente podía ser el último que acababa de sonar. Al barajar,
si eso ocurre y hay más de una pista, se intercambia la primera con otra posición.
Se conservan las cuatro pistas, una vez cada una por ciclo, sin reiniciar el
reproductor ni cambiar volumen, crossfade o modos Local/Mezcla.

No se incorporaron archivos de canciones externas. La búsqueda exploratoria no
produjo una pista con licencia de audio y procedencia verificadas para incluir;
no se deduce permiso sobre una grabación de la licencia de código de un repo.
Tampoco se atribuyen derechos de nuevas canciones al runtime importador.

## Evidencia

- `test_house_layout.py` compila la **clase completa** y recorre 200 combinaciones
  bilingües de tamaño, ambas páginas estrechas, límites, solapamientos, cabeceras,
  altura de sliders, persistencia al cambiar de página y retorno tras resize.
  GUI/fuente/config/audio son dobles (fuente de 9 px), no capturas de Minecraft.
- La suite de candidato público mantiene otras 66 geometrías de La casa, ayudas
  por hover/foco y reconstrucción; se actualizan sus dobles para `Icon.NONE` y
  `active`, que existen realmente en los widgets.
- Los 21 escenarios de callbacks/volúmenes/reset de La casa siguen aprobados.
- `test_searchlight_geometry.py`: 7.160 combinaciones de claves comparadas con
  geometría de extremos, continuidad entre rectángulos, reutilización acotada y
  regeneración tras evicción. No mide ejecución en la GPU.
- `test_menu_music.py`: clase completa contra motor de sonido simulado, 22 flujos;
  el nuevo recorre 2.000 ciclos de barajado y comprueba frontera sin repetición,
  pertenencia de las cuatro pistas y ausencia de efectos de reproducción.
- Controles negativos: el barajado anterior falla la nueva prueba; restituir los
  antiguos límites Y de los haces hace fallar la comparación geométrica.
- **Suite local completa: 242 tests OK, uno omitido** por falta de PowerShell.
  Gate e instalador estáticos, espejos y lint también pasan. Java 17/ECJ local.
- Los dos tests nuevos se incluyen en workflow activo y plantilla; el envío a CI
  comprende también las tandas anteriores de generación, humo, nubes y lluvia.

No hay captura/escucha ni benchmark del modpack real en esta validación local.
La compilación Forge y los escenarios nativos Windows se comprueban por CI de
forma separada; no se atribuye a estas fuentes el resultado de una tanda vieja.
No se publica una release ni se cambia el instalador.
