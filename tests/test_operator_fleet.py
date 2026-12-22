import contextlib
import importlib.util
import io
import tempfile
import unittest
from collections import Counter
from datetime import date
from decimal import Decimal
from pathlib import Path

SKILLS = Path(__file__).resolve().parent.parent / "plugins/operator-fleet/skills"


def load(rel):
    spec = importlib.util.spec_from_file_location(Path(rel).stem, SKILLS / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


aging = load("finance-operator/scripts/aging.py")
filing = load("archivist-operator/scripts/filing_audit.py")
calib = load("inspectorate/scripts/calibration_check.py")


class Tmp(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dir = Path(t.name)

    def write(self, name, text):
        p = self.dir / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return str(p)

    def run_main(self, mod, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = mod.main(list(args))
        return code, out.getvalue(), err.getvalue()


class Aging(Tmp):
    HEAD = "contact,number,due_date,amount_due,currency\n"

    def test_bucket_edges(self):
        for days, want in [(-5, "Current"), (0, "Current"), (1, "1-30"), (30, "1-30"), (31, "31-60"),
                           (60, "31-60"), (61, "61-90"), (90, "61-90"), (91, "90+")]:
            self.assertEqual(aging.bucket(days), want, days)

    def test_total_credits_and_currencies(self):
        f = self.write("a.csv", self.HEAD + 'A,1,2026-03-31,"1,000.10",CAD\nA,2,2026-02-01,-0.10,cad\nB,3,2025-01-01,50,USD\n')
        code, out, _ = self.run_main(aging, f, "--as-of", "2026-03-31")
        self.assertEqual(code, 0)
        self.assertIn("Control total: 1,000.00 CAD", out)
        self.assertIn("Control total: 50.00 USD", out)

    def test_refuses_bad_rows_and_reports_all(self):
        f = self.write("a.csv", self.HEAD + "A,1,2026-13-01,5,CAD\nA,2,2026-01-01,abc,CAD\nA,3,2026-01-01,NaN,CAD\nA,4,2026-01-01,5,\nB,5,2026-01-01,5,CAD\nB,5,2026-01-01,5,CAD\n")
        code, out, err = self.run_main(aging, f, "--as-of", "2026-03-31")
        self.assertEqual((code, out), (1, ""))
        self.assertEqual(err.count("line "), 5)

    def test_empty_export_is_not_zero(self):
        code, out, _ = self.run_main(aging, self.write("a.csv", self.HEAD), "--as-of", "2026-03-31")
        self.assertEqual((code, out), (1, ""))


class Filing(Tmp):
    def test_names(self):
        for n in ("2026-05-04_report_cash_v01.md", "MASTER-CONTEXT.md", "TASK-0142.md"):
            self.assertTrue(filing.good_name(n), n)
        for n in ("scan003.pdf", "2026-13-04_report_cash_v01.md", "2026-05-04_Report_cash_v01.md", "2026-05-04_report_cash.md"):
            self.assertFalse(filing.good_name(n), n)

    def test_each_finding(self):
        a, b, c = (f"2026-05-04_report_{x}_v01.md" for x in ("a", "b", "c"))
        self.write("README.md", "root")
        self.write("s/README.md", f"[a]({a}) [gone](gone.md) [web](https://example.com/x)")
        self.write(f"s/{a}", "same"); self.write(f"s/{b}", "same")
        self.write(f"t/{c}", "other"); self.write("archive/junk.txt", "x")
        got = {(k, p) for k, p, _ in filing.audit(self.dir, exclude=["archive"])}
        self.assertEqual(got, {("dead-link", "s/README.md"), ("unlisted", f"s/{b}"),
                               ("duplicate", f"s/{b}"), ("no-index", "t")})

    def test_clean_and_unrunnable(self):
        self.write("README.md", "nothing here")
        self.assertEqual(self.run_main(filing, str(self.dir))[0], 0)
        self.assertEqual(self.run_main(filing, str(self.dir / "nope"))[0], 2)

    def test_partial_name_is_not_a_listing(self):
        n = "2026-05-04_report_a_v01.md"
        self.write("README.md", f"old-{n}"); self.write(n, "x")
        self.assertEqual([k for k, _, _ in filing.audit(self.dir)], ["unlisted"])


class Calibration(Tmp):
    HEAD = "operator,date,confidence,outcome,category\n"

    def rows(self, n, bad, cat="x", day="2026-05-01"):
        return "".join(f"op,{day},HIGH,{'corrected' if i < bad else 'approved'},{cat}\n" for i in range(n))

    def check(self, body, *args):
        return self.run_main(calib, self.write("o.csv", self.HEAD + body), *args)

    def test_threshold_is_strictly_over_ten_percent(self):
        self.assertIn("calibration OK", self.check(self.rows(10, 1))[1])
        code, out, _ = self.check(self.rows(10, 2))
        self.assertEqual(code, 1)
        self.assertIn("calibration FINDING", out)

    def test_small_sample_is_never_ok(self):
        out = self.check(self.rows(9, 9))[1]
        self.assertIn("INSUFFICIENT", out)
        self.assertNotIn(" OK", out)

    def test_js_range(self):
        self.assertAlmostEqual(calib.js_divergence(Counter(a=3, b=1), Counter(a=6, b=2)), 0)
        self.assertAlmostEqual(calib.js_divergence(Counter(a=3), Counter(b=9)), 1)

    def test_drift(self):
        old = self.rows(10, 0, "x", "2026-01-01")
        self.assertIn("drift FINDING - 1.000", self.check(old + self.rows(10, 0, "y"), "--baseline-before", "2026-04-01")[1])
        self.assertIn("drift INSUFFICIENT - not computed", self.check(old, "--baseline-before", "2026-04-01")[1])

    def test_bad_input_stops(self):
        self.assertEqual(self.check("op,2026-05-01,SURE,approved,x\n")[0], 2)
        self.assertEqual(self.check("")[0], 2)


if __name__ == "__main__":
    unittest.main()
