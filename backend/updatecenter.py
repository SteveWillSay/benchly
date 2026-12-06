"""Update center — one check across every update source.

"Is this PC up to date?" used to mean four separate buttons on three pages. This
module runs them as ONE background job and reports each source as it lands:

  windows  pending Windows Updates (the WU agent's own search — Microsoft Update,
           or the organisation's WSUS on a managed PC; never overridden)
  winget   apps the Windows Package Manager can upgrade
  catalog  a curated list of common apps, checked against each vendor's OFFICIAL
           source over plain HTTPS (works where winget is blocked)
  benchly  Benchly's own latest release

It only ever *reads*. Nothing is downloaded or installed here; installing stays an
explicit, confirmed action elsewhere (winget per app, Windows Update in Settings).

Two deliberate safety choices:
  * Nothing runs until the technician presses Check — every source touches the
    network, and nothing in Benchly leaves the machine quietly.
  * winget is OFF by default on a managed PC (domain / Entra joined, or WSUS),
    because endpoint protection on corporate machines often blocks package-manager
    behaviour. The choice is the technician's and is remembered per machine — the
    settings file roams with the user, so each choice is stored against the machine
    it was made on and never follows them to another PC.
"""

import ctypes
import hashlib
import threading
import winreg

from . import (appupdates, corpnet, pendingreboot, selfupdate, settings, software,
               updates, winget, wuhistory)
from .jobs import JobStore

SOURCES = ("windows", "winget", "catalog", "benchly")
_PREF_KEY = "update_sources"
_STATUS_ORDER = {"update": 0, "unknown": 1, "current": 2}

_jobs = JobStore()


# --------------------------------------------------------------------------- #
# is this a managed PC?  (cheap, local, read-only — no PowerShell)
# --------------------------------------------------------------------------- #
def _domain_joined():
    try:
        netapi = ctypes.WinDLL("netapi32")
        netapi.NetGetJoinInformation.argtypes = [
            ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_void_p), ctypes.POINTER(ctypes.c_int)]
        netapi.NetGetJoinInformation.restype = ctypes.c_uint
        netapi.NetApiBufferFree.argtypes = [ctypes.c_void_p]
        name, status = ctypes.c_void_p(), ctypes.c_int()
        if netapi.NetGetJoinInformation(None, ctypes.byref(name), ctypes.byref(status)) != 0:
            return False
        if name:
            netapi.NetApiBufferFree(name)
        return status.value == 3          # NetSetupDomainName
    except Exception:
        return False


def _entra_joined():
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                            r"SYSTEM\CurrentControlSet\Control\CloudDomainJoin\JoinInfo") as k:
            return winreg.QueryInfoKey(k)[0] > 0
    except OSError:
        return False


def _wsus_policy():
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                            r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU") as k:
            return winreg.QueryValueEx(k, "UseWUServer")[0] == 1
    except OSError:
        return False


def _managed():
    """Why this PC looks organisation-managed — an empty list means it doesn't."""
    reasons = []
    if _domain_joined():
        reasons.append("domain-joined")
    if _entra_joined():
        reasons.append("Entra-joined")
    if _wsus_policy():
        reasons.append("updates managed by WSUS")
    return reasons


# --------------------------------------------------------------------------- #
# which sources to check (remembered per machine)
# --------------------------------------------------------------------------- #
def _machine_key():
    """A stable, opaque name for THIS PC. settings.json lives in the roaming profile,
    so a choice has to be tied to the machine it was made on; the raw MachineGuid is
    hashed so the identifier itself never lands in a file that travels."""
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography", 0,
                            winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as k:
            guid = str(winreg.QueryValueEx(k, "MachineGuid")[0])
        return "pc-" + hashlib.sha256(guid.lower().encode("utf-8")).hexdigest()[:16]
    except OSError:
        return "pc-unknown"


def _all_saved():
    try:
        saved = settings.get(_PREF_KEY)
    except Exception:            # an unreadable settings file must not take the page down
        saved = None
    return saved if isinstance(saved, dict) else {}


def _saved():
    """This machine's explicit choices: {source: bool}, plus `winget_managed` — whether
    the PC was managed when winget was last chosen."""
    mine = _all_saved().get(_machine_key())
    if not isinstance(mine, dict):
        return {}
    return {k: v for k, v in mine.items()
            if (k in SOURCES or k == "winget_managed") and isinstance(v, bool)}


def prefs():
    saved = _saved()
    has_winget = winget.available()
    managed = _managed()
    if managed and saved.get("winget") and saved.get("winget_managed") is False:
        # winget was switched on while this PC was unmanaged, and it has since been
        # joined to an organisation — that old yes doesn't cover the new situation.
        saved.pop("winget")
    defaults = {"windows": True, "catalog": True, "benchly": True,
                "winget": has_winget and not managed}
    enabled = {s: saved.get(s, defaults[s]) for s in SOURCES}
    if not has_winget:
        enabled["winget"] = False
    return {
        "ok": True,
        "sources": enabled,
        "winget_available": has_winget,
        "managed": managed,
        # winget is off because of the managed-PC default, not a choice the user made
        "winget_held_back": has_winget and bool(managed) and "winget" not in saved,
        "catalog_size": appupdates.catalog_size(),
    }


