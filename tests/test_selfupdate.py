"""The self-updater must only ever run the file whose checksum was published (issue #3).

Nothing here downloads, elevates or swaps anything: the tests work on throwaway files.

Run:  .venv/Scripts/python -m unittest discover -s tests -v
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend import ps, selfupdate  # noqa: E402


@unittest.skipUnless(os.name == "nt", "Windows only")
class StagedFileTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="benchly test ")   # a space, like "Program Files"
        self.path = os.path.join(self.dir, "Benchly new.exe")
        with open(self.path, "wb") as f:
            f.write(b"published build")
        self.digest = hashlib.sha256(b"published build").hexdigest()

    def tearDown(self):
        selfupdate._release_staged()
        selfupdate._staged.clear()
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_lock_hashes_the_file_and_blocks_changes(self):
        lock, digest = selfupdate._lock_and_hash(self.path)
        try:
            self.assertEqual(digest, self.digest)
            with self.assertRaises(OSError):
                open(self.path, "wb")                       # cannot be overwritten
            with self.assertRaises(OSError):
                os.remove(self.path)                        # cannot be deleted
            with self.assertRaises(OSError):
                os.replace(self.path, self.path + ".bak")   # cannot be swapped out
            with open(self.path, "rb") as f:                # can still be read (and so run)
                self.assertEqual(f.read(), b"published build")
        finally:
            lock.close()
        os.remove(self.path)                                # and is free again afterwards

    def test_a_file_changed_after_download_is_refused(self):
        target = os.path.join(self.dir, "Benchly.exe")
        shutil.copyfile(self.path, target)
        selfupdate._staged.update({"path": self.path, "target": target, "mode": "portable",
                                   "verified": True, "sha256": self.digest})
        with open(self.path, "wb") as f:
            f.write(b"swapped after the check")
        r = selfupdate.apply_update()
        self.assertFalse(r["ok"])
        self.assertIn("changed on disk", r["error"])
        self.assertFalse(os.path.exists(self.path), "the tampered file should be removed")
        self.assertEqual(selfupdate._staged, {})
        self.assertEqual(selfupdate._held, [])

    def test_a_download_with_no_recorded_checksum_is_refused(self):
        target = os.path.join(self.dir, "Benchly.exe")
        shutil.copyfile(self.path, target)
        selfupdate._staged.update({"path": self.path, "target": target, "mode": "portable", "verified": True})
        self.assertFalse(selfupdate.apply_update()["ok"])

    def test_paths_with_spaces_reach_the_new_process_whole(self):
        """Start-Process adds no quotes: each argument must arrive as one piece."""
        out = os.path.join(self.dir, "argv.json")
        script = os.path.join(self.dir, "show args.py")
        with open(script, "w", encoding="utf-8") as f:
            f.write("import json, sys\njson.dump(sys.argv[1:], open(sys.argv[1], 'w'))\n")
        target = r"C:\Program Files\Benchly\Benchly.exe"
        cmd = ("$ErrorActionPreference='Stop'; Start-Process -FilePath %s -ArgumentList %s -Wait -WindowStyle Hidden"
               % (ps.quote(sys.executable), selfupdate._argument_list(script, out, "--apply-update", self.path, target)))
        r = subprocess.run([ps.POWERSHELL, "-NoProfile", "-NonInteractive", "-Command", cmd],
                           capture_output=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
        with open(out, encoding="utf-8") as f:
            self.assertEqual(json.load(f), [out, "--apply-update", self.path, target])


class PowerShellPathTest(unittest.TestCase):
    @unittest.skipUnless(os.name == "nt", "Windows only")
    def test_powershell_is_launched_by_full_path(self):
        self.assertTrue(os.path.isabs(ps.POWERSHELL), ps.POWERSHELL)
        self.assertTrue(os.path.isfile(ps.POWERSHELL))


if __name__ == "__main__":
    unittest.main()
