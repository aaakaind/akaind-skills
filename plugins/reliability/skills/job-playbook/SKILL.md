---
name: "job-playbook"
description: "Turn a recurring job into a durable playbook an agent can run without you — extracted by interview, backed by a registered toolbox, and gated by checkable proof of done. Use when an agent keeps repeating a mistake, when the same job is re-explained every session, when setting up an agent for recurring work, or before building yet another specialist agent."
---

# Job playbook

Turn one recurring job into something an agent runs without you, and fix it in a place that survives the session.

## The premise

When an agent gets something wrong, the instinct is to correct it in the conversation. The correction works. The conversation ends. The next run makes the same mistake, and the model gets the blame.

The unit of improvement is not the prompt and not the model. It is the document the job runs on. If a correction did not land in a file, it did not happen.

The same reasoning kills the usual escape hatch. Building a specialist agent per job multiplies the surface you have to maintain without multiplying capability, because the capability was never in the agent — it was in the instructions it was handed. **One agent, many playbooks.** A playbook is cheap to read, cheap to diff, and cheap to fix. An agent is none of those.

A job earns a playbook when it will run more than about three times and its output has a standard. Everything else is cheaper to just do.

## Three artifacts, not one

A playbook alone produces an agent that follows instructions and still returns work you have to check. All three are required.

| Artifact | Answers | Failure it prevents |
|---|---|---|
| **Playbook** | How is this job done? | Re-explaining the job every session |
| **Toolbox** | What already exists? | Rebuilding a slightly different version each run |
| **Proof** | What does finished mean? | Wrong work arriving back on your desk |

## 1. Extract the playbook — by interview

Do not write it from memory. You do not have conscious access to most of what you do; you will write the happy path and omit every judgment that actually matters.

Have the agent interview you until it could run the job without you. Drive the interview past the procedure into the parts that are normally invisible:

- **Inputs** — what must be in hand before starting, and how to tell a bad input from a good one.
- **Exceptions** — what makes you stop, escalate, or throw the work out. This is most of the real knowledge.
- **Precedent** — what a good past example looked like, and what made it good.
- **Prohibitions** — what must never happen, including the ones that feel too obvious to say.
- **Authority** — what the agent decides alone, and what needs a person. Name the person by role.

Stop interviewing when the answers stop surprising you, not when you get bored.

Keep the result short enough to be read before every run. A playbook nobody reads is a document, not a control. If it will not fit on two screens, the job is two jobs.

## 2. Register the toolbox

Every approved script, template, query, or reference the job produced gets a path and a one-line rule for when it applies, recorded in the playbook.

Unregistered artifacts are the quiet failure. The agent rebuilds something functionally similar each run, each version slightly different, and the job drifts without anyone making a decision to change it. Registration converts an artifact into a rule: *use this one; do not write another.*

An entry is a path, a purpose, and a trigger. If you cannot state when it applies, it is not ready to register.

## 3. Define the proof

Almost nobody ships this, and it is what separates an agent that drafts from an agent you can stop reading.

Write the conditions that make the output finished, as assertions the agent checks against its own work before returning it.

- **Check the artifact, not the intent.** "Well-written" is not a check. "Every figure in the summary appears in the source file" is.
- **A check must be able to fail.** If you cannot name a plausible output that fails it, it is decoration — delete it.
- **A check that cannot run reads as FAIL.** Never as a pass, never as silence. Verification that degrades to "looks fine" is worse than no verification, because it spends your trust.
- **Record the result with the output**, not the fact that checking occurred.

Proof checks are not tests of the model. They are the definition of the deliverable, which is why they belong in the playbook and not in the agent.

## Fixing — route the correction

When output comes back wrong, do not fix it in the chat. Diagnose which of the three was missing:

| What went wrong | What was missing |
|---|---|
| Took the wrong approach, or missed a case | Playbook |
| Rebuilt something that already existed | Toolbox |
| Was wrong and handed it over anyway | Proof |

The third is the one that gets misdiagnosed. An agent returning wrong work is usually read as an instruction problem when it is a gate problem — it did not know what finished meant, so it finished.

Then make the edit in the file and re-run. One correction, one line, permanent.

## Limits

- No credentials, no machine-specific paths, no anything that goes stale faster than the playbook gets read.
- A playbook is not a transcript. Delete anything that records what happened rather than what to do.
- Revisit it when a correction repeats. A correction that has to be made twice means the first edit went to the wrong artifact.

## Output

One playbook file per job, named for the job. It contains: the procedure, the toolbox register, and the proof conditions — in that order, in one file, so that reading the job and knowing when it is done cannot drift apart.
