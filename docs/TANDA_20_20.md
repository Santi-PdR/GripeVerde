# Tanda: 20 correcciones y 20 mejoras

Fecha: 2026-11-13. Minecraft 1.20.1 / Forge 47.x. Sin bump ni nueva release.

Esta lista cuenta comportamientos distintos; búsqueda con/sin tildes es una sola
mejora, y las cuatro categorías de error del proveedor también cuentan como una.
No se cuentan commits, documentación ni pruebas como funcionalidades adicionales.

## 20 correcciones

| # | Problema corregido | Implementación / regresión |
|---|---|---|
| C01 | Ganancias iniciales o dinámicas negativas, fuera de rango, NaN o infinitas llegaban a las instancias de audio. | FadingMusicInstance, LoopingAmbienceInstance y entrada LocalMenuMusic; test_audio_primitives. |
| C02 | Velocidad o delta inválidos podían hacer retroceder o contaminar con NaN una animación. | EasedValue; test_audio_primitives. |
| C03 | Parámetros/rueda/objetivos no finitos podían contaminar la inercia de listas. | SmoothScroll; escenario finite_inputs. |
| C04 | Una entrada vacía o truncada a menos de cinco bytes se cargaba como canción. | validAudio; filesafety. No sustituye la validación completa del decoder. |
| C05 | Una entrada con cabecera distinta de OggS se ofrecía como audio local. | validAudio; filesafety. Se conserva el archivo indexado para diagnóstico, sin borrarlo como huérfano. |
| C06 | library.properties podía ser un enlace simbólico y leerse fuera de la carpeta. | Carga NOFOLLOW_LINKS; symlinkindex. |
| C07 | title.txt de una importación podía seguir un enlace simbólico. | Comprobación y apertura NOFOLLOW_LINKS; titlelink. |
| C08 | El cálculo de caché incluía directorios o seguía enlaces .ogg, incluso rotos. | Solo archivos regulares sin seguir enlaces; filesafety. |
| C09 | Un IOException al leer una entrada del índice invalidaba también las otras pistas. | Error aislado por entrada; aviso de almacenamiento sin descartar las demás. Guarda estructural más fixtures de biblioteca parcial. |
| C10 | El patrón amplio de huérfanos incluía nombres de 36 guiones, que no son UUID válidos. | Patrón UUID canónico; filesafety conserva el archivo ajeno. |
| C11 | Una carpeta raíz musical o runtime enlazada podía redirigir escrituras/extracción. | Validación del componente raíz con NOFOLLOW_LINKS antes de usarlo; symlinkroot y BundleHarness. No pretende bloquear enlaces legítimos en todos los directorios padre del perfil. |
| C12 | El stream local se comprobaba sin seguir enlaces, pero la apertura posterior sí los seguía. | Apertura NOFOLLOW_LINKS en LocalMusicInstance; compila con Forge. No elimina todas las carreras posibles de un sistema de archivos hostil. |
| C13 | Se perdía el último registro de progreso/diagnóstico si el proceso terminaba sin salto de línea. | finish acotado por el tamaño máximo del log; tailend. |
| C14 | Cancelar sin una importación activa dejaba activada la bandera de cancelación. | Guarda de operación importando; tailend conserva el parser operativo. |
| C15 | Títulos nulos o con un surrogate UTF-16 aislado podían fallar o llegar dañados al renderer/narrador. | cleanTitle tolerante y saneado; tailend. |
| C16 | Al cerrar, una operación encolada retirada por shutdownNow nunca publicaba fin y quedaba busy. | Publicación de cancelación para tareas descartadas; closequeued con cola bloqueada. |
| C17 | El manifiesto permitía nombres Windows reservados, puntos finales o colisiones sin distinguir mayúsculas. | Validación previa a extraer; BundleHarness con CON.exe, bad. y duplicado. |
| C18 | Referencias a archivos de un archivo comprimido inexistente o tipos de paquete desconocidos no se rechazaban al validar el manifiesto. | Límites de archive y kinds raw/zip; BundleHarness. |
| C19 | Una caché con ejecutables correctos pero una DLL adicional se consideraba válida. | Lista exacta de archivos permitidos; caché alterada se pone aparte y se extrae otra verificada. Prueba injected.dll. |
| C20 | Verificar hashes de una caché grande ignoraba la interrupción de cierre. | Comprobación de interrupción entre archivos y bloques; BundleHarness. |

## 20 mejoras

