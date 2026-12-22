# Bank reconciliation SOP — starter

The skill requires a binding SOP before any reconciliation. If you have none, propose this one: fill the blanks, have the owner ratify it, then use it. **Until it is ratified it authorizes nothing.**

## Settings the owner must fill

| Setting | Value | Why it is the owner's call |
|---|---|---|
| Accounts in scope | ____ | An account not listed is out of scope |
| Materiality threshold | ____ | Above it, any non-exact match is flagged |
| Date tolerance | ____ days | How far apart bank and book dates may be |
| Payees always flagged | owner, related parties, tax authority, ____ | These lines carry tax consequences |

## Decide each line in this order

1. **Is it already in the books?** Search by amount across the whole tolerance window before creating anything. Skipping this is how duplicates are born: the bill was entered, then the bank line gets coded as a fresh expense.
2. **Exact match** — same amount, same direction, date within tolerance, payee consistent. Match it.
3. **Two or more candidates** — same amount, several invoices. Flag. Do not take the oldest by habit.
4. **An existing bank rule covers it** — apply, then read the result. A rule written for one vendor can catch another with a similar name.
5. **A transfer between own accounts** — match as a transfer on both sides. Never income, never expense.
6. **Known payee, one obvious existing account** — categorize, with the rationale logged.
7. **Anything else** — flag.

## Always flag, whatever the amount

- A payee not seen before
- Refunds and chargebacks (they belong against the original sale)
- Anything that looks personal
- Payments to a tax authority (instalment, arrears and payroll remittance are different accounts)
- Loan payments (principal and interest must be split)
- A processor payout that does not equal the sales it covers: the fee is missing. Gross 1,000.00 less fee 29.30 lands as 970.70; coding 970.70 as sales understates both revenue and fees.

## Log line

```
2026-03-14 | Operating | -86.40 | "ACME HOSTING" | matched BILL-0231 | exact amount, 1 day apart | HIGH
2026-03-15 | Operating | +970.70 | "PROCESSOR PAYOUT" | FLAGGED | net of fee; gross and fee needed | —
```

## Finish

- Closing book balance + outstanding items = statement balance, **with the arithmetic shown**.
- Count check: lines on the statement = matched + categorized + flagged. If the count is off, a line was skipped.
- If the opening balance does not equal the last closing balance, stop. Someone changed a reconciled period. That is an incident, not a difference to plug.
- **Never create an entry whose only purpose is to make the balance agree.**
