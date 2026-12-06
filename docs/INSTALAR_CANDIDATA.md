# Instalar la candidata musical en test-1

Cerrar Minecraft antes de instalar. Este procedimiento es para **Windows** y
la instancia `D:\Minecraft\SKLauncher\sklauncher-data-v4\instances\test-1\mods`.
No instala nada en el servidor. No descarga ni actualiza Darkest Hours.

## JAR directo, sin ZIP ni GitHub CLI

[Descargar gripeverde-0.401.0.jar](https://github.com/Santi-PdR/GripeVerde/releases/download/candidate-87f1d97/gripeverde-0.401.0.jar).
Es la prerelease de prueba candidate-87f1d97, no una sustitución de la estable.
Con Minecraft cerrado, reemplazar el GripeVerde anterior en la carpeta indicada;
no dejar dos JAR de este mod. No modificar otros mods. Para instalación automática
con validaciones transaccionales se conserva el helper de abajo.

## Desde un checkout del repositorio

Los dos scripts deben estar juntos en `tools/`. Desde la raíz del checkout:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\install-music-candidate.ps1
```

La descarga automática requiere **GitHub CLI (`gh`) con una sesión iniciada**
para acceder al artefacto de Actions. Esto es una herramienta del instalador,
no un requisito del jugador para usar la música: yt-dlp, FFmpeg y Deno ya están
dentro del JAR. El script no pide, muestra ni guarda tokens.

Se fija una candidata concreta, no «la última build» ni «la última release»:
verifica commit, build terminada/aprobada, identidad del artefacto, caducidad,
tamaño y SHA-256 del JAR. Si la descarga falla o caduca, se detiene: **no instala
una release antigua como alternativa**. La identidad verificable está en
[CANDIDATA_PUBLICA.md](CANDIDATA_PUBLICA.md).

## Sin GitHub CLI

Descargar el ZIP **GripeVerde-jar** de la ejecución indicada en la ficha de la
candidata, iniciando sesión en GitHub en el navegador si corresponde. Después:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\install-music-candidate.ps1 `
    -ArtifactZip "$env:USERPROFILE\Downloads\GripeVerde-jar.zip"
```

Este modo no hace peticiones de red. El JAR debe coincidir exactamente con el
tamaño y SHA-256 fijados; no basta renombrar un JAR o ZIP. La falta/caducidad
del artefacto en GitHub no impide verificar un ZIP ya descargado de esa candidata.

Para otra ubicación de la instancia, pasar `-Mods 'D:\ruta\instancia\mods'`.
La carpeta debe existir; el instalador no crea una instancia nueva por error.

## Qué cambia y qué conserva

- Comprueba también `mods.toml`, modId y versión del manifiesto antes de instalar.
- Copia y verifica un temporal en el mismo volumen antes de reemplazar el JAR.
- Solo después de comprobar la copia instalada retira otras versiones con
  nombre `gripeverde-<numero>.<numero>.<numero>.jar`. Compara nombres dentro de
  esa carpeta, no rutas completas: un alias Windows 8.3 (como `RUNNER~1`) no
  debe hacer que el JAR recién instalado se confunda con uno anterior.
- Conserva Darkest Hours, CEDA Dispatch, JourneyMap y cualquier otro mod. También
  conserva nombres no versionados como `gripeverde-backup.jar` y los archivos
  que no sean JAR; estos últimos se notifican, no se mueven automáticamente.
- La candidata sigue siendo `0.401.0`: el nombre por sí solo no distingue builds.
  Usar commit, ejecución y SHA-256 para identificarla.
- No usar `install-latest.ps1` para esta candidata: obtiene la release pública,
  que no tiene por qué contener el motor integrado.

## Validación del instalador

`tools/test_candidate_installer.py` incluye fixtures de transacciones reales en
PowerShell con un `gh` simulado, sin acceso a proveedores ni descarga de binarios.
Cubre instalación automática y offline, reemplazo de la misma versión,
conservación de otros mods/backups, rechazo de tamaño/hash/commit incorrectos,
build fallida, artefacto caducado/ajeno, errores de sesión/API/descarga y JARs
ambiguos. CI Windows lo exige con `--require-powershell`; en máquinas sin
PowerShell la ejecución se declara omitida, no aprobada por simulación estática.

Validación aprobada: [CI 46315703190](https://github.com/Santi-PdR/GripeVerde/actions/runs/46315703190),
job `candidate-installer-windows`, **14 casos en cada uno de PowerShell 5.1 y 7**.
El mismo CI aprobó Forge/Java y el motor musical extraído del JAR. Las regresiones
Java incluyen cancelación antes de preparar el runtime y cierre durante esa
preparación, además de los procesos hijos, la persistencia y la reproducción.

Esto **no** verifica render, clic del botón de Darkest Hours, descargas reales de
YouTube/SoundCloud/Bandcamp ni escucha dentro de Minecraft. Esas comprobaciones
del modpack siguen siendo manuales.
