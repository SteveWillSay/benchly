# The full tour

This is the long version — every page, every tool, what it reads and what it does. If you
just want the highlights, the [README](../README.md) has those. And if you're wondering
whether a particular button is safe to press, [privacy-and-safety.md](privacy-and-safety.md)
is the page you actually want.

Pages live down the left rail. Number key **1** opens Home, **2–9** jump to the pages they always have, **0** lands on
the Toolbox, and **Ctrl + K** searches every page and action by name.

Two things hold across every page below. **Hover almost anything — a page, a button, a tweak
toggle — and a plain-English tooltip explains what it does** before you click. And **anything
that needs administrator rights stays hidden until you elevate** (via **Run as admin** in the
title bar), rather than showing as a locked or greyed-out control — so the standard view is
only ever the things you can actually use. Where a feature below notes that it *wants* or
*needs* admin, that's one of the things that appears once you elevate.

---

## Home

The page Benchly opens on. One sentence says how this PC is doing; underneath, what needs
attention is listed worst first.

- **Verdict** — for example "This PC needs attention: 1 urgent problem and 3 things to look at."
- **Worklist** — each finding from the health audit as a row: a severity (Urgent, Look at, Note or
  Passed, shown as a shape and a word), what is wrong in plain words, and one button that opens
  the right page. Home only reads and navigates; it never changes anything.
- **Notes** — checks that need administrator rights, checks that could not be read, and whether
  updates have been checked this session (Home never starts that check itself).
- **Live now / This PC** — processor, memory, drive and network readings, and the PC's basics.
- **Check again** re-runs the audit.

The pages are grouped into five sections on the left rail — **Home**, **Inspect**, **Protect**,
**Fix** and **Manage** — with each section's pages as tabs across the top.

## Live view

What this PC is doing right now, on the second tab under Home.

- **Verdict** — one sentence naming what is working hard: the processor, memory, or a drive that
  is nearly full. Otherwise "Nothing is working hard right now." It changes only after five
  readings in a row agree, so a one-second spike does not make it flicker.
- **Processor, Memory, Drive activity, Network** — each with a graph that updates once a second
  (the loop pauses when the window is hidden, so it does not pile up work in the background).
- **Processor threads** — every thread's load at a glance.
- **Busiest processes** — what is using the processor and memory now; **All processes** opens
  the full list.
- **Drives** — a bar per drive; click one to see what is using the space.

The health score is on **Health audit** and the PC's basic facts are on **Home**.

Every other page starts the same way: one sentence at the top says what the page found, with when
it was checked beside it.

## System

The deep inventory — everything the machine actually *is*.

Make, model and serial; the OS edition and build; the CPU with its cores, cache and live
clocks; **every RAM module** on its own row (slot, size, speed, maker, part number); the
GPUs; the monitor's EDID; the motherboard; and the firmware — BIOS/UEFI version, Secure
Boot, TPM. Give it admin and it'll also pull **live sensors**: NVIDIA GPU temp/load/VRAM/
power, disk temperatures, ACPI thermal zones, and CPU core temps when a LibreHardwareMonitor
bridge is running (and it'll say so honestly when one isn't). On a laptop, a **battery
health trend** charts a reading a day across the battery's whole life.

For the overclockers and the home-lab crowd there's a deeper layer:

- **GPU stability & throttle forensics** — live core/memory clocks, the *reason* the GPU is
  throttling right now (power, thermal, or power-brake), and a 30-day history of GPU driver
  resets (TDRs / Event 4101). The honest answer to "is my overclock actually stable?"
- **Display refresh check** — reads each monitor's current mode against the fastest mode it
  could run at that resolution and flags one left below its best: the classic "I bought a
  144 Hz panel and Windows parked it at 60."
- **Virtualization health** — your WSL distros and their memory cap, ballooning WSL/Docker
  `ext4.vhdx` files (with an optional, non-destructive compact to reclaim the space),
  Hyper-V switches, and whether hardware virtualization is actually switched on in firmware.

And a few forensics cards for the awkward questions:

- **Battery & power efficiency** — battery wear and cycle count, and a short `powercfg`
  energy trace (admin) that names what's hurting efficiency: USB selective-suspend left off,
  a device blocking sleep, a thirsty driver.
