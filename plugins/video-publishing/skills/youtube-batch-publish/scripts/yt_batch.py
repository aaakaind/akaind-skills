#!/usr/bin/env python3
"""Check, upload and verify a batch of scheduled YouTube videos from a CSV manifest.

  python yt_batch.py batch.csv                                    check only; prints an approval code
  python yt_batch.py batch.csv --upload --channel UC... --approval CODE
  python yt_batch.py batch.csv --verify --channel UC...

The code covers every field and every file's contents, so any edit after approval
stops the upload. Every video goes up private, with a scheduled publish time.

Needs, for --upload and --verify only:
  pip install google-api-python-client google-auth-oauthlib
Credentials: client_secret.json and yt_token.json in --auth-dir. Never commit either.
"""
import argparse
import csv
import hashlib
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

SCOPES = ["https://www.googleapis.com/auth/youtube"]
CONTENT = ["file", "title", "description", "tags", "playlist", "thumbnail", "category_id",
           "publish_at", "made_for_kids", "synthetic"]
FIELDS = CONTENT + ["status", "video_id"]
LEAD, SPACING = timedelta(minutes=30), timedelta(hours=3)
STOP = {"quotaExceeded", "uploadLimitExceeded", "rateLimitExceeded"}


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in FIELDS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"missing column(s): {', '.join(missing)}")
        rows = [{k: (r[k] or "").strip() for k in FIELDS} for r in reader]
    if not rows:
        raise ValueError("manifest is empty")
    for r in rows:
        r["status"] = r["status"] or "pending"
    return rows


def save(path, rows):
    """Write through a temp file, so a crash can't leave half a manifest."""
    tmp = f"{path}.tmp"
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, path)


def tag_list(row):
    return [t.strip() for t in row["tags"].split(";") if t.strip()]


