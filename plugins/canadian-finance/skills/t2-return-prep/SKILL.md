---
name: t2-return-prep
description: "Prepare a Canadian T2 corporate income tax return for owner/accountant review: pin the corporation, CRA fiscal period and prior filings; pull the books from any accounting system (e.g. Xero, QuickBooks, Wave, a trial balance export) and receipts from email or a document store; reconcile unbooked spend; map to GIFI (Schedules 100/125/141) and the T2 schedules (S1, S4, S50, provincial); and drive a CRA-certified T2 software package up to — never past — the filing step. Use for any T2, GIFI, nil return, corporate year-end, late or missing corporate return, or 'help me file my corporation's taxes' task."
---

# T2 return prep

> **Not tax advice.** This skill prepares a draft for review. Every deliverable opens with **"Prepared for review by your accountant — not tax advice."** Recommend that a CPA review the return before it is filed, and say so plainly. **Nothing is submitted to CRA without the owner's explicit go-ahead in the conversation.**

## 0 · Pin the facts before any numbers move

Get these wrong and every later step is wasted work.

1. **Which corporation.** Confirm the exact legal name and business number on the CRA account. The name in the accounting system often differs (abbreviations, an old name, a trade name). If the owner has more than one corporation, **each one files its own T2** — confirm which ones exist and which you are doing.
2. **Fiscal period per CRA, not per the books.** The year-end in the accounting system, in prior returns and on CRA's records can disagree. Only CRA's is authoritative: ask the owner to read it from their CRA business account or the last Notice of Assessment. A fiscal period cannot be changed without CRA approval, so if the books disagree with CRA, fix the books' year-end and re-run reports on CRA's period.
3. **Prior filings.** Ask whether earlier T2s were filed — receipts from tax-software vendors or accountants in email are a clue. Prior returns supply opening balances, loss carryforwards (Schedule 4) and confirmation of the fiscal period. **Never originate a year that was already filed** — amend it through the software's amended-return function (or CRA's online adjustment request) instead.

Representative instance: the books were set to a December 31 year-end while the return already on file used a fiscal period ending a few days earlier. Every report had to be re-run on the CRA period before a single GIFI figure was usable.

## 1 · Gather (research before any form work)

**Books (read-only).**
- Pull the income statement and balance sheet **for the CRA fiscal period**, plus a trial balance and the general-ledger detail for any account you need to examine.
- Use accounting connectors read-only. Do not post, reclassify or reconcile through the connector; adjustments are proposed to the owner and made by them (or by you only with explicit approval) in the accounting system's own interface.
- Some connectors only expose recent years. For older years, ask the owner for exported reports.

**Receipts.**
- Search the mailbox or document store year by year with a subject-line filter rather than broad keywords, e.g. `subject:(receipt OR invoice OR "billing statement" OR "payment confirmation") after:YYYY/01/01 before:YYYY+1/01/01`, adjusted to the fiscal period. Exclude known newsletter and marketplace senders that match those words. Broad terms like "subscription" drown in marketing email.
- Expect recurring sources: cloud hosting, code hosting, software subscriptions, design tools, domain/website hosts, corporate registry annual-return fees, tax-software licences, professional fees.
- Personal-looking charges (app stores, streaming, social media subscriptions) are **flagged, not booked**.

**Reconcile the two.**
- Anything in receipts that is not in the books goes on an **unbooked list**: vendor, date, amount, currency, suggested GIFI code, confidence.
- **Never guess a categorisation** for something material or ambiguous — flag it for the owner.
- Year-end problems concentrate in "General expenses", "Uncategorized", "Ask my accountant" and suspense accounts. Review every line in them.
- Check the shareholder loan account: a **credit** balance (the corporation owes the shareholder) raises no shareholder-benefit issue; a **debit** balance (the shareholder owes the corporation) can become income to the shareholder if not repaid within one year after the corporation's year-end. Flag debit balances.

## 2 · Map to GIFI and the T2 schedules