def set_source(name, enabled):
    name = str(name)
    if name not in SOURCES:
        return {"ok": False, "error": "Unknown update source."}
    saved = _saved()
    saved[name] = bool(enabled)
    if name == "winget":
        saved["winget_managed"] = bool(_managed())
    everything = {k: v for k, v in _all_saved().items()        # other machines' choices stay
                  if k.startswith("pc-") and isinstance(v, dict)}
    everything[_machine_key()] = saved
    try:
        result = settings.set_value(_PREF_KEY, everything)
    except Exception as e:
        return {"ok": False, "error": f"Couldn't save that choice: {e}"}
    if not result.get("ok"):
        return result
    return prefs()


# --------------------------------------------------------------------------- #
# the sources
# --------------------------------------------------------------------------- #
def _future(fut, fallback):
    try:
        value = fut.result()
        return value if isinstance(value, dict) else fallback
    except Exception:
        return fallback


def _src_windows(job):
    from concurrent.futures import ThreadPoolExecutor
    # The search is the slow part (10–60 s); read the context alongside it.
    with ThreadPoolExecutor(max_workers=2) as ex:
        f_health = ex.submit(wuhistory.wu_health)
        f_mgmt = ex.submit(corpnet.update_management)
        res = updates.get_pending_updates()
        health = _future(f_health, {})
        mgmt = _future(f_mgmt, {})

    out = {
        "management": mgmt.get("mode") or "",
        "managed": bool(mgmt.get("wsus")) or "WSUS" in (mgmt.get("mode") or ""),
        "last_search": health.get("last_search"),
        "last_install": health.get("last_install"),
        "service_concern": [s.get("name") for s in (health.get("services") or [])
                            if isinstance(s, dict) and s.get("concern")],
    }
    if not res.get("ok"):
        return {"state": "error", "error": res.get("error") or "The Windows Update search failed.",
                "advice": res.get("advice") or "", "hresult": res.get("hresult"), **out}

    ups = res.get("updates") or []
    main = [u for u in ups if not u.get("optional")]
    return {
        "state": "done",
        "updates": ups,
        "count": len(main),
        "optional": len(ups) - len(main),
        "critical": sum(1 for u in main if u.get("severity") == "Critical"),
        "important": sum(1 for u in main if u.get("severity") == "Important"),
        "security": sum(1 for u in main if u.get("kind") == "Security"),
        "needs_restart": any(u.get("reboot") for u in main),
        **out,
    }


def _src_winget(job):
    r = winget.list_updates()
    if not r.get("ok"):
        if r.get("error") == "no_winget":
            return {"state": "error", "error": "winget (App Installer) isn't available on this PC."}
        return {"state": "error", "error": r.get("error") or "winget didn't answer."}
    rows = r.get("updates") or []
    return {"state": "done", "rows": rows, "count": len(rows)}


def _src_catalog(job):
    progress = job["sources"]["catalog"]     # live total/checked land here while it runs
    rows = appupdates.check_now(progress)
    return {"state": "done", "rows": rows, "total": progress.get("total", 0),
            "checked": progress.get("checked", 0), "results": None}


def _src_benchly(job):
    r = selfupdate.check_update(job["version"])
    if not r.get("ok"):
        return {"state": "error", "error": r.get("error") or "Couldn't check for a newer Benchly."}
    out = {"state": "done", "current": r.get("current") or job["version"],
           "configured": bool(r.get("configured")), "reachable": bool(r.get("reachable")),
           "newer": False, "latest": None, "url": None, "message": r.get("message") or ""}
    if r.get("configured") and r.get("reachable"):
        out.update(newer=bool(r.get("newer")), latest=r.get("latest"), url=r.get("url"))
    return out


_RUNNERS = {"windows": _src_windows, "winget": _src_winget,
            "catalog": _src_catalog, "benchly": _src_benchly}


def _guard(job, name):
    """Run one source; whatever happens, it ends in a final state (never 'running')."""
    try:
        result = _RUNNERS[name](job)
    except Exception as e:                       # a broken source must not sink the others
        result = {"state": "error", "error": f"{type(e).__name__}: {e}"}
    job["sources"][name] = result


# --------------------------------------------------------------------------- #
# apps: winget + official sources, merged into one list
# --------------------------------------------------------------------------- #
def _same_app(winget_name, display):
    """winget's Name column is the app's installed DisplayName (possibly cut short
    with '…'), which is exactly what the catalog matched on — so compare those,
    rather than guessing from loose substrings."""
    a, b = (winget_name or "").strip().lower(), (display or "").strip().lower()
    if not a or not b:
        return False
    if a == b:
        return True
    return a.endswith("…") and len(a) > 8 and b.startswith(a[:-1].rstrip())


