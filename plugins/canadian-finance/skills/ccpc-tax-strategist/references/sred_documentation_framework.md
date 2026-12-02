# SR&ED documentation framework

> Not tax advice. SR&ED eligibility is decided on facts by CRA reviewers; rates, limits and policy change. Verify against current CRA guidance (the SR&ED eligibility policy and the T661 guide) and have a CPA or SR&ED specialist review any claim.

## Core principle

Documentation must be **contemporaneous** — created as the work happens, not reconstructed at year-end. Reviewers look at timestamps, version history and metadata. A strong narrative with no dated evidence behind it is a weak claim.

## What to capture

**1. Technological uncertainty**
- What could not be known or achieved with the existing knowledge base of the field (not just of the team)?
- Why standard practice, published methods or available products were insufficient.
- The hypotheses that were formed to resolve it.

**2. Systematic investigation**
- The experiments or trials run, in order: hypothesis → test → result → next hypothesis.
- People, equipment and tools used; start/end dates and milestones.
- What failed and why (failures are often the best evidence).

**3. Technological advancement**
- What was learned that was not known before — even if the project's commercial goal was not met.
- What can now be done that could not before.

## Where the evidence usually lives

- **Issue trackers** (e.g. Jira, Linear, Azure DevOps): label experimental tickets; keep the uncertainty and the outcome in the ticket text; log time against them.
- **Engineering notebooks / design logs:** dated entries describing problem, approach, results, dead ends and pivots.
- **Design documents and architecture decision records:** rationale, alternatives evaluated, benchmark results.
- **Version control:** commit messages that say *why*; branches for abandoned approaches (do not delete them).
- **Meeting notes:** technical design reviews with attendees, date and decisions.
- **Timesheets:** hours by person by project. Without them, salary allocation is an estimate that a reviewer can cut.

## T661 project description — structure

The form asks for each project's uncertainty, the work done and the advancement, with tight word limits. Write in that order:

1. **Uncertainty:** "The objective was [X]. At the outset it was not known whether [specific technical unknown] could be achieved because [why existing knowledge/practice did not answer it]."
2. **Work performed:** "We hypothesised [H1] and tested it by [method]; result [R1]. That led to [H2] …" — show iteration.
3. **Advancement:** "The work established [new knowledge], which was not available in the field's knowledge base at the start."

**Language that signals eligible work:** uncertainty, hypothesis, experiment, iteration, systematic investigation, advancement.
**Language that signals routine work:** standard practice, known technique, off-the-shelf, configuration, routine engineering, debugging, data collection, quality control.

Word choice does not create eligibility. The work has to have been experimental.

### Illustrative uncertainty statements (fictional)

- **Algorithm:** whether fraud detection on a streaming transaction feed could meet a sub-100 ms latency budget when tested tree-ensemble models exceeded it; compressed trees, quantised networks and graph-based anomaly detection were evaluated in turn.
- **Distributed systems:** whether a lock manager could keep transactional guarantees across a large cluster while tolerating network partitions, where standard consensus protocols failed the availability target.
- **Integration:** whether a batch-oriented legacy system could participate in a real-time payment flow with consistent state across asynchronous systems and incompatible data models.

## Claiming methods — proxy vs. traditional

These are methods for **overhead**, not for estimating SR&ED time.

- **Proxy method:** claim salaries of employees directly engaged in SR&ED, plus a *prescribed proxy amount* (PPA) — a set percentage (currently 55%) of the eligible salary base — in lieu of identifying actual overhead. Simpler; usually favoured by smaller claimants. Capped by the corporation's actual overhead-type costs.
- **Traditional method:** claim actual overhead directly attributable to SR&ED (and an allocation of shared costs) with records to support it. More work; can be better when overhead is genuinely large.

Either way, the **SR&ED portion of each person's time** must be supported — ideally by timesheets.

## Contract work

- **You perform SR&ED for a client:** generally, the party that bears the financial risk and directs the work is the one entitled to claim; fixed-price vs. time-and-materials terms and IP ownership matter. Confirm before claiming.
- **You pay an arm's-length Canadian contractor to do SR&ED for you:** 80% of the contract payment is generally eligible. Get the contractor's technical reports. Non-arm's-length contracts follow different rules.

## Government assistance and the claim base

- Grants and other government or non-government assistance received for the SR&ED work (e.g. IRAP contributions, provincial grants) **reduce** qualified expenditures. This is mandatory, not an election.
- **Provincial SR&ED tax credits are also government assistance** for federal purposes: compute the provincial credit first, then reduce the federal base by it. The bundled `sred_calculator.py` does this.
- Assistance that is later repaid can be added back in the year of repayment.

## Common review triggers (practitioner heuristics, not CRA rules)

- First-time claim, or a large year-over-year jump.
- Claim large relative to revenue or payroll.
- Vague project descriptions that read like product features.
- Salary allocations with no time records.
- Same narrative recycled year after year with no new uncertainty.

## Preparing for a review

- Organise evidence **by project**, not by fiscal year.
- Have the technical lead (not the finance lead) ready to explain the uncertainty and the experiments.
- Have source history, test results, benchmarks and design records ready to show.
- Be able to explain plainly how the work differed from routine development.

### Typical challenges and how to answer them

- **"This is routine engineering."** Show the state of knowledge at project start, the hypotheses, and the evidence that the outcome was not predictable by a competent practitioner using known methods.
- **"You could have bought this."** Show which products/methods were evaluated and the specific technical constraint none of them met.
- **"Where is the advancement?"** Name the specific knowledge gained, even if the product failed.

## Often-missed eligible items (confirm each)

- Failed experiments and abandoned approaches.
- Experimental performance or architecture work where the outcome was uncertain.
- Novel data-pipeline or infrastructure work where the uncertainty was technological, not just operational.
- Co-op/student salaries for those directly engaged.
- Materials consumed or transformed in experiments.
- 80% of arm's-length Canadian contractor payments.

## Deadlines

- Federal SR&ED: the T661 and supporting schedule (T2 Schedule 31) must be filed within **12 months after the T2 filing due date** — in practice about 18 months after year-end. Missing it forfeits the claim; there is no extension.
- Provincial SR&ED-type credits generally follow the same or a similar outer deadline. Confirm per province.
