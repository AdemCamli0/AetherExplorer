# Privacy and Data Handling

## Local Data

Aether Explorer is designed to run locally. It does not provide an upload, telemetry, remote analytics, or cloud synchronization service.

Local settings and operation history are stored in SQLite under:

```text
%LOCALAPPDATA%\AetherExplorer\
```

Depending on feature use, this can include:

- Theme and startup preferences
- Scan exclusions and scan settings
- Absolute source and destination file paths
- File-operation dates, status, and error details
- Lightweight cached scan data

## System Information

The application reads local drive metadata, filesystem entries, and Windows uninstall registry entries. Installed application names, publishers, versions, installation paths, and estimated sizes can appear in the UI.

## Sharing Guidance

Do not publish the local database or screenshots containing personal filenames, folder names, registry application paths, or drive labels. Before submitting logs or issue attachments, remove absolute paths and local usernames.

## Deleting Local Data

Use the application's cache control to remove cached scan files. The SQLite database can be deleted only after the application is closed, but this removes settings and operation history.
