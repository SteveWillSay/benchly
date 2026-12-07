# Changelog

Every release of Benchly, newest first. Dates are when each build was cut.
Versioning is semantic-ish: minor versions add features, patch versions fix and polish.
The same notes show up in the app — click the version number in the corner for "What's new".

## [3.1.0] — 2026-12-07

The second step of the redesign: every page now starts the way Home does, and the Updates, Health
audit, Event log, Devices and Live view pages are rebuilt in the same style.

### Added
- **Every page opens with a verdict.** One plain sentence at the top says what the page found
  ("2 drives are nearly full", "Windows Security is on and up to date"), with when it was checked
  beside it.
- **Tests.** A small test suite covers the PowerShell quoting helper and the updater's file checks.

### Changed
- **Updates page: verdict, then rows.** The four tiles and the tabs are gone. What was found is
  listed worst first — a pending restart, Windows updates, the Windows Update service, apps,
  Benchly — and each row opens to its detail in place. Sources are switches under the verdict, and
  **History and health** is its own view with a way back. Nothing is checked until you ask.
- **Health audit, Event log and Devices** list their findings as rows, worst first, with the score
  and explanations in a side column.
- **Live view shows live readings only.** The verdict names what is working hard right now
  (processor, memory or a full drive) and only changes after five readings in a row, so it does
  not flicker. The health ring and "At a glance" moved out: the score lives on Health audit, the
  PC's facts on Home.
- **Home is on number key 1.** Keys 2–9 and 0 open the pages they always have; Live view, which used to be on 1, is one click away as Home's second tab.
- **No more small print.** Text that was 10–12px is now 13px throughout.
- **Dates read correctly everywhere.** Dates read from Windows are parsed the same way whatever
  the PC's regional format, and Windows Update times are shown in local time.

### Fixed
- **Updating a copy in Program Files.** The update could fail because the path was cut at the
  space in "Program Files". Choosing **No** on the Windows permission prompt now leaves Benchly
  open with a clear message instead of closing it.
- **Windows contrast themes:** processor-thread cells and the chart colour keys on Live view stay
  visible.

