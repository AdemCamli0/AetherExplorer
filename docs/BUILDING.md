# Building Windows Packages

## Requirements

- Windows 10 or Windows 11
- Python 3.11 or newer
- PowerShell

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Debug Build

```powershell
.\build_windows.ps1 -Configuration Debug
```

The Debug package includes a console window and writes diagnostic output to the console.

## Release Build

```powershell
.\build_windows.ps1 -Configuration Release
```

The Release package runs without a console window and is suitable for GitHub releases.

Both commands create two Release files in `dist/`:

- `AetherExplorer.exe` or `AetherExplorer-Debug.exe`
- `AetherExplorer.msi` or `AetherExplorer-Debug.msi`

The Windows executable icon is loaded from `resources/icons/AetherExplorer.ico` by PyInstaller.

## GitHub Actions

Every push to `main` and every pull request builds both configurations. A pushed `v*` tag builds the Release package and creates a GitHub Release with the EXE and MSI attached.

## Versioning

The application version is defined by `APP_VERSION` in `app/config.py`. Release documentation and the GitHub tag should use the same semantic version. The current application version is `1.0.0`.
