# Contract review: checklist, severity and memo

Everything here produces a draft for the owner. Prepared by an AI operator for owner review — not legal advice.

## Before reading a clause

1. **Which side are we?** Customer and supplier want opposite things from the same clause.
2. **Is the document complete?** List every schedule, exhibit, policy and URL it incorporates. An incorporated document you have not read is an open finding, not a footnote.
3. **What wins in a conflict?** Find the order-of-precedence clause. A good liability cap in the main agreement is worthless if an order form overrides it.
4. **Read the definitions.** Most surprises live in "Confidential Information", "Affiliate", "Services" and "Losses".

## Severity

| Level | Means | Example |
|---|---|---|
| **S1 — do not sign as written** | Could threaten the business, or can't be undone | Uncapped indemnity; assignment of IP you had before the deal |
| **S2 — negotiate** | Material cost or lost freedom | Auto-renewal for 12 months with 90 days' notice |
| **S3 — ask** | Off-market, or unclear, but survivable | Payment terms of net 60 |
| **S4 — note** | Fine; the owner should know | Governing law is the counterparty's home |

Rate the consequence, not how unusual the drafting is. If a missing clause is the problem, rate the absence.

## What to look for

| Clause | Question to answer | Typical trap |
|---|---|---|
| Term and renewal | What date must we act by to get out? | Notice counted from the end of term, by courier only |
| Termination | Can we leave without cause? Do prepaid fees come back? | Only one side has convenience termination |
| Fees | Can the price move? By how much, with what notice? | Increases tied to "then-current rates" |
| Liability cap | What is the number, in currency? | Cap on "fees paid in the last 12 months", which is near zero in month one |
| Cap carve-outs | What sits outside the cap? | "Any breach of confidentiality" can swallow the cap |
| Indemnity | Who pays, for whose claims, who controls the defence? | Covers first-party losses, not just third-party claims |
| IP | Who owns the output? What about tools we brought? | "All work product" with no carve-out for pre-existing material |
| Data | Where does it go, who can use it, how is it returned? | A right to use it to "improve services" |
| Assignment | Can they hand us to a competitor? | Change of control counts for us but not for them |
| Exclusivity / non-compete | What business does this stop? | Hidden inside "partnership" language |
| Unilateral change | Can they rewrite terms by posting them? | Continued use counts as acceptance |
| Disputes | Where, under what law, who pays? | Mandatory arbitration in a distant city |

**Work out the real numbers.** "Twelve months' fees" means nothing until you write "at $500 a month, their maximum exposure is $6,000; ours, under 9.2, has no maximum."

**Work out the real dates.** Term ends 30 September with 60 days' notice: the last safe day is 1 August. Put that date in the contract register, plus a reminder 30 days earlier.

## Finding format

```markdown
### S1 — Uncapped indemnity (clause 9.2)
> "Customer shall indemnify Provider against any and all losses arising from Customer's use of the Services."

**Effect:** we carry unlimited exposure, including for losses the provider causes.
**Option A (preferred):** limit to third-party claims caused by our breach, and bring it under the cap in 10.1.
**Option B (fallback):** keep the scope, cap it at 2x annual fees.
**If they refuse both:** owner decision, with licensed counsel.
**Confidence:** HIGH on the reading (quoted, definitions checked). LOW on enforceability — a question for counsel.
```

## Memo skeleton

```markdown
Prepared by an AI operator for owner review — not legal advice. Jurisdiction: ____.
Document: <title, version, date, file path>   We are: <customer/supplier>
Not reviewed: <incorporated documents not provided>

**Bottom line:** sign / sign after changes / do not sign — in one sentence.
**Money:** total committed, maximum exposure each way.
**Dates:** effective, renewal, last day to give notice.
**Findings:** S1 first.
**Missing clauses:** ____
**For licensed counsel:** specific questions, not "please review".
```

## Self-check before filing

- [ ] Every quotation searched for in the source text and found, character for character
- [ ] Clause numbers taken from the version named in the memo
- [ ] Every defined term used in a finding was read in the definitions
- [ ] Missing clauses listed as well as bad ones
- [ ] No statement of law without a current source, or marked LOW
