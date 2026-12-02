# Control plane specification

Everything the chief of staff reasons over lives in one control-plane directory (here, `control-plane/`). The design goal: any number of machines and cloud sessions can write concurrently without collisions, and every state change is attributable.

## Directory

```
control-plane/
  queue/          one file per task        <- written by operators + chief of staff
  runs/           one file per run         <- append-only, never edited
  heartbeat/      one file per machine     <- overwritten by that machine only
  metrics/        one file per day         <- written by build_index.py
  OBJECTIVES.md   hand-maintained
  TASK-QUEUE.md        GENERATED
  OPERATOR-ROSTER.md   GENERATED
  dashboard-data.json  GENERATED
```

**The rule that makes this work: one writer per file.** Task files are written by whoever holds the task. Heartbeats are written only by their own machine. Run records are never rewritten. Generated files are never hand-edited. Follow this and git merges silently; break it and you get conflicts in the documents you can least afford to lose.

## Task file — `queue/TASK-####.md`

```yaml
---
id: TASK-0142
title: Reconcile last month to bank
lane: finance-operator
status: OPEN
priority: P2
opened: 2026-08-14
due: 2026-08-20
claimed_by: null
claimed_at: null
machine: null
blocked_reason: null
objective: OBJ-2026-01
---

## Notes
- 2026-08-14 — opened by owner. Source: Monday brief action item 3.
```

### Fields

| Field | Values | Notes |
|---|---|---|
| `id` | `TASK-####` | Zero-padded, monotonic, never reused |
| `lane` | operator skill name, or `unassigned` | Must match a row in the lane charters; `unassigned` marks owner-action-only work |
| `status` | `OPEN` `CLAIMED` `IN-PROGRESS` `BLOCKED` `DONE` `CANCELLED` | See transitions below |
| `priority` | `P1` `P2` `P3` | P1 = the owner is woken for it |
| `due` | `YYYY-MM-DD` or `null` | No due date means it can never be overdue — use sparingly |
| `blocked_reason` | free text | Required when `status: BLOCKED`. Only the holder may set or clear it |
| `objective` | `OBJ-YYYY-##` or `null` | Links throughput to strategy |

### Status transitions

```
OPEN ──► CLAIMED ──► IN-PROGRESS ──► DONE
  │         │             │
  │         └──────┬──────┘
  │                ▼
  └──────────► BLOCKED ──► (holder clears) ──► IN-PROGRESS
  └──────────► CANCELLED
```

The chief of staff may perform `OPEN → CLAIMED` (dispatch) and open new tasks. It may never set `DONE`, and may never clear `BLOCKED` — only the holding operator can, because only the holder knows whether the blocker actually lifted.

### Progress lines

Append to `## Notes`, never rewrite:

```
- 2026-08-17 — finance-operator: 3 of 4 accounts matched. One discrepancy under investigation.
- 2026-08-17 — chief-of-staff: chase 1. No update in 6 days, due in 3.
```

Append-only notes are what make aging and stall detection honest, and they are the audit trail the inspectorate samples. The chief of staff's own chase lines do **not** count as movement when computing stalls.

## Run record — `runs/YYYY-MM-DD_<operator>_r####.json`

```json
{
  "run_id": "r0031",
  "operator": "finance-operator",
  "started": "2026-08-17T09:02:11Z",
  "ended": "2026-08-17T09:14:48Z",
  "machine": "DESKTOP-MAIN",
  "tasks_touched": ["TASK-0142"],
  "outputs": ["finance/2026-08-17_report_reconciliation_v01.md"],
  "dispatched_by": "chief-of-staff",
  "dispatch_reason": "unclaimed P2 inside 24h of due date",
  "flags": []
}
```

Write-once. The operator roster (last run, run count per operator) is generated entirely from this directory, which is why nothing regenerates it by hand.

## Heartbeat — `heartbeat/<MACHINE-ID>.json`

```json
{
  "machine": "DESKTOP-MAIN",
  "os": "Windows",
  "last_seen": "2026-08-17T09:14:22Z",
  "head": "a1b2c3d",
  "dirty": false,
  "sync_result": "ok"
}
```

