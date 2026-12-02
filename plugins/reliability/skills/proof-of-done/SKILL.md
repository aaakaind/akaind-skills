---
name: "proof-of-done"
description: "Check something an AI built against the goal it was asked for, with an independent checker and planted bugs. Use when asked to review, verify, accept or sign off a built artifact, or before calling AI-built work done."
---

# Proof of done

Check a built artifact against the goal it was built for, and return a pass/fail table the owner can reproduce.

## Why this exists

The one who builds a thing is the worst judge of whether it is finished. A builder's own tests pass because the builder wrote them to pass. The first time this loop was run, on an app with 89 green tests, four deliberate bugs planted in its curve-fitting code all went unnoticed, and five of fourteen deliverables had no test of the thing they claimed. The app itself worked. Nobody could have known that from the green tests.

So this skill separates four things that usually get blurred: what was asked for, what was built, what was actually observed, and who observed it.

## Rules

These hold for the whole run.

1. **Reading is not evidence.** A criterion passes only on something that was run and observed in this session. Docs, code comments, old logs and "it passed last time" do not count.
2. **Fail closed.** A criterion that cannot be evaluated here (no device, no data, no access) is a FAIL with the reason "not evaluable", and becomes an owner flag. It is never a pass, a warning or "probably fine".
3. **The checker did not build it.** The exercising in step 3 is done by a separate agent that has not seen the build conversation. If you built the artifact and cannot spawn a checker, say so at the top of the report and mark every result "self-checked".
4. **No fix without a failing row.** Change nothing that passed. Every change in the new version maps to a criterion that failed.
5. **The original is never touched.** The version under review is frozen before anything else happens and stays byte-identical.
6. **Stay inside the goal.** Things found that the goal did not ask for are listed separately and not applied.
7. **Owner-only actions stay with the owner.** Do not merge, publish, deploy, send, delete, spend, or handle a credential's value. Approving the new version as the replacement is the owner's call.

## Preflight

Before starting, confirm you can reach all of these. If one is missing, stop and name it; do not reconstruct it from memory.

- The artifact itself (files, repo, document), not a description of it.
- The place the goal was stated (the request, a charter, a spec, a ticket).
- Whatever is needed to exercise the artifact (a runtime, a test runner, a browser, a build tool).
- A place to file the results.

If the owner did not name the artifact or the goal, use the most recent artifact in the current conversation and the most recent restatement of its goal, and say at the top of the report that you did.

## The loop

### 1. Freeze v01

Identify the artifact and freeze it before running anything.

- A repository: tag the current commit. The commit hash is the checksum.
- A file or folder: copy it unmodified beside the original with a `_v01` suffix and record a SHA-256.

Quote the artifact's first and last line in the log so a near-miss name (the wrong file, the wrong chat) is caught early.

### 2. Turn the goal into criteria

Quote the goal verbatim. Split it into numbered criteria, each with a pass condition someone else could check. Include one criterion that is the goal sentence itself, walked through end to end the way its intended user would.

If the goal source lists deliverables with a "verified by" column, use those as criteria, and add a second condition to each: the named test must actually test the claim.

If no goal can be found, stop here and ask the owner. Do not invent one.

### 3. Exercise v01 with an independent checker

Hand a fresh agent the artifact, the verbatim goal and the criteria. Do not hand it your conclusions or expectations. Tell it to:

- run the check each criterion names, and record the exact command or action and the observed result (numbers, counts, exit codes);
- for the walkthrough criterion, drive the artifact itself the way a user would, with its own throwaway script, not the artifact's own test suite;
- check any numbers independently (a second tool, a hand calculation) where the artifact computes something;
- change no tracked file, and confirm that at the end;
- report defects it noticed outside the criteria separately.

### 4. Plant bugs

A green test suite proves little until you know it can go red. For each criterion whose pass condition is "the tests cover X":

1. In a scratch copy, break X on purpose in a way a real mistake might (drop a square root, hard-code a result, silently use a simpler method, flip a comparison).
2. Run the suite.
3. If it still passes, the criterion FAILS as "weak test", even though the suite is green and the feature works.
4. Restore the file.

Three to five planted bugs per area is enough. Record each bug and whether it was caught.

### 5. Build v02

For each failed criterion, either fix it or file an owner flag with the reason. A fix for a "weak test" fail is a test that catches the planted bug; compute its expected values with something other than the code under test. The count of failed rows must equal the count of fixes plus owner flags.

Put v02 beside v01: a new branch on top of the tag, or a `_v02` copy.

### 6. Re-run on v02

Re-run every check from steps 3 and 4 on v02, including the planted bugs. Report "N of M" for both versions.

### 7. Write the records

File these with v02:

- **Goal check.** Identity and checksums, the verbatim goal, and one table: criterion, v01 result, v02 result, how to reproduce. Then the owner flags.
- **Change log.** Every difference between v01 and v02, each mapped to a criterion. For planted bugs, a table of bug, caught in v01, caught in v02.
- **Found, not applied.** Defects and improvements outside the goal, with how each was observed and a rough size. Mark which ones a user would actually hit.
- **Session log.** What ran, any deviation from this skill, and decisions proposed for the owner, each marked "proposed, owner to decide".

## Reporting to the owner

Lead with the two numbers (v01: N of M, v02: N of M) and what kind of fails they were: broken features, or features that worked but were unproven. Those are very different findings and the owner needs to know which.

Then: what still needs the owner, what was found but not applied, and where the files are. Say plainly what was not run and why. Do not describe a version as approved, shipped or final; only the owner makes it so.

## Stop conditions

Stop and report, without retrying, when: the goal cannot be found; the artifact cannot be reached; two attempts at the same fix change nothing; or a fix would need an owner-only action.