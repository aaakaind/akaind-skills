# Approval cards — the contract

When the owner approves fleet requests by tapping a card instead of reading an email and typing a reply, the card is the approval instrument — and it carries real risk. This note is the contract any implementation should meet: what a card must contain, what a tap does, and what the link buys anyone who gets hold of it.

A declarative UI message format such as A2UI works well for this (a flat component list, data bound by JSON Pointer, pinned spec version in every message), but the rules below hold for any format.

---

## The card's shape

```
Card
└ Column
  ├ Text     caption   /decision/age        "raised 3h ago"
  ├ Text               /decision/summary    the request, in one line
  ├ Divider
  ├ Row  Lane   ·  /decision/lane
  ├ Row  Task   ·  /decision/task
  ├ Row  Grade  ·  /decision/grade   "Urgency elevated · impact external · confidence 0.81"
  ├ Row  Risk   ·  /decision/risk    "0.62 — moderate"
  ├ Divider
  └ Row  [Approve] [Reject]
```

- **Risk is a number and a word, and status is never colour alone.**
- Write grades label-then-value. Urgency values are often adjectives that do not survive being suffixed ("critical urgency" reads as a mistake).
- Keep the component set tiny (e.g. Column, Row, Card, Text, Button, Divider). A renderer should draw an unsupported component as a **visible marker**, not drop it — a card the owner cannot fully read is worse than an obvious gap.
- Every component has a unique id; the tree is built by id reference only; one component has id `root`.

## Missing values — the sentinel

A field the decision record does not carry renders as the exact string **`not stated`**, drawn muted. This is contract, not decoration.

The rule behind it: **a missing number is never rendered as a number.** An absent risk score shown as `0.00 — low`, or an absent confidence shown as `confidence 0.00`, tells the owner the opposite of the truth at the exact moment they are deciding. A real zero still renders as `0.00 — low`; only absence renders as absence.

## Validate before emitting

The emitter must raise, rather than let a broken card reach the owner, on:
- an unknown component, or one outside the supported set;
- a duplicate component id;
- a child reference to an id that does not exist, or a reference cycle;
- no `root` component;
- a message missing its pinned format version;
- **a data binding whose pointer does not resolve against the data model** — a dangling pointer silently blanks a field the owner is deciding on, and it is the defect most likely to survive a casual read of the JSON.

The renderer, likewise, swallows nothing: an unresolved binding shows `[unresolved: /decision/whatever]` in place of the value, a missing child shows `[missing component "x"]`, and a message written for a newer format version renders with a warning strip rather than silently.

## Actions

Two event names only: **`approve`** and **`reject`**. Any other event name is ignored and logged — an unknown event must never resolve anything.

**Never re-ask a settled question.** Re-emitting a card whose decision is already resolved or expired must be refused. The verdict is already recorded; a second answer would be refused and the card would sit there looking broken.

**Sequence.** Create the escalation/decision record first (status `pending`, `requires_owner = true`), then emit the card referencing its id. A card with no decision id resolves to nothing and counts for nothing.

## What a tap does — in one transaction
1. Map the verdict (`approve → approved`, `reject → rejected`).
2. Check the token; on failure, record the attempt and return `unauthorized`.
3. Refuse a card that is not open (a replayed link changes nothing).
4. Refuse a decision that is no longer pending, and close the card — the answer already exists elsewhere.
5. Set the decision's status, `decided_by`, `decided_at`.
6. Append to the approval log with a channel tag for the card.
7. Mark the card resolved.

## The token model, stated plainly

If the card page is opened from a link that carries a token, **the token is the whole authorization. Anyone holding the link can approve or reject on the owner's behalf.** There is no second factor and no per-user identity; a verdict recorded through a leaked link is indistinguishable from one the owner tapped.

- **Bought:** a card the owner can act on from a phone in seconds, with no login and no privileged key on the page.
- **Cost:** the link is a credential. Never paste it into a chat thread the fleet can read, an email, or a shared note.

Rules that came out of getting this wrong:
- **Public configuration tables hold no secret, no hash of a secret, and no identifying prefix of a secret — ever.** A representative failure: a token's hash and a few plaintext characters were stored in a config table that an unrelated, older policy had made anonymously readable. A verifier caught it before the link was handed over; the token was moved and rotated.
- Store the secret as a **salted** hash (per-secret random salt; no plaintext prefix) in a table with no anonymous or authenticated access at all — revoke privileges, don't rely on an empty policy list, because a policy added later by an unrelated migration can quietly open it.
- **Rotation** replaces the salt and hash; every existing link dies the moment the row changes.
- Put the token in the URL **fragment** (never sent to the server) and set `referrer: no-referrer`.
- If the link can name the backend, accept only your own backend's host and warn on anything else — otherwise a doctored link points the page at a host that harvests the token on the first call.
- Log every failed token attempt and **throttle, don't lock out**: if the endpoints are anonymously callable, a lockout counter lets any passer-by lock the owner out of their own approvals. If the failure log starts filling, someone is guessing — rotate, and tell the inspectorate.
- **Residual risk:** anyone with the link, browser history on a shared device, or a screenshot of the address bar can act as the owner. If that is unacceptable, the replacement is a per-verdict signed link that expires — the owner's decision, not the fleet's.

## The autonomy hook

If processes are promoted up an autonomy ladder (e.g. L1 → L2 after N clean runs with no owner correction), the approval log is what the promotion counter reads — and a rejected staged request *is* an owner correction, countable precisely because the verdict landed in the log.

Cap the **approval load** (e.g. at most three approval requests per day across the whole fleet). More open cards than that is a fleet defect, not an owner queue: the surplus waits, and the chief of staff names the responsible processes in the weekly review.

A card is a **request**, never a **notice**. Anything the owner does not need to decide belongs in the brief, where it costs words instead of a decision.
