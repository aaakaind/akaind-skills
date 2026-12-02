#!/usr/bin/env python3
"""
build_index.py — regenerate the operator-fleet control-plane index files.

Reads:   queue/*.md, runs/*.json, heartbeat/*.json
Writes:  TASK-QUEUE.md, OPERATOR-ROSTER.md, dashboard-data.json,
         plus one metrics/YYYY-MM-DD.json snapshot per day (for trends)

These three outputs are GENERATED. Never hand-edit them; edit the source
files and rerun this script. Standard library only, no dependencies.

Usage:
    python build_index.py [--root PATH] [--cp DIR] [--check]

    --root   workspace root; defaults to $OPS_ROOT, else walks up for .ops-root
    --cp     control-plane directory relative to the root (default: control-plane,
             or $OPS_CONTROL_PLANE)
    --check  compute and print a summary, write nothing (safe to run anywhere)
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone, date
from pathlib import Path

CP = os.environ.get("OPS_CONTROL_PLANE", "control-plane")
CHASER = os.environ.get("OPS_CHASER", "chief-of-staff")
OPEN_STATES = {"OPEN", "CLAIMED", "IN-PROGRESS", "BLOCKED"}
STALL_DAYS = 5
NODE_DARK_HOURS = 48


# ---------------------------------------------------------------- root

def resolve_root(explicit=None):
    if explicit:
        return Path(explicit).resolve()
    env = os.environ.get("OPS_ROOT")
    if env:
        return Path(env).resolve()
    here = Path.cwd().resolve()
    for candidate in [here, *here.parents]:
        if (candidate / ".ops-root").exists():
            return candidate
    sys.exit("ERROR: cannot resolve workspace root. Set OPS_ROOT or pass --root.")


# ------------------------------------------------- minimal front-matter

def parse_front_matter(text):
    """Parse a simple `key: value` YAML front-matter block. No nesting."""
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    block, body = text[3:end], text[end + 4:]
    meta = {}
    for line in block.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, _, value = line.partition(":")
        value = value.strip().strip('"').strip("'")
        if value in ("null", "~", ""):
            value = None
        elif value.lower() == "true":
            value = True
        elif value.lower() == "false":
            value = False
        meta[key.strip()] = value
    return meta, body


def parse_date(value):
    if not value:
        return None
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def parse_ts(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def last_note_date(body):
    """Most recent `- YYYY-MM-DD — author: ...` note that counts as real movement.

    The chief of staff's own chase lines are excluded on purpose:
    if chasing a task reset its stall clock, a task could be chased forever and
    never register as stalled. Only the holder's work counts as movement.
    """
    best = None
    for line in body.splitlines():
        line = line.strip()
        if not line.startswith("- ") or len(line) < 12:
            continue
        d = parse_date(line[2:12])
        if not d:
            continue
        rest = line[12:].lstrip(" —-–:").lower()
        if rest.startswith(CHASER):
            continue
        if best is None or d > best:
            best = d
    return best


# ---------------------------------------------------------------- load

def load_tasks(cp, root):
    tasks = []
    qdir = cp / "queue"
    if not qdir.is_dir():
        return tasks
    for path in sorted(qdir.glob("TASK-*.md")):
        meta, body = parse_front_matter(path.read_text(encoding="utf-8"))
        if not meta.get("id"):
            meta["id"] = path.stem
        meta["_path"] = str(path.relative_to(root))
        meta["_last_note"] = last_note_date(body)
        meta.setdefault("status", "OPEN")
        meta.setdefault("priority", "P3")
        meta.setdefault("lane", "unassigned")
        meta.setdefault("title", meta["id"])
        tasks.append(meta)
    return tasks


def load_runs(cp):
    runs = []
    rdir = cp / "runs"
    if not rdir.is_dir():
        return runs
    for path in sorted(rdir.glob("*.json")):
        try:
            runs.append(json.loads(path.read_text(encoding="utf-8")))
        except json.JSONDecodeError:
            print(f"WARN: unreadable run record {path.name}", file=sys.stderr)
    return runs


def load_heartbeats(cp):
    beats = []
    hdir = cp / "heartbeat"
    if not hdir.is_dir():
        return beats
    for path in sorted(hdir.glob("*.json")):
        try:
            beats.append(json.loads(path.read_text(encoding="utf-8")))
        except json.JSONDecodeError:
            print(f"WARN: unreadable heartbeat {path.name}", file=sys.stderr)
    return beats


# ------------------------------------------------------------- compute

def analyse(tasks, runs, beats, today=None, now=None):
    today = today or datetime.now(timezone.utc).date()
    now = now or datetime.now(timezone.utc)

    open_tasks = [t for t in tasks if t["status"] in OPEN_STATES]

    overdue = []
    for t in open_tasks:
        due = parse_date(t.get("due"))
        if due and due < today:
            t["_days_over"] = (today - due).days
            overdue.append(t)
    overdue.sort(key=lambda t: -t["_days_over"])

    due_today = [t for t in open_tasks if parse_date(t.get("due")) == today]

    stalled = []
    for t in open_tasks:
        if t["status"] not in ("CLAIMED", "IN-PROGRESS"):
            continue
        marker = t["_last_note"] or parse_date(t.get("claimed_at")) or parse_date(t.get("opened"))
        if marker and (today - marker).days >= STALL_DAYS:
            t["_days_quiet"] = (today - marker).days
            stalled.append(t)
    stalled.sort(key=lambda t: -t["_days_quiet"])

    blocked = [t for t in open_tasks if t["status"] == "BLOCKED"]
    p1 = [t for t in open_tasks if t.get("priority") == "P1"]
    unclaimed = [t for t in open_tasks if t["status"] == "OPEN"]

    # Completion rate: of the tasks whose due date has passed inside the window,
    # how many closed. Today is excluded — a task due today is not yet late.
    def completion(window_days):
        due_in_window, closed_in_window = 0, 0
        for t in tasks:
            due = parse_date(t.get("due"))
            if not due:
                continue
            if 1 <= (today - due).days <= window_days:
                due_in_window += 1
                if t["status"] == "DONE":
                    closed_in_window += 1
        if not due_in_window:
            return None
        return round(100 * closed_in_window / due_in_window)

    lanes = {}
    for t in tasks:
        lane = t["lane"]
        entry = lanes.setdefault(lane, {"open": 0, "overdue": 0, "done": 0, "runs": 0, "last_run": None})
        if t["status"] in OPEN_STATES:
            entry["open"] += 1
        if t["status"] == "DONE":
            entry["done"] += 1
    for t in overdue:
        lanes.setdefault(t["lane"], {"open": 0, "overdue": 0, "done": 0, "runs": 0, "last_run": None})["overdue"] += 1
    for r in runs:
        lane = r.get("operator", "unknown")
        entry = lanes.setdefault(lane, {"open": 0, "overdue": 0, "done": 0, "runs": 0, "last_run": None})
        entry["runs"] += 1
        started = r.get("started")
        if started and (entry["last_run"] is None or started > entry["last_run"]):
            entry["last_run"] = started

    nodes = []
    for b in beats:
        seen = parse_ts(b.get("last_seen"))
        hours = round((now - seen).total_seconds() / 3600, 1) if seen else None
        nodes.append({
            "machine": b.get("machine", "?"),
            "os": b.get("os", "?"),
            "last_seen": b.get("last_seen"),
            "hours_ago": hours,
            "head": b.get("head"),
            "dirty": bool(b.get("dirty")),
            "dark": hours is None or hours > NODE_DARK_HOURS,
        })
    nodes.sort(key=lambda n: n["machine"])

    return {
        "generated": now.isoformat(timespec="seconds"),
        "today": today.isoformat(),
        "totals": {
            "all": len(tasks),
            "open": len(open_tasks),
            "unclaimed": len(unclaimed),
            "overdue": len(overdue),
            "stalled": len(stalled),
            "blocked": len(blocked),
            "p1": len(p1),
            "done": sum(1 for t in tasks if t["status"] == "DONE"),
        },
        "metrics": {
            "completion_7d": completion(7),
            "completion_30d": completion(30),
            "oldest_overdue_days": overdue[0]["_days_over"] if overdue else 0,
            "nodes_live": sum(1 for n in nodes if not n["dark"]),
            "nodes_total": len(nodes),
        },
        "due_today": [slim(t) for t in due_today],
        "overdue": [slim(t) for t in overdue],
        "stalled": [slim(t) for t in stalled],
        "blocked": [slim(t) for t in blocked],
        "p1": [slim(t) for t in p1],
        "lanes": lanes,
        "nodes": nodes,
    }


def record_history(cp, data, write=True):
    """Snapshot today's metrics to metrics/YYYY-MM-DD.json and return the trend.

    One file per day rather than a shared log, so two machines rebuilding the
    index on the same day overwrite the same file with the same content instead
    of conflicting.
    """
    mdir = cp / "metrics"
    if write:
        mdir.mkdir(exist_ok=True)
        (mdir / f"{data['today']}.json").write_text(json.dumps({
            "date": data["today"],
            "completion_7d": data["metrics"]["completion_7d"],
            "overdue": data["totals"]["overdue"],
            "stalled": data["totals"]["stalled"],
            "open": data["totals"]["open"],
        }, indent=2), encoding="utf-8")

    days = []
    if mdir.is_dir():
        for path in sorted(mdir.glob("*.json"))[-14:]:
            try:
                days.append(json.loads(path.read_text(encoding="utf-8")))
            except json.JSONDecodeError:
                continue
    return {
        "dates": [d.get("date") for d in days],
        "completion_7d": [d.get("completion_7d") for d in days if d.get("completion_7d") is not None],
        "overdue": [d.get("overdue") for d in days],
        "stalled": [d.get("stalled") for d in days],
    }


def slim(t):
    return {
        "id": t["id"],
        "title": t["title"],
        "lane": t["lane"],
        "status": t["status"],
        "priority": t.get("priority"),
        "due": t.get("due"),
        "claimed_by": t.get("claimed_by"),
        "blocked_reason": t.get("blocked_reason"),
        "days_over": t.get("_days_over"),
        "days_quiet": t.get("_days_quiet"),
        "path": t.get("_path"),
    }


# -------------------------------------------------------------- render

BANNER = "<!-- GENERATED BY build_index.py — DO NOT HAND-EDIT. Edit queue/ or runs/ and rerun. -->"


def render_queue(data, tasks):
    L = [BANNER, "", "# TASK QUEUE", "",
         f"*Generated {data['generated']} · {data['totals']['open']} open · "
         f"{data['totals']['overdue']} overdue · {data['totals']['stalled']} stalled*", ""]

    def table(rows, cols):
        out = ["| " + " | ".join(cols) + " |",
               "|" + "|".join(["---"] * len(cols)) + "|"]
        for r in rows:
            out.append("| " + " | ".join(str(c) if c is not None else "—" for c in r) + " |")
        return out

    if data["p1"]:
        L += ["## P1 — urgent", ""]
        L += table([(t["id"], t["title"], t["lane"], t["status"], t["due"]) for t in data["p1"]],
                   ["ID", "Title", "Lane", "Status", "Due"]) + [""]

    if data["overdue"]:
        L += ["## Overdue", ""]
        L += table([(t["id"], t["title"], t["lane"], t["status"], t["due"], f"{t['days_over']}d")
                    for t in data["overdue"]],
                   ["ID", "Title", "Lane", "Status", "Due", "Over"]) + [""]

    if data["blocked"]:
        L += ["## Blocked", ""]
        L += table([(t["id"], t["title"], t["lane"], t["blocked_reason"]) for t in data["blocked"]],
                   ["ID", "Title", "Lane", "Reason"]) + [""]

    if data["stalled"]:
        L += ["## Stalled — no movement 5+ days", ""]
        L += table([(t["id"], t["title"], t["lane"], t["claimed_by"], f"{t['days_quiet']}d")
                    for t in data["stalled"]],
                   ["ID", "Title", "Lane", "Holder", "Quiet"]) + [""]

    L += ["## All open, by lane", ""]
    by_lane = {}
    for t in tasks:
        if t["status"] in OPEN_STATES:
            by_lane.setdefault(t["lane"], []).append(t)
    for lane in sorted(by_lane):
        L += [f"### {lane}", ""]
        rows = sorted(by_lane[lane], key=lambda t: (t.get("due") or "9999", t.get("priority") or "P9"))
        L += table([(t["id"], t["title"], t["status"], t.get("priority"), t.get("due"))
                    for t in rows],
                   ["ID", "Title", "Status", "Pri", "Due"]) + [""]

    return "\n".join(L) + "\n"


def render_roster(data):
    L = [BANNER, "", "# OPERATOR ROSTER", "",
         f"*Generated {data['generated']}*", "",
         "| Operator | Runs | Last run | Open | Overdue | Closed |",
         "|---|---|---|---|---|---|"]
    for lane in sorted(data["lanes"]):
        e = data["lanes"][lane]
        L.append(f"| {lane} | {e['runs']} | {e['last_run'] or '—'} | {e['open']} | {e['overdue']} | {e['done']} |")
    L += ["", "## Nodes", "",
          "| Machine | OS | Last seen | Age (h) | HEAD | Dirty | State |",
          "|---|---|---|---|---|---|---|"]
    for n in data["nodes"]:
        L.append(f"| {n['machine']} | {n['os']} | {n['last_seen'] or '—'} | {n['hours_ago'] if n['hours_ago'] is not None else '—'} "
                 f"| {n['head'] or '—'} | {'yes' if n['dirty'] else 'no'} | {'**DARK**' if n['dark'] else 'ok'} |")
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root")
    ap.add_argument("--cp", default=CP)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    root = resolve_root(args.root)
    cp = root / args.cp
    if not cp.is_dir():
        sys.exit(f"ERROR: control plane not found at {cp}")

    tasks = load_tasks(cp, root)
    runs = load_runs(cp)
    beats = load_heartbeats(cp)
    data = analyse(tasks, runs, beats)

    t = data["totals"]
    m = data["metrics"]
    summary = (f"{t['open']} open · {t['overdue']} overdue · {t['stalled']} stalled · "
               f"{t['blocked']} blocked · {t['p1']} P1 · "
               f"completion 7d {str(m['completion_7d']) + '%' if m['completion_7d'] is not None else 'n/a'} · "
               f"nodes {m['nodes_live']}/{m['nodes_total']}")

    if args.check:
        print(summary)
        return

    data["history"] = record_history(cp, data)

    (cp / "TASK-QUEUE.md").write_text(render_queue(data, tasks), encoding="utf-8")
    (cp / "OPERATOR-ROSTER.md").write_text(render_roster(data), encoding="utf-8")
    (cp / "dashboard-data.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"index rebuilt: {summary}")


if __name__ == "__main__":
    main()