- **Environment & PATH** — reads the Machine and User `PATH` straight from the registry and
  flags every entry that points at a folder that no longer exists, is a duplicate, or has a
  stray quote — the baffling "command not found / the wrong version runs" fixer. One click
  cleans the broken and duplicate entries, backing up the prior value first.
- **Installed runtimes** — the .NET Framework, .NET (Core/5+), Visual C++ redistributables
  and DirectX a program quietly needs, all in one place: the "app won't start, missing
  runtime" diagnosis.

## Storage

Physical disks first — model, bus, and **real SMART health**: temperature, wear, and
power-on hours (the wear and hours want admin). Then your volumes, with capacity and file
system. The **space analyzer** lets you dig into any folder with drive chips, a breadcrumb
trail, and a reveal-in-Explorer on every row — so "where did 200 GB go?" is about four
clicks, not an afternoon.

Beyond the live SMART snapshot, a **drive health forecast** *trends* the numbers that
actually matter — wear, and any read/write errors that are creeping up — over time, and
scores each drive's risk so you can swap a dying disk before it takes your data with it.
The trend sharpens the more you check; a small history is kept locally in
`%APPDATA%\Benchly\history`.

An **advanced storage health** card goes past SMART: whether **TRIM** is actually running on
your SSDs, the health of any **Storage Spaces** pool, the drives' **reliability counters**
(wear, temperature, read/write errors — wear and temperature want admin), how much space
**System Restore's shadow copies** are eating, and the filesystem **dirty bit** (set means
Windows wants a chkdsk at next boot).

## Network

Adapter and Wi-Fi detail, your public IP on request, and quick-target chips for the gateway
and DNS. Then the tools, each logging to a console you can copy from:

- **ping / traceroute / DNS lookup / port test / active connections / flush DNS** — the
  daily console grind, plus a WAN **speed test** via speed.cloudflare.com.
- **Domain & website lookup** — paste any domain or URL and you get a trust verdict back:
  WHOIS/RDAP registration (registrar, age, expiry, abuse contact), DNS records with SPF and
  DMARC, the resolved IP's host and country, a live look at the TLS certificate, and
  optional VirusTotal reputation. Young domains, dodgy certs and bad reputation all get
  called out in plain English.
- **URL / redirect unmasker** — give it a shortened link and it follows the redirect chain
  hop by hop to show you where it really lands, **without ever running the page's scripts**.
  It flags chained shorteners and client-side redirects it can't safely follow.
- **Wi-Fi analyzer** — nearby networks with signal (as a % and in dBm), band, and how
  congested the 2.4 GHz channels are across the non-overlapping 1 / 6 / 11.
- **LAN toolkit** — a subnet scanner (parallel ping sweep + ARP + reverse DNS + vendor
  lookup), saved-machine Wake-on-LAN, and a DHCP & DNS health check.
- **Bufferbloat test** — measures latency while the line's idle, then again while it's
  saturated, and grades the gap. It's the reason a video call falls apart the moment someone
  in the house starts a big download.

Below the tools, a **Sharing & firewall** panel for the silent "can't see the printer / it
keeps asking me to sign in" problems:

- **Network profile** — catches a connection left on **Public** (which blocks file/printer
  sharing and network discovery) and flips it to **Private** in a click, explaining what that
  changes.
- **Firewall** — the per-profile state (Domain/Private/Public, on/off, default inbound action)
  and the inbound *allow* rules that are actually enabled — app or port, on which profile,
  from where. Anything running from a user-writable folder (AppData/Temp/Downloads) gets
  flagged; near-duplicate rules are folded together. You can disable a single rule (confirmed,
  reversible).
- **Drives & credentials** — mapped network drives and their status (stale ones flagged), and
  the Credential Manager entries — **names and types only; the stored passwords are never read
  or shown**.
- **DNS & Winsock** — the live DNS resolver cache (an odd address for a site you know is a
  hijack hint) and the Winsock/LSP catalog, flagging any third-party layered providers (a
  classic adware foothold).

## Processes

A live process table you can sort by any column and filter as you type, with end-task on
hover. Click a row and a Process-Explorer-style drawer slides out: loaded modules, open
handles, the network connections it owns, and the full command line.

## Software

