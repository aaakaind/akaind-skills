# Content Calendar

Turning strategy into a dated, batched plan. The calendar is where "we should post more" becomes "this post, this channel, this day." It exists to remove per-day decision fatigue and to make production batchable.

## Table of contents
- [The planning horizon](#the-planning-horizon)
- [Batch, don't drip](#batch-dont-drip)
- [The weekly grid](#the-weekly-grid)
- [The monthly rhythm](#the-monthly-rhythm)
- [Slotting to times](#slotting-to-times)
- [The repurposing schedule](#the-repurposing-schedule)
- [The calendar artifact](#the-calendar-artifact)

## The planning horizon

Plan in two layers:

- **Month ahead, loosely** — pillars and campaigns mapped to weeks. Enough to know what's coming and to batch production. Don't over-specify; reality shifts.
- **Week ahead, tightly** — exact posts, channels, dates, and captions, staged into the publishing tool. This is what gets scheduled.

Re-plan weekly. A month locked rigidly breaks on contact with reality; a month sketched loosely and refined weekly stays useful.

## Batch, don't drip

The single biggest efficiency move. Produce in batches, schedule ahead, then let your publishing tool fire on the rhythm — instead of scrambling daily.

- **Batch production** — film/produce many pieces in one session around ideas that repurpose widely.
- **Batch staging** — upload, write, and queue a week (or more) at once.
- **Schedule, then walk away** — the publishing tool fires on the dates; the daily act becomes engaging with responses, not producing from zero.

This is what makes consistent cadence survivable. Without batching, frequency collapses within weeks.

## The weekly grid

A simple, repeatable week keeps the program coherent. Assign each slot a pillar and a primary channel; let repurposing fill the rest. An illustrative grid for a builder/maker brand (adapt to the brand's pillars and capacity):

| Day | Primary asset | Pillar | Channels |
|---|---|---|---|
| Mon | Hook reel | The build | Reels + TikTok + Shorts |
| Tue | Carousel | The system | LinkedIn + IG |
| Wed | Deep cut | The build | Reels + YouTube |
| Thu | Insight/quote post | The why | X + Threads |
| Fri | Result/proof reel | The result | Reels + TikTok |
| Sat | Repurposed stills / Pin | (rotates) | IG grid + Pinterest |
| Sun | Email | (week's best) | Your email tool (e.g. Listmonk, MailerLite) |

The grid is a default, not a cage — but having one means you fill slots instead of inventing a schedule each week.

## The monthly rhythm

Across a month, vary so the feed has range and the program has purpose:

- **Weeks 1–3** — pillar rotation; steady awareness + retention.
- **A campaign window** when there's something to push (a drop, a launch, an event) — the campaign architecture from `marketing-strategy.md`, concentrated in its window.
- **One "anchor" piece/month** — a bigger production (a real build, a long YouTube cut) that repurposes into weeks of smaller assets.
- **Review at month end** — pull analytics (see `analytics-iteration.md`), and let what worked reshape next month's mix.

## Slotting to times

Exact "best times" are overstated and shift; don't over-optimize. Sensible defaults:

- Post when the audience is active (often mid-morning and evening in the audience's timezone — confirm against the brand's own analytics, which beat any generic chart).
- Space same-channel posts so they don't cannibalize (don't stack two Reels an hour apart).
- For a cross-posted piece, you can fire all channels the same day; stagger by a few hours if you want each to breathe.
- Consistency of *day/slot* matters more than hitting a magic minute — audiences learn your rhythm.

Scheduling tools generally want absolute ISO 8601 datetimes (Postiz, for example, requires `-s "2026-03-02T14:00:00Z"`); mind the timezone offset when converting the brand's local posting time to UTC.

## The repurposing schedule

One idea doesn't post once — it posts as a *sequence* across channels and days, so a single production fills many slots. A repurposing cascade for one core idea:

- Day 1: hook reel → Reels + TikTok + Shorts.
- Day 2: carousel of the same → LinkedIn + IG.
- Day 3: silent text version → wherever the first underperformed, or a second platform.
- Day 4: the standout line as a quote/insight post → X + Threads.
- Day 5–7: hook-variant tests (same body, different opener), stills, a Pin.
- End of week: the idea folded into the email.
- Later: the long-form cut → YouTube.

So the calendar isn't "find 7 ideas/week" — it's "find 1–2 ideas that each cascade into a week." Plan production around cascade-friendly ideas.

## The calendar artifact

When the user wants a calendar to execute against, produce a file (`.md` or `.csv`) in the working or outputs directory. A workable CSV shape that also feeds the publishing queue:

```csv
date,time_local,brand,channels,pillar,asset_type,hook,caption_first_line,media,status,goal
2026-03-02,09:00,@example_brand,"reels,tiktok,shorts",the build,hook_reel,"Don't bolt your workbench to the wall.","Most workbenches are permanent. This one isn't.",bench_hook.mp4,draft,awareness
2026-03-03,11:00,@example_brand,"linkedin,instagram",the system,carousel,"Built to be un-built.","Why we designed a workbench that comes apart.",bench_carousel.pdf,draft,traffic
```

This calendar maps cleanly onto the post queue used by `prepare_queue.py` (see `publishing-postiz.md`): each row is a scheduled post, `status` defaults to `draft`, and `channels` resolve to the publishing tool's channel/integration IDs at staging time.
