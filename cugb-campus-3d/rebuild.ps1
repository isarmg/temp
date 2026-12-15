param(
    [string]$Blender = "blender.exe",
    [switch]$Preview,
    [int]$Samples = 48
)
$ErrorActionPreference = "Stop"
Push-Location $PSScriptRoot
try {
    $buildArgs = @("-b","--factory-startup","--python-exit-code","7","--python","build_blender.py")
    if ($Preview) { $buildArgs += @("--","--preview","--samples","$Samples") }
    & $Blender @buildArgs
    if ($LASTEXITCODE -ne 0) { throw "Blender build failed with exit code $LASTEXITCODE" }
    & $Blender -b --factory-startup --python-exit-code 7 --python verify_blender.py
    if ($LASTEXITCODE -ne 0) { throw "Blender verification failed with exit code $LASTEXITCODE" }
} finally {
    Pop-Location
}
