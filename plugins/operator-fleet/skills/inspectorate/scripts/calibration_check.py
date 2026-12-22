#!/usr/bin/env python3
"""Check whether operators' stated confidence matches outcomes, and flag drift.

CSV columns: operator, date (YYYY-MM-DD), confidence (HIGH/MED/LOW),
outcome (approved/edited/corrected), category

Too few samples is reported as INSUFFICIENT, never as OK.

Usage: python calibration_check.py outcomes.csv [--baseline-before 2026-04-01]
Exit code: 0 no findings, 1 findings, 2 bad input.
"""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from datetime import date
from math import log2

BANDS = {"HIGH", "MED", "LOW"}
OUTCOMES = {"approved", "edited", "corrected"}


def load(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        need = {"operator", "date", "confidence", "outcome", "category"}
        missing = need - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"missing column(s): {', '.join(sorted(missing))}")
        for r in reader:
            row = {k: (r[k] or "").strip() for k in need}
            row["confidence"] = row["confidence"].upper()
            row["outcome"] = row["outcome"].lower()
            where = f"line {reader.line_num}"
            if not row["operator"] or not row["category"]:
                raise ValueError(f"{where}: blank operator or category")
            if row["confidence"] not in BANDS:
                raise ValueError(f"{where}: confidence {row['confidence']!r}")
            if row["outcome"] not in OUTCOMES:
                raise ValueError(f"{where}: outcome {row['outcome']!r}")
            try:
                row["date"] = date.fromisoformat(row["date"])
            except ValueError as e:
                raise ValueError(f"{where}: {e}") from None
            rows.append(row)
    if not rows:
        raise ValueError("no rows")
    return rows


def calibration(rows, limit=0.10, min_n=10):
    """(status, corrected, n) for outputs stated HIGH."""
    high = [r for r in rows if r["confidence"] == "HIGH"]
    bad = sum(r["outcome"] == "corrected" for r in high)
    if len(high) < min_n:
        return "INSUFFICIENT", bad, len(high)
    return ("FINDING" if bad / len(high) > limit else "OK"), bad, len(high)


def js_divergence(a, b):
    """Jensen-Shannon divergence between two Counters, in bits (0 to 1)."""
    na, nb = sum(a.values()), sum(b.values())
    total = 0.0
    for k in set(a) | set(b):
        p, q = a[k] / na, b[k] / nb
        m = (p + q) / 2
        total += (p * log2(p / m) if p else 0) / 2 + (q * log2(q / m) if q else 0) / 2
    return total


def drift(rows, before, limit=0.10, min_n=10):
    """(status, divergence or None, n_before, n_after) for the category mix."""
    old = Counter(r["category"] for r in rows if r["date"] < before)
    new = Counter(r["category"] for r in rows if r["date"] >= before)
    n_old, n_new = sum(old.values()), sum(new.values())
    if min(n_old, n_new) < min_n:
        return "INSUFFICIENT", None, n_old, n_new
    d = js_divergence(old, new)
    return ("FINDING" if d > limit else "OK"), d, n_old, n_new


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("csv")
    p.add_argument("--baseline-before", type=date.fromisoformat, metavar="YYYY-MM-DD",
                   help="also compare the category mix before and after this date")
    p.add_argument("--min-samples", type=int, default=10)
    p.add_argument("--max-corrected", type=float, default=0.10)
    p.add_argument("--max-drift", type=float, default=0.10)
    a = p.parse_args(argv)
    if a.min_samples < 1:
        p.error("--min-samples must be at least 1")
    try:
        rows = load(a.csv)
    except (OSError, ValueError) as e:
        print(f"Cannot audit: {e}", file=sys.stderr)
        return 2
    by_op = defaultdict(list)
    for r in rows:
        by_op[r["operator"]].append(r)
    findings = 0
    for op in sorted(by_op):
        status, bad, n = calibration(by_op[op], a.max_corrected, a.min_samples)
        findings += status == "FINDING"
        rate = f" ({bad / n:.0%})" if n else ""
        print(f"{op}: calibration {status} - {bad} of {n} HIGH outputs corrected{rate}")
        if a.baseline_before:
            status, d, before, after = drift(by_op[op], a.baseline_before, a.max_drift, a.min_samples)
            findings += status == "FINDING"
            size = "not computed" if d is None else f"{d:.3f} bits"
            print(f"{op}: drift {status} - {size} (n={before} before, {after} after)")
    print(f"\n{findings} finding(s) from {len(rows)} sampled outputs.")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
