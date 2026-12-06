"""Pending Windows Updates via the Microsoft.Update.Session COM searcher.

Listing is reliable without extra tooling; installing is not (USOClient verbs are
undocumented on Win 11), so we list + deep-link into Settings and stay honest.

The search goes wherever this PC is *configured* to look — Microsoft Update on a
standalone machine, the organisation's WSUS server on a managed one. Benchly never
overrides that, so a managed PC only ever reports what its admins have approved.
"""

import re

from .ps import ps_json, as_list
from . import wuhistory

# Always emits a wrapper object: zero pending updates must produce JSON too,
# otherwise "fully patched" is indistinguishable from "search failed". A failed
# search comes back as an HRESULT so the UI can say *why* in plain English.
# NOTE: a constant script — nothing is ever interpolated into it.
_PENDING_PS = r"""
$out = [ordered]@{ updates = @(); hresult = $null; message = $null }
try {
    $session = New-Object -ComObject Microsoft.Update.Session -ErrorAction Stop
    $session.ClientApplicationID = 'Benchly'
    $searcher = $session.CreateUpdateSearcher()
    $result = $searcher.Search("IsInstalled=0 and IsHidden=0")
    $out.updates = @($result.Updates | ForEach-Object {
        [pscustomobject]@{
            Title      = [string]$_.Title
            KB         = (@($_.KBArticleIDs) -join ',')
            Severity   = [string]$_.MsrcSeverity
            Downloaded = [bool]$_.IsDownloaded
            SizeMB     = [math]::Round([double]$_.MaxDownloadSize / 1MB, 1)
            Categories = (($_.Categories | ForEach-Object { $_.Name }) -join ', ')
            Type       = [int]$_.Type
            Optional   = [bool]$_.BrowseOnly
            Reboot     = [int]$_.InstallationBehavior.RebootBehavior
            Released   = if ($_.LastDeploymentChangeTime) { $_.LastDeploymentChangeTime.ToString('yyyy-MM-dd', [Globalization.CultureInfo]::InvariantCulture) } else { $null }
        }
    })
} catch {
    $e = $_.Exception
    while ($e.InnerException) { $e = $e.InnerException }
    $out.hresult = [int]$e.HResult
    $out.message = [string]$e.Message
}
[pscustomobject]$out
"""

_SEV_RANK = {"Critical": 0, "Important": 1, "Moderate": 2, "Low": 3, "": 4}

# What kind of update is this? First match wins — ordered most → least urgent.
_KINDS = (
    ("Security", ("security updates",)),
    ("Critical", ("critical updates",)),
    ("Definitions", ("definition updates",)),
    ("Driver", ("drivers",)),
    ("Feature", ("upgrades", "feature packs")),
    ("Service pack", ("service packs",)),
    ("Rollup", ("update rollups",)),
    ("Tools", ("tools",)),
)
_KIND_RANK = {"Security": 0, "Critical": 1, "Definitions": 2, "Rollup": 3, "Update": 4,
              "Service pack": 5, "Tools": 6, "Driver": 7, "Feature": 8}

_KB_RE = re.compile(r"^\d{4,8}$")
# MaxDownloadSize is an upper bound across every payload variant; for cumulative
# updates it can be absurd (tens of GB). Past this, showing it only misleads.
_SANE_MB = 20_000


def _kind(categories, utype):
    low = (categories or "").lower()
    if utype == 2:
        return "Driver"
    for name, needles in _KINDS:
        if any(n in low for n in needles):
            return name
    return "Update"


def _kbs(raw):
    """KB article numbers as digit strings. They become part of a support URL,
    so anything that isn't purely numeric is dropped rather than trusted."""
    return [k for k in (p.strip() for p in str(raw or "").split(",")) if _KB_RE.match(k)]


def _search_error(hresult, message):
    hexs, decoded = wuhistory.decode_hresult(hresult)
    meaning = (decoded or {}).get("meaning")
    advice = (decoded or {}).get("advice")
    if not meaning or meaning.startswith("Unrecognised"):
        meaning = (message or "").strip() or "The Windows Update search failed"
        advice = advice or ""
    return {"ok": False, "error": meaning, "advice": advice, "hresult": hexs}


def get_pending_updates():
    """Slow (10–60 s) — the searcher talks to the WU service. Called on demand only."""
    result = ps_json(_PENDING_PS, timeout=180)
    if not isinstance(result, dict):
        return {"ok": False, "hresult": None, "advice": "",
                "error": "Windows Update search failed (service unavailable or no internet)."}
    if result.get("hresult") is not None:
        return _search_error(result.get("hresult"), result.get("message"))

    updates = []
    for u in as_list(result.get("updates")):
        if not isinstance(u, dict):
            continue
        try:
            utype = int(u.get("Type") or 1)
        except (TypeError, ValueError):
            utype = 1
        try:
            reboot = int(u.get("Reboot") or 0)
        except (TypeError, ValueError):
            reboot = 0
        size = u.get("SizeMB")
        if not isinstance(size, (int, float)) or size <= 0 or size > _SANE_MB:
            size = None
        categories = u.get("Categories") or ""
        kbs = _kbs(u.get("KB"))
        updates.append({
            "title": u.get("Title") or "(untitled update)",
            "kb": kbs,
            "kb_url": f"https://support.microsoft.com/help/{kbs[0]}" if kbs else None,
            "severity": u.get("Severity") or "",
            "kind": _kind(categories, utype),
            "optional": bool(u.get("Optional")),
            "downloaded": bool(u.get("Downloaded")),
            "size_mb": size,
            "reboot": reboot == 1,          # 1 = always needs a restart
            "released": u.get("Released") or None,
            "categories": categories,
        })
    updates.sort(key=lambda x: (x["optional"], _SEV_RANK.get(x["severity"], 4),
                                _KIND_RANK.get(x["kind"], 4), x["title"]))
    return {"ok": True, "updates": updates}
