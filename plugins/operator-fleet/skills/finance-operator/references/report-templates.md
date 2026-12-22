# Finance report templates

Copy the block you need. Every figure carries its source and as-of date. A figure you could not pull is written `not available — <reason>`; it is never written as 0. All names and amounts below are invented.

## Cash position

```markdown
# Cash position — as of 2026-03-31 17:00 (base currency: CAD)

| Account | Book balance | Bank balance | Difference | Source |
|---|---:|---:|---:|---|
| Operating | 41,200.00 | 43,050.00 | -1,850.00 | Bank summary report, pulled 2026-03-31 |
| Savings | 15,000.00 | 15,000.00 | 0.00 | same |
| USD account | USD 4,000.00 | not available — feed disconnected 2026-03-24 | — | same |

Difference explained: 1 cheque issued 2026-03-29, not yet cleared (1,850.00).
Known outflows, next 14 days: payroll 9,400.00 (04-05), rent 2,100.00 (04-01).
Cash after known outflows: 41,200 + 15,000 - 9,400 - 2,100 = 44,700.00 CAD, excluding the USD account.
Confidence: HIGH on CAD accounts. LOW on USD: feed is 7 days stale → owner flag.
```

Three habits this enforces:
- **Book and bank are separate columns.** Reporting whichever one is handy hides uncleared items.
- **Show the subtraction.** A reader should be able to redo it on a phone.
- **Leave excluded money out loudly.** Never convert a foreign balance at a rate you did not cite.

## AR aging

Age from the **due date**, not the invoice date. An invoice due today is current. Use the same basis every period and print it on the report.

| Bucket | Days past due |
|---|---|
| Current | 0 or fewer |
| 1–30 | 1 to 30 |
| 31–60 | 31 to 60 |
| 61–90 | 61 to 90 |
| 90+ | 91 or more |

`scripts/aging.py` does the bucketing from a CSV export and refuses rows it cannot read instead of dropping them:

```
python scripts/aging.py invoices.csv --as-of 2026-03-31
```

It ends with a control total. **Tie that total to the AR control account on the balance sheet.** If they disagree, the difference is the finding; report it before you report the aging. Unapplied credits are the usual cause.

## Invoice-chase ladder

Drafts only. The owner sends. Check for a payment or a reply in the last 48 hours before drafting anything: chasing someone who has paid costs more goodwill than the reminder earns.

| Stage | When | Tone | Must contain |
|---|---|---|---|
| 1 | 3 days past due | Assume it was missed | Invoice number, amount, due date, how to pay |
| 2 | 14 days | Direct question | The same, plus "is anything holding this up?" |
| 3 | 30 days | Firm, specific | The same, plus a date you need an answer by |
| 4 | 45+ days | **No draft** | Owner decision: call, payment plan, pause work, or counsel |

```markdown
DRAFT — not sent — stage 2
Subject: Invoice 1042, due 14 March

Hi Dana,

Invoice 1042 for $3,200.00 was due on 14 March and I can't see a payment against it yet.
Is anything holding it up on your side? If it's already on its way, just tell me the date and I'll look out for it.

Copy attached. Payment details are on page 1.
```

Never mention interest, late fees, collections or legal action unless the signed contract provides for it **and** the owner has approved that wording.

## Month-end close checklist

State is one of `done`, `blocked — why`, `not started`. "Done" needs an evidence link.

- [ ] Every bank and card account reconciled to a statement dated the last day of the month
- [ ] Reconciling items listed with age; nothing older than 60 days unexplained
- [ ] AR aging ties to the AR control account
- [ ] AP aging ties to the AP control account
- [ ] Sales-tax account agrees with the detailed tax report for the period
- [ ] Payroll liabilities agree with the payroll provider's report
- [ ] Suspense and uncategorized accounts are zero, or each line is listed for the owner
- [ ] Recurring expenses present: compare the vendor list with last month, and flag anyone **missing**
- [ ] P&L variance note for each line that moved past your materiality threshold
- [ ] Proposed adjusting entries listed for the owner or accountant (you never post them)
- [ ] Period lock requested from the owner

The missing-vendor check catches what the others can't. A bill that never arrived reconciles perfectly.

## Variance note

```markdown
Software: 1,940 vs 1,210 last month (+730, +60%). Source: P&L by month, pulled 2026-04-02.
Cause: annual renewal of one tool, 720, invoice in documents/2026-03. Remaining +10 is exchange rate.
Recurs next month: no. Confidence: HIGH (invoice seen).
```

"Timing" and "higher usage" are not causes. Name the transaction.