def when(row):
    t = datetime.fromisoformat(row["publish_at"].replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise ValueError("publish_at needs a UTC offset, e.g. 2026-05-04T12:00:00-04:00")
    return t


def check(rows, now=None):
    """Return a list of problems. Empty means the batch can be shown for approval."""
    now = now or datetime.now(timezone.utc)
    problems, times, seen = [], [], set()
    for n, r in enumerate(rows, 1):
        def bad(msg):
            problems.append(f"row {n} ({r['title'][:40] or 'untitled'}): {msg}")
        try:
            t = when(r)
            times.append((t, n))
            if r["status"] == "pending" and t < now + LEAD:
                bad("publish_at is under 30 minutes away")
        except ValueError as e:
            bad(str(e))
        if not Path(r["file"]).is_file():
            bad(f"no such file: {r['file']}")
        if r["thumbnail"] and not Path(r["thumbnail"]).is_file():
            bad(f"no such thumbnail: {r['thumbnail']}")
        if r["file"] in seen:
            bad("same file listed twice")
        seen.add(r["file"])
        if not 1 <= len(r["title"]) <= 100:
            bad(f"title is {len(r['title'])} characters; allowed 1-100")
        if len(r["description"]) > 5000:
            bad("description is over 5,000 characters")
        if any(ch in r["title"] + r["description"] for ch in "<>"):
            bad("title and description can't contain < or >")
        tags = tag_list(r)
        if sum(len(t) + (2 if " " in t else 0) for t in tags) + max(0, len(tags) - 1) > 500:
            bad("tags are over 500 characters in total")
        if not r["category_id"].isdigit():
            bad("category_id must be a number")
        for field in ("made_for_kids", "synthetic"):
            if r[field] not in ("true", "false"):
                bad(f"{field} must be true or false; it is a declaration, so it has no default")
    times.sort()
    for (a, i), (b, j) in zip(times, times[1:]):
        if b - a < SPACING:
            problems.append(f"rows {i} and {j}: under 3 hours apart")
    return problems


def approval_code(rows):
    h = hashlib.sha256()
    for r in rows:
        h.update(json.dumps([r[k] for k in CONTENT], ensure_ascii=False).encode())
        for path in filter(None, (r["file"], r["thumbnail"])):
            with open(path, "rb") as f:
                h.update(hashlib.file_digest(f, "sha256").digest())
    return h.hexdigest()[:12]


def show(rows):
    for n, r in enumerate(rows, 1):
        print(f"{n}. [{r['status']}] {r['publish_at']}  {r['title']}\n"
              f"   file {r['file']} | thumbnail {r['thumbnail'] or 'NONE'} | playlist {r['playlist'] or 'none'}"
              f" | kids {r['made_for_kids']} | synthetic {r['synthetic']}")


def connect(auth_dir, channel):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    token = Path(auth_dir) / "yt_token.json"
    creds = Credentials.from_authorized_user_file(token, SCOPES) if token.exists() else None
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            secret = Path(auth_dir) / "client_secret.json"
            creds = InstalledAppFlow.from_client_secrets_file(secret, SCOPES).run_local_server(port=0)
        with open(os.open(token, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
            f.write(creds.to_json())
    yt = build("youtube", "v3", credentials=creds)
    mine = [c["id"] for c in yt.channels().list(part="id", mine=True).execute().get("items", [])]
    if channel not in mine:
        raise ValueError(f"signed in to {mine or 'no channel'}, not {channel}")
    return yt


def media(path):
    from googleapiclient.http import MediaFileUpload
    return MediaFileUpload(path, chunksize=8 * 1024 * 1024, resumable=True)


def reason(e):
    details = getattr(e, "error_details", None)
    if isinstance(details, list) and details and isinstance(details[0], dict):
        return details[0].get("reason", str(e))
    return f"{type(e).__name__}: {e}"


def upload(yt, path, rows, media=media):
    for r in rows:
        if r["status"] != "pending":
            continue
        r["status"] = "uploading"  # if we die here, the row is never retried blindly
        save(path, rows)
        try:
            request = yt.videos().insert(part="snippet,status", media_body=media(r["file"]), body={
                "snippet": {"title": r["title"], "description": r["description"],
                            "tags": tag_list(r), "categoryId": r["category_id"]},
                "status": {"privacyStatus": "private",  # the API default is public
                           "publishAt": when(r).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                           "selfDeclaredMadeForKids": r["made_for_kids"] == "true",
                           "containsSyntheticMedia": r["synthetic"] == "true"}})
            response = None
            while response is None:
                _, response = request.next_chunk(num_retries=5)
        except Exception as e:
            why = reason(e)
            r["status"] = "pending" if why in STOP else f"failed: {why}"
            save(path, rows)
            print(f"{r['title']}: {r['status']} ({why})")
            if why in STOP:
                print("Limit reached. Remaining rows stay pending; run again after it resets.")
                return
            continue
        r["video_id"], r["status"] = response["id"], "uploaded"
        save(path, rows)
        try:
            if r["thumbnail"]:
                yt.thumbnails().set(videoId=r["video_id"], media_body=media(r["thumbnail"])).execute()
            if r["playlist"]:
                yt.playlistItems().insert(part="snippet", body={"snippet": {
                    "playlistId": r["playlist"],
                    "resourceId": {"kind": "youtube#video", "videoId": r["video_id"]}}}).execute()
        except Exception as e:
            r["status"] = f"incomplete: video is up, but {reason(e)}"
            save(path, rows)
        print(f"{r['title']}: {r['status']} {r['video_id']}")


def verify(yt, path, rows):
    """Compare what YouTube holds with the manifest."""
    for r in rows:
        if not r["video_id"]:
            continue
        items = yt.videos().list(part="snippet,status", id=r["video_id"]).execute().get("items", [])
        if not items:
            wrong = ["video not found"]
        else:
            got, st = items[0]["snippet"], items[0]["status"]
            at = st.get("publishAt")
            wrong = [name for name, ok in {
                "title": got["title"] == r["title"],
                "description": got["description"].strip() == r["description"],
                "privacy": st["privacyStatus"] == "private",
                "publish time": bool(at) and datetime.fromisoformat(at.replace("Z", "+00:00")) == when(r),
                "processing": st.get("uploadStatus") in ("uploaded", "processed"),
            }.items() if not ok]
        if wrong:
            r["status"] = "mismatch: " + ", ".join(wrong)
        elif not r["status"].startswith("incomplete"):
            r["status"] = "verified"
        print(f"{r['title']}: {r['status']}")
    save(path, rows)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("manifest")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--upload", action="store_true")
    mode.add_argument("--verify", action="store_true")
    p.add_argument("--approval", help="code printed by the check the owner approved")
    p.add_argument("--channel", help="channel ID (UC...) the batch is meant for")
    p.add_argument("--auth-dir", default=".")
    a = p.parse_args(argv)
    if (a.upload or a.verify) and not a.channel:
        p.error("--channel is required")
    try:
        rows = read(a.manifest)
        if a.verify:
            verify(connect(a.auth_dir, a.channel), a.manifest, rows)
            return 0 if all(r["status"] == "verified" for r in rows) else 1
        show(rows)
        problems = check(rows)
        if problems:
            print("\nFix before approval:", *problems, sep="\n  ")
            return 1
        code = approval_code(rows)
        if not a.upload:
            print(f"\nChecks pass. Nothing uploaded. Approval code: {code}")
            return 0
        if a.approval != code:
            print("\nRefused: the approval code doesn't match this manifest. Get it approved again.")
            return 1
        upload(connect(a.auth_dir, a.channel), a.manifest, rows)
    except (OSError, ValueError) as e:
        print(f"Stopped: {e}", file=sys.stderr)
        return 2
    return 0 if all(r["status"] in ("uploaded", "verified") for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
