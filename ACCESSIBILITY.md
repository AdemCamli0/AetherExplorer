# Accessibility

Aether Explorer is a Windows desktop application designed for keyboard and pointer use on Windows 10 and Windows 11.

## Supported environments

- Windows 10 and Windows 11.
- Standard desktop display scaling and common keyboard/mouse input.
- Dark and light application themes.
- PySide6 Qt controls with visible focus, selection, hover, disabled, and tooltips where applicable.

## Current accessibility support

- Navigation buttons are keyboard focusable and use visible selected/focus states.
- Tables support keyboard selection and clickable column headers for sorting.
- Tooltips provide additional text for truncated labels, file details, chart segments, and controls.
- Form controls have labels or placeholders.
- Dark and light themes provide distinct text/background contrast.
- Long status text is elided with the full text available in a tooltip.
- File organization requires explicit confirmation before moves.

## Known limitations

- Some custom-painted chart and treemap elements rely on pointer hover for details.
- Complex tables and large result sets may require horizontal scrolling at narrow window sizes.
- Screen-reader coverage for custom-painted charts and file cards has not been formally audited.
- Windows Explorer integration opens native Windows behavior outside the application.
- Some native Qt controls may vary in accessibility behavior by Windows/Qt version.

## Reporting barriers

If a control is difficult to use with keyboard, screen reader, display scaling, contrast, or another accessibility need, open a GitHub issue and select the feature request template. Include:

- Windows version.
- Aether Explorer version.
- Screen-reader or assistive technology, if used.
- Display scaling percentage.
- The page/control where the barrier occurs.
- Steps to reproduce.
- A screenshot if it does not contain personal paths or data.

Remove usernames, absolute filesystem paths, credentials, and private data before posting.
