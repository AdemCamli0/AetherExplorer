# Security

## Reporting

For a vulnerability, do not publish sensitive details in a public issue. Use a private security report channel through the repository owner or hosting platform. Include reproduction steps, affected components, expected behavior, and environment details.

## Security Expectations

- Scans must remain read-only.
- Symlinks and junctions must not be followed during directory walks.
- File moves must not overwrite an existing destination.
- Undo operations must verify that source and destination conditions are safe.
- The application must not transmit local filesystem or registry data to remote services.
