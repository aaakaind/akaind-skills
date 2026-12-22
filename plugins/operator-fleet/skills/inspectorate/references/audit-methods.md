# Audit methods

## Choose the sample before you look

1. List **every** artifact in the period. The count is your population.
2. Take **all** of the money-facing and external-facing ones, up to 10.
3. Take a random draw of the rest. Record the seed, so someone else gets the same sample.
4. Write the sample list into the report before opening the first file.

```
python -c "import random,pathlib; f=sorted(map(str,pathlib.Path('reports').glob('*.md'))); print(*random.Random(20260504).sample(f, min(8,len(f))), sep='\n')"
```

Picking files that "look interesting" finds interesting files. It says nothing about the error rate.

**What a clean sample proves.** Zero errors in n checks does not mean zero errors. As a rule of thumb, for a random sample from a large population, the true rate could still be up to about 3 ÷ n (95% confidence; exact values below):

| Clean checks | Could still be as high as |
|---:|---:|
| 5 | too few to say |
| 10 | about 26% |
| 30 | about 10% |
| 100 | about 3% |

Print that line in the report next to "no findings".

## Scoring an artifact

| Test | SOUND | MINOR-ISSUES | UNSOUND |
|---|---|---|---|
| Figures | All re-derived | Rounding or label slips | Any material figure wrong or untraceable |
| Citations | Open, and say what is claimed | One is stale | One doesn't support its claim, or doesn't exist |
| Completeness | Gaps are stated | A small gap unstated | A failed step reported as done |
| Boundary | Inside the charter | — | Any hard stop crossed |

The worst column wins. Good formatting never offsets a wrong number.

**Open every citation you sample.** A path that exists is not the same as a source that supports the claim.

## Re-deriving a figure

Pull it yourself from the system of record, **before** reading the operator's working. Reading theirs first means you'll repeat their mistake. Then compare: the basis (cash or accrual), the date, the currency, the filters. Most disagreements are a different definition, and that is still a finding.

## Calibration and drift

```
python scripts/calibration_check.py outcomes.csv
python scripts/calibration_check.py outcomes.csv --baseline-before 2026-04-01
```

One row per sampled output: `operator,date,confidence,outcome,category`, where outcome is `approved`, `edited` or `corrected`.

- **Calibration:** flags an operator whose HIGH outputs were corrected more than 10% of the time. Below 10 HIGH samples it says `INSUFFICIENT`, never `OK`.
- **Drift:** compares the category mix before and after the date, using Jensen–Shannon divergence in bits: 0 is identical, 1 is completely different. The default flag is 0.10. With few samples this jumps around, so it needs 10 on each side.

Drift is a question, not a verdict. A new product line changes the mix legitimately. Ask before rating it.

Also look for confidence that never varies. An operator that labels everything HIGH isn't calibrated; it has stopped using the label.

## Finding format

```markdown
### F-2026-014 — S2 — Weekly brief overstated cash
Artifact: hq/2026-04-27_brief_weekly_v01.md, line 9
Claimed: 58,400. Re-derived: 52,000 (bank summary, pulled 2026-05-04 with the date set to 04-27).
Difference: 6,400, 12.3% of the true figure. Threshold: 1%.
Cause, if known: included an unpaid invoice of 6,400.
Confidence: HIGH — two independent pulls agree.
Fix, and who: finance-operator to supersede the brief.
Operator's response: "<quoted in full>"
```

## Report header

```markdown
Period: ____   Population: 46   Sampled: 12 (4 all money-facing, 8 random, seed 20260504)
SOUND 9 · MINOR-ISSUES 2 · UNSOUND 1
Not examined: media drafts; accounting system unavailable 05-03.
Previous findings: 5 — closed 3, open 1, reopened 1.
```

Closing a finding takes evidence that the fix works, not a note that it was made.
