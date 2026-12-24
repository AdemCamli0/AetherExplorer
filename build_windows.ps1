param(
    [ValidateSet("Debug", "Release")]
    [string]$Configuration = "Release"
)

$ErrorActionPreference = "Stop"

python -m pip install -r requirements.txt

$name = if ($Configuration -eq "Debug") { "AetherExplorer-Debug" } else { "AetherExplorer" }
$consoleOption = if ($Configuration -eq "Debug") { "--console" } else { "--noconsole" }

python -m PyInstaller `
    --clean `
    --noconfirm `
    --onedir `
    --name $name `
    $consoleOption `
    main.py

if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller failed."
}

$source = Join-Path "dist" $name
$archiveName = if ($Configuration -eq "Debug") { "AetherExplorer-Debug.zip" } else { "AetherExplorer-Release.zip" }
$archive = Join-Path "dist" $archiveName

if (Test-Path -LiteralPath $archive) {
    Remove-Item -LiteralPath $archive -Force
}

Compress-Archive -Path $source -DestinationPath $archive
Write-Host "Built $Configuration package: $archive"
