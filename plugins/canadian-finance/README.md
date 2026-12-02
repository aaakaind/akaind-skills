# Canadian Finance & Tax

Two [Claude](https://claude.com/claude-code) skills for Canadian owner-managed corporations — corporate tax strategy and T2 return preparation — from the [AKA IND](https://akaind.ca) skills marketplace. MIT-licensed.

Both skills prepare work **for review by a CPA — they are not tax advice**. Every deliverable says so up front, estimates state their rates and assumptions, and nothing is filed with CRA without the owner's explicit go-ahead. The discipline is the point: pin the facts (which corporation, which fiscal period, what was already filed) before any number moves, compute credits in the order the law applies them, and flag what needs a professional.

| Skill | What it does |
|---|---|
| `ccpc-tax-strategist` | Tax planning for CCPCs — SR&ED estimates and contemporaneous documentation, CCPC status screening before a financing, salary vs dividend, the passive-income grind on the small business deduction, provincial R&D and digital-media credits, and exit planning (estate freeze, QSBC purification, LCGE). Includes calculators and a quarterly planning checklist. |
| `t2-return-prep` | Prepare a T2 corporate return: pull books from any accounting system and receipts from email, reconcile unbooked spend, map to GIFI (S100/S125/S141) and the T2 schedules, and drive certified T2 software up to — never past — the filing step. |

## Install

```
/plugin marketplace add aaakaind/akaind-skills
/plugin install canadian-finance@akaind
```

Skills are model-invoked: Claude activates the right one when your request matches its description — e.g. "estimate our SR&ED refund," "will this investment cost us CCPC status," "salary or dividends this year," "prepare our T2," "we never filed last year's corporate return." You can also copy any single skill folder from `skills/` into your `~/.claude/skills/` directory.

## Disclaimer

Tax rates, thresholds and programs change with every federal and provincial budget. The skills and their scripts flag figures to verify, but you are responsible for confirming current law and having a licensed professional review anything before it is filed or implemented.

## License

MIT — see [LICENSE](../../LICENSE). By AKA IND Technologies Inc., released through AI² Lab.
