---
name: youtube-batch-publish
description: "Upload and schedule a batch of finished videos to YouTube from a CSV manifest: check every row, get one approval tied to the exact files and text, upload as private with a publish time, then verify against YouTube. Ships a tested script that checks by default and refuses edits made after approval. Use when asked to publish, schedule or bulk-upload videos or Shorts to YouTube."
---

# YouTube batch publish

The last step of a video pipeline. It takes finished files with approved copy and gets them onto the channel without surprises. It doesn't edit footage, and it doesn't write titles.

**Nothing uploads without the owner's yes to this exact batch.** The script enforces that: its check prints a code covering every field and every file's contents, and an upload with any other code is refused. Change a comma after approval and you need a new approval.

## 1. Collect

Take only videos whose quality check passed and whose title, description and thumbnail are already approved. A file with no check on record isn't ready. Leave it out and say so.

## 2. Build the manifest

One CSV per channel per batch, with these columns:

| Column | Rule |
|---|---|
| `file` | Path to the finished video |
| `title` | 1–100 characters, no `<` or `>` |
| `description` | Up to 5,000 characters, no `<` or `>`. Chapters start at `0:00` |
| `tags` | Separated by `;`, 500 characters in total |
| `playlist` | Playlist **ID**, or blank |
| `thumbnail` | Image path, or blank |
| `category_id` | A number, e.g. `28` for Science & Technology |
| `publish_at` | With an offset: `2026-05-04T12:00:00-04:00` |
| `made_for_kids` | `true` or `false` — a legal declaration, so **ask, don't assume** |
| `synthetic` | `true` if it contains realistic altered or generated content |
| `status`, `video_id` | Leave blank; the script fills them in |

`synthetic` is YouTube's altered-content disclosure. Its API describes this as making a real person appear to say or do something they didn't, altering footage of a real event or place, or a realistic scene that never happened. Check YouTube's current policy when unsure, and let the owner decide.

## 3. Check and get approval

```bash
python scripts/yt_batch.py batch.csv
```

It catches missing files, over-length fields, times without an offset, publish times under 30 minutes away, videos under 3 hours apart, and undeclared fields. Show the owner its full output, plus anything it can't judge: a claim with no source, a video without a thumbnail, a title that oversells. **The approval must quote the code.**

## 4. Upload

```bash
python scripts/yt_batch.py batch.csv --upload --channel UCxxxx --approval 3f9a1c0b72de
```

First-time setup, done by the owner: create a Google Cloud project, enable the YouTube Data API, create a desktop OAuth client, and save it as `client_secret.json` in a folder outside any repository. Pass that folder with `--auth-dir`. The sign-in token is saved beside it. Never print, paste or commit either file.

- It confirms the signed-in channel is the one you named. Wrong-channel uploads are the most common mistake, and the most embarrassing.
- **Every video goes up as private with a publish time.** The API's own default is public, so the script always sets it.
- The manifest is saved after every step, so a crash can be resumed.
- When a quota or upload limit is hit, it stops and leaves the rest `pending`. Google changes these limits; look up the current ones before a big batch.

| Status | Meaning | Do |
|---|---|---|
| `pending` | Not started | Run again |
| `uploading` | Stopped partway | **Look in YouTube Studio first.** It may be there already; the script won't retry it |
| `uploaded` | Accepted | Verify |
| `incomplete: …` | Video is up; thumbnail or playlist failed | Fix that part in Studio |
| `failed: …` | Rejected | Read the reason |
| `verified` | Matches the manifest | Done |

## 5. Verify

```bash
python scripts/yt_batch.py batch.csv --verify --channel UCxxxx
```

This reads each video back and compares title, description, privacy, publish time and processing state. It can't confirm the thumbnail, the playlist or the altered-content label, so check those in Studio. **After the first publish time passes, open the public link while signed out.** Scheduled isn't published.

Report how many are scheduled, the first and last times, every failure with its reason, and what you couldn't confirm.

## If the API isn't available

Use a scheduler the owner has already connected, or YouTube Studio in a browser, one video at a time. The manifest and the approval stay the same. Re-read the page before each field, because Studio's layout changes.
