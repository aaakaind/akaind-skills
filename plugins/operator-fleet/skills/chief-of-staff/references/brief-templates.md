# Brief templates

House rules for all four: conclusions before evidence, deltas before restatement, one recommendation not five, and confidence bands on anything load-bearing. Length caps are real — a brief the owner skims is a brief that failed.

Every brief ends with the **provenance line**. It is what separates a report from an assertion.

All figures and task ids below are illustrative.

---

## Morning brief

File: `<briefs folder>/YYYY-MM-DD_brief_morning_v01.md`
Channels: dashboard + email. Push only if a P1 or a dark node.
Cap: one screen.

```markdown
# Morning Brief — <Day> <DD Month YYYY>

**Do first:** <one sentence. The single highest-leverage thing. Never a list.>

## Nodes
DESKTOP-MAIN ok (12m) · LAPTOP-FIELD ok (3h) · WORKSTATION-STUDIO **dark 61h** · CLOUD ok (2m)
> Studio dark since Friday — TASK-0155 (media render) assumed in progress there is unverified. [MED]

## Overnight
Closed 3 · Opened 1 · **Newly overdue 2** · Newly blocked 0

## Due today
| Task | Lane | Status | Age |
|---|---|---|---|
| TASK-0142 Reconcile last month | finance | IN-PROGRESS | 3d |

## Needs you
- **TASK-0151** [P1, unclaimed 2d] — outside every lane charter. Owner call needed. [HIGH]
- **TASK-0138** [BLOCKED 9d] — waiting on a client contract. Second time this client has stalled us. [HIGH]

## Numbers
Completion 7d: **71%** (prior 84%, ▼) · Past due: 6, oldest 19d · Stalled: 3 (prior 1, ▲) · Nodes live 3/4

> Completion fell with the studio node going dark; media closes are missing rather than late. [MED — inferred, not confirmed]

## Flags
<or: none>

---
*root: <resolved root> · HEAD a1b2c3d · pulled 06:58 UTC (4m before run) · scope: full queue, 4 nodes*
```

---

## Midday chase

Channels: team chat (exceptions), dashboard. **No output at all when nothing is drifting** — do not send a "nothing to report" message. Silence is the signal, and breaking it dilutes every future one.

```markdown
# Midday Chase — <DD Month>

**Dispatched**
- TASK-0149 → sales-operator. Unclaimed, due tomorrow, squarely in charter.

**Chased**
- TASK-0142 (finance) — chase 1. No update 6d, due in 3.
- TASK-0133 (tech) — **chase 2**. No update 11d. One more and this escalates as abandoned.

**Escalated**
- TASK-0151 [P1] — unclaimed 2d, no lane owns it. Needs an owner decision today. [HIGH]

---
*HEAD a1b2c3d · pulled 12:58 UTC*
```

---

## Evening close

Channels: dashboard + email. Cap: half a screen.

```markdown
# Evening Close — <DD Month>

Due today 4 · Closed 3 · **Slipped 1**

**Closed** TASK-0142 finance · TASK-0147 media · TASK-0150 hq
**Slipped** TASK-0139 tech — blocked on a vendor API key since Tuesday. Third day. [HIGH]

Completion 7d: **74%** (▲ from 71% this morning)

**Tomorrow, in order:** TASK-0151 (your call) · TASK-0144 (finance, due) · TASK-0138 (chase the client)

---
*HEAD d4e5f6a · pulled 17:58 UTC*
```

---

## Weekly exec review

File: `..._brief_weekly-exec_v01.md`. Channels: email + dashboard. Cap: two screens.

```markdown
# Weekly Exec Review — week ending <DD Month YYYY>

## Where the objectives stand
| Objective | Target | Now | Trend | Read |
|---|---|---|---|---|
| OBJ-2026-01 Quarterly revenue | <target> | <now> | ▲ | On track [HIGH] |
| OBJ-2026-02 Studio capacity | 4 projects | 2 | flat | At risk — node dark 3 of 7 days [HIGH] |

## Throughput by lane
| Lane | Closes | Baseline | Read |
|---|---|---|---|
| finance | 6 | 5 | normal |
| tech | 1 | 4 | **well below — investigate** |

## Trends (4 weeks)
Completion: 84 → 79 → 71 → 74% · Past due: 3 → 4 → 6 → 6 · Stalled: 1 → 1 → 3 → 3

## Aging — open past due 14d+
| Task | Lane | Days | Holder | Last movement |
|---|---|---|---|---|
| TASK-0121 | tech | 19 | tech-operator | 12d ago |

## Long-running
TASK-0133 has been IN-PROGRESS 23 days. Tasks that live this long are usually mis-sized rather than slow.
**Two options:** (a) split into three scoped tasks — task-fit high, divergence none; (b) cancel and reopen with a tighter brief — task-fit medium, divergence none. Recommend (a). [MED]

## What I got wrong
Flagged 11 items this week; you acted on 4. Ignore rate 64%, up from 41%. Four of the seven ignored were P3 aging items — I am over-weighting age relative to consequence. **Proposing a decision-log row** to stop flagging P3 items under 30 days overdue.

## Flags
<or: none>

---
*HEAD 9f8e7d6 · pulled Mon 07:58 UTC · scope: full queue, 4 nodes, 4-week window*
```

---

## Escalation ladder

| Weight | Channels |
|---|---|
| Routine | Dashboard |
| Notable | Dashboard + email |
| Exception | + team chat |
| P1 / node down / repeat escalation | + mobile push |

Push messages: one line, under 200 characters, lead with the action. *"TASK-0151 P1 unclaimed 2 days — no lane owns it, needs your call today."*

## Confidence bands

| Band | Use for |
|---|---|
| HIGH | Read directly from a task file, run record, or heartbeat |
| MED | Inference from patterns — why something stalled, what a trend implies |
| LOW | Prediction without a named mechanism. Anything material at LOW gets an explicit owner flag |

Never state an inference in the flat voice of a fact. The bands exist so the owner can tell, at a glance, which parts of a brief they can act on without checking.
