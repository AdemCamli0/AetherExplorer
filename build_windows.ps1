param(
    [ValidateSet("Debug", "Release")]
    [string]$Configuration = "Release"
)

$ErrorActionPreference = "Stop"

python -m pip install -r requirements.txt

$name = if ($Configuration -eq "Debug") { "AetherExplorer-Debug" } else { "AetherExplorer" }
$consoleOption = if ($Configuration -eq "Debug") { "--console" } else { "--noconsole" }
$icon = Join-Path $PSScriptRoot "resources\icons\AetherExplorer.ico"
if (-not (Test-Path -LiteralPath $icon)) {
    throw "Application icon not found: $icon"
}

python -m PyInstaller `
    --clean `
    --noconfirm `
    --onefile `
    --name $name `
    --icon $icon `
    $consoleOption `
    main.py

if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller failed."
}

$exe = Join-Path "dist" "$name.exe"
if (-not (Test-Path -LiteralPath $exe)) {
    throw "PyInstaller did not create $exe"
}

$wixVersion = "5.0.2"
$wixSource = Join-Path $env:TEMP "AetherExplorer-$Configuration.wxs"
$msiName = if ($Configuration -eq "Debug") { "AetherExplorer-Debug.msi" } else { "AetherExplorer.msi" }
$msi = Join-Path "dist" $msiName

$installedWix = Get-Command wix -ErrorAction SilentlyContinue
if (-not $installedWix) {
    dotnet tool install --global wix --version $wixVersion
    $wixDirectory = Join-Path $env:USERPROFILE ".dotnet\tools"
    $env:Path = "$wixDirectory;$env:Path"
}

$upgradeCode = "5e9a95e3-c73d-4d5d-bf70-5ecf9e663d8a"
$wix = @"
<Wix xmlns="http://wixtoolset.org/schemas/v4/wxs">
  <Package Name="Aether Explorer $Configuration"
           Manufacturer="AdemCamli0"
           Version="1.0.0"
           UpgradeCode="$upgradeCode"
           Scope="perUser">
    <MajorUpgrade DowngradeErrorMessage="A newer version of Aether Explorer is already installed." />
    <MediaTemplate EmbedCab="yes" />

    <StandardDirectory Id="LocalAppDataFolder">
      <Directory Id="INSTALLFOLDER" Name="AetherExplorer">
        <Component Id="MainComponent" Guid="*">
          <File Id="AetherExplorerExe"
                Name="$name.exe"
                Source="$exe" />
        </Component>
      </Directory>
    </StandardDirectory>

    <StandardDirectory Id="ProgramMenuFolder">
      <Component Id="ShortcutComponent" Guid="*">
        <Shortcut Id="AetherExplorerShortcut"
                  Name="Aether Explorer"
                  Target="[INSTALLFOLDER]$name.exe"
                  WorkingDirectory="INSTALLFOLDER" />
        <RemoveFolder Id="RemoveProgramMenuFolder" On="uninstall" />
        <RegistryValue Root="HKCU"
                       Key="Software\AdemCamli0\AetherExplorer"
                       Name="installed"
                       Type="integer"
                       Value="1"
                       KeyPath="yes" />
      </Component>
    </StandardDirectory>

    <Feature Id="MainFeature" Title="Aether Explorer" Level="1">
      <ComponentRef Id="MainComponent" />
      <ComponentRef Id="ShortcutComponent" />
    </Feature>
  </Package>
</Wix>
"@

Set-Content -LiteralPath $wixSource -Value $wix -Encoding UTF8
if (Test-Path -LiteralPath $msi) {
    Remove-Item -LiteralPath $msi -Force
}
wix build $wixSource -o $msi -arch x64
if ($LASTEXITCODE -ne 0) {
    throw "WiX MSI build failed."
}

Write-Host "Built $Configuration EXE: $exe"
Write-Host "Built $Configuration MSI: $msi"
