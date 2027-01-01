# Aether Explorer v1.0.0 — Windows File Organizer and Disk Analysis App

Aether Explorer is a Windows desktop file organizer and storage analysis app for analyzing disk usage, finding large files, inspecting installed applications, and safely organizing files with preview-first moves.

## Download

- [Standalone Windows EXE](https://github.com/AdemCamli0/AetherExplorer/releases/download/v1.0.0/AetherExplorer.exe)
- [Windows MSI installer](https://github.com/AdemCamli0/AetherExplorer/releases/download/v1.0.0/AetherExplorer.msi)
- [SHA256 checksums](https://github.com/AdemCamli0/AetherExplorer/releases/download/v1.0.0/SHA256SUMS.txt)
- [Aether Explorer repository](https://github.com/AdemCamli0/AetherExplorer)

## Initial release

- Windows disk discovery and disk usage analysis with capacity, free-space, and usage information.
- Dashboard storage categories and searchable category file lists.
- Recursive folder analysis, breadcrumbs, and treemap visualization.
- Windows Registry application discovery and installation-size estimation.
- Find large files across selected drives with streaming background scans.
- Logical `Size` and Windows disk allocation `Disk size` columns.
- Recursive Organizer scanning for source subfolders.
- Organization modes: Smart auto, By type, By size, By name, By creation date/time, and Move all to root.
- Smart auto fallback chain: type, size, name, then year/month/day.
- Same-folder staging with safe restoration when staging fails.
- Preview folder/file color differentiation and high-contrast tooltips.
- SQLite settings, operation history, and reversible file moves.
- Dark/light themes and Windows EXE/MSI packaging.

## Known limitations

- Organizer recursively scans files but does not remove empty source folders.
- Windows `Disk size` uses compressed/allocated size where the filesystem API supports it; otherwise logical size is shown.
- The public release is not digitally signed. Windows SmartScreen may show publisher-unknown warnings.
