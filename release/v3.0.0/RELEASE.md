# Benchly v3.0.0 — Triage

Benchly has been redesigned from the ground up. This release is the foundation: a new look, new
navigation and a new Home page. The other pages keep their existing layout under the new look for
now and will be rebuilt in the same style, section by section, in the 3.x releases.

- **Home.** One sentence says how this PC is doing, then what needs attention is listed worst
  first. Each row says what is wrong in plain words and has one button that takes you to the right
  place. Home only reads and navigates: it never changes anything and never starts an update check.
- **Light and dark.** Light and Windows-native by default, with a dark mode. **Appearance** (bottom
  of the left rail) offers Match Windows, Light, Dark and Chevron; the title bar follows.
- **Five sections.** Home, Inspect, Protect, Fix and Manage on a slim rail, with each section's
  pages as tabs. Ctrl K and the number keys work as before; the old dashboard is the **Live view**
  tab.
- **Severity as a shape and a word**, never colour alone.

## Removed

- The Precision, Graphite and Frosted Glass looks and the accent and background pickers. A saved
  choice of one of these now matches Windows. `--theme` accepts `light`, `dark` or `chevron`.

## Fixed

- Typing numbers in the email-headers and scam-check boxes no longer switches page.
- Restarting as administrator from the Toolbox shows the repair tools straight away.
- Confirmation dialogs appear above the process drawer and What's new.
- Recycle and Reveal buttons in the large-files lists appear on hover.
- Keyboard and screen-reader fixes for Appearance, the command palette and Home.

## Downloads

- `Benchly-3.0.0-portable.exe` — single file, no install.
- `Benchly-Setup-3.0.0.exe` — installer.
- `SHA256SUMS.txt` — checksums; the in-app updater verifies against this file.

The binaries are not code-signed yet, so Windows SmartScreen may ask before the first run.
