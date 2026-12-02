#!/usr/bin/env python3
"""
prepare_queue.py — turn a content plan into publish-ready Postiz actions.

This is the orchestration helper for the social-program-orchestrator skill.
Postiz is the example publishing tool; to target another scheduler, replace
postiz(), build_brand_map_from_postiz() and construct_command(). It does the
tedious, error-prone parts of staging a queue — validating, resolving channels to
Postiz integration IDs, uploading media, and building the exact `postiz posts:create`
commands — WITHOUT publishing anything by default.

Safety model (matches the skill's publishing line):
  • Default mode is DRY RUN: it validates the plan and prints the exact actions it
    *would* take. It does not touch Postiz at all.
  • --drafts   : uploads media and creates posts as DRAFTS (-t draft). Not public.
  • --schedule : uploads media and creates LIVE scheduled posts for rows whose
                 status is `scheduled` (rows marked `draft` stay drafts).
                 Irreversible — requires --confirm AND should only be run after
                 the user has approved the previewed queue in chat.

Plan format (CSV): columns
  date,brand,channels,content,media,status,settings
    date     - ISO 8601, e.g. 2026-03-02T14:00:00Z  (UTC; convert from local)
    brand    - handle/identity, used to disambiguate integration IDs
    channels - comma-separated channel keys or raw integration IDs
               (instagram/ig, reels->instagram, tiktok/tt, youtube/shorts/yt,
                x/twitter, linkedin/li, reddit, pinterest/pin, threads,
                facebook/fb, mastodon, bluesky, listmonk/email)
    content  - the caption/copy that gets posted
    media    - comma-separated local file path(s), or empty
    status   - draft (default) or scheduled
    settings - optional JSON string for per-platform settings (Reddit subreddit,
               YouTube title, IG post_type, etc.)

One row = one piece of content to one or more channels that SHARE the same settings.
Channels that need different per-platform settings (e.g. IG reel vs Reddit) go in
their own rows.

Usage:
  python prepare_queue.py plan.csv                       # dry run (default)
  python prepare_queue.py plan.csv --map brandmap.json   # dry run with an ID map
  python prepare_queue.py plan.csv --drafts              # create drafts in Postiz
  python prepare_queue.py plan.csv --schedule --confirm  # LIVE schedule (after approval)
  python prepare_queue.py plan.csv --out ./queue_out     # write payload + preview files

brandmap.json (optional) lets dry runs resolve IDs without calling Postiz:
  { "@brand_one": {"instagram":"abc123","tiktok":"ghi789"}, ... }
"""

import argparse
import csv
import json
import shlex
import subprocess
import sys
from datetime import datetime

# Friendly channel key -> Postiz integration identifier.
# Note: reels are Instagram, shorts are YouTube — Postiz has no separate integration
# for them; choose the post type via the `settings` column when needed.
CHANNEL_ALIASES = {
    "instagram": "instagram", "ig": "instagram", "reels": "instagram", "reel": "instagram", "story": "instagram",
    "tiktok": "tiktok", "tt": "tiktok",
    "youtube": "youtube", "yt": "youtube", "shorts": "youtube", "short": "youtube",
    "x": "twitter", "twitter": "twitter",
    "linkedin": "linkedin", "li": "linkedin",
    "reddit": "reddit",
    "pinterest": "pinterest", "pin": "pinterest",
    "threads": "threads",
    "facebook": "facebook", "fb": "facebook",
    "mastodon": "mastodon",
    "bluesky": "bluesky",
    "listmonk": "listmonk", "email": "listmonk", "newsletter": "listmonk",
}

REQUIRED_COLUMNS = {"date", "channels", "content"}