Written by the sync wrapper on every run. Only that machine ever writes its own file. `dirty: true` means uncommitted local changes were present at sync time — worth a flag if it persists across runs, because it usually means something is failing to commit rather than someone mid-edit.

## Machine IDs

Stable and uppercase: e.g. `DESKTOP-MAIN`, `LAPTOP-FIELD`, `WORKSTATION-STUDIO`, `CLOUD`. Set as an environment variable on each machine and registered in your device registry. Cloud sessions all share `CLOUD`.

## The sync wrapper (what it must do)

Whatever you write it in, a machine's sync step should: take a lock so two runs on one machine cannot interleave; pull with rebase; resolve generated-file conflicts by regenerating; refuse (and flag) task-file conflicts; write this machine's heartbeat; drain and re-validate the outbox (below); rebuild the indexes; commit; push; and — if you use a cloud mirror — push the mirror. It must never force-push.

## Conflict policy

| File type | On conflict |
|---|---|
| Generated (`TASK-QUEUE.md`, roster, dashboard data) | Take either side, rerun `build_index.py` |
| Run records | Impossible by construction — unique filenames |
| Heartbeats | Take the remote's for other machines, yours for your own |
| **Task files** | **Never auto-resolve.** Preserve both versions, write `queue/CONFLICT-TASK-####.md`, flag the owner |

A task-file conflict means two operators believed they held the same task. That is a control-plane failure worth understanding, not a merge to be papered over.

## The cloud mirror (optional)

Git is the source of truth. The mirror is a read-optimized copy in a database you control, pushed at the end of every machine sync. It exists so a phone or a scheduled cloud session can see the whole operation without holding a git credential.

| Table | Mirrors | Written by |
|---|---|---|
| tasks | `queue/` | machines |
| runs | `runs/` | machines |
| heartbeats | `heartbeat/` | machines |
| metrics | `metrics/` | machines |
| dispatch outbox | nothing — it is the inbound channel | **cloud sessions** |

Every mirrored row carries `synced_at`, `synced_from`, and `git_head`. A cloud reader can therefore always answer "how old is this, and which machine said so" — and must, in every brief. Lock the tables down so nothing is reachable anonymously (e.g. row-level security on with no anonymous policies).

## The outbox

A cloud session cannot write the repo. It writes a request:

```json
{"action": "dispatch", "task_id": "TASK-0151", "lane": "finance-operator",
 "reason": "P1 unclaimed, due tomorrow, squarely in charter"}
```

Actions are limited to `dispatch`, `chase`, `open_task`, `escalate`, `note`. Requests expire after 48 hours so a stale dispatch never lands against a queue that has moved on.

The next machine sync drains the outbox and **re-validates every request locally** before applying it. The cloud is treated as an untrusted requester by construction — not because it is expected to misbehave, but because a control plane that trusts a remote caller has no boundary at all. A request is refused if:

- it has expired;
- the task does not exist, or is not `OPEN` when a dispatch requires it;
- the task is already claimed;
- the lane is not in the lane charters;
- the task is `BLOCKED` and the action is a chase (escalate instead);
- the reason or payload mentions money, an external send, a signature, or a credential — hard stops that no charter match overrides;
- the action is not one of the five.

Refusals are written back with a reason and surfaced in the next brief. A rising refusal rate means the chief of staff is misjudging the boundary, and that is worth seeing.

## OBJECTIVES.md

Hand-maintained. Keep it short — a business in trouble does not have five priorities. Each objective: an id (`OBJ-YYYY-##`), a target with a date, a baseline with its as-of date, the task ids that serve it, and a one-paragraph "read it honestly" note on what will make it slip. Task files reference objectives by id in their `objective:` field.

## Never

- Force-push. There is no situation where it is the right answer here.
- Apply an outbox request in the cloud. Machines apply; the cloud only asks.
- Treat the mirror as writable truth. It is a copy, and a copy that is edited is a lie.
- Hand-edit a generated file — the next sync silently overwrites the edit.
- Rewrite history on the shared branch. The audit trail is the point.
- Commit credentials. A `.gitignore` covers the known shapes, but the rule is yours to keep.
