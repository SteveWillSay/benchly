"""Regression test for the PowerShell literal-quoting helper (GitHub issue #11).

PowerShell closes a single-quoted string at any of five characters, not just the ASCII
apostrophe. ps.quote() must neutralise all of them. The second test runs real PowerShell:
each hostile value has to come back byte for byte, and nothing it contains may execute.

Run:  .venv/Scripts/python -m unittest discover -s tests -v
"""
import base64
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend import ps  # noqa: E402

QUOTES = ["'", "\u2018", "\u2019", "\u201a", "\u201b"]
MARK = "BENCHLY_INJECTED"
HOSTILE = [
    "plain value",
    r"C:\Program Files\Some App\app.exe",
    "it's",
    "$(Write-Output %s)" % MARK,
    "`$env:USERNAME; Write-Output %s" % MARK,
    '"; Write-Output %s; "' % MARK,
    "a\u201cb\u201dc\u201ed",          # typographic double quotes are inert inside single quotes
] + ["x%s; Write-Output %s; %sy" % (q, MARK, q) for q in QUOTES] \
  + ["%s%s" % (q, q) for q in QUOTES] + ["".join(QUOTES)]


class QuoteTest(unittest.TestCase):
    def test_every_single_quote_character_is_doubled(self):
        for q in QUOTES:
            lit = ps.quote("a%sb" % q)
            self.assertEqual(lit, "'a%s%sb'" % (q, q))
        self.assertEqual(ps.quote(""), "''")
        self.assertEqual(ps.quote(12), "'12'")

    def test_no_unescaped_quote_inside_the_literal(self):
        for value in HOSTILE:
            inner = ps.quote(value)[1:-1]
            i = 0
            while i < len(inner):
                if inner[i] in QUOTES:
                    self.assertTrue(i + 1 < len(inner) and inner[i + 1] in QUOTES, repr(value))
                    i += 2
                else:
                    i += 1

    @unittest.skipUnless(os.name == "nt", "needs Windows PowerShell")
    def test_powershell_round_trip(self):
        for value in HOSTILE:
            out = ps.run_ps(
                "$v = %s; [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($v))" % ps.quote(value),
                timeout=30)
            self.assertNotIn(MARK, out, "command ran for %r" % value)
            self.assertEqual(base64.b64decode(out).decode("utf-8"), value, "changed in transit: %r" % value)


if __name__ == "__main__":
    unittest.main()
