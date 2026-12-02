# Formats & Repurposing

One shoot should become many assets. Filming or producing is the expensive step; cutting that raw material into multiple format-native posts is nearly free and multiplies reach across surfaces and viewer types. This file covers the multi-format split, the repurposing playbook, and the shot-list CSV that drives a render pipeline.

## Table of contents
- [The format split (one idea → an asset set)](#the-format-split-one-idea--an-asset-set)
- [Why split formats](#why-split-formats)
- [The repurposing playbook](#the-repurposing-playbook)
- [Carousel construction](#carousel-construction)
- [Shot-list CSV template](#shot-list-csv-template)
- [Content brief structure](#content-brief-structure)

## The format split (one idea → an asset set)

From a single shoot or concept, default to producing this set. Not every idea needs all four — but think in sets, not single posts.

1. **Hook reel (primary)** — ~13–15s, 9:16. Cold open, hook text in the first ~1s, tightest version of the value, loop-friendly ending. This is the distribution engine.
2. **Deep cut** — ~30–40s, 9:16, same footage. More steps, more context, more of the process, for the slice of the audience that wants depth. Same hook discipline; just a longer body.
3. **Silent text-carried post** — works fully muted. On-screen text tells the entire story start to finish, because a large share of viewers never turn sound on. Often the same footage with a stronger text layer.
4. **Carousel (4:5)** — hook slide → step/proof slides → result → CTA. Built for the *save and share* economy rather than the watch economy. Stills or short clips pulled from the same shoot. (LinkedIn: ship this as a PDF document carousel — it overperforms native there.)

This is one validated split; adapt the count to the content. A quick tip might be one hook reel only; a full build might justify all four plus a long-form YouTube cut.

## Why split formats

- **Different viewers, different formats.** Some watch 12-second loops; some read silent carousels; some want the 40-second how. One format reaches one slice.
- **Different surfaces reward different shapes.** 9:16 for Reels/TikTok/Shorts; 1:1 or 4:5 + PDF carousel for LinkedIn; 2:3 for Pinterest. Native shape beats letterboxed re-uploads every time.
- **More shots on goal.** Three posts from one shoot is three chances to catch the algorithm, at roughly the cost of one.
- **Compounding, not cannibalizing** — because each format serves a different viewer and surface, they don't steal from each other; they stack.

## The repurposing playbook

From one capture session, harvest:

- The **hook reel** (tightest cut).
- The **deep cut** (extended cut).
- The **silent version** (text-forward).
- The **carousel** (stills + result).
- **Standalone hook tests** — the same content with 2–3 *different* opening hooks, posted apart, to learn which framing lands. The body is identical; only the first 2 seconds change.
- **A photo set** — the best stills for grid posts / Pinterest / a blog.
- **Quote/insight cards** — the one surprising line as a text post for X or Threads.
- **A long-form cut** (YouTube) if there's enough substance to justify a full watch.

Tie it back to the funnel: each asset should point, softly, at whatever the next step is (the product, the site, the next build) — without breaking the voice gate into salesmanship.

## Carousel construction

A carousel is a paced argument; each slide earns the swipe to the next.

- **Slide 1 — the hook.** Same job as a video hook: contradict an assumption or make a specific claim. It also has to read as a *thumbnail* in the grid.
- **Slides 2–(n-1) — the substance.** One idea per slide. Step, proof, detail. Short. A swipe is a micro-commitment; reward each one.
- **Penultimate slide — the result/payoff.** The "after," the finished thing, the conclusion.
- **Final slide — one CTA.** A single clear next action. Don't end on a wall of links.
- **Visual through-line** — consistent type, color, and layout so it reads as one object. (Brand system applies here — e.g. a fixed mono typeface and a single accent color.)

Open-loop trick: end a slide mid-thought so the swipe completes it ("The mistake everyone makes →").

## Shot-list CSV template

When the user has a render/edit pipeline (e.g. a `clip.py` / `build.py` flow that ingests rows), output a shot list as CSV — one row per shot. Keep it pipeline-driveable: stable column names, one action per row, machine-readable durations.

**Columns:**

| Column | Meaning |
|---|---|
| `shot_id` | Sequential ID (1, 2, 3…) |
| `format` | Which asset this shot belongs to: `hook_reel`, `deep_cut`, `silent`, `carousel` |
| `scene` | Short label for the action/setup |
| `action` | What happens in the shot (imperative, one beat) |
| `duration_s` | Length in seconds (number) |
| `on_screen_text` | Exact overlay text, or empty |
| `audio_cue` | Music beat, diegetic sound, or VO note |
| `loop_role` | `open`, `body`, `close`, or empty — flags the loop seam frames |
| `notes` | Framing, lens, transition, or edit notes |

**Example:**

```csv
shot_id,format,scene,action,duration_s,on_screen_text,audio_cue,loop_role,notes
1,hook_reel,raw stock,blade hits raw 2x4 mid-cut,1.5,"Stop buying shelf brackets.",beat 1 hit,open,start mid-action; match final frame
2,hook_reel,assembly,glue + screw the ladder frame,4,,diegetic drill,body,fast cuts on each fastener
3,hook_reel,stand up,unit rises into final position,3,"$40. One weekend.",beat drop,body,motion toward camera
4,hook_reel,loaded,shelf holds full load,4,,track sustain,close,land on result; carry motion back to shot 1 framing
5,carousel,hero,finished unit straight-on,0,"Stop buying shelf brackets.",,,slide 1 / thumbnail
6,carousel,detail,close on the screwed joint,0,"Zero brackets. 400 lb.",,,slide 2 — the proof
```

Notes:
- For carousels, `duration_s` can be `0` (stills) and each row is a slide.
- `loop_role` lets the pipeline (or editor) verify the open/close frames match before render.
- Keep `on_screen_text` as the *final* copy — this is what gets burned in.

## Content brief structure

For campaigns or multi-asset shoots, save a brief to the working or outputs directory and present it. Structure:

```markdown
# [Concept name] — Content Brief

**Platform(s):** ...
**Brand voice:** ...
**The one idea:** [single sentence]

## Hook options
1. ...
2. ...
3. ...

## Hook reel (~13–15s)
- Cold open: ...
- Beats: ...
- Loop mechanic: ...
- On-screen text: ...
- Caption: [first line = hook] ...
- Hashtags: ...

## Deep cut (~30–40s)
...

## Silent version
...

## Carousel (4:5)
- Slide 1 (hook): ...
- Slides 2–n: ...
- Result: ...
- CTA: ...

## Repurposing
- Hook tests: ...
- Stills / quote cards: ...

## Shot list
[link to CSV, or inline table]
```
