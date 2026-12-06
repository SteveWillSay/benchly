# Benchly v2.16.0 — One check for every update

A new **Updates** page. One button — **Check for updates** — asks Windows Update, your installed
apps and Benchly itself, and one screen shows the answer: a plain-English verdict, four tiles
(Windows, Apps, Benchly, Restart) and a tab for the detail behind each.

Until now this was spread over two tabs on the Software page and a card in the Toolbox. They've
all moved here, with their own entry in the left rail and a badge that carries the total.

- **Windows.** What's pending, with its type, severity, size, KB link and whether it needs a
  restart. Optional updates are counted separately so they don't read as a problem, and a
  WSUS-managed PC reports what's been approved for it. Installing stays with Windows — **Open
  Windows Update** hands over to Settings.
- **Apps.** winget and Benchly's winget-free official-source check, merged into one list. Update
  one app, **Update all via winget** with live output, or open the vendor's official download
  page. Every install asks first.
- **Straight about gaps.** "Up to date" is only shown when everything that was asked actually
  answered. If a source fails or a vendor can't be reached the Apps tile reads **Partly checked**,
  **Couldn't check** or **Not compared**, and the verdict names what's missing.
- **You choose the sources, per PC.** Chips under the title switch each source on or off, and the
  choice is stored against the machine it was made on. On a domain-, Entra- or WSUS-managed PC
  winget starts **off**, and the page says why.
- **Nothing is checked until you ask.** Every source is a network lookup, so none runs on page
  load.
- **History & health.** Pending-restart state, the decoded Windows Update history and the health
  of the update services, in one tab.

## Fixed

- A winget failure (blocked by policy, sources unreachable, client broken) is no longer reported
  as "no updates" — the page shows winget's own reason.
- winget's list is read correctly in any display language, including two-word column titles and
  wide (CJK) characters.
- winget's "restart required *before* this can install" is no longer shown as a successful
  install.
- Update dates no longer depend on the Windows display language or calendar — on the Updates
  page, the Software page's hotfix list and the Health audit's "last update" check.
- The sidebar scrolls instead of pushing its footer off-screen at the smallest window size, and a
  long confirmation list scrolls inside its dialog.

## Security

- When Benchly runs elevated, `winget.exe` is located through the machine-wide package repository
  in `HKLM` rather than the search path, so a binary planted on `PATH` can't be run with admin
  rights.
- An app update is only accepted for a well-formed package id that winget's own latest scan
  listed, one install at a time.
- The Windows Update search is a constant script — nothing from the page or the machine is
  interpolated into PowerShell.
- Source switches are enforced in the backend, not just on the page, and the old separate entry
  points the moved tabs used are gone.

## Notes

- Benchly still doesn't install Windows updates itself; that's deliberate.
- Releases are not Authenticode-signed yet. The in-app updater verifies every download against
  `SHA256SUMS.txt` and refuses a build it can't verify.

## Downloads
- `Benchly-2.16.0-portable.exe` — portable
- `Benchly-Setup-2.16.0.exe` — installer
- `SHA256SUMS.txt` — checksums

See CHANGELOG.md for the full history.
