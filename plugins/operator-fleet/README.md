# AI Operator Fleet

Thirteen [Claude](https://claude.com/claude-code) skills that together form an AI operator fleet you can run a small company on — part of the [AKA IND](https://akaind.ca) skills marketplace. MIT-licensed.

Each skill is a charter: what the operator owns, what it must read before acting, what it may never do, and how it reports. They share one discipline — drafts-only external boundaries, owner-only hard stops, every figure cited, calibrated HIGH/MED/LOW confidence, a drift check against the operator's own past runs, a bounded number of retries, and an end-of-run "mirror note" on where the owner overruled it. The fleet proposes; the owner decides.

| Skill | What it does |
|---|---|
| `hq-operator` | Headquarters lane: strategy and OKR docs, executive briefs, decision memos, cross-lane coordination, company performance reporting. |
| `tech-operator` | Build, fix, deploy and run incidents across a software estate — run sizing, an owner-gated production promote, severity-based paging, explicit hard stops. |
| `finance-operator` | Cash, AR/AP and close prep from the accounting system; SOP-bound bank reconciliation; invoice-chase drafts. Read-only data discipline, never moves money. |
| `legal-operator` | Contract review with quoted clauses, NDA triage, compliance-deadline tracking, policy drafts. Analysis only — never signs, files, or advises definitively. |
| `sales-operator` | CRM pipeline reviews, evidence-based lead scoring, deal-stage hygiene, outreach drafts. Sourced-only CRM updates; no merges or deletes. |
| `media-operator` | Content strategy, social drafts, campaigns and brand assets. Verifiable claims only; never publishes or schedules. |
| `ai-engineer-operator` | Design, review and build AI operators and their subsystems from first principles, with a PASS/GAP checklist to clear before promotion. |
| `archivist-operator` | Custodian of shared memory and filing standards: misfiles, index audits, inbox triage, logged archive moves, and catching dropped commitments. |
| `decision-council` | Strategy, Risk and Finance counsel produce a decision memo with options, recorded dissent, one recommendation, and the conditions that would change it. Advises; never decides. |
| `inspectorate` | Read-only audit of everyone's work: output sampling, independent re-derivation of figures, standards sweeps, incident review, confidence calibration and drift. |
| `watchtower` | External intelligence — market scouting, competitor watch, threat radar, market-entry recon. Every claim cited or marked UNVERIFIED; never acts. |
| `growth-engine` | Revenue motions — scored lead lists, outreach drafts, campaign briefs, launch checklists — measured by how often its drafts are sent unchanged. |
| `chief-of-staff` | The control layer: tracks flow across the task queue, writes the morning / midday / evening / weekly briefs, dispatches in-charter work, chases stalls, escalates on a ladder. |

Each lane and oversight skill ships with templates and worked examples in its `references/` folder, loaded only when the task needs them. Three also carry small read-only Python scripts (standard library, no installs): invoice aging, a filing audit, and a confidence-calibration check.

## How the pieces fit

Three layers. **Lanes** do the work, each inside a written charter. **Oversight systems** sit across all lanes — one advises, one audits, one looks outward, one drives revenue. The **control layer** tracks flow: what was promised, what is moving, what has stalled. Only the owner decides, approves, sends, signs, or spends.

```
                              ┌───────────────┐
                              │     OWNER     │  decides · approves · sends · spends
                              └───────▲───────┘
                     briefs, flags,   │   approvals, ratified decisions
                     memos, audits    │
          ┌───────────────────────────┴───────────────────────────┐
          │                 CONTROL LAYER: chief-of-staff          │
          │   task queue · run records · heartbeats · 5 metrics    │
          │   dispatch (in-charter only) · chase · escalate        │
          └──────┬────────────────────────────────────────▲───────┘
        dispatch │                                        │ run records, progress notes
                 ▼                                        │
  ┌───────────────────────────────────────────────────────┴────────────┐
  │ LANES   hq · tech · finance · legal · sales · media ·               │
  │         ai-engineer · archivist                                     │
  └───────────────────────────────────────────────────────▲────────────┘
                                                          │
  ┌──────────────────────── OVERSIGHT SYSTEMS ────────────┴────────────┐
  │ decision-council  advises on major decisions   (memos → owner)      │
  │ inspectorate      audits every lane & system   (read-only → owner)  │
  │ watchtower        external intel               (files & flags only) │
  │ growth-engine     revenue motions              (drafts only)        │
  └─────────────────────────────────────────────────────────────────────┘
```

A few of the joins: the watchtower's intel feeds the council's memos and the growth engine's targeting; the council's "what would change our mind" conditions become the inspectorate's monitoring items; the inspectorate's drift and calibration findings route back to the operators via the owner; the archivist keeps the shared memory every skill boots from honest.

### The workspace the skills assume

Every skill boots from a shared operations workspace (a folder, ideally a git repo). The skills use this suggested layout — rename freely, but keep one home per kind of record:

```
memory/
  MASTER-CONTEXT.md        what the business is and is trying to do
  agent-instructions/      standing orders, do-not-do list, error-and-incident protocol, AI-design doctrine
  DECISION-LOG.md          proposed and ratified decisions
  session-logs/<year>/     one log per operator run
  knowledge-inbox/         anything ambiguous, waiting for the owner or the archivist
charters/
  LANE-CHARTERS.md         one row per lane operator: scope, may, may-not
  SYSTEM-CHARTERS.md       the same for the oversight systems and the control layer
control-plane/             task queue, run records, heartbeats (see chief-of-staff)
<sections>/                headquarters, finance, legal, sales, media, governance, … each with an index file
archive/                   nothing is deleted; it is archived with a note
```

You don't need all thirteen. A single lane operator works on its own; the control layer earns its keep once three or more lanes are running.

## Install

```
/plugin marketplace add aaakaind/akaind-skills
/plugin install operator-fleet@akaind
```

Skills are model-invoked: Claude activates the right one when your request matches its description — e.g. "morning brief," "where does everything stand," "review this contract," "reconcile the bank account," "should we enter this market," "audit last week's reports." You can also copy any single skill folder from `skills/` into your `~/.claude/skills/` directory.

## License

MIT — see [LICENSE](../../LICENSE). By AKA IND Technologies Inc., released through AI² Lab.
