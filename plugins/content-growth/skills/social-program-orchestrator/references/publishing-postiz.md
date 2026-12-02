# Publishing via Postiz (the example adapter)

The operational bridge between a content plan and live posts, shown concretely with Postiz — an open-source, self-hostable social scheduler with a CLI. Postiz is the *example*, not a requirement. The workflow (resolve channels → upload media → build queue → preview → gate → create → verify) is the same for any scheduler with an API or CLI (e.g. Buffer, Hootsuite, Later, a platform's native scheduler, or your own script). To swap tools, keep the workflow and the safety gate, and replace each command below with your tool's equivalent — see [Swapping the publishing tool](#swapping-the-publishing-tool).

For exact Postiz command syntax, per-platform `--settings` schemas, threading, and analytics commands, use the Postiz CLI documentation (or a postiz skill, if one is installed) — this file does not duplicate it.

## Table of contents
- [Setup check](#setup-check)
- [The staging workflow](#the-staging-workflow)
- [Integration discovery & per-brand ID mapping](#integration-discovery--per-brand-id-mapping)
- [Media upload is mandatory](#media-upload-is-mandatory)
- [Draft-first, then the approval gate](#draft-first-then-the-approval-gate)
- [The post queue format](#the-post-queue-format)
- [Per-platform settings cheatsheet](#per-platform-settings-cheatsheet)
- [Common gotchas](#common-gotchas)
- [Swapping the publishing tool](#swapping-the-publishing-tool)

## Setup check

Postiz is a CLI keyed on an environment variable. Before any operation, confirm it's available:

```bash
# Required; the user sets this — never hardcode or echo a real key
export POSTIZ_API_KEY=...           # user-provided
export POSTIZ_API_URL=...           # optional, only for self-hosted/custom

postiz integrations:list            # if this returns channels, you're connected
```

If `integrations:list` errors, the key isn't set or is wrong — tell the user to set `POSTIZ_API_KEY`; don't try to work around it. If `postiz` isn't installed, see the Postiz docs for installation (at time of writing, `npm install -g postiz`).

## The staging workflow

Every scheduled/published post follows this order. The helper `scripts/prepare_queue.py` automates steps 2–4 from a plan file.

1. **Resolve channels** — `integrations:list`, map the target channels to integration IDs for the correct brand (see below).
2. **Upload media** — `postiz upload <file>` for each asset; capture the returned `.path` URL. Required (see below).
3. **Build the queue** — one entry per post: content, channel ID(s), ISO 8601 date, uploaded media URL, any per-platform settings.
4. **Preview** — render the full queue for the user: for each post, the brand, channel(s), date/time, content, and media. This is the artifact the user approves.
5. **Gate** — draft by default; live/scheduled only on explicit approval (next sections).
6. **Create** — run `posts:create` (per the Postiz docs) — as drafts (`-t draft`) or, once approved, scheduled.
7. **Verify** — `posts:list` to confirm what's queued; later, analytics (see `analytics-iteration.md`).

## Integration discovery & per-brand ID mapping

Channels in Postiz are "integrations," each with an ID. With multiple brands, the same platform (e.g. Instagram) may appear several times — one per brand. Mixing them up posts to the wrong audience, publicly. So:

```bash
# List all connected channels with their IDs and identifiers
postiz integrations:list
# → [{"id":"abc123","identifier":"instagram","name":"@brand_one"}, {"id":"def456","identifier":"instagram","name":"@brand_two"}, ...]
```

- **Map once per brand, then reuse.** Build a brand → {channel: integration_id} map at the start of a session and reference it. Confirm the `name` field matches the intended brand — `identifier` only tells you the platform, `name` tells you the account.
- **Never assume an ID.** If you don't have the map for this brand yet, list first. An assumed ID is a wrong-account post waiting to happen.
- **When ambiguous, confirm with the user** which account before staging.

A brand map looks like:

```
@brand_one:  instagram=abc123, tiktok=ghi789, youtube=jkl012, x=mno345
@brand_two:  instagram=def456, tiktok=pqr678
```

## Media upload is mandatory

TikTok, Instagram, YouTube, and several others **reject external URLs** — they only accept media uploaded to Postiz. So every image/video must be uploaded first, and the returned URL used in the post:

```bash
RESULT=$(postiz upload reel.mp4)
MEDIA_URL=$(echo "$RESULT" | jq -r '.path')   # use $MEDIA_URL in -m
```

`prepare_queue.py` does this for every media file in a plan and uses the uploaded URLs in the commands it builds. Skipping this is the most common cause of failed posts.

## Draft-first, then the approval gate

This is the safety mechanism from the main SKILL.md, made concrete.

**Draft-first (default):** stage posts as drafts so the user reviews and publishes them in the Postiz UI. Nothing goes live from here.

```bash
postiz posts:create -c "<content>" -s "<ISO8601>" -t draft -i "<integration-id>"
```

Note the date is still required even for drafts — use the intended publish time; the user can adjust in Postiz.

**Live/scheduled (requires explicit approval):** only after showing the full queue and getting a clear yes. Drop `-t draft` to schedule for the given date:

```bash
postiz posts:create -c "<content>" -s "<ISO8601>" -m "<uploaded-url>" -i "<integration-id>"
```

The approval covers *that previewed batch*. A new batch needs a new yes. Don't generalize one approval into standing permission, and don't construct an open-ended recurring posting arrangement unless the user explicitly asks to establish one and confirms it — the CLI schedules discrete dated posts, so "ongoing automation" is really "a defined, approved set of future-dated posts."

## The post queue format

The queue is the structured plan `prepare_queue.py` ingests. CSV is simplest; JSON when you need per-platform settings. CSV columns:

| Column | Meaning |
|---|---|
| `date` | ISO 8601 publish datetime, e.g. `2026-03-02T14:00:00Z` (UTC; convert from local) |
| `brand` | Brand/handle (for the ID map + sanity check) |
| `channels` | Comma-separated channel keys (`reels,tiktok,shorts`) resolved to integration IDs |
| `content` | The post caption/copy (the final text that gets posted) |
| `media` | Comma-separated local file path(s), or empty |
| `status` | `draft` (default) or `scheduled` — only `scheduled` rows go live, and only under `--schedule --confirm` |
| `settings` | Optional JSON for per-platform settings (Reddit subreddit, YouTube title, etc.) |

`assets/queue-template.csv` is a ready-to-fill template. For posts needing rich per-platform settings or threads/comments, use Postiz JSON mode (see the Postiz docs) instead of a flat CSV row.

## Per-platform settings cheatsheet

Several platforms require settings beyond content+media. The Postiz docs have the full schemas; the ones you'll hit most:

- **Reddit** — requires `subreddit` + `title` (+ optional flair, fetched via `integrations:trigger <id> getFlairs`).
- **YouTube** — requires `title`; optional `type` (public/unlisted/private), `tags`, `playlistId`.
- **Instagram** — `post_type`: `post`, `story`, or `reel`. Media required and must be uploaded.
- **TikTok** — `privacy` (e.g. `PUBLIC_TO_EVERYONE`), optional `duet`/`stitch`. Verified URL required.
- **LinkedIn** — personal by default; `companyId` (via `getCompanies`) to post as a company/page.
- **X** — optional `who_can_reply_post`.
- **Pinterest** — board selection (via `getBoards`).

When a target channel needs settings, fetch the dynamic data with `integrations:trigger` first (per the Postiz docs), then include it in the post's `--settings` or the JSON payload.

## Common gotchas

- **Date is always required**, even for drafts and "post now" — use a near-future ISO 8601 timestamp.
- **Timezone** — Postiz dates are absolute (UTC `Z`); convert the brand's local posting time correctly or posts land at the wrong hour.
- **External media URLs get rejected** — upload to Postiz first, always.
- **Wrong integration ID = wrong account, publicly** — list and verify `name`, never assume.
- **Character limits differ per platform** — check `integrations:settings <id>` for `maxLength` and trim before staging (the helper script does not check length).
- **Analytics `{"missing": true}`** — some platforms (e.g. TikTok) don't return a post ID immediately; resolve with `posts:missing` then `posts:connect` (see `analytics-iteration.md`).
- **Don't echo the API key** — it's a secret; keep it in the env var, never in output, logs, or committed files.

## Swapping the publishing tool

Nothing in the orchestration depends on Postiz specifically. To run the same program on another scheduler, map each step to its equivalent and keep the gate:

| Step | Postiz | What to find in your tool |
|---|---|---|
| Connection check | `postiz integrations:list` | Any authenticated read that lists connected accounts |
| Channel IDs per brand | `integrations:list` → `id` + `name` | Account/profile/channel IDs, and the field that names the account (not just the platform) |
| Media upload | `postiz upload <file>` → `.path` | The tool's media-upload endpoint; whether platforms accept external URLs |
| Draft | `posts:create ... -t draft` | A draft / "needs approval" / unscheduled state that does **not** publish |
| Schedule | `posts:create ... -s <ISO8601>` | Scheduled create with an absolute timestamp |
| Verify | `posts:list` | List queued posts |
| Analytics | `analytics:platform`, `analytics:post` | Account- and post-level metrics endpoints |

If the tool has **no draft state**, the approval gate moves entirely into chat: preview the full queue, get the yes, and only then create anything. `scripts/prepare_queue.py` is written against the Postiz CLI; to retarget it, replace the `postiz()` wrapper, `build_brand_map_from_postiz()`, and `construct_command()` — the validation, preview, dry-run default and `--confirm` gate carry over unchanged.
