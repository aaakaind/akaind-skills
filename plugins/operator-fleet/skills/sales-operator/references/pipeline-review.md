# Pipeline review: evidence, scoring and hygiene

Company names and figures are invented.

## Stage by evidence

A stage is a claim about what the **buyer** has done. If the evidence is only something we did, the deal is one stage earlier.

| Stage | Buyer evidence required | Does not count |
|---|---|---|
| Lead | A person and a way to reach them | A company name |
| Qualified | They described a problem we solve, in their words | They opened an email |
| Proposal | They asked for terms, and we know who decides | We sent a PDF unprompted |
| Negotiation | They responded to the terms | "Looks good, will get back to you" |
| Won | Signed agreement or payment received | A verbal yes |
| Lost | They said no, or the owner closed it | Silence — that is *stalled* |

Rename the stages to match your CRM; keep the evidence test.

## Lead score

Score = evidence × prior. Show both, so the owner can argue with either half.

**Evidence of fit, 0–5** — one point for each you can cite:
1. Has the problem, stated by them or visible publicly
2. Can pay: size, funding, or already buying something similar
3. We have a named person with authority, or a path to one
4. Something makes it timely: a deadline, a launch, a new hire
5. They have engaged: replied, booked, asked

**Prior, 0.2–1.0** — how often this segment has bought from us. Work it out from closed deals: (won + 1) / (closed + 2). With no history that gives 0.50, and a segment at 3 won of 8 closed gives 4/10 = 0.40. State the counts beside it. The added 1 and 2 stop a single lucky win from reading as 100%.

| Lead | Evidence | Prior | Score | Reasoning |
|---|---:|---:|---:|---|
| Northside Dental | 4 (1,2,3,5) | 0.40 (3 of 8 clinics) | 1.60 | No deadline found |
| Harbour Logistics | 3 (1,2,4) | 0.50 (no history) | 1.50 | No named contact yet |
| Pine Retail | 2 (2,3) | 0.40 (1 of 3 shops) | 0.80 | No problem stated; park it |

The gap between 1.60 and 1.50 is noise. Say so, instead of presenting a ranking as if it were a measurement.

## Hygiene sweep

| Check | Finding | Action |
|---|---|---|
| Close date in the past | Always wrong on an open deal | Propose a new date **with evidence**, or mark stalled |
| No next step with a date | The deal isn't moving | Draft one for the owner |
| No buyer activity in 21 days | Stalled | List it; propose one re-engage draft or close |
| Same stage over twice your usual time | Stuck | Ask what the buyer needs to decide |
| Amount blank or a round guess | Forecast is fiction | Flag; never fill it in yourself |
| Possible duplicate | Two records, one company | Flag with both links. **Never merge** |

Pushing a close date forward by a month, every month, is the commonest way a dead deal stays in the forecast. Count the pushes and report anything pushed twice.

## Weekly report

```markdown
# Pipeline — 2026-05-04 (CRM export 09:10, reporting currency CAD)
Open: 11 deals, 64,500. New: 2. Won: 1 (4,000). Lost: 1 (reason: went in-house).
Moved forward on buyer evidence: 3. Moved back: 1. Stalled: 4 deals, 27,000 — 42% of open value.

Needs the owner:
1. Northside Dental — asked for terms on 05-01, unanswered for 3 days. Draft: drafts/2026-05-04_...
2. Pine Retail — close date pushed twice. Recommend closing as lost.

CRM changes made (3): <record> <field> <old → new> <source>
```

Lead with the stalled share. A growing total made of stalled deals is bad news that looks like good news.

## Change log rule

Every CRM write is listed as record, field, old value, new value, source. If you can't name the source, you can't make the change.
