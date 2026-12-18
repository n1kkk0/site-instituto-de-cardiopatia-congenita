$ErrorActionPreference = 'Stop'
$source = Join-Path $PSScriptRoot 'src'
$outputDir = Join-Path $PSScriptRoot 'dist'
if (-not (Test-Path -LiteralPath (Join-Path $source 'index.html') -PathType Leaf)) {
    throw 'Página inicial ausente em src.'
}
New-Item -ItemType Directory -Path $outputDir -Force | Out-Null
Get-ChildItem -LiteralPath $source -Force | Copy-Item -Destination $outputDir -Recurse -Force