Installed apps (read straight from the registry, not a flaky WMI query), startup entries
with their on/off state and an estimated boot impact, services, and hotfix history. Plus
two audits — non-Microsoft **scheduled tasks** (failures first) and **browser extensions**
across Chrome/Edge/Brave/Firefox. (Wondering what's out of date? That has its own page now —
see [Updates](#updates).)

## Devices

The **problem-device audit** — those yellow-bang devices, with their Configuration Manager
error codes decoded into something a human can read — plus a **driver audit** (third-party
drivers, old/duplicate flagged), and **USB device history**: everything that's ever been
plugged in, serials and all.

The **printer doctor** goes past a stuck-queue purge: it catches printers Windows has marked
"offline," spots a network printer that grabbed a new IP from DHCP (it actually pings the
address to check), and flags duplicate drivers — then brings a printer back online or fires
off a test page in a click.

The **audio device doctor** is the "no sound / wrong output / can't pick a device" triage:
the playback and recording endpoints with their state (active / disabled / unplugged), the
two audio services everything depends on, and a one-click restart of them.

## Security

The trust hub, in tabs:

- **Overview** — every registered antivirus via Security Center (so Bitdefender, ESET and
  the like show as active instead of "no protection"), and firewall / BitLocker / UAC /
  Secure Boot / TPM at a glance.
- **Autoruns** — the full autostart map (Run keys, Winlogon, IFEO, services, scheduled
  tasks, WMI consumers…), each target signature-checked, with the unsigned ones in dodgy
  paths floated to the top and a one-click VirusTotal on any of them.
- **Browser hijack** — hosts-file tampering, system proxy/PAC, and per-browser homepage and
  default-search hijacks.
- **Remote access** — installed and running remote-access tools, plus the local admin
  accounts worth reviewing after a suspected scam.
- **Root certificates** — audits the trusted root store for interception and adware roots
  (Superfish, antivirus TLS-scanners, corporate proxies, dev tools) and any self-signed CA
  it doesn't recognise, with weak-key and old-signature notes alongside.
- **Listening ports** — every port the machine's accepting connections on, the process
  behind it, and whether that program's signed. Unsigned listeners on a network interface
  get flagged.
- **Email headers** — paste the raw headers from a suspicious email and Benchly rebuilds the
  delivery path, finds the originating IP, reads SPF/DKIM/DMARC, and points out the classic
  spoofing tells (Return-Path, Reply-To and display-name mismatches). All parsed right on
  your machine.
- **VirusTotal** — hash a local file or paste a hash. The file never leaves; only its
  SHA-256 does.
- **Persistence & exclusions** — the hiding spots a plain autoruns view flattens or misses:
  **WMI event subscriptions** (the classic fileless persistence), **services and scheduled
  tasks running from suspicious places** (binaries in user-writable folders, encoded
  PowerShell), the **Microsoft Defender exclusion list**, and **what's actually been run
  recently** read from Prefetch. Everything here is ranked *context*, not a verdict — plenty
  of legitimate software trips these heuristics, so nothing is ever auto-removed.
- **Hardening scorecard** — a curated set of high-value Windows hardening checks (LLMNR,
  SMBv1, AutoRun, Network Level Authentication, PowerShell logging, the Guest account, PUA
  protection, always-elevated installers) scored out of 100, each with a reversible one-click
  fix that spells out exactly what it changes. Sitting alongside it, the key **Attack Surface
  Reduction rules** (the anti-ransomware and credential-theft ones) can be flipped to **Audit**
  — just logging — and then to **Block**, straight from the app.

## Health Audit

Fourteen weighted checks across security, maintenance and resources, rolled into a score out
of 100 and a grade. A pass earns full marks, a warning half, a fail nothing — and anything
that can't run (no admin, no battery) is left out rather than counted against you. Every
failure comes with a one-click jump to the right Windows Settings page.

## Event Log

A **triage summary** that groups events by source and explains them in plain English, with
remediation links — so you read "your disk reported three bad sectors" instead of squinting
at Event ID 7. Then the raw log with level filters, a **Crashes** tab (BSOD bugchecks, dirty
shutdowns, app crashes grouped by faulting module, with the minidumps), and a **Reliability
timeline** that charts Windows' own stability index against crashes and updates. A **Boot
time** tab reads Windows' own boot-performance log: how long recent boots actually took (to
desktop, and to fully settled), the specific apps, drivers and services Windows blamed for
dragging it out, Fast Startup state and uptime, and a trend over time. (The detailed
breakdown needs admin; uptime and Fast Startup show without it.)

## Toolbox

The repair bench:

- **Repair tools** — SFC, DISM scan/repair, chkdsk, winsock reset, Windows Update cache
  reset, each streaming its output live and each spelling out exactly what it touches. Two more
  live here: a **component-store (WinSxS) analyzer** that measures the store, tells you how much
  is reclaimable and cleans it up (with an optional, clearly-warned Reset Base) — the honest
  answer to "where did the space on C: go?" — and a read-only **reserved-storage** check.
- **Pending restart** — reads every signal Windows leaves when it's waiting on a reboot to
  finish servicing (component servicing, Windows Update, files queued to move on boot, a queued
  rename, the ConfigMgr client if there is one) and explains each in plain English. Until you
  reboot, new updates and some installers quietly fail — so this is often the first thing to
  check. One-click restart when you're ready.
- **Update doctor** — the recent Windows Update history with the cryptic `0x800f…` / `0x80070…`
  result codes **decoded into plain English and what to do**, the last successful scan and
  install, and the health of the services updates rely on. It treats the cause where the
  Update-cache reset treats the symptom. (It's also the **History & health** tab of the
  [Updates](#updates) page, which is where *checking for* updates lives.)
- **Configuration baseline** — snapshot installed software, services and startup while the
  machine's healthy, then compare later to see precisely what changed. The **"what changed?"**
  diff also catches everyday Windows settings that have drifted since the snapshot — display
  language, default browser, taskbar alignment, app theme, file associations, mouse buttons,
  text size — each with a one-click "put it back."
- **Performance snapshot** — a 30-second "why's it slow *right now*?" capture of the top CPU,
  memory and disk offenders plus overall pressure, ready to paste into a ticket.
- **Restore point** and **backup-posture** cards, a **memory diagnostic** launcher, and a
  paste-ready **ticket summary** for your PSA.
- **Power, sleep & wake doctor** — plain-English answers to "why won't it sleep," "what woke
  it at 3 AM," and "what's even allowed to wake it," all built on `powercfg`. Reversible
  toggles let you disarm a wake-happy device or a wake-capable scheduled task on the spot.
- **Gremlin hunters** — for the weird, intermittent stuff that's gone by the time you look:
  - *Disk / CPU culprit* — what's *actually* hammering the disk or CPU when "nothing" is,
    named and explained (Search indexer, Defender, Windows Update…).
  - *USB drops* — devices that keep reconnecting, plus anything sitting in a fault state.
  - *Mark the freeze* — hit it the instant something hiccups and Benchly scoops up every log
    entry from around that moment, so an intermittent stall leaves a trail.

## Updates

"Is this machine up to date?" used to mean looking in three places. Now it's one page and one
button: **Check for updates** asks every source at once. The page answers in one sentence, then
lists what it found as rows, worst first — a pending restart, Windows updates, apps, Benchly —
and each row opens to its detail where it is. Results land as each source answers, so the quick
ones don't wait for the slow one.

- **Windows.** Benchly asks Windows' own update service what's pending — the same question
  Settings asks — and shows each update with what it *is* (security, driver, definitions,
  feature…), its severity, size, a link to the **KB article**, and whether it'll need a restart.
  Optional updates are tagged so they don't look like a problem. It uses whichever server the PC
  is set up for, so on a **WSUS-managed** machine you see what your administrators have approved,
  and the page says so. If the search fails you get the reason in plain English rather than a
  hex code. Installing stays with Windows: one click opens Windows Update in Settings, where the
  licence terms, restarts and active hours are handled properly.
- **Apps.** Two checks, merged into one list. The **Windows Package Manager (winget)** covers
  every installed app its catalogue recognises. Alongside it, Benchly's own **official-source**
  check compares a curated list of common apps (browsers, IT and dev tools, media, utilities)
  against each vendor's own version endpoint or GitHub Releases — no package manager involved,
  so it still works on locked-down machines where endpoint protection blocks winget. An app both
  know about appears once, tagged with who found it. From there: **Update** one app, **Update
  all** that winget can (with live output), or open the vendor's **official download page**.
  Every install asks first.
- **Benchly.** Whether there's a newer build of Benchly itself — the same check as clicking the
  version number.
- **Restart.** Whether Windows is waiting on a reboot. It matters here because a pending restart
  is the usual reason the *next* update won't install.
- **History and health.** A view of its own, opened from the side column: the recent Windows
  Update history with result codes decoded, the last successful scan and install, and the health
  of the update services. **Back to updates** returns to the list.

It's careful by default. **Nothing is checked until you press the button** — every source is a
network lookup, so none of it runs on its own. The **source switches** under the verdict let you
turn any of the four off, and Benchly remembers per PC. And on a **work PC** (domain- or
Entra-joined, or pointed at WSUS) winget starts **switched off**, because security software on
managed machines often blocks it — switch it on if your organisation allows it. No tool can
check *every* app; the page tells you how many programs are installed and what each source can
cover, rather than implying the rest are fine. The same goes for failures: if a source can't be
reached or an app can't be compared, the row says **Partly checked** or **Couldn't check** —
never a green "Up to date".

## Fix-It

Symptom-first runbooks for the everyday gripes — no internet, no sound, Windows Update stuck,
can't print, running slow — that chain the right diagnostics together and offer safe,
confirm-first fixes as they go. There's also a **Recover from a scam** runbook: one guided
pass after a remote-access incident that checks remote-access tools, persistence, Defender
exclusions and admin accounts, then hands you a clear, ordered checklist of what to do next.
It only ever flags things for you to review — it never deletes anything on its own.

## Helper

The page for when *you're* the family's IT person and you're fixing a relative's PC — big,
friendly buttons, plain language, nothing that needs explaining over the phone.

- **Text my tech person** — a plain-English summary of what looks wrong, ready to copy
  straight into a message to whoever fixes the computer.
- **Calm this computer down** — silences taskbar widgets, tips, lock-screen ads, Start
  suggestions, Start web search, the advertising ID and tailored experiences, all in one
  click. Every bit of it is reversible from Cleanup → Tweaks.
- **Make it normal again** — instant, reversible text-size presets for the "everything's
  suddenly huge (or tiny)" call, plus a jump into the display settings.
- **Camera & microphone doctor** — the "works everywhere except Zoom" fix: it checks the
  Windows privacy permission and which app currently holds the device, and lets you allow a
  blocked app in a click.
- **BitLocker recovery key** — shows which drives are encrypted, whether a recovery key
  exists, and reveals it (with admin) so you can save it somewhere safe *before* a repair ever
  demands it. The key is never logged, never cached, and never sent anywhere.
- **Rescue my photos & documents** — copies Desktop, Documents and Pictures onto a drive you
  plug in. It only ever *copies*, never moves, so a failing source disk is never written to.
- **Is this a scam?** — paste a suspicious email or link and get a simple red / amber / green
  read, built on the same email-header and URL tools from the Security page.

## Cleanup

- **Junk** — measure and clear temp files, caches, Update leftovers, crash dumps and the
  Recycle Bin. File-scoped, and it won't follow junctions.
- **Large & duplicate** — the biggest files over a threshold, plus a byte-for-byte duplicate
  finder. Deletions go to the Recycle Bin, so they're undoable.
- **Debloat** — curated, reversible removal of the preinstalled junk; the obvious bloat comes
  pre-ticked, and system packages are never touched.
- **App remnants** — finds the leftovers uninstalled or half-removed **Store / UWP (AppX)** apps
  leave behind: orphaned per-user data folders under `%LOCALAPPDATA%\Packages` (with the space
  each is using), and broken package registrations Windows still lists but whose files are gone.
  Read-first — the data folders go to the Recycle Bin (reversible, and scoped so only folders
  under your `Packages` directory are ever touched), a broken registration is cleared with
  `Remove-AppxPackage`. Browser/IE AppContainer sandbox folders are filtered out so they're never
  mistaken for remnants.
- **Shell & cache repair** — one-click fixes for the cosmetic Windows breakages: blank or
  wrong icons, broken thumbnails, garbled fonts, a dead Microsoft Store, or a Start search
  that's stopped finding anything. It rebuilds the relevant caches and restarts the shell —
  none of it touches your files.
- **Tweaks** — a shelf of documented, reversible Windows toggles across Performance, Privacy,
  Interface, and Ads & noise (Game Mode, GPU scheduling, power plans, Copilot, Recall, the
  Win11 classic right-click menu, faster shutdown, lock-screen ads, and plenty more). Each
  one shows you the exact registry key it writes.

## Fleet

For when it's more than one machine: compare exported report JSONs side by side to spot
drift, and pull **remote snapshots over WinRM** (credentials passed through the environment
for that single call, never stored).

## Workplace

The page for the corporate and small-business machines an IT pro actually looks after. Four
tabs — three read-only, one that configures.

**Posture** is read-only — the "what kind of machine is this, and is it set up right?" view:

- **Activation & licensing** — read through CIM (no slmgr pop-ups): whether Windows is
  activated, the licence channel (OEM / Retail / Volume), and the product key embedded in the
  machine's firmware — its own key, handy to recover before a reinstall.
- **Identity & domain** — a one-line verdict from `dsregcmd`: Entra (Azure AD) joined, hybrid,
  AD domain-joined, Entra-registered, or just an unmanaged workgroup PC, plus SSO (PRT) and
  tenant detail. The fast "why won't Teams / Outlook / SSO sign in" answer.
- **Group Policy** — which GPOs actually applied (computer and user scope), when policy last
  refreshed, and any that were filtered out. Computer scope wants admin; user scope shows
  without.
- **Clock & time sync** — where the machine gets its time, how far off it is *right now*
  (measured against an NTP server), the time-service state, and a one-click resync. Clock
  drift quietly breaks HTTPS, Kerberos, MFA and licensing.

**Applied policies** is read-only — the honest answer to "what is my management *actually*
doing to this machine?" Benchly walks the policy registry hives and lists **every Group Policy
and MDM setting that's genuinely in force**, grouped by area (Windows Update, BitLocker,
Defender, Edge, privacy/telemetry, security options, and so on). Each row shows the setting's
**registry key, value type and value**, so you're reading what was applied rather than trusting
that *something* was. It works without admin — these policy hives are world-readable — and you
can export the lot to JSON for documentation. (This is the receipts; the *Posture → Group
Policy* card just tells you which GPO objects applied.)

**Corporate IT** is read-only — the management and security stack layered onto the machine:

- **Management agents** — the ConfigMgr / SCCM client (with its version), the Intune Management
  Extension, and MDM enrolment (provider and the enrolled account), each shown present/running.
- **Security & EDR** — Microsoft Defender for Endpoint (the Sense sensor) and the common
  third-party endpoint agents (CrowdStrike Falcon, SentinelOne, VMware Carbon Black, Sophos,
  Cylance), with their running state.
- **VPN & ZTNA** — Cisco AnyConnect / Secure Client, Palo Alto GlobalProtect, Zscaler,
  Tailscale, OpenVPN.
- **Backup** — Veeam, Acronis, Cohesity, CrashPlan / Code42.
- **Update management & network** — whether Windows Update is pointed at **WSUS** or governed by
  **Update for Business** policy, the system **proxy** (and any PAC), and managed-network signals.

It's pure detection and reporting — Benchly reads what's installed and what state it's in, and
changes none of it.

**Managed baseline** is the configurator for standalone, unmanaged PCs — set the policies an
admin normally pushes via GPO or Intune, right here:

- **Windows Update for Business** — defer quality and feature updates, pin to a version, and
  control restart and driver behaviour.
- **BitLocker** — require a startup TPM+PIN and set a minimum PIN length.
- **Diagnostic data**, **auto-lock timeout**, and **UAC**.

Every control is read first; applying is opt-in per item, shows the exact registry key it
writes, and is reversible — **Clear** deletes the policy and returns the setting to its
Windows default. Two guards run alongside: a warning when the machine is already centrally
managed (real GPO/MDM would overwrite local changes), and SKU/hardware awareness (a startup
PIN needs a TPM; the "Security" telemetry level needs Enterprise). The local password and
lockout policy is shown read-only for reference. Changes need admin; you can export the whole
policy state to JSON for documentation.

## Export Report

One click gives you a clean, standalone **HTML** report and a **PDF**, built in the
background with stage-by-stage progress, plus a machine-readable **JSON twin** saved next to
them that powers the Fleet comparison. Hand the HTML or PDF to a client; keep the JSON for
yourself.
