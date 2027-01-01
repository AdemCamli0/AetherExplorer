# Aether Explorer

**Aether Explorer is a Windows file organizer and disk analysis app built with Python and PySide6.** It helps you analyze disk usage, find large files, inspect installed applications, and organize files safely with preview-first moves.

Designed for Windows 10 and Windows 11, Aether Explorer combines storage analysis, large-file scanning, application discovery, and safe file organization in one desktop application.

Current version: **1.0.0**

## Highlights

- Analyze Windows disk usage with drive capacity cards and storage categories.
- Find large files across selected drives with streaming background scans.
- Compare logical file size with Windows disk allocation size.
- Inspect installed Windows applications and estimated installation sizes.
- Browse folders recursively with breadcrumbs, tables, and treemap visualization.
- Organize files safely with preview-first moves and conflict-safe renaming.
- Use Smart auto fallback: type, size, name, then year/month/day.
- Choose organization modes for type, size, name, creation date/time, or move all to root.
- Keep settings and reversible move history in SQLite.
- Use separate dark and light themes.

## Download

- [Download Aether Explorer v1.0.0](https://github.com/AdemCamli0/AetherExplorer/releases/tag/v1.0.0)
- [Standalone Windows EXE](https://github.com/AdemCamli0/AetherExplorer/releases/download/v1.0.0/AetherExplorer.exe)
- [Windows MSI installer](https://github.com/AdemCamli0/AetherExplorer/releases/download/v1.0.0/AetherExplorer.msi)
- [SHA256 checksums](https://github.com/AdemCamli0/AetherExplorer/releases/download/v1.0.0/SHA256SUMS.txt)

The public release is not digitally signed. Windows SmartScreen may show a publisher-unknown warning. Verify the SHA256 checksum and download from the official GitHub release page.

## Requirements

- Windows 10 or Windows 11
- Python 3.11 or newer
- Packages listed in `requirements.txt`

## Installation

For source development:

```powershell
git clone https://github.com/AdemCamli0/AetherExplorer.git
cd AetherExplorer
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pytest
```

## Run

```powershell
python main.py
```

## Test

```powershell
python -m pytest -q
```

## Build

Build a Windows executable locally:

```powershell
python -m pip install -r requirements.txt
.\build_windows.ps1 -Configuration Release
.\build_windows.ps1 -Configuration Debug
```

Release builds are packaged without a console window. Debug builds include console output for troubleshooting.

GitHub Actions builds both configurations for every push and pull request. Tagging `v*` creates a GitHub release containing standalone EXE and MSI installers.

## Windows Security and Installer Notes

The EXE and MSI include the Aether Explorer application icon. The public release is not currently digitally signed with a code-signing certificate. Windows SmartScreen may therefore show **Windows protected your PC** or publisher-unknown warnings, especially on the first download. Open **More info** and then **Run anyway** only if you obtained the package from the official Aether Explorer GitHub releases page.

A certificate from a trusted code-signing provider is required to remove publisher warnings and establish SmartScreen reputation consistently. MSI and EXE contents should be virus-scanned and rebuilt from source for security-sensitive environments.

## Project Structure

```text
app/       Application configuration, database, icon, and theme definitions
core/      Read-only scanning and file-operation logic
workers/   Qt background workers for long-running operations
ui/        Windows, pages, dialogs, and reusable widgets
tests/     Automated unit and UI regression tests
resources/ Application resources
docs/      Architecture and privacy documentation
```

## Data and Privacy

Aether Explorer stores application preferences and operation history locally under:

```text
%LOCALAPPDATA%\AetherExplorer\
```

This may include selected settings and absolute filesystem paths recorded by file operations. Scanned file contents are not uploaded or transmitted by the application. Registry discovery and file-system scans run locally. Before sharing a database or history export, remove local paths and operation records because they are user-specific data.

See [Privacy and Data Handling](docs/PRIVACY.md) for details.

## Safety

- Scans are read-only.
- Long-running scans can be cancelled.
- Symlinks and junctions are not followed as filesystem directories.
- File organization requires confirmation before any move.
- Existing destinations are never overwritten; conflicts use safe renamed destinations.
- Organization staging uses a temporary folder inside the source and restores files if staging fails.
- Undo only proceeds when source and destination conditions are valid.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Privacy and Data Handling](docs/PRIVACY.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [Accessibility](ACCESSIBILITY.md)
- [Contributing](CONTRIBUTING.md)
- [Security](SECURITY.md)
- [Building Windows Packages](docs/BUILDING.md)

## Screenshots

Representative interface screenshots with synthetic demo data:

### Dashboard
![Aether Explorer Dashboard](docs/screenshots/dashboard-dark.png)

### Drives
![Aether Explorer Drives](docs/screenshots/drives-dark.png)

### Applications
![Aether Explorer Applications](docs/screenshots/applications-dark.png)

### Light Theme Settings
![Aether Explorer Light Theme Settings](docs/screenshots/settings-light.png)

### Large Files
![Aether Explorer Large Files](docs/screenshots/large-files-dark.png)

### Organizer
![Aether Explorer Organizer](docs/screenshots/organizer-dark.png)

## License

This project is licensed under the [MIT License](LICENSE).