def _merge_apps(wg, cat):
    wg_rows = list((wg or {}).get("rows") or [])
    cat_rows = list((cat or {}).get("rows") or [])
    used, rows = set(), []

    for c in cat_rows:
        row = {
            "name": c.get("name") or "", "detail": c.get("publisher") or "",
            "installed": c.get("installed") or "", "available": c.get("latest") or "",
            "status": c.get("status") or "unknown", "note": c.get("note") or "",
            "sources": ["official"], "winget_id": None, "url": c.get("url"),
        }
        hit = next((i for i, w in enumerate(wg_rows)
                    if i not in used and _same_app(w.get("name"), c.get("display"))), None)
        if hit is not None:
            used.add(hit)
            w = wg_rows[hit]
            row["sources"] = ["winget", "official"]
            row["status"] = "update"
            row["note"] = ""
            # The Update button acts on the install winget found, so show ITS version —
            # two installs can share one name (a 64-bit copy and a leftover 32-bit one).
            cur = (w.get("current") or "").strip()
            if cur and cur.lower() != "unknown" and not cur.startswith("<"):
                row["installed"] = cur
            row["installed"] = row["installed"] or cur
            row["available"] = w.get("available") or row["available"]   # what Update installs
            row["winget_id"] = w.get("id") if w.get("updatable") else None
        rows.append(row)

    for i, w in enumerate(wg_rows):
        if i in used:
            continue
        rows.append({
            "name": w.get("name") or "", "detail": w.get("id") or "",
            "installed": w.get("current") or "", "available": w.get("available") or "",
            "status": "update", "note": "",
            "sources": ["store" if (w.get("source") or "").lower() == "msstore" else "winget"],
            "winget_id": w.get("id") if w.get("updatable") else None, "url": None,
        })

    rows.sort(key=lambda r: (_STATUS_ORDER.get(r["status"], 1), r["name"].lower()))
    return rows


def _apps(job, want):
    threads = [threading.Thread(target=_guard, args=(job, n), daemon=True)
               for n in ("winget", "catalog") if n in want]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    job["apps"] = _merge_apps(job["sources"].get("winget"), job["sources"].get("catalog"))
    try:
        job["installed_count"] = len(software.get_installed())
    except Exception:
        job["installed_count"] = None


def _restart(job):
    try:
        r = pendingreboot.pending_reboot()
        job["restart"] = {"ok": True, "pending": bool(r.get("pending")),
                          "summary": r.get("summary") or "",
                          "reasons": [s.get("label") for s in (r.get("signals") or [])
                                      if isinstance(s, dict) and s.get("set")]}
    except Exception:
        job["restart"] = {"ok": False, "pending": False, "summary": "", "reasons": []}


# --------------------------------------------------------------------------- #
# the job
# --------------------------------------------------------------------------- #
def _run(job):
    want = set(job["want"])
    work = [threading.Thread(target=_restart, args=(job,), daemon=True)]
    work += [threading.Thread(target=_guard, args=(job, n), daemon=True)
             for n in ("windows", "benchly") if n in want]
    if want & {"winget", "catalog"}:
        work.append(threading.Thread(target=_apps, args=(job, want), daemon=True))
    for t in work:
        t.start()
    for t in work:
        t.join()


def start_check(sources=None, app_version=""):
    """Kick off one check. `sources` narrows it to those names; a source that is
    switched off is never run, whatever the caller asks for — the saved choice (and
    the managed-PC default behind it) is enforced here, not just in the page."""
    p = prefs()
    if isinstance(sources, (list, tuple)):
        asked = {str(s) for s in sources}
        want = [s for s in SOURCES if s in asked and p["sources"][s]]
    else:
        want = [s for s in SOURCES if p["sources"][s]]
    if "winget" in want and not p["winget_available"]:
        want.remove("winget")
    if not want:
        return {"ok": False, "error": "Switch on at least one source to check."}

    initial = {s: {"state": "running"} for s in want}
    if "catalog" in initial:   # pre-seeded so the runner never adds keys mid-read
        initial["catalog"].update(total=0, checked=0, results=None)
    job_id = _jobs.start(_run, want=want, version=str(app_version or ""),
                         sources=initial, restart=None, apps=None, installed_count=None)
    if job_id is None:
        return {"ok": False, "error": "An update check is already running."}
    return {"ok": True, "job": job_id, "sources": want}


def get_check(job_id):
    job = _jobs.get(str(job_id))
    if not job:
        return {"ok": False, "error": "No such update check."}
    # Read the flag FIRST: the workers finish without a lock, so "done" read after the
    # snapshot could pair done=True with a source still marked running — and the page
    # stops polling on done. Read first, a late finish just costs one more poll.
    done = bool(job["done"])
    sources = {}
    for name, state in list(job["sources"].items()):
        view = dict(state)
        view.pop("rows", None)       # superseded by the merged `apps` list
        view.pop("results", None)
        sources[name] = view
    out = {"ok": True, "done": done, "sources": sources,
           "restart": job.get("restart"), "apps": job.get("apps"),
           "installed_count": job.get("installed_count")}
    return out
