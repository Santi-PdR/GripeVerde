# Continuación: gestos seguros y scroll recuperable

Esta tanda continúa la reparación de audio sin modificar música, importador,
volúmenes ni los 22 Ogg ya corregidos. No añade dependencias al mod distribuido.

## Correcciones

### Sliders genérico, música y ambiente

- `onClick` directo respeta `active` y `visible`; una llamada rechazada no arma
  una confirmación posterior ni escribe preferencias.
- `onDrag` directo exige un gesto propio. No permite cambiar valores desde una
  llamada aislada, ni continuar un gesto después de desactivar el control.
- Controles con ancho/alto cero o negativo no aceptan un gesto directo.
- Si el control colapsa durante el arrastre o antes de soltar, se cancela el
  gesto; restaurar su tamaño no revive la confirmación pendiente.
- Coordenadas de suelta NaN/infinito cancelan el gesto sin confirmar ni emitir
  clic. Una suelta válida posterior no puede confirmar ese gesto antiguo.
- El despachador de arrastre devuelve `false` para coordenadas/deltas no finitos,
  además de cancelar el gesto y no emitir callbacks.
- Se conservan las sueltas válidas fuera del control, captura del propietario,
  teclado, límites y sliders estrechos de 1–8 px.

### Scroll

- Si una lista recibe un scroll externo NaN, se repara también su posición,
  no solo el destino de la animación. La siguiente rueda vuelve a funcionar.
- Dos valores de rueda finitos pueden producir un producto infinito: se satura
  hacia el extremo solicitado en lugar de saltar erróneamente al principio.
- Si se reduce el contenido sin cambiar la posición actual, se ajusta el destino
  **antes** de interpolar. Se evita el salto brusco al nuevo límite.
- La recuperación funciona también con movimiento reducido; se mantienen los
  cambios externos de barra/teclado y la sustitución de lista.

## Regresiones y validación ejecutada

- `test_slider_input.py`: **194 escenarios Java**, incluidos 27 nuevos (nueve
  gestos por cada uno de los tres sliders), más las pruebas de cableado.
- `test_smooth_scroll.py`: **28 tests**, cuatro escenarios nuevos. La aserción
  numérica ahora rechaza explícitamente NaN: antes `abs(NaN) > tolerancia` daba
  false y podía ocultar un fallo real.
- Contraprueba contra las fuentes de `2c275960c6af5c57a1f883fdc33da87eede8c66e`:
  31 escenarios fallaron por AssertionError (27 de sliders y cuatro de scroll).
  Con las correcciones pasan. No se reemplazaron las fuentes de trabajo para
  ejecutar esa contraprueba; se compilaron copias temporales.
- Suite local completa: **222 tests, OK, uno omitido** (fixtures de transacciones
  PowerShell, no disponible localmente). Además, siete tests del gate de release
  y siete comprobaciones estáticas del instalador pasan.
- Se decodificaron de nuevo los **22 Ogg** reales: inventario, hashes y márgenes
  de pico conservados. Cinco ejecutables/DLL del runtime embebido verificados.
- Espejos, traducciones, lint y `git diff --check` aprobados. Se retiraron dos
  líneas con espacios finales que impedían terminar la comprobación local.

### Herramientas y límites

Las suites ejecutables locales se compilaron con **Eclipse ECJ 3.32.0**, lenguaje
Java 17, y se ejecutaron con Java 17 (`jdk4py 17.0.9.2`). Un adaptador local
`javac` tradujo `--release 17` a `-17` para ese compilador sobre un runtime 17;
**no fue OpenJDK javac ni una compilación Forge**. Las herramientas descargadas
están en `.cache/` ignorado, fuera del JAR y sin requisitos para el jugador.

Se añadieron asimismo regresiones de estas guardas a
`src/test/java/com/eternalcraft/gripeverde/client/SliderPointerRegression.java`
para la jerarquía real de Minecraft. **Esa ampliación estaba pendiente de Forge en el registro
local inicial; después fue aprobada en la CI detallada abajo**; las pruebas locales de entrada usan el padre vanilla simulado.

No se ejecutó Minecraft, escucha/OpenAL, prueba visual, despliegue de servidor ni
publicación de JAR. La CI aprobada de la tanda anterior no valida estos cambios
posteriores. En un entorno con JDK 17 completo, repetir:

```sh
bash tools/check-local.sh --require-java
bash ./gradlew --no-daemon build
```

La decodificación opcional local usa `soundfile==0.13.1` y `numpy==2.2.6`;
`python3 tools/test_ui_assets.py --require-decode` exige ambas en vez de omitirla.

## Actualización: validación completa en CI

Las tres continuaciones (gestos/scroll, render de sliders y botones/tipografía)
quedaron compiladas y aprobadas sobre
`6b17a021571dbefd7ebea872758775de88733df3` en
[CI 46343895102](https://github.com/Santi-PdR/GripeVerde/actions/runs/46343895102).

- Java 17/OpenJDK javac y compilación Forge, incluidas las regresiones contra la
  jerarquía real de sliders de Minecraft.
- Suites nuevas de botones/tipografía, render completo de sliders, scroll y
  entrada; decodificación real de los 22 Ogg.
- Fixtures del instalador en PowerShell/Windows y conversión Vorbis offline con
  los ejecutables embebidos reales en Windows.
- JAR `gripeverde-0.401.0.jar`: **157422960 bytes**, SHA-256
  `451941c635615507b545f8ef1a5d6265b35fa99564a6c64576ebca0fee6d15fe`.
  Artifact `GripeVerde-jar`, ID `15342884370` (no se creó otra release).

Esto resuelve la compilación Forge/Windows pendiente de los registros locales
anteriores. **No sustituye la prueba visual/escucha dentro del modpack del usuario**.
No hubo despliegue de servidor ni sobrescritura de la release estable/prerelease.
