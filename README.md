# Aether Explorer

Aether Explorer is a Windows desktop storage and file-management application built with Python and PySide6. It provides disk overview, file-system analysis, installed application discovery, large-file scanning, preview-first organization, and reversible move history.

Current version: **1.0.0**

## Highlights

- Disk discovery with capacity, free-space, and usage information
- Dashboard storage categories and searchable category file lists
- Recursive folder analysis with cancellation and inaccessible-path reporting
- Clickable Windows breadcrumb navigation for drive, folder, and file traversal
- Streaming large-file scans across multiple drives with logical and disk allocation sizes
- Windows Registry application discovery and size estimation
- Preview-first file organization with recursive source scanning and conflict-safe renaming
- Smart auto organization with type, size, name, and date fallback
- Organization modes for type, size, name, creation date/time, and move all to root
- SQLite-backed settings, operation history, and scan cache
- Separate dark and light themes with persistent preferences

## Requirements

- Windows 10 or Windows 11
- Python 3.11 or newer
- Packages listed in `requirements.txt`

## Installation

```powershell
git clone <repository-url>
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