### Security
- **PowerShell quoting is complete.** Values passed to PowerShell are now quoted against every
  character PowerShell treats as a quotation mark, not only the plain apostrophe (issue #11).
- **The updater re-checks the file it is about to run.** The downloaded build is locked, hashed
  again and held until the new version is running, and it is downloaded into a folder of its own
  (part of issue #3; code signing is still to come).
- **Nothing is looked up by name when Benchly is elevated.** PowerShell and Explorer are started
  from their full Windows paths, and links and Settings pages are checked against an allow-list
  before they are opened.
- **Build tooling:** Pillow 13.0.0, which clears every open advisory (issue #10). Pillow is only
  used to draw the icon; it is not in the app.

## [3.0.0] — 2026-12-06

"Triage" — Benchly redesigned from the ground up. This release is the foundation: the new look, the
new navigation and the new Home page. The other pages keep their existing layout under the new look
and will be rebuilt in the same style, section by section, in the 3.x releases.

### Added
- **Home page.** One sentence says how this PC is doing, then what needs attention is listed worst
  first. Each row says what is wrong in plain words and has one button that takes you to the right
  place. Notes and the checks that passed sit underneath; a side column shows live processor,
  memory, drive and network readings and the PC's basic facts. Home only reads and navigates: it
  never changes anything and never starts an update check.
- **Light and dark.** Benchly is now light and Windows-native by default, with a dark mode.
  **Appearance** (bottom of the left rail) offers Match Windows, Light, Dark and Chevron, and the
  window's title bar follows the choice.
- **Grouped navigation.** Five sections on a slim rail (Home, Inspect, Protect, Fix, Manage), with
  each section's pages as tabs. A command field in the header opens the palette; Ctrl K and the
  number keys work as before. The old dashboard is the **Live view** tab under Home.
- **Severity as a shape and a word** (Urgent, Look at, Note, Passed), never colour alone. Windows
  contrast themes keep the shapes, bars and switches visible.

### Changed
- Health-check wording is plainer and consistent ("restart" rather than "reboot", no capitals for
  emphasis).
- The session label reads "Administrator session" or "Standard session".
- `--theme` accepts `light`, `dark` or `chevron`.

### Removed
- The Precision, Graphite and Frosted Glass looks, and the accent and background pickers. A saved
  choice of one of these now matches Windows.

### Fixed
- Typing a number or "/" in the email-headers and scam-check boxes no longer switches page, and
  number keys are ignored while Ctrl or Alt is held.
- Restarting as administrator from the Toolbox now shows the repair tools straight away.
- Confirmation dialogs appear above the process drawer and the What's new panel.
- The Recycle and Reveal buttons in the large-files and analyzer lists appear when you point at a
  row.
- Live view's list of failed checks refreshes whenever the health audit is re-run.
- Event log rows that are safe to ignore show the neutral marker.
- The Appearance menu, the command palette and Home's verdict now work properly with a keyboard and
  a screen reader.

## [2.16.0] — 2026-12-06

The "one check for everything" release — a dedicated **Updates** page.

### Added
- **Updates page.** One button — **Check for updates** — asks every source at once and shows the
  answer on one screen: a plain-English verdict, four tiles (Windows, Apps, Benchly, Restart) and
  a tab for the detail behind each. Sources run side by side and each result appears as it lands,
  so the fast ones don't wait for Windows Update. A badge on the left rail carries the total.
  - **Windows.** Pending updates from the Windows Update Agent, each with its type (security,
    critical, definitions, driver, feature, rollup…), MSRC severity, size, **KB article link**,
    release date, download state and whether it needs a restart. Optional updates are tagged and
    counted separately so they don't read as a problem. The search uses whichever server the PC is
    configured for, so a **WSUS-managed** machine reports what's been approved for it — and the page
    says who manages updates. A failed search is now explained (the HRESULT is decoded, with what
    to try) instead of a bare "search failed". Installing stays with Windows: **Open Windows
    Update** hands over to Settings.
  - **Apps.** winget and Benchly's winget-free **official-source** check, merged into one list —
    an app both know about appears once, tagged with who found it. **Update** one app, **Update
    all via winget** with live output, or open the vendor's **official download page**. Every
    install asks first. A coverage note says how many programs are installed and what each source
    can see, so "up to date" never quietly means "didn't look".
  - **Straight about gaps.** If one app source fails, or an app's latest version can't be fetched
    (a vendor site down, a rate limit), the Apps tile reads **Partly checked** and the verdict
    names what's missing; if no app source answers it reads **Couldn't check**; and if the
    sources answered but none of the apps they cover are installed, it reads **Not compared**.
    "Up to date" is only shown when everything that was asked actually answered. Counts drop as
    you update apps from the page, without needing a re-check.
  - **Benchly.** The self-update check, as a tile.
  - **History & health.** Pending-restart state, the decoded Windows Update history and the health
    of the update services (the Toolbox's Update doctor, where you'd look for it).
- **Per-source switches, remembered per PC.** Chips under the page title choose which of the four
  sources a check uses. Benchly's settings roam with your Windows profile, so each choice is
  stored against the machine it was made on and never follows you to another PC.
- **Managed-PC default.** On a domain- or Entra-joined PC, or one pointed at WSUS, the **winget**
  source starts **off** (and the page says why) — endpoint protection on managed machines often
  blocks it. The official-source check still runs. Switch winget on if your organisation allows.

### Changed
- **One place to look.** The Software page's **Pending updates** and **App updates** tabs and the
  Toolbox's **Software updates (no winget)** card moved into the Updates page. The Toolbox keeps
  **Pending restart** and the **Update doctor**. Command palette: "Check for updates (Windows +
  apps)", "Update my apps", "Windows Update history & health".
- **Nothing is checked until you ask.** Every source is a network lookup, so none of them runs on
  page load.

### Fixed
- **A winget failure is no longer reported as "no updates".** If `winget upgrade` can't list
  packages — blocked by Group Policy, sources unreachable, the client broken — the page now shows
  winget's own reason instead of an empty, reassuring list.
- **winget's list is read correctly in any display language.** The table is parsed by its shape
  (the header row above the dashed rule) rather than by English column titles, and wide (CJK)
  characters are measured as the two columns they occupy, so names no longer bleed into ids.
- **winget's "restart first" result is no longer shown as success.** "Restart required *before*
  this can install" now reads as not installed; only "installed, restart to finish" counts.
- **Update dates no longer depend on the Windows display language or calendar** — they're always
  written `yyyy-MM-dd`, on the Updates page, the Software page's hotfix list and the Health
  audit's "last update" check (which could fail outright on a non-Gregorian calendar).
- The sidebar scrolls instead of pushing its footer off-screen at the smallest window size, and a
  long confirmation list scrolls inside the dialog so its buttons stay in reach.

### Security
- **winget is no longer resolved from the search path when Benchly runs elevated.** The elevated
  app now locates `winget.exe` through the machine-wide package repository in `HKLM` (which only
  administrators can write) instead of `PATH`, so a binary a standard-user process planted earlier
  on the path can't be run with admin rights. Standard-user sessions fall back to `PATH` only when
  the registry lookup finds nothing.
- **The bridge now validates app updates itself.** `update_app` accepts only a well-formed winget
  package id (so nothing that looks like an option, such as `--all`), only one that winget's own
  most recent scan listed as updatable, and only one install at a time. The page was already the
  only caller; this is defence in depth.
- **The Windows Update search is a constant script** — no value from the page or the machine is
  interpolated into PowerShell — and KB numbers are digits-only before they're turned into a link.
- **Source switches are enforced in the backend, not just the page.** A check never runs a source
  that's switched off, whatever the caller asks for; and a "winget on" choice made while a PC was
  unmanaged stops applying if that PC is later joined to a domain, Entra or WSUS.
- **Smaller bridge.** The separate "list app updates", "pending Windows updates" and "version
  check" entry points the old tabs used are gone; the Updates page's single job is the only way
  to start a check.

### Notes
- Benchly still doesn't install Windows updates itself; that's deliberate.
- Authenticode signing of releases (issue #3) remains an open follow-up.

## [2.15.2] — 2026-08-21

### Fixed
- **Security: working files for privileged operations no longer live at guessable paths**
  (audit issues #8, #9). Three code paths wrote to a fixed name in `%TEMP%` while running
  elevated. Anything else running as the same user could stake out those names in advance and
  redirect the elevated write via a junction — or, in the worst case, swap the file's contents
  between it being written and being used:
  - `virt.py` wrote the **diskpart script** behind *Compact a virtual disk* to
    `%TEMP%\benchly-compact.txt` and then ran it as admin — so winning that race meant
    attacker-chosen diskpart commands with admin rights. It now uses `tempfile.mkstemp()`
    (`O_EXCL`, unpredictable name) and is removed in a `finally`, so it no longer leaks on the
    error path either.
  - `power.py`'s battery and energy reports wrote powercfg's output to fixed `%TEMP%` names.
    Same fix. A useful side effect: the battery XML the app parses is now always a file it
    created itself rather than one that could have been planted.
  - The self-updater's log moved off `%TEMP%\benchly-update.log` to
    `%APPDATA%\Benchly\update.log`, and refuses to follow a symlink or junction sitting at that
    path — that mode can be relaunched elevated via UAC.
- **Pillow is no longer listed as a runtime dependency** (audit issue #7). It is only used by
  the dev-time icon generator (`_dev/make_icon.py`) and was never imported by the app or bundled
  into a build, but it sat in the Runtime block of `requirements.txt` pinned to a version with
  known image-parsing CVEs. Moved to the dev tooling section and bumped to 12.3.0.

### Notes
- No feature or UI changes. Authenticode signing of releases (issue #3) remains an open
  follow-up.

## [2.15.1] — 2026-07-09

### Added
- **Find Store-app (AppX) remnants.** A new **Cleanup → App remnants** tab surfaces the leftovers
  that uninstalled or half-removed Store / UWP apps leave behind:
  - **Orphaned per-user data folders** — `%LOCALAPPDATA%\Packages\<PackageFamilyName>` directories
    whose package is no longer registered, with the space each is using. Removable to the **Recycle
    Bin** (reversible), and scoped so the removal only ever touches folders under your `Packages`
    directory (a reparse point can't escape it).
  - **Broken package registrations** — packages `Get-AppxPackage` still lists but whose install
    files are gone or whose status isn't "Ok"; clearable with `Remove-AppxPackage` (all-users when
    elevated).
  - Read-first: nothing is removed until you choose. Browser/IE **AppContainer** sandbox folders
    (`cr.sb.*`, `windows_ie_ac_001`, …) that also live under `Packages` are filtered out so they're
    never mistaken for app remnants.

## [2.15.0] — 2026-07-09

### Changed
- **New default appearance: "Precision" (redesign Phase 1).** An editorial / instrument-panel
  design language replaces the old soft-card look as the default — hairline rules and a strict
  grid instead of drop-shadows and bento cards, squared corners, a cool blue-grey neutral ramp,
  and colour reserved for meaning. This is the foundation phase of a larger redesign; a task-first
  **Home** screen, grouped navigation, and progressive-disclosure deep pages follow in v2.15.x.
- **User-selectable accent.** Precision ships with four accents — **Iris** (default), **Coral**,
  **Amber**, **Teal** — chosen from the Appearance menu and remembered per user.
- **Graphite retained as an opt-out.** The original flat dark theme is preserved pixel-for-pixel
  and is one click away in the Appearance menu (`data-theme="graphite"` / `--theme graphite`).
  Frosted Glass and Chevron are unchanged.
- **Zero-flash launch.** The saved theme and accent are now mirrored to `localStorage` and painted
  synchronously before the first frame, so switching the default to Precision never flashes the
  previous theme on relaunch.

### Notes
- Scope of this phase is the design system + theme plumbing only — every page, tool and shortcut is
  unchanged, and the number-key page shortcuts, Ctrl+K palette, tooltips and hide-until-elevated
  hardening are all preserved. The bespoke icon set, Home screen and PowerShell consolidation land
  in the following phases. Light mode is deferred to a later phase (Precision is dark-first for now).

## [2.14.1] — 2026-06-27

### Security
A hardening patch from a NIST SSDF / pentest-style review (no feature changes). None of these were
remotely exploitable — the bridge is local-only and the UI is XSS-clean — but they were real
defects worth removing. Filed and tracked as issues #3–#6.
- **Self-update authenticity (#3).** The updater now refuses any release without a published
  `SHA256SUMS.txt` (previously a missing checksum silently *skipped* verification and ran the
  unverified exe), and an installed build only ever updates from Benchly's baked-in official
  source — the user-writable `update_repo` override is honoured only when running from source.
  Together these close a local privilege-escalation path (write settings.json → next update runs
  attacker code, elevated). *Authenticode signing of the released exe remains an open follow-up,
  pending a code-signing certificate.*
- **Scoped cleanup deletes (#4).** The Recycle-Bin delete behind the large-file / duplicate finders
  is now constrained to folders you actually scanned this session, and refuses system /
  Program Files locations — bounding the blast radius of a privileged delete primitive.
- **Credential-removal escaping (#5).** Removing a saved credential now passes the target as a
  PowerShell *literal* (single-quoted), so an entry whose name contains a `$(...)` subexpression
  can no longer execute on removal.
- **No cleartext secret fallback (#6).** If Windows DPAPI encryption ever fails, the VirusTotal API
  key is now refused with an error rather than silently written to `settings.json` in cleartext.

## [2.14.0] — 2026-06-27

### Added
- **Software update check (no winget).** A new Toolbox card reads what's installed locally and
  cross-references a **curated list of common apps** (browsers, IT/dev tools, media, utilities)
  against their **official** sources — the vendor's own version endpoint, or that project's GitHub
  Releases — for a newer version. When something's behind, it shows the installed-vs-latest gap and
  a button to open the **official download page** in your browser.
  - **Deliberately winget-free.** Only plain HTTPS "what's the latest version?" lookups go out, each
    straight to the one vendor — so there's no package-manager behaviour for tight endpoint
    protection to terminate, and **no list of your installed software is sent anywhere**. It's
    read-only: Benchly never downloads or installs anything itself.
  - Coverage is the curated catalogue (matched against what you actually have installed) and grows
    over time; apps it doesn't recognise are left out rather than guessed at. Results are cached for
    six hours so re-checks don't re-hit the network.
  - Reachable from the command palette: "Check for app updates (no winget)".

## [2.13.0] — 2026-06-25

### Added
- **Hover tips throughout the app.** Almost every interactive piece of Benchly now shows a
  small, plain-English tooltip on hover (or keyboard focus) that explains what it does:
  - **Sidebar** — each page button describes what you'll find there (e.g. *Network* → "Adapters,
    Wi-Fi, public IP, ping / traceroute / DNS, and a LAN toolkit").
  - **Title bar** — appearance, run-as-admin, export-report and the version "what's new" control.
  - **Tweaks** — every toggle says what flipping it does and whether it needs a reboot or restarts
    Explorer, so nothing is a mystery before you click.
  - The ~40 existing native hints (repair-tool descriptions, copy buttons, printer actions, …) were
    folded into the same styled component, so they all look and behave consistently.
- One shared tooltip component, themed with the design-system tokens (`--overlay`, `--border-2`,
  `--text-1`, `--r1`, `--shadow-overlay`), so it fits graphite, Frosted Glass and Chevron alike.
  It opens after a short delay, flips above/below to stay on screen, hides on scroll/click, honours
  `prefers-reduced-motion`, and is exposed as `role="tooltip"` to assistive tech.

## [2.12.2] — 2026-06-25

### Fixed
- **Frosted Glass theme contrast.** Its panels were white-translucent, which *lightened* the
  gradient behind them — so on bright backgrounds (and near the corner glow) the text and the
  lighter accents, especially the yellow "warn" pills, washed out and became hard to read.
  Panels are now a translucent **dark "smoked glass"**: the customisable gradient reads as an
  ambient glow around and through them, while text and the vivid Apple accent colours sit on a
  dark backing and stay legible on any background. The corner glow was also toned down.

## [2.12.1] — 2026-06-25

### Changed
- **Chevron theme** now renders all text in lower case (visual only — copied values keep their
  real case), shows a true double-chevron glyph in the logo tile, and adds a tagline under the
  wordmark: "it looks like you're trying to troubleshoot a pc, need some help?". Other themes are
  unaffected.

## [2.12.0] — 2026-06-25

### Added
- **Chevron appearance** — a new theme in the Appearance menu: warm amber-orange on a warm-dark
  steel palette, squared corners, an uppercase wordmark, and a chevron hazard-band across the
  title bar.
- **Workplace → Applied policies** — a read-only view of every Group Policy / MDM setting
  actually applied to this machine (walked from the policy registry hives), grouped by area
  (Windows Update, Defender, Edge, Explorer…) with each setting's registry key, type and value.
  The "show me everything that's been imposed on this PC" view.
- **Workplace → Corporate IT** — the management and security agents present and their state
  (ConfigMgr/SCCM, Intune Management Extension, MDM enrolment, Defender for Endpoint, third-party
  EDR, VPN/ZTNA, backup), plus Windows Update management (WSUS server or Update-for-Business
  deferrals), system/user proxy, and managed-network identity. All read-only.

## [2.11.1] — 2026-06-25

### Fixed
- **Self-update for the machine-wide (Program Files) install** — the case that "closed but never
  installed". Updating that copy must write into Program Files, which needs elevation; the old
  flow fired a hidden `cmd.exe` UAC prompt *after* the window closed, which was easy to miss or
  decline. Now the freshly-downloaded build performs the swap itself, the elevation prompt is
  branded **Benchly** and **expected** (the UI tells you to click **Yes**), and the helper logs
  to `%TEMP%\benchly-update.log` for diagnosis. Portable builds (no elevation needed) are
  unchanged and were already reliable.
- **Why a stuck copy needs one manual update:** the updater that runs is the one baked into your
  *installed* version. A copy already on an older build (e.g. v2.7.0) can't retroactively get
  this fix — install this version once by hand, and self-update is reliable from then on.

## [2.11.0] — 2026-06-25

A hardening pass on the UI: elevation-gated features are now hidden until the app is elevated,
rather than shown disabled or labelled "needs admin".

### Changed
- **Anything that requires elevation to run is hidden from the standard (non-elevated) view** and
  only appears once you Run as admin: the repair Toolbox, admin-only tweaks, the hardening fixes
  and ASR controls, Defender exclusion removal, restore-point creation, the Workplace managed
  baseline (Apply/Clear), take-ownership, memory diagnostic, print-queue purge, Set-Private,
  machine-PATH clean, audio-service restart, VHDX compaction, BitLocker recovery-key reveal, and
  admin runbook steps. Command-palette entries for those tools are filtered out too.
- **Privileged read-only data that can't populate without elevation is also hidden** (rather than
  a "needs admin" placeholder): SMART attributes, TPM / Secure Boot / BitLocker status, advanced
  storage health, the Defender exclusion list, recent-execution (Prefetch), and the full boot
  breakdown.
- The **"Standard" badge** now explains elevated tools are hidden, and **Run as admin** reveals
  them all. The Health Audit and hardening scorecard stay visible and degrade honestly — they're
  informational audits, not actionable tools.

## [2.10.1] — 2026-06-25

### Changed
- **Treemap folders are now tinted by their dominant content type** — a folder mostly full of
  video is purple, mostly images teal, mostly code green, and so on (same palette as the File
  types view). Computed during the existing size walk, so no extra cost. Makes "what is this
  drive full of?" readable at a glance, not just "where are the big folders."

## [2.10.0] — 2026-06-25

The space analyzer goes visual.

### Added
- **Treemap view** in the Storage space analyzer — a WinDirStat-style map where every folder and
  file is a rectangle sized by the disk it uses and colour-coded by type, so the space hogs are
  obvious at a glance. Click a folder tile to drill in; hover for the exact size.
- **File types view** — aggregates every file under the current folder by extension (one walk),
  so you can see whether it's video, images, archives or logs eating the space.
- Files are colour-coded by category (images, video, audio, documents, archives, code, binaries)
  using the existing chart palette. A **Map / List / File types** toggle switches between them;
  the original List view (with reveal-in-Explorer and drill-down) remains.

## [2.9.0] — 2026-06-25

"Bundle J" — more one-stop tools, deeper diagnostics, and a UI/accessibility sweep.

### Added — tools
- **File hash** (Toolbox) — MD5 / SHA-1 / SHA-256 of any file, computed locally; pairs with the
  VirusTotal check.
- **Hosts file viewer** (Toolbox) — every active mapping in the Windows hosts file, with
  non-default entries flagged (a classic redirect/hijack check). Read-only.
- **SMART attributes** (Storage) — the raw drive self-monitoring counters (reallocated, pending
  and uncorrectable sectors flagged), read on demand. SATA/ATA mostly; NVMe rarely exposes them.
- **Crash-dump suspects** (Event Log → Crashes) — parses the minidumps to list the third-party
  drivers loaded at crash time, the usual BSOD culprits. (The Stop code itself still comes from
  the authoritative WER event.)

### Added — tweaks (now 53)
- New **Network & power** group: disable IPv6, show Hibernate in the power menu.
- **Take ownership** right-click verb (the "access denied, can't delete" fix), **This PC** on
  the desktop, and **drive letters before names** in Explorer.

### Changed — UI & accessibility (from a full design + a11y review)
- **Sidebar number shortcuts** now read as a clean 1–0 run — Security was sitting unnumbered
  inside the numbered group and interrupting it; it moved to the secondary group. The keys were
  always correct; this aligns the badges with them.
- Tweak toggles are now real **switches** to assistive tech (role / state / label), and every
  text input gets an accessible name — closing the WCAG 2.1 AA findings from the review.

## [2.8.1] — 2026-06-25

Tweaks expansion — Cleanup → Tweaks grew from 25 to **48** reversible, documented toggles.
Every one shows its exact registry location and restores the Windows default when turned off.

### Added — tweaks
- **New Gaming group**: disable mouse acceleration, Game DVR background recording, and
  multimedia network throttling.
- **Performance**: disable transparency effects, window animations, and **Fast Startup**
  (hybrid shutdown) — the "did you really do a full shutdown?" fix for dual-boot and driver oddities.
- **Privacy**: disable Activity History/Timeline, Cortana, inking & typing personalization,
  most-used-app tracking, and language-list sharing with websites.
- **Interface**: hide the Task View button, compact File Explorer view, disable Aero Shake,
  snappier menus (no show delay), expand-nav-pane-to-current-folder, show full path in the
  title bar, and add **"End task"** to the taskbar right-click (Win11 23H2+).
- **Ads & noise**: hide File Explorer promo (OneDrive) ads, "Finish setting up" nags, the
  post-update welcome page, suggested actions, and Start menu recommendations.

The new ad/noise toggles also join the one-click **"calm this computer down"** quiet mode.

## [2.8.0] — 2026-06-25

"Bundle I" — the repair bench: deeper fixes, error decoding, and an accessibility pass.

### Added
- **Error-code decoder** (Toolbox + Ctrl+K) — paste any Windows status code (`0x8007…`, an
  NTSTATUS, a Stop code, or a decimal) for plain English: the meaning (resolved via the OS
  itself, so it never goes stale), the HRESULT severity/facility breakdown, and
  Windows-Update-specific advice for `0x8024…` codes.
- **What's locking this file?** (Toolbox) — enter a file/folder path and see which processes
  hold an open handle to it — the "can't delete, it's in use" answer.
- **Full network reset** (Toolbox) — Winsock + TCP/IP stack reset, flush DNS, and release/renew
  in one guided sequence, plus a standalone TCP/IP stack reset (`netsh int ip reset`).
- **User profile health** (Toolbox) — read-only detection of corrupted (`.bak`) and temporary
  user profiles from the ProfileList registry. Migrating to a fresh account stays a manual call.
- **Re-register Store & built-in apps** (Toolbox repair tools) — the standard fix for a broken
  Start menu, Store, or built-in apps; per-user, reversible, no uninstalls.

### Changed
- **Blue screens now name the Stop code** (Event Log → Crashes) — e.g. `0x000000D1
  DRIVER_IRQL_NOT_LESS_OR_EQUAL` — and Kernel-Power 41 events that carried a bugcheck are
  surfaced as the crashes they actually were (the decimal→hex conversion is handled).
- **Wider autostart/persistence coverage** (Security → Autoruns) — adds RunServices(Once),
  policy `Explorer\Run`, RunOnceEx, LSA security/authentication providers, and print monitors.

### Accessibility
- Dim tertiary text lifted to meet **WCAG AA** contrast (4.5:1) on the card surfaces.
- The OS **"reduce motion"** setting is now honoured — decorative transitions/animations drop
  while live telemetry keeps updating.
- Icon-only buttons gained accessible names (`aria-label`).

### Deferred to a later bundle
- Named SMART-attribute decoding and minidump faulting-driver analysis — both need careful
  low-level parsing (vendor attribute bytes; dump-format walking) and are scoped for a follow-up.

## [2.7.1] — 2026-06-23

A maintenance and security-hardening patch — no feature changes.

### Security & stability
- **Domain TLS inspector** now pins a minimum of **TLS 1.2** explicitly when it connects to
  read a site's certificate. It already negotiated 1.2+ in practice; this makes the floor
  unambiguous and clears a static-analysis (CodeQL) finding.
- **Page navigation** dispatches through a `Map` of known page loaders, so a page name can
  never resolve to anything but one of the real loaders — clears a second CodeQL finding.

### Developer / tooling
- Added a pinned **`requirements.txt`** (runtime + build + audit deps) so the environment
  rebuilds identically on any machine.
- Documented the **dependency & CVE audit** routine in `docs/dependency-audit.md`, with a
  GitHub issue template and a recurring audit that files issues on real findings.

## [2.7.0] — 2026-06-14

The "power, storage & runtime forensics" release — Bundle H, the last of the
v2.4–v2.7 roadmap.

### Added
- **Battery & power efficiency** (System) — battery wear and cycle count (from
  `powercfg`'s battery report), plus a short on-demand `powercfg /energy` trace that
  names what's hurting power efficiency (selective-suspend off, devices blocking
  sleep, thirsty drivers). The trace needs admin.
- **Environment & PATH audit** (System) — reads the Machine and User PATH from the
  registry and checks every entry for a missing folder, duplicate, or quoting issue —
  the baffling "command not found / wrong version runs" fixer. One-click clean of the
  broken and duplicate entries, with the prior value backed up for undo.
- **Installed runtimes** (System) — the .NET Framework, .NET (Core/5+), Visual C++
  redistributables and DirectX a program quietly needs. The "app won't start, missing
  runtime" diagnosis in one place.
- **Advanced storage health** (Storage) — beyond SMART: whether **TRIM** is running on
  the SSDs, **Storage Spaces** pool/virtual-disk health, the drives' **reliability
  counters** (wear, temperature, read/write errors — wear/temp need admin), the
  **shadow-copy** (System Restore) space in use, and the filesystem **dirty bit**.
- **Audio device doctor** (Devices) — the "no sound / wrong output / can't pick a
  device" triage: playback and recording endpoints with their state, the audio
  services, and a one-click restart.

## [2.6.0] — 2026-06-14

The "network & sharing deep" release — Bundle G of the roadmap. A new **Sharing &
firewall** section on the Network page for the silent "can't see the printer / keeps
asking me to sign in" problems.

### Added
- **Network profile** — spots a connection left on **Public** (which blocks file/printer
  sharing and network discovery) and flips it to **Private** in one click, with a clear
  explanation of what that changes.
- **Firewall audit** — the per-profile state (Domain/Private/Public, enabled, default
  inbound action) plus the inbound **allow** rules that are actually enabled — app or
  port, on which profile, from where. Rules whose program runs from a user-writable
  folder (AppData/Temp/Downloads) are flagged; near-duplicate per-binding rules are
  de-duplicated. Optional, confirmed, reversible disable of a single rule.
- **Drives & credentials** — mapped network drives and their status (stale/disconnected
  ones flagged), and the Credential Manager entries (**names and types only — passwords
  are never read or shown**). Optional confirmed removal of a stale entry.
- **DNS & Winsock** — the live DNS resolver cache (an unexpected address for a known
  site is a hijack hint) and the Winsock/LSP catalog, flagging any **third-party layered
  providers** (a classic adware/malware foothold).

## [2.5.0] — 2026-06-14

The "Workplace" release — Bundle F of the roadmap, aimed at the corporate and
small-business machines an IT pro looks after. A new **Workplace** page with two
tabs: **Posture** and **Managed baseline**.

### Added
- **Activation & licensing** — read through CIM (no slmgr pop-ups): whether Windows
  is activated, the licence channel (OEM / Retail / Volume), how it's activated, and
  the product key embedded in the machine's firmware — its own key, handy to recover
  before a reinstall.
- **Identity & domain join** — `dsregcmd`-based verdict: Entra (Azure AD) joined,
  hybrid, AD domain-joined, Entra-registered, or an unmanaged workgroup PC, plus SSO
  (PRT) and tenant detail. The fast "why won't Teams/Outlook/SSO sign in" answer.
- **Group Policy results** — which GPOs actually applied (computer and user scope),
  when policy last refreshed, and any that were filtered out. Computer scope needs
  admin; user scope shows without.
- **Time sync health** — where the clock gets its time, how far off it is right now
  (measured against an NTP server), the W32Time service state, and a one-click
  resync. Clock drift quietly breaks HTTPS, Kerberos, MFA and licensing.
- **Managed baseline** — the configurator for standalone/unmanaged PCs: set the
  policies an admin normally pushes via GPO or Intune — **Windows Update for Business**
  deferrals and driver/restart behaviour, **BitLocker** startup-PIN policy and minimum
  PIN length, **diagnostic-data (telemetry)** level, **auto-lock** timeout, and **UAC**.
  Every control is read first; applying is opt-in per item, shows the exact registry
  key it writes, and is reversible — **Clear** deletes the policy to return the setting
  to its Windows default. Two guards: a warning when the machine is already centrally
  managed (real GPO/MDM would overwrite local changes), and SKU/hardware awareness
  (a startup PIN needs a TPM; telemetry "Security" needs Enterprise). The local
  password & lockout policy is shown read-only for reference. Needs admin to change.

## [2.4.0] — 2026-06-14

The "won't update, won't boot, disk's full" release — Bundle E of the v2.4–v2.7
roadmap, aimed squarely at the everyday bench killers.

### Added
- **Pending restart check** (Toolbox) — reads every signal Windows leaves when it's
  waiting on a reboot to finish servicing: component servicing (CBS), Windows Update,
  files queued to move on boot (`PendingFileRenameOperations`), a queued computer
  rename, and the ConfigMgr client if one's present. Each is explained in plain
  English, because until you reboot, new updates and some installers quietly fail.
  A one-click restart (with a 10-second warning) when you're ready.
- **Update doctor** (Toolbox) — the recent Windows Update history with the cryptic
  `0x800f…` / `0x80070…` result codes **decoded into plain English and what to do**,
  the last successful scan and install, and the health of the services updates rely
  on (wuauserv, BITS, and friends). Pairs with the existing Update-cache reset.
- **Component store cleanup** (Toolbox → repair tools) — `AnalyzeComponentStore` tells
  you how big WinSxS really is and how much is reclaimable; `StartComponentCleanup`
  (with an optional, clearly-warned `/ResetBase`) reclaims it. Plus a read-only
  reserved-storage check. The honest answer to "where did the space on C: go?"
- **Boot-time breakdown** (Event Log → Boot time) — how long recent boots actually
  took (to desktop, and to fully settled), the specific apps, drivers and services
  Windows itself blamed for slowing the boot, Fast Startup state and uptime, and a
  trend over time. (The detailed breakdown reads the Diagnostics-Performance log,
  which needs admin; uptime and Fast Startup show without it.)

## [2.3.1] — 2026-06-14

A focused fix for the self-updater.

Updating an **installed** copy used to hand off to the installer, which closed the
running app, swapped files, and relaunched. On this app that "close the running
application" step could hang — you'd see the installer stick on *Closing
application…* and then vanish without finishing the update.

Both update paths now use the same mechanic the portable build already used and
that's been tested working: download the new program file, quit Benchly, and a
tiny helper waits for the file to unlock, moves the new version into place, and
starts it back up. Installs under `Program Files` get a single UAC prompt so the
helper can write there; the usual per-user install (under your AppData) needs no
prompt at all.

One catch worth knowing: the fix lives in the version doing the updating, so it
only kicks in from the **next** update onward. Install v2.3.1 by hand this once,
and every update after it applies itself.

## [2.3.0] — 2026-06-14

The "home lab & power user" release — Bundle D, the last of the v2 roadmap.

### Added
- **GPU stability & throttle forensics** (System) — live clocks, the active throttle
  reasons (power / thermal / power-brake), and a 30-day history of GPU driver resets
  (TDR / Event 4101) — the "is my overclock actually stable?" view.
- **Display refresh check** (System) — reads each monitor's current mode versus the
  fastest mode available at that resolution, and flags one left below its best (the
  classic "144 Hz panel running at 60").
- **Virtualization health** (System) — WSL distros and their memory cap, ballooning
  WSL/Docker `ext4.vhdx` files (with an optional, non-destructive compact), Hyper-V
  switches, and whether hardware virtualization is enabled in firmware.
- **Drive health forecast** (Storage) — goes beyond the SMART snapshot to *trend* the
  scary numbers (wear, growing read/write errors) over time and score each drive's
  risk, so a dying disk can be replaced before it fails. Trends build up the more you
  check; a small local history is kept in `%APPDATA%\Benchly\history`.
- **Bufferbloat test** (Network) — measures latency while idle, then while saturating
  the connection, and grades the difference — why a call stutters the moment someone
  starts a download.

## [2.2.0] — 2026-06-14

The "Helper" release — Bundle C of the v2 roadmap. A new **Helper** page of friendly,
big-button tools for the family IT person fixing a relative's PC.

### Added
- **Text my tech person** — a plain-English summary of what looks wrong, ready to copy
  into a message to whoever fixes the computer.
- **Calm this computer down** — silences taskbar widgets, tips, lock-screen ads, Start
  suggestions, Start web search, the advertising ID and tailored experiences in one
  click. All reversible from Cleanup → Tweaks.
- **Make it normal again** — instant, reversible text-size presets for "everything's
  suddenly huge/tiny", plus a jump into display settings.
- **Camera & microphone doctor** — the "works everywhere but Zoom" fix: checks the
  Windows privacy permission and which app is using the device, and allows a blocked
  app in one click.
- **BitLocker recovery key** — shows which drives are encrypted, whether a recovery key
  exists, and reveals it (admin) so you can save it somewhere safe before a repair ever
  demands it. The key is never logged, cached or sent anywhere.
- **Rescue my photos & documents** — copies Desktop / Documents / Pictures onto a drive
  you plug in. It only ever *copies*, never moves, so a failing source disk is never
  written to.
- **Is this a scam?** — paste a suspicious email or link and get a simple red / amber /
  green read (built on the email-header and URL tools).
- A one-click **system proxy reset** to undo a common browser hijack.

## [2.1.0] — 2026-06-14

The "security & incident response" release — Bundle B of the v2 roadmap.

### Added
- **Persistence & exclusions** (Security) — maps the hiding spots autoruns flattens
  or misses: **WMI event subscriptions** (fileless persistence), **services and
  scheduled tasks** with suspicious paths (binaries in user-writable folders,
  encoded PowerShell), **Microsoft Defender exclusions**, and **what's executed
  recently** from Prefetch. Findings are ranked context, not verdicts — legit
  software trips some heuristics, so nothing is auto-removed.
- **Hardening scorecard** (Security) — a curated set of high-value Windows hardening
  checks (LLMNR, SMBv1, AutoRun, NLA, PowerShell logging, Guest account, PUA
  protection, always-elevated installers) scored out of 100, each with a reversible
  one-click fix that documents exactly what it changes.
- **Attack Surface Reduction rules** — set the key anti-ransomware/credential-theft
  rules to **Audit** (just logs) then **Block**, right from the app.
- **Recover from a scam** (Fix-It) — one guided pass after a remote-access incident:
  remote-access tools, persistence, Defender exclusions and admin accounts, followed
  by a clear, ordered checklist of what to do next. It flags things to review; it
  never deletes anything for you.
- One-click **Defender exclusion removal** (admin, reversible).

## [2.0.1] — 2026-06-14

### Changed
- The self-updater now shows a proper, on-theme **progress bar** — download stage,
  percentage and megabytes downloaded, with a moving indeterminate bar when the
  server doesn't report a size. (Visible on updates *from* this version onward, since
  it's the running version that draws the progress.)

## [2.0.0] — 2026-06-14

The "everyday fixes & gremlin hunting" release — the first of the v2 bundles.

### Added
- **Power, sleep & wake doctor** (Toolbox) — plain-English answers to "why won't it
  sleep", "what woke it at 3 AM", and "what's armed to wake it", built on `powercfg`.
  Reversible toggles to disarm a wake device or a wake-capable scheduled task.
- **Gremlin hunters** (Toolbox) — for the weird, intermittent stuff:
  - *Disk / CPU culprit* — what's actually hammering the disk when "nothing" is, named
    and explained (Search indexer, Defender, Windows Update…).
  - *USB drops* — devices that repeatedly reconnect, plus any in a fault state.
  - *Mark the freeze* — hit it the instant something hiccups and Benchly pulls every
    log entry around that moment.
- **Cache & shell repair** (Cleanup → Repair) — one-click fixes for blank icons, broken
  thumbnails, garbled fonts, a dead Microsoft Store, or a stuck Start search. Nothing
  touches your files.
- **Printer doctor** (Devices) — catches "offline" printers, a printer that got a new IP
  from DHCP (it pings the address), and duplicate drivers; bring a printer back online or
  print a test page.
- **"What changed?"** (Toolbox → Configuration baseline) — the comparison now spots
  everyday Windows settings that changed since your baseline (display language, default
  browser, taskbar alignment, app theme, file extensions, mouse buttons, text size), each
  with a one-click "put it back".

## [1.9.0] — 2026-06-14

The "update itself" release.

### Added
- **One-click updates.** When a newer version is published, **Check for updates**
  (click the version number, or Ctrl+K → "Check for Benchly updates") now offers
  **Download & install**. Benchly fetches the new build, verifies it, and restarts
  into the new version.
  - An **installed** copy updates in place via the installer (it closes Benchly,
    updates, and relaunches it).
  - A **portable** exe downloads the new file and hands off to a small helper that
    swaps it in and relaunches — no install required.
- Downloads are verified against the release's published **SHA-256 sums** before
  anything is run.

## [1.8.1] — 2026-06-14

A small polish release.

### Changed
- The glass appearance is now called **Frosted Glass** (it was previously named
  after a certain cloud). Same look — just a name that says what it is. Switch it
  from the Appearance menu in the title bar.
- Rewrote the README and the `docs/` set in a friendlier, more conversational
  voice, and added a gallery of screenshots.

## [1.8.0] — 2026-06-13

The "triage toolkit & app updates" release — eight new technician tools.

### Added — Updates & maintenance
- **App updates** (Software → App updates) — finds installed apps with a newer
  version via the Windows Package Manager (winget) and updates them individually
  or all at once, with live output.
- **Check for updates** — Benchly can check a configured GitHub release source for
  a newer version (set the source from the "What's new" panel).
- **More Windows tweaks** — Windows 11 classic right-click menu, faster shutdown
  (force hung apps), enable hibernation, kill lock-screen & Settings ads, verbose
  sign-in messages, and open Explorer to "This PC". Each documents what it changes
  and where, and is reversible.

### Added — Security & phishing triage
- **Trusted root certificate audit** (Security → Root certificates) — flags
  interception/adware roots (Superfish, antivirus HTTPS scanning, corporate
  proxies, dev tools) and unrecognised self-signed CAs, with weak-key/old-signature
  notes.
- **Listening ports** (Security → Listening ports) — every port the PC accepts
  connections on, the owning process, and whether that program is signed; unsigned
  listeners on a network interface are flagged.
- **Email header analyzer** (Security → Email headers) — paste raw headers to
  reconstruct the delivery path, find the originating IP, read SPF/DKIM/DMARC and
  catch the classic spoofing tells (Return-Path / Reply-To / brand mismatches).
  Parsed entirely locally.
- **URL / redirect unmasker** (Network) — expands shortened links and reveals the
  real destination, every hop in the chain, without running page scripts.

### Added — Diagnostics
- **Wi-Fi analyzer** (Network) — nearby networks, signal/band, and 2.4 GHz channel
  congestion across the non-overlapping 1 / 6 / 11 channels.
- **Performance snapshot** (Toolbox) — a 30-second "why is it slow right now?"
  capture of the top CPU, memory and disk offenders plus system pressure, ready to
  copy into a ticket.

## [1.7.0] — 2026-06-13

The "know who you're dealing with" release — domain & website intelligence.

### Added
- **Domain & website lookup** (Network) — type any domain or URL and get a
  one-screen trust check, with a plain-English verdict that flags young
  domains, invalid certificates and poor reputation:
  - *Registration (WHOIS/RDAP)* — registrar, registration / update / expiry
    dates, domain age, registry status flags, registrant org and abuse contact.
  - *DNS* — A / AAAA / NS / MX records, plus SPF and DMARC checks for how
    spoofable the domain's email is.
  - *Hosting* — the resolved IP, reverse DNS, and the owning network /
    organisation and country (via RDAP, no API key needed).
  - *TLS certificate* — issuer, validity window, an expiry countdown, whether
    it validates against the hostname, and the names it covers.
  - *Reputation* — VirusTotal domain verdict when an API key is configured.
  - Privacy: only the domain name leaves the machine (to rdap.org, and to
    VirusTotal if enabled), plus a TLS handshake to the host.

## [1.6.0] — 2026-06-12

Windows tweaks and full change-transparency.

### Added
- **Tweaks** tab (Cleanup) — reversible toggles across three groups:
  - *Performance*: Game Mode, hardware-accelerated GPU scheduling, stop background
    Store apps, and one-click power plans (Balanced / High / Ultimate).
  - *Privacy*: turn off advertising ID, tailored experiences, Start suggestions,
    tips, web results in Search, Copilot, Recall, location, and minimise telemetry.
  - *Interface*: left-align the taskbar, show file extensions / hidden files,
    seconds in the clock, dark mode — with a one-click Explorer restart.
- **In-app changelog** — click the version number (or Ctrl+K → "What's new") to see
  every release; a dot marks unseen updates.

### Changed
- **Every action that changes Windows now documents what it does and where** — repair
  tools show the exact paths/services they touch, each tweak shows its registry
  location, and destructive confirmations spell out the files/keys affected.

### Security & stability
- Full senior peer review and SOC security review before release. Hardening applied:
  a strict content-security-policy on the UI; the VirusTotal API key is now encrypted
  at rest with Windows DPAPI; file open/reveal is restricted to web links and report
  files (no arbitrary execution via the bridge); junction-safe cleanup deletion;
  secure temp-file creation; subprocess/stream-leak fixes; and many correctness/robustness
  fixes (poll retry caps, list-snapshot races, error-path handling).

## [1.5.0] — 2026-06-12

The "safety, cleanup & triage" release — 13 new features plus a glass-themed
appearance overhaul.

### Added — Security & malware triage
- **Autostart persistence map** (Security → Autoruns) — enumerates the full
  autostart surface (Run keys, Winlogon, IFEO, AppInit_DLLs, Active Setup,
  auto-start services, WMI consumers), Authenticode-checks each target, floats
  unsigned entries in temp/profile folders to the top, and checks any entry on
  **VirusTotal** with one click (hash-only, never uploads the file).
- **Browser hijack scan** (Security → Browser hijack) — hosts-file tampering,
  system proxy/PAC, and per-browser homepage & default-search hijacks.
- **Remote-access / scam aftermath check** (Security → Remote access) — detects
  installed/running remote-access tools (AnyDesk, TeamViewer, ScreenConnect…),
  lists local administrators and enabled accounts to review after a scam.

### Added — Cleanup & optimization (new Cleanup page)
- **Safe junk cleanup** — measures and clears temp files, browser/Windows
  caches, Update leftovers, crash dumps and the Recycle Bin. File-scoped only.
- **Large & duplicate file finder** — largest-N over a threshold, plus a
  byte-identical duplicate finder (size → SHA-1). Deletions go to the Recycle
  Bin (reversible).
- **Debloat** — curated, reversible per-user AppX removal; recommended bloat
  pre-ticked, system packages never touched.
- **Privacy & telemetry toggles** — documented, reversible switches (advertising
  ID, tailored experiences, Start suggestions, tips, telemetry level, activity
  history) showing current state.

### Added — Repair & guidance
- **Guided Fix-It runbooks** (new Fix-It page) — symptom-first wizards for
  No internet / No sound / Windows Update stuck / Can't print / Running slow,
  chaining diagnostics and safe, confirm-first fixes.
- **Restore-point safety net** (Toolbox) — one-click checkpoint before changes,
  list of existing points, and a shortcut to System Restore.
- **Backup posture audit** (Toolbox) — red/amber/green review of OneDrive folder
  backup, File History, restore points and system image. Audits, never backs up.

### Added — Deep inspection
- **Per-process deep inspect** (Processes → click a row) — a Process-Explorer /
  TCPView style drawer: loaded modules, open file handles, owning network
  connections, full command line, with open-location and end-task.
- **Reliability timeline** (Event log → Reliability) — Windows' stability index
  over time correlated with crashes, WHEA hardware errors and updates.
- **USB device history** (Devices) — every USB device ever connected, with serials.
- **Startup impact estimate** (Software → Startup) — High/Medium/Low boot-impact
  rating alongside each entry.

### Added — Appearance
- **Frosted Glass theme polish** — pronounced frosted-glass translucency, a
  customizable gradient background (presets + custom colours, persisted), and fully
  rounded Win11 window corners. The Graphite theme stays flat and solid.
- **Appearance menu** in the title bar to switch theme and background live.

### Changed
- Reusable Recycle Bin helper so all file deletions are reversible by default.

## [1.4.2] — 2026-06-12

### Added
- **Frosted Glass appearance** — an optional glass-and-gradient theme as a pure CSS
  skin (purple wash, frosted cards, colourful squircle nav icons, blue accent).
  Switchable live from the title bar, via `--theme frost`, or saved as default.
  One codebase, two looks — no fork.

## [1.4.1] — 2026-06-12

### Fixed
- **Dashboard "Not Responding" after ~20–30 minutes idle.** The live loop used
  `setInterval` with an `await` inside, so on display-sleep/throttle the queued
  ticks piled up and flooded the WebView2 message pump. Polling now self-chains
  with `setTimeout` (one pending tick max, paused while hidden).

### Added
- Crash logging + a liveness watchdog (`%APPDATA%\Benchly\benchly.log`):
  uncaught-exception hooks and a 30 s heartbeat (memory, threads, bridge age).
  Verified stable over a 7-hour-equivalent soak (memory flat, no leaks).
- `--turbo` soak-test mode (20× polling).

## [1.4.0] — 2026-06-12

The "Field Kit" release — 11 advanced technician tools.

### Added
- **LAN toolkit** (Network) — subnet scanner (ping sweep + ARP + reverse DNS +
  vendor lookup), saved-machine Wake-on-LAN, and DHCP/DNS health.
- **Port profile scan** — TCP-connect sweep of 25 common service ports + banners.
- **Fleet** page — remote machine snapshots over WinRM (credentials passed via
  environment, never stored) and cross-machine report comparison.
- **Live sensors** (System) — NVIDIA GPU temp/load/VRAM/power, disk temps,
  ACPI zones, LibreHardwareMonitor bridge for CPU cores when present.
- **Driver audit** (Devices) — third-party drivers with old/duplicate flags.
- **Memory diagnostic** launcher + past-results reader (Toolbox).
- **Battery health trend** (System) — one reading/day charted over time.
- **Ticket summary** (Toolbox) — paste-ready plain-text triage block.
- Report export now also writes a machine-readable **JSON twin** (powers Fleet
  comparison).

## [1.3.0] — 2026-06-12

Field-testing fixes plus the Security hub.

### Fixed
- **Report export hang** — generation moved to a background job with
  stage-by-stage progress and proper error surfacing; also renders a **PDF**.
- **Third-party antivirus mis-reported** — now reads Security Center, so
  Bitdefender/ESET/etc. are detected correctly (was Defender-only).
- **Dashboard slowdown** — visibility-aware polling and diffed DOM updates;
  fixed a stacked-interval bug on re-selecting the Processes page.
- **Hotfixes tab never populated** — falls back to Windows Update history.
- **Event log range change** — now reloads with a wider window and clear note.

### Added
- **Security hub** with antivirus products, defenses, and **VirusTotal** file
  reputation (local SHA-256, never uploads files).
- **Event-log triage summary** — events grouped by source with plain-English
  explanations and one-click remediation links; plus a Crashes/BSOD tab.
- Editorial title-bar meta cluster replacing the pill chips.

### Changed
- Full peer review of the codebase (36 findings): shared job store, single CIM
  date parser, thread-safe caches, removed dead code.

## [1.2.0] — 2026-06-12

Power-tools release.

### Added
- **Toolbox** — streamed repair tools (SFC, DISM scan/repair, chkdsk, winsock
  reset, Windows Update cache reset) and a **configuration baseline** snapshot +
  diff.
- **Devices** — problem-device (yellow-bang) audit with decoded error codes, and
  printer triage with stuck-queue purge.
- **Software** — scheduled-task audit, browser-extension audit, pending Windows
  Updates.
- **Event log** — BSOD/crash summary grouped by faulting module + minidump list.
- **Network** — WAN speed test (Cloudflare).
- **Command palette** (Ctrl+K) across every page and action.

### Changed
- Applied the typeui "Perspective" design language: vivid green accent, condensed
  display typeface (Bahnschrift), elevation-on-hover.

## [1.1.0] — 2026-06-12

Premium visual overhaul.

### Changed
- Rebuilt the UI to a flat, senior-grade dark design system (one accent, hairline
  borders, real type scale) — replacing the first-draft look.
- Elegant feature improvements: dashboard vitals strip, space-analyzer drill-down,
  sortable process table, health-audit remediation links, click-to-copy values,
  startup enabled/disabled state.

### Added
- Cached/pre-warmed collectors so deep pages open instantly.

## [1.0.0] — 2026-06-12

Initial release.

### Added
- Live dashboard (CPU/RAM/disk/network), full hardware/firmware inventory,
  SMART disk health + space analyzer, network adapter detail and tools
  (ping/traceroute/DNS/port/connections), process manager, installed software /
  startup / services / hotfixes, weighted health-score audit, event log, and a
  standalone HTML report.
- Single portable exe (PyInstaller) and an Inno Setup installer.
