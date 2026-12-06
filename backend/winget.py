"""App updates via winget — list what has updates and upgrade selected / all.

winget has no machine-readable output for `upgrade`, so the fixed-width table is
parsed by deriving column offsets from the header row. The header is found by its
shape (the line above the dashed rule), never by its words — winget translates
them — and columns are measured in display cells, as winget pads them.

Which winget.exe runs matters, because Benchly is often elevated: a bare `winget`
looked up on PATH can resolve into a user-writable folder, and whatever sits there
would then run as admin. So the real, packaged executable is located through the
machine-wide package repository in HKLM (writable by administrators only) — never
through PATH or an environment variable — and only accepted when it sits directly
inside the protected package root. PATH is a fallback for standard-user sessions
only, where nothing gains rights it didn't already have.
"""

import ctypes
import os
import re
import shutil
import subprocess
import threading
import unicodedata
import uuid
import winreg

from .ps import CREATE_NO_WINDOW
from .jobs import JobStore
from . import security

_ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
_jobs = JobStore()
_winget_path = None

# Common winget result codes (facility 0x8A15). Stored as unsigned ints.
_REBOOT_CODES = {0x8A150109,      # INSTALL_REBOOT_REQUIRED_TO_FINISH — installed, restart to finish
                 0x8A15010B}      # INSTALL_REBOOT_INITIATED — installed, the PC will restart
_REBOOT_FIRST = 0x8A15010A        # INSTALL_REBOOT_REQUIRED_FOR_INSTALL — NOT installed
_NO_UPDATE_CODES = {0x8A15002B}   # UPDATE_NOT_APPLICABLE — treat as no-op success
# `winget upgrade` with nothing to list: no table is printed and one of these comes back.
_NOTHING_LISTED = {0, 0x8A15002B, 0x8A150014}   # …, NO_APPLICATIONS_FOUND

# Every staged Store package, machine-wide. "App Installer" ships winget.exe.
_PKG_REPO = (r"SOFTWARE\Classes\Local Settings\Software\Microsoft\Windows"
             r"\CurrentVersion\AppModel\PackageRepository\Packages")
_PKG_PREFIX = "Microsoft.DesktopAppInstaller_"
_PKG_SUFFIX = "__8wekyb3d8bbwe"   # an architecture package; the "_neutral_~_" bundle has no exe
_APPX_KEY = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Appx"   # PackageRoot lives here
_FOLDERID_PROGRAM_FILES = "{905e63b6-c1bf-494e-b29c-65b732d3d21a}"

# A package id is passed to winget as one argv element (never through a shell), but
# it must still look like an id — and never like an option ("--all").
_ID_RE = re.compile(r"^(?!-)[\w.+-]{1,128}\Z")
_last_ids = frozenset()           # ids winget itself reported upgradable in the last check
_busy = threading.Lock()          # one winget install at a time


def _norm(path):
    return os.path.normcase(os.path.normpath(path))


def _package_roots():
    """Where Windows keeps machine-wide Store packages (…\\Program Files\\WindowsApps):
    TrustedInstaller-owned, not writable by users. Taken from HKLM and from the shell's
    own answer for Program Files — never from an environment variable."""
    roots = set()
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, _APPX_KEY) as k:
            value, kind = winreg.QueryValueEx(k, "PackageRoot")
        if kind == winreg.REG_SZ and os.path.isabs(str(value)):
            roots.add(_norm(str(value)))
    except OSError:
        pass
    try:
        fid = (ctypes.c_byte * 16).from_buffer_copy(uuid.UUID(_FOLDERID_PROGRAM_FILES).bytes_le)
        out = ctypes.c_wchar_p()
        shell32, ole32 = ctypes.WinDLL("shell32"), ctypes.WinDLL("ole32")
        shell32.SHGetKnownFolderPath.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p,
                                                 ctypes.POINTER(ctypes.c_wchar_p)]
        shell32.SHGetKnownFolderPath.restype = ctypes.c_long
        ole32.CoTaskMemFree.argtypes = [ctypes.c_void_p]
        if shell32.SHGetKnownFolderPath(ctypes.byref(fid), 0, None, ctypes.byref(out)) == 0 and out.value:
            roots.add(_norm(os.path.join(out.value, "WindowsApps")))
            ole32.CoTaskMemFree(ctypes.cast(out, ctypes.c_void_p))
    except Exception:
        pass
    return roots


