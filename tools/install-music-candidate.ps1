<#
.SYNOPSIS
    Descarga e instala la candidata musical verificada, NO la ultima release.
.DESCRIPTION
    Ejecutar desde un checkout junto a install-artifact.ps1. Reutiliza la sesion
    de GitHub CLI; nunca solicita tokens. Con -ArtifactZip se puede instalar
    un ZIP descargado manualmente sin GitHub CLI ni peticiones de red.
    Cerrar Minecraft antes de instalar. No instala ni actualiza Darkest Hours.
.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File tools\install-music-candidate.ps1
.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File tools\install-music-candidate.ps1 -ArtifactZip "$env:USERPROFILE\Downloads\GripeVerde-jar.zip"
#>
[CmdletBinding()]
param(
    [string] $Mods = 'D:\Minecraft\SKLauncher\sklauncher-data-v4\instances\test-1\mods',
    [string] $ArtifactZip = ''
)

$ErrorActionPreference = 'Stop'
$repo = 'Santi-PdR/GripeVerde'
$run = '46309145500'
$commit = '74a411edfd65e3cef95b2e4fec488448553aba98'
$artifactId = '15329730050'
$expectedSize = 157433620L
$expectedHash = 'cc48eefe10f7480c319cea45c5b66690f1be000e251cfb6cb3cbf856de003cb5'
$installer = Join-Path $PSScriptRoot 'install-artifact.ps1'
$temp = $null

if (-not (Test-Path -LiteralPath $Mods -PathType Container)) {
    throw "No existe la carpeta de mods: $Mods"
}
if (-not (Test-Path -LiteralPath $installer -PathType Leaf)) {
    throw 'Falta install-artifact.ps1 junto a este script. Descarga ambos desde el mismo checkout.'
}

try {
    $temp = Join-Path ([IO.Path]::GetTempPath()) ('gripeverde-candidate-' + [Guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $temp | Out-Null

    if ($ArtifactZip) {
        if (-not (Test-Path -LiteralPath $ArtifactZip -PathType Leaf)) {
            throw "No existe el ZIP: $ArtifactZip"
        }
        $zip = (Resolve-Path -LiteralPath $ArtifactZip).Path
        $download = Join-Path $temp 'manual'
        Expand-Archive -LiteralPath $zip -DestinationPath $download
    } else {
        if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
            throw "Falta GitHub CLI. Alternativa: descarga https://github.com/$repo/actions/runs/$run/artifacts/$artifactId y usa -ArtifactZip <ruta.zip>."
        }
        & gh auth status
        if ($LASTEXITCODE -ne 0) {
            throw 'La sesion de GitHub CLI necesita atencion. Ejecuta gh auth login y vuelve a intentar.'
        }
        $runJson = & gh run view $run --repo $repo --json 'headSha,status,conclusion'
        if ($LASTEXITCODE -ne 0) { throw 'No se pudo consultar la build. No se modificaron los mods.' }
        $build = ($runJson -join "`n") | ConvertFrom-Json
        if ($build.headSha -ne $commit -or $build.status -ne 'completed' -or $build.conclusion -ne 'success') {
            throw 'La build no coincide con la candidata aprobada. No se modificaron los mods.'
        }
        $artifactJson = & gh api "repos/$repo/actions/artifacts/$artifactId"
        if ($LASTEXITCODE -ne 0) { throw 'No se pudo consultar el artefacto; puede haber caducado.' }
        $artifact = ($artifactJson -join "`n") | ConvertFrom-Json
        if ($artifact.expired -ne $false -or $artifact.name -ne 'GripeVerde-jar' -or
            [string]$artifact.id -ne $artifactId -or [string]$artifact.workflow_run.id -ne $run) {
            throw 'El artefacto no coincide o ha caducado. No se instalara una release antigua como alternativa.'
        }
        $download = Join-Path $temp 'artifact'
        Write-Host 'Descargando candidata con motor incluido (~150 MiB)...'
        & gh run download $run --repo $repo --name GripeVerde-jar --dir $download
        if ($LASTEXITCODE -ne 0) { throw 'Fallo la descarga; no se modificaron los mods.' }
    }

    $jars = @(Get-ChildItem -LiteralPath $download -Recurse -File -Filter '*.jar')
    if ($jars.Count -ne 1 -or $jars[0].Name -notmatch '^gripeverde-[0-9]+\.[0-9]+\.[0-9]+\.jar$') {
        throw 'El artefacto debe contener un unico JAR versionado de GripeVerde.'
    }
    $jar = $jars[0]
    if ($jar.Length -ne $expectedSize -or
        (Get-FileHash -LiteralPath $jar.FullName -Algorithm SHA256).Hash -ne $expectedHash) {
        throw 'El tamano o SHA-256 no coincide con la candidata probada. No se modificaron los mods.'
    }
    # Empaqueta solo el JAR verificado; no ejecuta scripts descargados del artefacto.
    $zip = Join-Path $temp 'verified.zip'
    Compress-Archive -LiteralPath $jar.FullName -DestinationPath $zip -CompressionLevel NoCompression
    & $installer -ArtifactZip $zip -Mods $Mods -ExpectedSha256 $expectedHash
    Write-Host 'Candidata musical instalada y verificada. Los demas mods se conservan.' -ForegroundColor Green
} finally {
    if ($temp -and (Test-Path -LiteralPath $temp)) {
        Remove-Item -LiteralPath $temp -Recurse -Force -ErrorAction SilentlyContinue
    }
}
