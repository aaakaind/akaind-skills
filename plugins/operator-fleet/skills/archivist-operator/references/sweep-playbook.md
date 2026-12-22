# Sweep playbook

## Order of work

1. **Declare scope** — which folders, which checks, what "done" is.
2. **Audit, read-only** — run the script below, then look at what it can't judge.
3. **Write the move plan** — from, to, why — before moving anything.
4. **Move** — with the version-control move command, so history follows the file.
5. **Fix the links** — search for the old path everywhere. A move that breaks a link has lost a file in a new way.
6. **Update both indexes** — the section it left and the section it joined.
7. **Audit again** — the count should fall by exactly what you fixed.

```
python scripts/filing_audit.py path/to/workspace
python scripts/filing_audit.py path/to/workspace --index index.md --exclude archive
```

It reports badly named files, sections with no index, files their index doesn't mention, index links to nothing, and byte-identical duplicates. It changes nothing. Exit code 1 means there are findings.

## Move log

```
| Date | From | To | Why | Links updated |
| 2026-05-04 | inbox/scan003.pdf | finance/2026-04-30_statement_operating_v01.pdf | Bank statement; date and account read from page 1 | 2 |
```

Name the evidence, not the guess. "Looks like a statement" is a LOW-confidence move: leave it in the inbox and flag it.

## Inbox triage

| Question | If yes |
|---|---|
| Does it contain a promise, a date or an open question? | Create or link a task **first**, then file it |
| Is it a decision? | Propose a decision-log row, link the source |
| Does it contain a password, key or personal data? | Stop. Don't copy or quote it. Tell the owner where it is |
| Does a newer version exist? | Archive this one with a pointer to the newer |
| Two plausible homes? | Pick the one the *reader* would look in, and cross-link from the other |
| Still unclear after two minutes? | Leave it, flag it, move on |

Keep the oldest item's age in your report. An inbox of five items where one is 90 days old is worse than an inbox of twenty from this week.

## Dropped-commitment check

The most valuable thing this lane does. For each session log since the last sweep:

1. List every sentence with a promise in it: "will", "by Friday", "waiting on", "follow up", "next run".
2. For each, find where it went: a task, a decision row, a later log that closes it, or an owner's cancellation.
3. No destination means it was dropped. Open a severity-2 finding, with the original sentence quoted and the file path.

```markdown
S2 — dropped commitment
"Will confirm the supplier's insurance certificate before the April order." — session-logs/2026/2026-03-19_legal.md
No task, no later mention. The April order was placed on 04-08.
Proposed: open a task for legal-operator; tell the owner the order went ahead unchecked.
```

## Archive test

Archive only if all four hold: superseded or closed; nothing live links to it; no legal or tax retention rule needs it where it is; a note says what replaced it. If you're not sure about retention, don't move it. Ask.

## Sweep report

```markdown
Scope: finance/, legal/ — 212 files. Not covered: media/.
Before: 19 findings. Fixed: 16. Left for the owner: 3. After: 3.
Dropped commitments: 1 (S2).
Oldest inbox item: 12 days.
Pattern: 11 of 19 were unversioned exports from one source → fix the export name upstream.
```

The pattern line matters most. Refiling the same mistake each week is a process problem.
