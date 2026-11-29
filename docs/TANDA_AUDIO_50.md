# Tanda de reparación de audio y 50 intervenciones verificables

## Alcance y honestidad de la cuenta

Son **28 cambios de comportamiento/robustez + 22 muestras de audio distintas
corregidas**, no 50 funciones nuevas ni pruebas contadas como funciones. Cada
muestra es un archivo realmente modificado/decodificado. Las regresiones son la
evidencia de estos cambios, no elementos adicionales para inflar el total.

## Qué se pudo reproducir

Medición local de los Ogg originales: pestillo principal con pico 0.237 y RMS
-26.9 dBFS antes de multiplicar por el volumen; hovers alrededor de -31 a -33 dBFS.
Los clics/heavy tenían overshoot Vorbis (picos >1, hasta 1.96). Se corrigieron
niveles y margen de pico. Esto demuestra desequilibrio/clipping, **no prueba que
sea la única causa del silencio en el equipo del usuario**: no se aportó latest.log
ni se ejecutó su dispositivo/OpenAL/modpack. El diagnóstico y fallback cubren
otras rutas silenciosas sin forzar volúmenes ni instalar herramientas al jugador.

## Cambios 01–28

01. **Respaldo cuando falta un evento personalizado.** UiSounds.tryPlay comprueba getSoundEvent y usa el clic vanilla; missing_custom_fallback.
02. **Respaldo si el registro no devuelve evento.** safePlay contiene el fallo de RegistryObject y mantiene la navegación; registry_failure_retry/empty_registry.
03. **Reintento si aún no hay recursos.** Sin custom ni vanilla no se consume cooldown; missing_all_retry.
04. **Reintento de hover tras motor ausente.** El cooldown global solo se anota si hover_main se emitió; hover_failed_retry.
05. **Silencio Maestro sin bloquear el primer clic posterior.** No se agenda audio ni cooldown con Maestro a cero; master_muted_retry/master_nonfinite.
06. **Diagnóstico de interfaz silenciada.** Texto ES/EN orienta al volumen Interfaz sin cambiar preferencias; diagnostic_muted_spanish.
07. **Diagnóstico de Maestro silenciado.** Distingue Maestro de Interfaz y respeta ambos; master_muted_retry.
08. **Diagnóstico de recursos y salida.** Distingue recursos, fallo del motor y solicitud enviada, sin afirmar reproducción audible; missing_all_retry/diagnostic_engine.
09. **Probar con ayuda reactiva.** Tooltip del botón muestra el estado actual y se actualiza solo al cambiar; DiarySoundOptionsScreen.render.
10. **Toggle no suprimido por abrir una sección.** Cooldown independiente toggle; family_isolation.
11. **Escritura no suprimida por rueda.** Cooldown independiente type; family_isolation.
12. **Hover más perceptible.** Ganancias main/section aumentadas sin superar el volumen elegido; test_ui_sounds y assets decodificados.
13. **Registro de cooldowns seguro ante acceso concurrente.** ConcurrentHashMap para lastPlayed, sin cambiar semántica de reloj monotónico.
14. **DiaryButton rechaza acciones directas inactivas/ocultas.** Guardas también en onPress; DirectButtonHarness.
15. **SlimButton rechaza acciones directas inactivas/ocultas.** Guardas onPress; DirectButtonHarness.
16. **SlimButton sigue navegando si falla su sonido.** Contiene RuntimeException del callback acústico y admite acción nula; DirectButtonHarness.
17. **GreenFluButton rechaza acciones directas inactivas/ocultas.** Guardas onPress; DirectButtonHarness.
18. **GreenFluButton sigue navegando si falla el sonido.** Feedback no cancela la acción y acción nula es segura; DirectButtonHarness.
19. **SlimButton da feedback al enfocar con teclado.** isHoveredOrFocused y guardas active/visible; inspección de renderWidget.
20. **GreenFluButton no suena al pasar por un botón deshabilitado.** Hover requiere active/visible y permite foco de teclado; inspección renderWidget.
21. **Sliders rechazan clics con coordenadas no finitas.** Guarda en mouseClicked/onClick; nonfinite_press en tres clases.
22. **Sliders cancelan arrastre no finito.** No escriben NaN ni confirman el gesto inválido; nonfinite_drag en tres clases.
23. **Captura de release con propietario nulo.** releaseCaptured devuelve false; null_capture.
24. **Sliders rechazan valores de teclado no finitos.** updateKeyboardValue no muta ni emite callbacks; nonfinite_keyboard.
25. **Vista musical tolera fuente/fila ausentes.** Listas nulas devuelven vista vacía y filas nulas se omiten; metadata.
26. **Exportación conserva una canción por línea.** Omite filas nulas y sanea controles/separadores de párrafo; metadata.
27. **Slider tolera valor/formatter inválidos.** Normaliza entrada, admite formatter nulo o resultado nulo y usa porcentaje; SliderPointerRegression real.
28. **Slider no dibuja geometría diminuta invertida.** Render nulo/vacío se omite; controles diminutos usan placa acotada, y fuente/cliente ausentes no fallan.

