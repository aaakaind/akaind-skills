#!/usr/bin/env python3
"""Read-only filing audit. Reports; never renames, moves or deletes.

Checks: file naming (YYYY-MM-DD_type_subject_v01.ext), missing section indexes,
files their index does not mention, index links to nothing, exact duplicates.

Usage: python filing_audit.py ROOT [--index README.md] [--exclude archive ...]
Exit code: 0 clean, 1 findings, 2 could not run.
"""
import argparse
import hashlib
import os
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import unquote

NAME = re.compile(r"^(\d{4}-\d{2}-\d{2})_[a-z0-9-]+_[a-z0-9-]+_v\d{2,}\.[a-z0-9]+$")
LINK = re.compile(r"\[[^\]]*\]\(\s*<?([^)>#\s]+)[^)]*\)")
# Standing documents (MASTER-CONTEXT.md, TASK-0142.md) are named by role, not date.
STANDING = re.compile(r"^[A-Z0-9][A-Z0-9-]*\.md$")


def good_name(name):
    if STANDING.match(name):
        return True
    m = NAME.match(name)
    if not m:
        return False
    try:
        date.fromisoformat(m.group(1))
    except ValueError:
        return False
    return True


def audit(root, index_name="README.md", exclude=()):
    """Return a sorted list of (check, relative path, detail)."""
    root = Path(root)
    found, by_size = [], defaultdict(list)

    def rel(p):
        return p.relative_to(root).as_posix()

    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in exclude)
        folder = Path(folder)
        files = sorted(n for n in names if not n.startswith(".") and n != index_name)
        for n in files:
            p = folder / n
            if p.is_symlink():
                continue
            if not good_name(n):
                found.append(("naming", rel(p), "expected YYYY-MM-DD_type_subject_v01.ext"))
            if p.stat().st_size:  # empty files are all "identical"; that means nothing
                by_size[p.stat().st_size].append(p)
        index = folder / index_name
        if not index.is_file():
            if files:
                found.append(("no-index", rel(folder), f"{len(files)} file(s), no {index_name}"))
            continue
        text = index.read_text(encoding="utf-8", errors="replace")
        listed = unquote(text)
        for n in files:
            # Whole-name match, so report_v01.md is not "found" inside old-report_v01.md
            if not re.search(rf"(?<![\w.-]){re.escape(n)}(?![\w-])", listed):
                found.append(("unlisted", rel(folder / n), f"not in {rel(index)}"))
        for target in LINK.findall(text):
            if re.match(r"[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("/"):
                continue
            if not (folder / unquote(target)).exists():
                found.append(("dead-link", rel(index), target))

    for same_size in by_size.values():
        if len(same_size) < 2:
            continue
        by_hash = defaultdict(list)
        for p in same_size:
            by_hash[hashlib.sha256(p.read_bytes()).hexdigest()].append(p)
        for group in by_hash.values():
            for dup in group[1:]:
                found.append(("duplicate", rel(dup), f"identical to {rel(group[0])}"))
    return sorted(found)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("root")
    p.add_argument("--index", default="README.md", help="index filename in each section")
    p.add_argument("--exclude", nargs="*", default=[], help="folder names to skip")
    a = p.parse_args(argv)
    if not Path(a.root).is_dir():
        print(f"Not a folder: {a.root}", file=sys.stderr)
        return 2
    found = audit(a.root, a.index, a.exclude)
    for check, path, detail in found:
        print(f"{check:10} {path}  ({detail})")
    print(f"\n{len(found)} finding(s). Skipped folders: {', '.join(a.exclude) or 'none (hidden folders only)'}.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
