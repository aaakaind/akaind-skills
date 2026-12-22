#!/usr/bin/env python3
"""Bucket open invoices or bills by days past due.

Read-only: reads a CSV, prints a markdown table. Any row it cannot read stops
the run with a non-zero exit, because a silently dropped row makes the control
total look fine while being wrong.

CSV columns: contact, number, due_date (YYYY-MM-DD), amount_due, currency
Credits are negative amounts. Currencies are never added together.

Usage: python aging.py invoices.csv --as-of 2026-03-31
"""
import argparse
import csv
import sys
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation

BUCKETS = ["Current", "1-30", "31-60", "61-90", "90+"]
REQUIRED = ["contact", "number", "due_date", "amount_due", "currency"]


def bucket(days_past_due):
    if days_past_due <= 0:
        return "Current"
    if days_past_due <= 30:
        return "1-30"
    if days_past_due <= 60:
        return "31-60"
    if days_past_due <= 90:
        return "61-90"
    return "90+"


def load(path):
    """Return (rows, errors). Every bad row is reported, not just the first."""
    rows, errors, seen = [], [], set()
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
        if missing:
            return [], [f"missing column(s): {', '.join(missing)}"]
        for r in reader:
            line = reader.line_num
            try:
                if any(not (r[c] or "").strip() for c in REQUIRED):
                    raise ValueError("blank required field")
                due = date.fromisoformat(r["due_date"].strip())
                amount = Decimal(r["amount_due"].replace(",", "").strip())
                if not amount.is_finite():
                    raise ValueError("amount is not a finite number")
            except InvalidOperation:
                errors.append(f"line {line}: amount {r['amount_due']!r} is not a number")
                continue
            except ValueError as e:
                errors.append(f"line {line}: {e}")
                continue
            contact, currency = r["contact"].strip(), r["currency"].strip().upper()
            key = (contact, r["number"].strip())
            if key in seen:
                errors.append(f"line {line}: duplicate {key[1]} for {contact}")
                continue
            seen.add(key)
            rows.append((contact, currency, due, amount))
    return rows, errors


def age(rows, as_of):
    """{currency: {contact: {bucket: Decimal}}}"""
    out = defaultdict(lambda: defaultdict(lambda: defaultdict(Decimal)))
    for contact, currency, due, amount in rows:
        out[currency][contact][bucket((as_of - due).days)] += amount
    return out


def render(aged, as_of):
    lines = []
    for currency in sorted(aged):
        contacts = aged[currency]
        lines += [f"### Aging as of {as_of} — {currency} (basis: due date)", "",
                  "| Contact | " + " | ".join(BUCKETS) + " | Total |",
                  "|---|" + "---:|" * (len(BUCKETS) + 1)]
        for name in sorted(contacts, key=lambda c: -sum(contacts[c].values())):
            vals = [contacts[name][b] for b in BUCKETS]
            lines.append(f"| {name} | " + " | ".join(f"{v:,.2f}" for v in vals + [sum(vals)]) + " |")
        totals = [sum((c[b] for c in contacts.values()), Decimal(0)) for b in BUCKETS]
        lines.append("| **Total** | " + " | ".join(f"{v:,.2f}" for v in totals + [sum(totals)]) + " |")
        lines += ["", f"Control total: {sum(totals):,.2f} {currency}. Tie this to the control account.", ""]
    return "\n".join(lines)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("csv")
    p.add_argument("--as-of", required=True, type=date.fromisoformat, help="YYYY-MM-DD")
    a = p.parse_args(argv)
    rows, errors = load(a.csv)
    if errors:
        print("Refusing to report. Fix these rows first:", *errors, sep="\n  ", file=sys.stderr)
        return 1
    if not rows:
        print("No open items in the file. Confirm the export was not empty by mistake.", file=sys.stderr)
        return 1
    print(render(age(rows, a.as_of), a.as_of))
    return 0


if __name__ == "__main__":
    sys.exit(main())
