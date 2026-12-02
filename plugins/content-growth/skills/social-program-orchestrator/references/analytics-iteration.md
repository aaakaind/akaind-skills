# Analytics & Iteration

Closing the loop. Posting without reading results is just output; the program only improves when what happened feeds what's planned next. This stage pulls analytics from your publishing tool or the platforms themselves, reads the signals that actually matter, and pushes learnings back into strategy and calendar.

## Table of contents
- [Pulling the numbers](#pulling-the-numbers)
- [The missing-release-id fix](#the-missing-release-id-fix)
- [Signals that matter vs. vanity](#signals-that-matter-vs-vanity)
- [Reading per-platform](#reading-per-platform)
- [The feedback loop](#the-feedback-loop)
- [Review cadence](#review-cadence)

## Pulling the numbers

Most publishing tools expose analytics at two levels — platform and post. With Postiz (the example tool used throughout; full syntax in its own docs/skill):

```bash
# Platform-level: followers, impressions, engagement over a window
postiz analytics:platform <integration-id> -d 30

# Post-level: how a specific post performed
postiz analytics:post <post-id> -d 7
```

Both return arrays of metrics (Followers, Impressions, Likes, Comments, etc.) with daily data points and the percentage change over the period. Whatever the tool, pull per brand, per channel — never average across brands, since they have different audiences and goals.

## The missing-release-id fix

A Postiz-specific gotcha, with an equivalent in most tools: some platforms (notably TikTok) don't return a usable post ID right after publishing, so analytics come back as `{"missing": true}` instead of data. Resolve before reading:

```bash
postiz analytics:post <post-id>            # → {"missing": true}
postiz posts:missing <post-id>             # → list of provider content [{id, url}, ...]
postiz posts:connect <post-id> --release-id "<matching-content-id>"
postiz analytics:post <post-id>            # now returns real analytics
```

Match the right content by the returned cover URL. If `posts:missing` returns an empty array, the provider doesn't support this and analytics for that post won't be available — note it and move on.

## Signals that matter vs. vanity

Read against the post's *goal*, not raw likes. Likes are the weakest signal — cheap, and weakly tied to outcomes. The signals that actually predict reach and value:

- **Retention / watch-through** (video) — the strongest reach driver. High completion and rewatch are why a piece gets pushed. If a reel underperforms, suspect the first 2 seconds, not the topic.
- **Saves and shares** — intent signals; people save what's useful and share what's identity-defining. These correlate with durable reach far better than likes.
- **Profile visits and follows from a post** — did it earn a new relationship, not just a tap.
- **Link clicks / profile-tap-throughs** — for traffic goals, the only number that matters.
- **Comments that aren't just emojis** — real engagement and a ranking signal; replying compounds it.
- **Conversions / attributed sales** — for sales goals, the terminal metric (often tracked off-platform via the destination, not in the publishing tool).

Map metric to goal: awareness → reach + new follows; traffic → clicks; leads → signups; sales → conversions; retention → returning viewers + comments. A post can "do well" on likes and fail its actual job.

## Reading per-platform

- **TikTok/Reels/Shorts** — watch-through and rewatch dominate; a strong hook shows up as high early-retention. Compare hooks, not topics.
- **LinkedIn** — dwell time and saves on carousels; comments carry outsized weight.
- **YouTube** — click-through-rate on the title/thumbnail × average view duration; both must be healthy.
- **X/Threads** — replies and reposts over likes; a single insight's reach.
- **Pinterest** — saves and outbound clicks over time (evergreen — judge over weeks, not days).
- **Email** — open rate and click rate; the most direct line to conversion.

## The feedback loop

The point of measuring is to change what's next. After a review, translate findings into concrete plan changes:

- **Hooks** — which openers earned retention? Do more of that pattern; this is where the biggest gains hide. (The hook-variant tests from the content-engine's repurposing playbook exist precisely to feed this.)
- **Formats** — did carousels out-save reels for this brand? Shift the mix.
- **Pillars** — which themes consistently land? Weight the calendar toward them without losing range.
- **Channels** — where is effort paying back? Consider cutting a channel that won't move after a fair trial, and reinvesting that capacity.
- **Times/cadence** — let the brand's own data (not generic charts) set posting times and frequency.

Write the changes back into `marketing-strategy.md`-level decisions and the `content-calendar.md` grid. A finding that doesn't change the plan was just trivia.

## Review cadence

- **Weekly** — light: glance at the week's posts, note the standout and the flop, carry one lesson into next week's queue.
- **Monthly** — real: pull platform analytics per channel, compare against the month's goal, reshape next month's pillar mix and channel weighting.
- **Per-campaign** — after a launch window, a focused post-mortem feeding the next campaign.

Keep it proportionate — the goal is a steady, compounding signal, not a dashboard obsession. One real lesson applied per week beats a spreadsheet nobody acts on.