| # | Mejora | Uso |
|---|---|---|
| M01 | Búsqueda de títulos sin distinguir mayúsculas ni tildes. | Campo Buscar; no cambia el orden de reproducción. |
| M02 | Tres órdenes de vista: importación, título y más recientes primero. | Botón 1.. / A-Z / N↓. |
| M03 | Marcar/desmarcar canciones favoritas y conservarlas entre reinicios. | Estrella en cada fila; índice transaccional. |
| M04 | Vista solo de favoritos. | Estrella junto al buscador. No excluye otras pistas de la cola musical. |
| M05 | Renombrar títulos locales sin tocar el audio. | Botón … en la fila; editor de hasta 120 caracteres con Guardar y Volver. No necesita confirmación extra. |
| M06 | Orden aleatorio persistente para Local/Mezcla. | Más → Aleatorio. Cada pista aparece una vez por ciclo, sin repetir en el límite de ciclos si hay más de una. |
| M07 | Repetir la pista actual, persistente. | Más → Repetir pista. Solo repite una terminación sana; errores avanzan y siguiente/anterior explícitos tienen prioridad. |
| M08 | Localizar la canción actual aunque esté en otra página o filtrada. | Más → Ir a la pista actual; limpia filtros y abre su página. |
| M09 | Título y origen de lo que suena. | Con la cola Local/Mezcla activa, la cabecera muestra Mod/Local y título, ajustados al ancho disponible. |
| M10 | Tiempo transcurrido de la pista. | Cabecera Local/Mezcla en m:ss; lectura del reloj de la instancia, sin consultar archivos. |
| M11 | Consumo de audio local en MiB. | Más → Uso. Total cacheado por el worker; excluye el motor incluido y no recorre archivos al dibujar. |
| M12 | Conteo filtrado/total y rango de filas de la página, con estado Sin coincidencias distinto de biblioteca vacía. | Cabecera y mensaje de lista. |
| M13 | Copiar al portapapeles los títulos de la vista filtrada. | Más → Copiar títulos. Nunca copia enlaces, rutas, cuentas ni UUID. |
| M14 | Reintento de reproducción sin reiniciar Minecraft ni modificar archivos. | Más → Reintentar reproducción. Limpia la lista temporal de fallos. |
| M15 | Atajo para enfocar el buscador. | Ctrl+F. No borra el enlace introducido. |
| M16 | Control rápido de reproducir/parar. | Espacio, solo fuera de los campos de texto. Play también reintenta si no hay una instancia activa. |
| M17 | Transporte por teclado. | Alt+izquierda / Alt+derecha, solo fuera de editores. |
| M18 | Escape limpia una búsqueda activa antes de salir de ella. | Con el buscador enfocado y texto presente; el Escape siguiente mantiene el comportamiento de salida normal. |
| M19 | Títulos completos accesibles aunque el botón esté recortado. | Tooltip de las filas, más tooltips de orden/favoritos/renombrado. |
| M20 | Errores de proveedor más útiles sin mostrar logs privados. | Avisos específicos de límite de solicitudes, contenido privado/no disponible, bloqueo regional y filtro de duración/directo; fallback genérico si no se reconoce. |

## Límites de comportamiento

**Actualización posterior:** la revisión `45b9cb9` reemplaza la limpieza de Ogg
huérfanos descrita en el contexto original de esta tanda por conservación y
recuperación explícita. Solo se limpian temporales de importación. Ver
[recuperación y copias del índice](MUSICA_LOCAL.md#recuperación-de-audios-sin-volver-a-descargarlos).

- Las preferencias aleatorio/repetir se aplican al propietario Local/Mezcla. Mod
  conserva su motor original. La ordenación/búsqueda/favoritos de la pantalla no
  editan ni filtran automáticamente la cola de audio.
- Parar/Play detiene y reinicia la pista seleccionada; no es un seek ni reanuda
  desde la muestra exacta. El reloj vuelve a cero al crear una instancia nueva.
- Los títulos del mod en Mezcla se identifican como Mod #1…#4. La cabecera puede
  recortarse a tamaños compactos; los controles no deben invadirla.
- Renombrar, favoritos y preferencias se guardan en el worker. Si falla guardar,
  la vista mantiene el índice anterior. No se añaden cuentas ni enlaces al índice.
- La hoja Más pagina las acciones en ventanas bajas; el editor conserva el
  borrador al redimensionar y Volver no guarda.
- La validación de archivos no reemplaza un antivirus ni constituye aislamiento
  frente a un programa local malicioso con permisos de modificar el perfil.

## Evidencia de validación

Código inicial de la tanda: `21867e7f77530c0489d25c1bd0d7aefe2e1fc56b`.
CI de la tanda: [46291038769](https://github.com/Santi-PdR/GripeVerde/actions/runs/46291038769).
Compilación Forge, runtime nativo Windows, PowerShell y suites Java de biblioteca,
GUI, primitivas, scroll y extracción aprobadas. El JAR instalable es el artefacto
15322470685, 157428091 bytes, SHA-256
`cf5127c8c866f45c7423a7821b6a1f1acce24ea05e7f5791033f5ee005a822b6`.

Regresión suplementaria aprobada: [CI 46291628653](https://github.com/Santi-PdR/GripeVerde/actions/runs/46291628653),
commit `cb91c62ab2f93d749031b23ad724dc60054475da`: añade comprobaciones de los
botones favoritos, aleatorio, repetir, copiar y reintentar, así como las ganancias
no finitas en el propietario real y los pins actualizados del instalador.
Sin diferencias de código de producción respecto al JAR fijado de la primera CI.

- `test_audio_primitives.py`: instancias reales de música/ambiente y EasedValue
  con base Minecraft doble; valores no finitos, rangos y deltas.
- `test_local_music.py`: archivos/enlaces, índice parcial, metadatos/favoritos,
  opciones durables, fallo transaccional de rename, cola mixta/aleatoria/repetición
  con los dos propietarios reales y motor de sonido doble.
- `test_music_library_screen.py`: biblioteca, búsqueda, teclado, hoja paginada y
  editor de títulos en 80 tamaños; sin solapamientos entre hitboxes. No es prueba
  de píxeles/fuentes ni reproducción de audio real.
- `test_bundled_music_tools.py`: manifiestos inválidos, DLL no listada,
  interrupción de hashes, caché alterada y runtime enlazado con fixtures inertes.
- `test_smooth_scroll.py`: conserva todas las regresiones y añade finite_inputs.

Pendiente: probar descargas reales, escucha, fuente/escala y navegación en el
modpack del usuario. La CI no consulta proveedores ni inicia el cliente gráfico.
La identidad del artefacto instalable se mantiene en CANDIDATA_PUBLICA.md.
