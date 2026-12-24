# Contributing

## Development Setup

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install pytest
```

## Running Tests

```powershell
python -m pytest -q
```

Run the smallest relevant test set while developing, then run the complete suite before opening a pull request.

## Change Guidelines

- Keep filesystem operations in `core/` and UI behavior in `ui/`.
- Run long operations in `workers/`.
- Preserve safe, read-only scan behavior.
- Add focused regression tests for UI or worker lifecycle fixes.
- Do not commit databases, cache files, screenshots containing personal data, virtual environments, or editor configuration.
- Do not add API keys or credentials to source files.
