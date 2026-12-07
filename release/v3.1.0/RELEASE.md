# Benchly v3.1.0 — every page opens with a verdict

The second step of the redesign. Every page now starts the way Home does, and the Updates, Health
audit, Event log, Devices and Live view pages are rebuilt in the same style.

- **A verdict on every page.** One plain sentence at the top says what the page found, with when
  it was checked beside it.
- **Updates: verdict, then rows.** The four tiles and the tabs are gone. What was found is listed
  worst first — a pending restart, Windows updates, apps, Benchly — and each row shows its detail
  in place. Sources are switches under the verdict; **History and health** is its own view.
  Nothing is checked until you ask.
- **Health audit, Event log and Devices** list their findings as rows, worst first.
- **Live view shows live readings only.** Its verdict names what is working hard right now and
  only changes after five readings in a row. The health score is on Health audit; the PC's facts
  are on Home.
- **Home is on number key 1.** Keys 2–9 and 0 are unchanged; Live view is Home's second tab.
- **No more small print.** Text that was 10–12px is now 13px.
- **Dates read correctly** whatever the PC's regional format; Windows Update times are local.

## Fixed

- Updating a copy in Program Files could fail because the path was cut at the space. Choosing
  **No** on the Windows permission prompt now leaves Benchly open with a clear message.
- Windows contrast themes: processor-thread cells and chart colour keys on Live view stay visible.

## Security

- Values passed to PowerShell are quoted against every character PowerShell treats as a quotation
  mark (#11).
- The updater locks the downloaded build, hashes it again and holds it until the new version is
  running (part of #3; code signing is still to come).
- When Benchly is elevated, PowerShell and Explorer are started from their full Windows paths, and
  links and Settings pages are checked against an allow-list before they open.
- Build tooling: Pillow 13.0.0 (#10). Pillow only draws the icon; it is not in the app.

## Still to come

Security overview, Storage, Network, Workplace, Cleanup, Toolbox, Fix-It, Helper and Fleet have
their verdict but keep their cards underneath for now.

## Downloads

- `Benchly-3.1.0-portable.exe` — single file, no install.
- `Benchly-Setup-3.1.0.exe` — installer.
- `SHA256SUMS.txt` — checksums; the in-app updater verifies against this file.

The binaries are not code-signed yet, so Windows SmartScreen may ask before the first run.
