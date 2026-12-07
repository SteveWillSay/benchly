# Design system

Benchly's UI is hand-written CSS — no framework, no build step. But it isn't ad hoc: there's
a deliberate token set and a small component vocabulary, declared at the top of
[`ui/css/app.css`](../ui/css/app.css). This doc writes that system down so it stays consistent
release to release, and is honest about where it has drifted.

The house style since v3.0.0 ("Triage"): **light and Windows-native by default, flat surfaces,
hairline borders, one accent, base-4 spacing, and severity shown as a shape and a word.**

## Tokens

All tokens live in `:root` in `app.css` (the light theme). `html[data-theme="dark"]` in the same
file and `ui/css/theme-chevron.css` override the *values*, never the names — so everything
downstream just reads the token.

| Group | Tokens | Light | Dark |
|---|---|---|---|
| **Surfaces** | `--canvas` `--surface` `--raised` `--overlay` | `#F3F4F6` `#FFFFFF` `#FFFFFF` `#FFFFFF` | `#15181D` `#1D2127` `#242930` `#262B33` |
| **Borders** | `--border-1` `--border-2` `--border-3` | `#D9DDE3` `#C5CAD1` `#808893` | `#323841` `#414853` `#6E7783` |
| **Control outline** | `--control` (buttons and fields, 3:1 on every ground); `--line` = `--border-1` | `#808893` | `#6E7783` |
| **Text** | `--text-1` `--text-2` `--text-3` | `#1B1F24` `#5B6470` `#646C78` | `#ECEEF1` `#A7B0BC` `#929BA7` |
| **Accent** | `--accent` `--accent-text` `--on-accent` (`--accent-bg` is the accent at 10–14%) | `#0F5FBF` `#0F5FBF` `#FFFFFF` | `#5AA2F5` `#7DB6FA` `#0B1B2E` |
| **Focus / brand** | `--focus` and `--brand-grad` both resolve to `--accent`; only Chevron makes `--brand-grad` a gradient | | |
| **Status** | `--ok` `--warn` `--crit` `--info` `--unk`, each with a `-bg` tint | `#1E7A46` `#7A4F00` `#B3261E` `#0F5FBF` `#5B6470` | `#56C288` `#E8B339` `#FF7B72` `#7DB6FA` `#A7B0BC` |
| **Status marks** | `--warn-mark` (the triangle, where `--warn` text would be too dark) | `#C28500` | `#E8B339` |
| **Solid danger** | `--crit-solid` `--crit-solid-hover` `--on-crit` | `#B3261E` `#9A1F18` `#FFFFFF` | `#FF7B72` `#FF958D` `#2B0A08` |
| **States** | `--hover` `--hover-strong` `--track` (bar and ring tracks) `--scrim` (dialog veil) `--tile-scrim` (treemap label darkening) | text colour at 4% / 8%, `#CDD2D9`, 42% veil, `0.20` | text colour at 4.5% / 10%, `#3A414B`, 60% veil, `0.50` |
| **Chart series** | `--cpu` `--ram` `--dsk` `--net` | `#0F5FBF` `#6B4FBB` `#B26A00` `#1E7A46` | `#5AA2F5` `#A08BE8` `#E8B339` `#56C288` |
| **Radii** | `--r1` (6px, controls) `--r2` (8px, surfaces) | | |
| **Shadow** | `--shadow-overlay` — the one elevation, for overlays and popovers | | |
| **Type** | `--font` (Segoe UI Variable Text) `--font-display` (Segoe UI Variable Display) `--mono` (Cascadia Mono; consoles, hashes and code only, never small labels) | | |

`app.css` is the source of truth; if a value here disagrees with it, the file wins and this table
needs correcting.

### Type scale

Sizes are raw `px` (there are no size tokens yet). **13px is the floor and the body size.** The
scale in use is **13 / 14 / 16 / 28**, with 28px for the page verdict (a few 15px and 30–32px
strays remain in `app.css`). Nothing a person has to read
is smaller than 13px; 11–12px survives only in a few fixed-size marks in `app.css` (the number
inside a processor-thread cell, keyboard-key hints, the version stamp on the rail).