def fail(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def parse_iso(value):
    """Validate an ISO 8601 datetime; return it normalized, or None if invalid."""
    v = value.strip()
    if not v:
        return None
    try:
        # Accept trailing Z (UTC) which fromisoformat doesn't take before 3.11.
        datetime.fromisoformat(v.replace("Z", "+00:00"))
        return v
    except ValueError:
        return None


def load_plan(path):
    rows = []
    if path.lower().endswith(".json"):
        with open(path) as fh:
            data = json.load(fh)
        rows = data["posts"] if isinstance(data, dict) and "posts" in data else data
        if not isinstance(rows, list):
            fail("JSON plan must be a list of rows or an object with a 'posts' list.")
        return [{k: ("" if v is None else v) for k, v in r.items()} for r in rows]
    with open(path, newline="") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            fail("Plan file is empty.")
        missing = REQUIRED_COLUMNS - set(reader.fieldnames)
        if missing:
            fail(f"Plan is missing required column(s): {', '.join(sorted(missing))}")
        for r in reader:
            rows.append({(k or "").strip(): (v or "").strip() for k, v in r.items()})
    return rows


def postiz(*args, capture=True):
    """Call the postiz CLI. Raises on failure."""
    proc = subprocess.run(["postiz", *args], capture_output=capture, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"`postiz {' '.join(args)}` failed: {proc.stderr.strip() or proc.stdout.strip()}")
    return proc.stdout.strip()


def build_brand_map_from_postiz():
    """Build {brand_name_lower: {identifier: id}} from `postiz integrations:list`."""
    raw = postiz("integrations:list")
    try:
        items = json.loads(raw)
    except json.JSONDecodeError:
        fail("Could not parse `integrations:list` output as JSON.")
    brand_map = {}
    for it in items:
        name = (it.get("name") or "").strip()
        ident = (it.get("identifier") or "").strip()
        iid = it.get("id")
        if not (name and ident and iid):
            continue
        brand_map.setdefault(name.lower(), {})[ident] = iid
    return brand_map, items


def resolve_channels(channels_field, brand, brand_map, all_ids):
    """Resolve a row's channels to a list of integration IDs.

    A channel token is used directly if it's a known integration ID; otherwise it's
    treated as a channel key, mapped to a Postiz identifier, and matched to the brand.
    Returns (ids, notes) where notes explains any unresolved tokens.
    """
    ids, notes = [], []
    for tok in [c.strip() for c in str(channels_field).split(",") if c.strip()]:
        if tok in all_ids:                      # raw integration ID passed directly
            ids.append(tok)
            continue
        ident = CHANNEL_ALIASES.get(tok.lower(), tok.lower())
        match_id = None
        if brand_map is not None:
            brand_key = (brand or "").strip().lower()
            # exact brand match first, then any brand whose name contains the token
            candidates = []
            if brand_key and brand_key in brand_map and ident in brand_map[brand_key]:
                candidates.append(brand_map[brand_key][ident])
            else:
                for bname, chans in brand_map.items():
                    if ident in chans and (not brand_key or brand_key in bname):
                        candidates.append(chans[ident])
            if len(candidates) == 1:
                match_id = candidates[0]
            elif len(candidates) > 1:
                notes.append(f"'{tok}' matched multiple accounts for brand '{brand}' — disambiguate")
        if match_id:
            ids.append(match_id)
        else:
            notes.append(f"'{tok}' (→ {ident}) unresolved" + ("" if brand_map else " [no map; resolve at run time]"))
    return ids, notes


def validate_row(i, row):
    errs = []
    if parse_iso(row.get("date", "")) is None:
        errs.append(f"row {i}: invalid/empty ISO 8601 date '{row.get('date','')}'")
    if not str(row.get("channels", "")).strip():
        errs.append(f"row {i}: no channels")
    if not str(row.get("content", "")).strip() and not str(row.get("media", "")).strip():
        errs.append(f"row {i}: empty content and no media")
    settings = str(row.get("settings", "")).strip()
    if settings:
        try:
            json.loads(settings)
        except json.JSONDecodeError:
            errs.append(f"row {i}: settings is not valid JSON")
    return errs


def construct_command(content, date, integration_ids, media_urls, draft, settings):
    """Build the argv for `postiz posts:create` for one post."""
    argv = ["posts:create", "-c", content, "-s", date, "-i", ",".join(integration_ids)]
    if media_urls:
        argv += ["-m", ",".join(media_urls)]
    if draft:
        argv += ["-t", "draft"]
    if settings:
        argv += ["--settings", settings]
    return argv


def main():
    ap = argparse.ArgumentParser(description="Prepare (and optionally stage) a Postiz post queue. Dry run by default.")
    ap.add_argument("plan", help="Path to the content plan (.csv or .json)")
    ap.add_argument("--map", help="Optional brandmap.json to resolve integration IDs without calling Postiz")
    ap.add_argument("--drafts", action="store_true", help="Create posts as DRAFTS in Postiz (uploads media)")
    ap.add_argument("--schedule", action="store_true", help="Create LIVE scheduled posts (irreversible; requires --confirm)")
    ap.add_argument("--confirm", action="store_true", help="Required acknowledgement for --schedule")
    ap.add_argument("--out", help="Directory to write the payload + preview files")
    args = ap.parse_args()

    if args.drafts and args.schedule:
        fail("Choose either --drafts or --schedule, not both.")
    execute = args.drafts or args.schedule
    if args.schedule and not args.confirm:
        fail("--schedule publishes to LIVE accounts and is irreversible. Re-run with --confirm "
             "ONLY after the queue has been previewed and approved.")

    rows = load_plan(args.plan)
    if not rows:
        fail("Plan has no rows.")

    # Validate everything up front.
    all_errs = []
    for i, row in enumerate(rows, 1):
        all_errs += validate_row(i, row)
    if all_errs:
        print("Plan validation failed:\n  - " + "\n  - ".join(all_errs), file=sys.stderr)
        sys.exit(1)

    # Build the brand -> {identifier: id} map.
    brand_map, all_ids = None, set()
    if args.map:
        with open(args.map) as fh:
            raw_map = json.load(fh)
        brand_map = {k.lower(): v for k, v in raw_map.items()}
        all_ids = {iid for chans in brand_map.values() for iid in chans.values()}
    elif execute:
        brand_map, items = build_brand_map_from_postiz()
        all_ids = {it.get("id") for it in items if it.get("id")}
    # In dry run with no map, channels stay as keys and are flagged "resolve at run time".

    mode = "SCHEDULE (LIVE)" if args.schedule else "DRAFTS" if args.drafts else "DRY RUN"
    print(f"\n=== prepare_queue : {mode} : {len(rows)} post(s) ===\n")

    payload_commands = []
    for i, row in enumerate(rows, 1):
        date = parse_iso(row["date"])
        brand = row.get("brand", "")
        content = row.get("content", "")
        settings = str(row.get("settings", "")).strip()
        status = (row.get("status", "") or "").strip().lower()
        # A row only goes live when BOTH the run is --schedule and the row says scheduled.
        draft = not (args.schedule and status == "scheduled")

        ids, notes = resolve_channels(row.get("channels", ""), brand, brand_map, all_ids)

        # Media: upload only when executing; otherwise show local paths.
        media_field = str(row.get("media", "")).strip()
        media_items = [m.strip() for m in media_field.split(",") if m.strip()]
        media_urls = []
        if media_items:
            if execute:
                for m in media_items:
                    out = postiz("upload", m)
                    url = json.loads(out).get("path")
                    if not url:
                        fail(f"row {i}: upload of '{m}' returned no path")
                    media_urls.append(url)
            else:
                media_urls = [f"<upload:{m}>" for m in media_items]

        # Preview line.
        chan_disp = ",".join(ids) if ids else row.get("channels", "")
        print(f"[{i}] {date}  brand={brand or '-'}  channels={chan_disp}  type={'draft' if draft else 'scheduled'}")
        print(f"     {content[:110]}{'…' if len(content) > 110 else ''}")
        if media_urls:
            print(f"     media: {', '.join(media_urls)}")
        if settings:
            print(f"     settings: {settings}")
        for n in notes:
            print(f"     ! {n}")

        if not ids and execute:
            fail(f"row {i}: could not resolve any integration ID for channels '{row.get('channels','')}'. "
                 f"Check `postiz integrations:list` / the brand name.")

        cmd = construct_command(content, date, ids or [f"<{row.get('channels','')}>"], media_urls, draft, settings)
        payload_commands.append(cmd)

        if execute:
            postiz(*cmd, capture=False)
            print(f"     ✓ created ({'draft' if draft else 'scheduled'})")
        print()

    # Show the exact commands in dry run so a human can read what would happen.
    if not execute:
        print("--- commands that WOULD run (dry run; nothing was sent) ---")
        for cmd in payload_commands:
            print("  postiz " + shlex.join(cmd))
        print("\nNext: review the queue above, then re-run with --drafts (safe) "
              "or --schedule --confirm (LIVE, after approval).")

    # Optionally write artifacts.
    if args.out:
        import os
        os.makedirs(args.out, exist_ok=True)
        with open(os.path.join(args.out, "commands.txt"), "w") as fh:
            for cmd in payload_commands:
                fh.write("postiz " + shlex.join(cmd) + "\n")
        with open(os.path.join(args.out, "queue.json"), "w") as fh:
            json.dump(rows, fh, indent=2)
        print(f"\nWrote {args.out}/commands.txt and {args.out}/queue.json")


if __name__ == "__main__":
    main()
