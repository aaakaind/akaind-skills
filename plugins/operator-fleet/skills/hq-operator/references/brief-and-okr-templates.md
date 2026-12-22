# Executive brief, OKR and decision-memo templates

## Executive brief

One page. The owner should be able to stop after the first three lines.

```markdown
# Brief — week of 2026-05-04
**Bottom line:** On track for the pilot, but cash cover drops below plan in June unless invoice 1042 is paid.
**Decide this week:** (1) Offer Northside a payment plan? Recommend yes. (2) none
**Changed since last brief:** pilot start confirmed; second supplier dropped out.

| Objective | Target | Now | As of | State |
|---|---|---|---|---|
| OBJ-2026-01 Paying pilots | 5 by 06-30 | 2 | 05-04, CRM | Behind |
| OBJ-2026-02 Books closed by day 10 | Monthly | Day 8 | 05-01, close log | On track |

**Risks:** one line each — what, how likely, what it costs, who is on it.
**Not known:** website conversion; analytics has been down since 04-29.
```

Rules that keep it honest:
- **"Not known" is a required line.** Write "nothing" if it is empty. A brief that hides its gaps gets trusted more than it deserves.
- **State comes from arithmetic, not mood.** Two of five with 57 of 90 days left means 40% done at 37% of the time gone: roughly on pace if progress is steady. Call it "Behind" only if you can say why, such as no third pilot in the pipeline. Then say that.
- Bad news goes in the bottom line, never under Risks.
- A figure over 7 days old carries its age next to it.

## Objectives and key results

```markdown
## OBJ-2026-01 — Clinics pay for the intake product
Why now: ____
KR1: 5 clinics on a paid plan by 2026-06-30 (baseline 0 on 2026-04-01; source: billing)
KR2: 3 of them still using it weekly after 30 days (baseline: none yet; source: product log)
Read it honestly: KR1 can be hit with discounts. KR2 is the one that tells the truth.
Owner of the number: ____     Tasks: TASK-0142, TASK-0147
```

Test each key result:

| Test | Fails | Passes |
|---|---|---|
| Is it an outcome? | "Launch the new site" | "20 booked calls from the site" |
| Is there a baseline with a date? | "Double sign-ups" | "From 12 in March to 24 in June" |
| Can someone else check it? | "Improve quality" | "Under 2 re-opened tickets a week" |
| Could it be hit while the business gets worse? | "100 sign-ups" on its own | Paired with a retention result |

Three objectives at most. Adding a fourth means proposing which one to drop.

## Decision memo (small decisions)

For big or hard-to-reverse calls, use `decision-council`. For the rest:

```markdown
**Question:** Renew the scheduling tool for a year, or go monthly?
**Decide by:** 2026-05-12 (auto-renews on the 13th)
**Options:** A. Annual, 480, locked in. B. Monthly, 50 (600 a year), leave any time.
**Recommend:** B. The 120 premium buys an exit, and we may replace the tool in Q3.
**Would change my mind:** a firm decision to keep it past next February. The tenth monthly payment brings the total to 500, more than the annual price.
**If no answer:** it renews annually. That is the default, and it costs 480.
```

"If no answer" is the line people forget. Every pending decision has a default outcome, and the owner should know what silence buys.

## Cross-lane coordination note

```markdown
Goal: ____     Finish line, checkable: ____
| Lane | Delivers | To whom | By | Blocked by |
```

One owner per row. If two lanes share a row, split it.