## Muestras 29–50

Normalización de pico con margen posterior a codificar Vorbis. Se mantienen
mono, frecuencia y duración. Se atenúan los ficheros con overshoot; se elevan
los grabados demasiado bajos. No cambia el volumen configurado por el jugador.

| N.º | Muestra | Pico anterior | Pico corregido |
|---|---|---:|---:|
| 29 | `back1.ogg` | 0.353 | 0.804 |
| 30 | `back2.ogg` | 0.334 | 0.796 |
| 31 | `button_clean_03_brass_latch.ogg` | 0.237 | 0.784 |
| 32 | `click1.ogg` | 1.461 | 0.844 |
| 33 | `click2.ogg` | 1.396 | 0.803 |
| 34 | `click3.ogg` | 1.456 | 0.753 |
| 35 | `click_create.ogg` | 0.675 | 0.767 |
| 36 | `click_destroy.ogg` | 1.024 | 0.776 |
| 37 | `click_heavy1.ogg` | 1.962 | 0.744 |
| 38 | `click_heavy2.ogg` | 1.936 | 0.784 |
| 39 | `close1.ogg` | 0.253 | 0.817 |
| 40 | `close2.ogg` | 0.266 | 0.798 |
| 41 | `hover1.ogg` | 0.173 | 0.741 |
| 42 | `hover2.ogg` | 0.166 | 0.754 |
| 43 | `hover3.ogg` | 0.145 | 0.777 |
| 44 | `modal.ogg` | 0.338 | 0.811 |
| 45 | `notification.ogg` | 0.461 | 0.785 |
| 46 | `scroll1.ogg` | 0.583 | 0.742 |
| 47 | `scroll2.ogg` | 0.585 | 0.765 |
| 48 | `success.ogg` | 0.819 | 0.749 |
| 49 | `tab1.ogg` | 0.504 | 0.786 |
| 50 | `tab2.ogg` | 0.513 | 0.837 |

Datos reproducibles, SHA-256, duración y RMS: [UI_AUDIO_LEVELS.json](qa/UI_AUDIO_LEVELS.json).

## Validación y límites

- `test_ui_assets.py --require-decode`: 22 Ogg reales, inventario, hashes,
  mono/frecuencia/duración, muestras finitas y pico 0.60–0.95 tras decodificar.
- Tests Java: clases/métodos reales con dobles para audio, entrada y fallos.
  El constructor del slider se prueba además contra la jerarquía real de Forge.
- Local sin JDK: 185 tests, 44 omitidos; los 3 tests de assets pasan aparte
  con decodificación real de los 22 Ogg.
- **CI completa aprobada** sobre `c2150a5072f28c1256f464576f641cf4245018b3`:
  [run 46320970882](https://github.com/Santi-PdR/GripeVerde/actions/runs/46320970882).
  Java 17/Forge, todas las suites Java obligatorias (incluido constructor real
  del slider), decodificación Ogg, instalador PowerShell y conversión offline
  con ejecutables embebidos reales en Windows.
- JAR verificado por el trabajo Windows: 157422839 bytes, SHA-256
  `4b0774da9fc52d28ed6bead11f33b5193c4520202d7b099148b9901bc66328ea`.
  Artifact `GripeVerde-jar`, ID `15333344632`. No se publicó como nueva release.
- Escucha y comprobación en el modpack/dispositivo del usuario pendientes.
- Sin reloj de partida, sin bump, sin sobrescribir la prerelease anterior.
  El runtime musical sigue incluido: esta tanda no adelgaza el JAR.
