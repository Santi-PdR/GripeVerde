# Historial compacto y preparación musical visible

## Cambios

- El build omite historiales regionales **solo si sus bytes son idénticos** al
  documento de su familia (`es_es` o `en_us`). Se conservan los 25 originales en
  fuentes y todos los JSON de idioma en el JAR. Una traducción que diverja se
  empaqueta automáticamente, sin cambiar una lista manual de exclusiones.
- El lector consulta primero el recurso de la región seleccionada, después el
  español común cuando corresponde y por último el inglés. Un resource pack
  puede seguir aportando `changelog/es_uy.md`, por ejemplo. Un error leyendo ese
  archivo no contamina con filas parciales la alternativa completa.
- `processResources` limpia las copias regionales obsoletas de su propio output
  incremental. No borra las fuentes ni archivos de resource packs del jugador.
- La preparación musical informa comprobación de caché, extracción y verificación
  con porcentajes de **bytes de los archivos nativos**, no temporizadores ni una
  supuesta descarga de Internet. Los porcentajes son por fase, no globales.
  El copiado inicial de contenedores y la carga del decoder pueden dejar una
  fase en cero brevemente. Un máximo de 101 notificaciones por fase evita
  actualizaciones de interfaz por cada bloque leído.
- Cancelar interrumpe también el hilo mientras prepara el motor. La referencia
  está protegida con el mismo monitor que Cancelar y se retira antes de continuar
  con el importador. Se consume la interrupción de cancelación para no contaminar
  tareas posteriores; se mantienen hashes, staging y limpieza transaccional.

## Verificación

Las pruebas ejecutan el Java real para orden de idiomas, overrides regionales,
lecturas parciales, recuperación tras fallo, progreso medido y monótono, caché
reutilizada, observador defectuoso, extracción interrumpida y limpieza de staging.
El importador se prueba con un motor lento simulado: tanto cerrar como pulsar
Cancelar deben terminar pronto, sin lanzar una descarga; otro import posterior
sigue funcionando.

`tools/report_mod_size.py` compara además el JAR real con los recursos fuente:
rechaza historiales duplicados retenidos, traducciones únicas omitidas y JSON de
idioma eliminados o alterados. El ahorro adicional no se deduce del peso de las
fuentes: se debe medir con el JAR de CI. La reducción anterior de 23,64 % está
medida y documentada en `COMPRESION_DEL_MOD.md`.

No sustituye una prueba visual dentro de Minecraft ni una medición de FPS.
No cambia el fondo procedural, canciones, calidad de audio o ejecutables.

Validación local de esta tanda: **253 tests OK, uno omitido** (PowerShell no
instalado); 8/8 sellos espejo, linter de 88 Java sin errores y un aviso preexistente.
Las pruebas del gate de release y del instalador pasan también (7 + 7).