Common GIFI lines (confirm each against CRA's current GIFI guide):

| Item | GIFI |
|---|---|
| Cash | 1001 (deposits 1002) |
| Total assets | 2599 |
| Due to shareholder(s)/director(s) — current | 2780 |
| Due to shareholder(s)/director(s) — long-term | 3260 |
| Total liabilities | 3499 |
| Retained earnings / deficit | 3600 |
| Total revenue | 8299 |
| Advertising | 8521 |
| Bank charges | 8715 |
| Business taxes, licences and memberships | 8760 |
| Office expenses | 8810 |
| Professional fees (legal 8861, accounting 8862) | 8860 |
| Total operating expenses | 9367 |
| Net income/loss after taxes and extraordinary items | 9999 |

Pick one classification for recurring items (e.g. shareholder loan current vs long-term) and keep it consistent year to year.

**Schedules:**
- **S100** (balance sheet), **S125** (income statement) and **S141** (financial statement notes checklist) are required even on a nil return.
- **S1** reconciles net income per the books (GIFI 9999) to net income for tax purposes (T2 line 300): add back non-deductible items (e.g. 50% of meals and entertainment, penalties, accounting amortisation), deduct capital cost allowance (S8).
- **S50** for every shareholder holding 10% or more.
- **S4** for loss carryforwards. Non-capital losses carry forward 20 years and back 3.
- **S8** for capital cost allowance if the corporation owns depreciable property.
- Provincial schedules (and a separate provincial return in Alberta and Quebec) as applicable.
- SR&ED claims use T661 and Schedule 31 — see the `ccpc-tax-strategist` skill.

## 3 · Rules that bite (verify against current CRA guidance each season)

- **Filing deadline:** 6 months after year-end. **Balance due:** 2 months after year-end, or 3 months for a CCPC that meets the small-business conditions.
- **Late-filing penalty:** 5% of unpaid tax plus 1% per complete month, up to 12 months; repeat failure within three years is 10% plus 2% per month, up to 20 months. With no tax owing the penalty is nil — but CRA can still demand the return, and unfiled years block loss carryforwards and refunds.
- **Mandatory electronic filing** applies to almost all corporations for tax years beginning after 2023. Paper filing by a corporation required to e-file draws a penalty per return. Certified T2 software that files electronically satisfies this.
- **Every dormant year still needs a T2.** "Nothing happened" is a nil return, not no return. The corporate registry's annual return (federal or provincial) is a separate filing.
- **No short form needed:** if the software has no simplified mode, file the full T2 with monetary lines nil.
- **CCPC status** must hold throughout the year for the small business deduction and the enhanced SR&ED rate.

## 4 · Driving certified T2 software

Use any CRA-certified T2 package (desktop or web). General discipline:

- **Version coverage.** Each software release covers a specific range of fiscal year-ends. Check that the installed version covers the year you are preparing; older or newer year-ends need a different release. Licensing is often per return.
- **Input order:** corporation identification (name, BN, tax year start/end, type of corporation — e.g. CCPC) → S100 → S125 → S141 → S1 → S50 → other schedules → the T2 attachment questions → the software's verify/diagnostic pass → owner review → the software's e-file step.
- **Clear every diagnostic** or document why it does not apply.
- **When driving a desktop app through computer-use tools:** request access to the app by its exact name, open it, dismiss update/licensing dialogs first, and avoid clicking OS chrome (taskbar, window switchers) that can steal focus; if focus is lost, reopen the app rather than clicking around.
- **Never type** CRA credentials, web access codes, EFILE numbers, licence purchases or card details. Stop and hand control to the owner for those steps, and for the final submit.

## 5 · Report format

Under a page:

1. **"Prepared for review by your accountant — not tax advice."**
2. **Blockers first:** fiscal-period conflict, unbooked spend, missing prior returns, shareholder-loan debit balance — before any line numbers.
3. Key figures with **source, as-of date and confidence** (HIGH/MED/LOW).
4. The unbooked list.
5. **Owner decisions needed** — a numbered list.
6. A plain recommendation that a CPA review the return before it is filed.