## Components

The working vocabulary, all in `app.css`:

| Component | Variants | Notes |
|---|---|---|
| **Verdict** `h1.verdict` + `.verdict-sub` | one per page, ids `vd-<page>` / `vs-<page>` | The page's first line: one plain sentence saying what was found. `aria-live`, set with `setVerdict(page, text, note)`. The sub-line carries when it was checked and the page's main control. |
| **Worklist** `.worklist` > `.wl-row` | `.wl-head` group headings | Rows sorted worst first. Built with `wlRow({sev, title, meta, detail, sub, btn})`: a severity, an `h2.wl-title`, one line of detail, at most one button. |
| **Severity** `.sev` | `.sev-urgent` (filled square) `.sev-look` (triangle) `.sev-note` (ring) `.sev-passed` (tick) | Always a shape and a word, never colour alone. Pills, toasts and timeline dots reuse the same shapes. |
| **Page columns** `.home-cols` | `.worklist` + `aside.home-side` | The side column holds context (`h2` + `.side-p`), never actions the page depends on. |
| **Button** `.btn` | `.primary` `.ghost` `.danger` (+`.danger.solid`), `.small` | hover, active, disabled, focus-visible. One primary button per view. |
| **Rail and tabs** `.rail-item` `.nav-item` | active | Five sections on the rail; each section's pages are tabs. |
| **Pill / chip** `.pill` `.chip` | status colours via `--ok/warn/crit/info/unk` | |
| **Toggle** `.switch`, `.uc-src` | on/off | `role="switch"` with `aria-checked`. |
| **Card / panel** `.card` `.table-wrap` | | For pages not yet converted to a worklist. |
| **Table** | sortable, filterable, row-hover actions | |
| **Bar** `.bar` > `.fill` | | Track in `--track`. |
| **Toast** `.toast` | info / bad / good | timed dismiss |
| **Modal** `.modal` + `#palette` | | open/close |
| **Empty state** `.empty` | title + hint | Says what to do next. |

Global: `:focus-visible` draws a 2px `--focus` ring everywhere — keep it.

## Theming

Themes are pure token overrides keyed off an attribute on `<html>`:

```css
html[data-theme="dark"] { --canvas: …; --surface: …; /* same token names, new values */ }
```

`<html data-theme>` always holds the resolved theme (light, dark or chevron); "Match Windows" is
resolved in `app.js`, and the window's title bar is set to match from `app.py`. To add a theme:
copy the Chevron file, change the `data-theme` key and the values — never introduce new component
CSS in a theme, only token values.

### Windows contrast themes

The `@media (forced-colors: active)` block at the end of `app.css` redraws everything that is
painted with a background colour (which a contrast theme removes) in system colours: the severity
shapes, bars, the active-tab underline, switches, processor-thread cells and chart keys. Anything
new that shows state with a background needs a line there.

## Known gaps (audit backlog)

1. **Type sizes aren't tokenised.** About 270 inline `font-size:13px` declarations in `index.html`
   and `app.js` are left over from snapping small text up to the floor; they should become the
   default or a class.
2. **Pill radius `999px` isn't a token** (4 places). Add `--r-pill`.
3. **Screen-reader behaviour is untested by ear.** Roles, names and live regions are in place and
   checked in code, but no release has been run through Narrator end to end.
4. **Contrast themes are tested by forcing the mode in the browser engine**, which proves the
   structure survives but not how each of Windows' own contrast palettes looks.
5. **Nine pages still use cards under their verdict** (Security overview, Storage, Network,
   Workplace, Cleanup, Toolbox, Fix-It, Helper, Fleet); they are to move to worklists.

> Not a gap: the hex literals in `app.js` are the theme **background-preset** swatches —
> that's data, not chrome, and belongs inline.