def _trusted_winget():
    """The packaged winget.exe, via HKLM's package repository. None if absent.

    An entry only counts if its folder is a plain string, absolute, named exactly like
    its registry key and sitting directly in the protected package root — so a package
    registered from somewhere a user can write to (a developer-mode loose-file layout,
    say) is never picked, however high its version."""
    best = None
    roots = _package_roots()
    if not roots:
        return None
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, _PKG_REPO) as root:
            for i in range(winreg.QueryInfoKey(root)[0]):
                try:
                    name = winreg.EnumKey(root, i)
                except OSError:
                    break
                if not (name.startswith(_PKG_PREFIX) and name.endswith(_PKG_SUFFIX)):
                    continue
                try:
                    with winreg.OpenKey(root, name) as sub:
                        folder, kind = winreg.QueryValueEx(sub, "Path")
                except OSError:
                    continue
                if kind != winreg.REG_SZ or not isinstance(folder, str) or not os.path.isabs(folder):
                    continue
                parent, leaf = os.path.split(_norm(folder))
                if parent not in roots or leaf != os.path.normcase(name):
                    continue
                exe = os.path.join(folder, "winget.exe")
                if not os.path.isfile(exe):
                    continue
                ver = tuple(int(n) for n in
                            re.findall(r"\d+", name[len(_PKG_PREFIX):].split("_")[0]))
                if best is None or ver > best[0]:
                    best = (ver, exe)
    except OSError:
        pass
    return best[1] if best else None


def _resolve_winget():
    global _winget_path
    if _winget_path and os.path.isfile(_winget_path):
        return _winget_path
    found = _trusted_winget()
    if not found and not security.is_admin():
        # Standard user: whoever controls PATH already has every right this process
        # has, so the App Execution Alias on PATH is a safe fallback here — and only here.
        found = shutil.which("winget")
    _winget_path = found
    return found


def available():
    return _resolve_winget() is not None


def _run(args, timeout=120):
    exe = _resolve_winget()
    if not exe:
        return None, "winget (App Installer) is not available on this PC."
    try:
        r = subprocess.run([exe] + args, capture_output=True, timeout=timeout,
                           creationflags=CREATE_NO_WINDOW, encoding="utf-8", errors="replace")
        return r, None
    except subprocess.TimeoutExpired:
        return None, f"winget timed out after {timeout}s."
    except Exception as e:
        return None, str(e)


def _clean(text):
    out = []
    for line in (text or "").splitlines():
        line = _ANSI.sub("", line)
        if "\r" in line:
            line = line.split("\r")[-1]
        out.append(line)
    return out


def _cells(line):
    """One entry per terminal cell. winget pads columns by display width, so a wide
    (CJK / full-width) character takes two cells — the second is a filler."""
    out = []
    for ch in line:
        out.append(ch)
        if unicodedata.east_asian_width(ch) in ("W", "F"):
            out.append("\0")
    return out


def _text(cells, start, end=None):
    return "".join(c for c in cells[start:end] if c != "\0").strip()


def _parse_table(lines):
    """Parse winget's upgrade table. Returns (rows, found_table, unreadable_rows).

    The header is the line directly above the first dashed rule, and a column starts
    where a header word starts AND the first row starts a value. Matching by shape
    rather than by the words keeps this working on a non-English Windows, where winget
    translates the titles — including titles of two words, whose second word sits in
    the middle of a value and so is not taken for a column.

    Only the first table is read. When ordinary updates exist, the tables winget prints
    after them (packages that need explicit targeting, pinned packages) are not offered.
    If such a table is the ONLY one printed, its rows are listed: Update on a row
    targets the package by id, which is explicit targeting and works; Update all leaves
    it, by winget's design."""
    rule = next((i for i, line in enumerate(lines)
                 if i > 0 and len(line.strip()) >= 10 and set(line.strip()) == {"-"}
                 and lines[i - 1].strip()), None)
    if rule is None:
        return [], False, 0
    head = _cells(lines[rule - 1])
    first = _cells(lines[rule + 1]) if rule + 1 < len(lines) else []
    starts = [i for i, c in enumerate(head)
              if not c.isspace() and (i == 0 or head[i - 1].isspace())      # a header word…
              and (i == 0 or (len(first) > i and first[i - 1].isspace()     # …where the first
                              and not first[i].isspace()))]                 # row starts a value
    if not 4 <= len(starts) <= 5:       # Name, Id, Version, Available (+ Source)
        return [], True, 1
    c_id, c_ver, c_avail = starts[1], starts[2], starts[3]
    c_src = starts[4] if len(starts) > 4 else None

    rows, unreadable = [], 0
    for line in lines[rule + 1:]:
        if not line.strip():
            continue
        if set(line.strip()) == {"-"}:
            break                       # a later table — see the docstring
        cells = _cells(line)
        # a real row has a value starting exactly at each column, after a space
        aligned = all(len(cells) > c and not cells[c].isspace() and cells[c - 1].isspace()
                      for c in (c_id, c_ver, c_avail))
        if not aligned:
            if re.match(r"\s*\d+\s", line):
                break                   # the "N upgrades available." footer, in any language
            unreadable += 1
            continue
        name, pid = _text(cells, 0, c_id), _text(cells, c_id, c_ver)
        if not name or not pid:
            unreadable += 1
            continue
        rows.append({"name": name, "id": pid, "current": _text(cells, c_ver, c_avail),
                     "available": _text(cells, c_avail, c_src),
                     "source": _text(cells, c_src) if c_src is not None else ""})
    return rows, True, unreadable


