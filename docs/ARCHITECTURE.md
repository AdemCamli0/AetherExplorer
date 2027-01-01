# Architecture

## Runtime

Aether Explorer is a desktop application using PySide6 for the UI and SQLite for local persistence.

The application entry point creates the Qt application, loads a theme and settings database, displays the startup splash, discovers drives, and opens the main window.

## Modules

- `app/` contains application configuration, database access, icon generation, and Qt theme definitions.
- `core/` contains filesystem, scanner, registry, organizer, cache, and safe file-operation logic.
- `workers/` contains Qt `QObject` worker classes used for operations outside the UI thread.
- `ui/` contains pages, dialogs, sidebar navigation, and reusable widgets.
- `tests/` contains unit and Qt widget regression tests.

## Worker Lifecycle

Long operations run in `QThread` instances. Workers receive a thread-safe cancellation event and emit signals for progress, results, and failures. UI code guards stale results, cancels previous work before replacement scans, and restores controls when worker threads finish.

## Storage Scans

The scanner walks directories without following symlinks or Windows junctions. Each file is categorized by extension and optional callbacks stream progress or matching files. Inaccessible paths are collected instead of terminating the complete scan.

## Installed Applications

The application reads uninstall registry entries from standard Windows registry hives. Registry size estimates are displayed first. Installation folders are then measured in the background when a valid installation path is available.

## File Organization

Preview data is generated separately from the apply operation. Source scanning is recursive and skips symlinks, junctions, and temporary `.aether-organizer-*` staging folders. Smart auto uses a fallback plan: type groups first, then size ranges, name ranges, and finally year/month/day folders when the previous methods produce only one group.

The organization modes are smart auto, type, size, name, creation date/time, and move all to root. Applying a move stages files in a temporary folder inside the source, then moves them to planned destinations. Existing destinations are never overwritten; conflicts use safe renamed destinations. Successful and failed operations are recorded in SQLite history.