def valid_id(pkg_id):
    return bool(_ID_RE.match(str(pkg_id or "")))


def list_updates():
    global _last_ids
    if not available():
        return {"ok": False, "error": "no_winget"}
    r, err = _run(["upgrade", "--include-unknown", "--accept-source-agreements",
                   "--disable-interactivity"], timeout=120)
    if err:
        return {"ok": False, "error": err}
    lines = _clean(r.stdout)
    rows, table, unreadable = _parse_table(lines)
    code = _unsigned(r.returncode)
    if not table and code not in _NOTHING_LISTED:
        # winget printed an error instead of a list (blocked by policy, a broken source…).
        # That is "couldn't check", never "nothing to update".
        said = next((ln.strip() for ln in reversed(lines) if ln.strip()), "")
        return {"ok": False, "error": f"winget couldn't list updates (0x{code:08X})"
                                      + (f" — {said[:160]}" if said else "")}
    if table and not rows and unreadable:
        return {"ok": False, "error": "winget listed updates in a layout Benchly couldn't read."}
    for row in rows:
        # winget truncates a long id with "…" in its table; that can't be targeted
        # individually (it still updates under "Update all").
        row["updatable"] = valid_id(row["id"])
    _last_ids = frozenset(row["id"] for row in rows if row["updatable"])
    return {"ok": True, "updates": rows, "count": len(rows)}


def _unsigned(code):
    return code & 0xFFFFFFFF if code is not None else None


def _result_for(code):
    u = _unsigned(code)
    if u == 0:
        return "ok", "Updated"
    if u in _REBOOT_CODES:
        return "reboot", "Updated — reboot required"
    if u == _REBOOT_FIRST:
        return "error", "Not installed — restart the PC, then try again"
    if u in _NO_UPDATE_CODES:
        return "ok", "Already up to date"
    return "error", f"winget error 0x{u:08X}" if u is not None else "Failed"


_COMMON = ["--silent", "--accept-package-agreements", "--accept-source-agreements",
           "--disable-interactivity", "--include-unknown"]


def update_one(pkg_id):
    pkg_id = str(pkg_id or "")
    if not valid_id(pkg_id):
        return {"ok": False, "error": "Invalid package id."}
    # Only ever upgrade something winget itself just listed as upgradable — the bridge
    # can't be used to point winget at an arbitrary package.
    if pkg_id not in _last_ids:
        return {"ok": False, "error": "That app isn't in the latest update check — re-check, then try again."}
    if not _busy.acquire(blocking=False):
        return {"ok": False, "error": "Another app update is already running — let it finish first."}
    try:
        r, err = _run(["upgrade", "--id", pkg_id, "--exact"] + _COMMON, timeout=600)
    finally:
        _busy.release()
    if err:
        return {"ok": False, "error": err}
    state, msg = _result_for(r.returncode)
    return {"ok": state != "error", "state": state, "message": msg, "id": pkg_id}


def _run_all(job):
    if not _busy.acquire(blocking=False):
        job["lines"].append("Another app update is already running — let it finish first.")
        job["state"] = "error"
        return
    try:
        _run_all_locked(job)
    finally:
        _busy.release()


def _run_all_locked(job):
    proc = None
    exe = _resolve_winget()
    if not exe:
        job["lines"].append("winget is not available.")
        job["state"] = "error"
        return
    job["lines"].append("Upgrading all packages via winget…")
    try:
        proc = subprocess.Popen(
            [exe, "upgrade", "--all"] + _COMMON,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            creationflags=CREATE_NO_WINDOW, encoding="utf-8", errors="replace", bufsize=1)
        job["proc"] = proc
        for raw in proc.stdout:
            line = _ANSI.sub("", raw).rstrip()
            if "\r" in line:
                line = line.split("\r")[-1]
            if line.strip():
                job["lines"].append(line)
        proc.wait(timeout=1800)
        state, msg = _result_for(proc.returncode)
        job["lines"].append(msg + ".")
        job["state"] = state
    except Exception as e:
        job["lines"].append(f"Error: {e}")
        job["state"] = "error"
    finally:
        if proc:
            if proc.poll() is None:
                try:
                    proc.kill()
                except Exception:
                    pass
            try:
                proc.stdout.close()
            except Exception:
                pass


def update_all_job():
    if not available():
        return {"ok": False, "error": "winget is not available on this PC."}
    job_id = _jobs.start(_run_all, lines=[], state=None)
    if job_id is None:
        return {"ok": False, "error": "An update is already running."}
    return {"ok": True, "job": job_id}


def get_update_all_job(job_id, offset=0):
    job = _jobs.get(job_id)
    if not job:
        return {"ok": False, "error": "No such job."}
    lines = list(job["lines"])
    return {"ok": True, "lines": lines[int(offset):], "total": len(lines),
            "done": job["done"], "state": job.get("state")}
