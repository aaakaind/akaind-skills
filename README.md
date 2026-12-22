<div align="center">

# ◆ AKA IND Skills

**Hard-won operating discipline, packaged as [Claude](https://claude.com/claude-code) skills.**

Free, open-source skill packs from **AKA IND Technologies Inc.**, released through [AI² Lab](https://akaind.ca), our R&D and open-source arm.

[![License: MIT](https://img.shields.io/badge/license-MIT-black?style=flat-square)](./LICENSE)
![Packs](https://img.shields.io/badge/packs-7-1f6feb?style=flat-square)
![Skills](https://img.shields.io/badge/skills-39-2ea043?style=flat-square)
![Claude Code](https://img.shields.io/badge/Claude%20Code-plugin%20marketplace-d97757?style=flat-square)

[Quick start](#-quick-start) · [The packs](#-the-packs) · [All skills](#-all-skills) · [How skills work](#-how-skills-work) · [Provenance](#-provenance)

</div>

---

These skills are distilled from running a real, solo-operated, multi-venture business with an agent fleet. Every rule in them was written after something actually broke. They are **vendor-neutral**: internal infrastructure, private paths, account identifiers and financials have been removed, so you can drop them into your own setup.

## ⚡ Quick start

Add the marketplace once:

```
/plugin marketplace add aaakaind/akaind-skills
```

Then install only the packs you want:

```
/plugin install reliability@akaind
/plugin install operator-fleet@akaind
/plugin install content-growth@akaind
/plugin install design-build@akaind
/plugin install digital-twins@akaind
/plugin install video-publishing@akaind
/plugin install canadian-finance@akaind
```

> [!TIP]
> New to the collection? Start with **Reliability & Shipping**. It is the foundation the other packs lean on: every operator and builder here is held to its "prove it, don't claim it" bar.

## 📦 The packs

The packs fall into three groups.

### 🛡️ Operate: run the business and prove it works

<table>
<tr>
<td width="50%" valign="top">

#### [Reliability & Shipping](./plugins/reliability/README.md)
`reliability` · **8 skills**

Ship real systems and prove they work. Catches the class of failure that reports success while delivering nothing: green dashboards over dead services, tests that can't go red, "done" that nobody can check.

</td>
<td width="50%" valign="top">

#### [AI Operator Fleet](./plugins/operator-fleet/README.md)
`operator-fleet` · **13 skills**

A multi-agent operating system for a small company: eight lane operators, four oversight systems, and a chief-of-staff control layer. External actions are drafts only, and hard stops are reserved for the owner.

</td>
</tr>
</table>

### 🎨 Create: design, build and publish

<table>
<tr>
<td width="33%" valign="top">

#### [Content & Growth](./plugins/content-growth/README.md)
`content-growth` · **3 skills**

Scroll-stopping social content, a draft-first social program orchestrator, and a print-ready nonfiction book writer.

</td>
<td width="33%" valign="top">

#### [Design & Build](./plugins/design-build/README.md)
`design-build` · **5 skills**

Industrial and interior design, garment patterns, end-to-end electronic devices, and reference-accurate Blender models.

</td>
<td width="33%" valign="top">

#### [Digital Twins](./plugins/digital-twins/README.md)
`digital-twins` · **3 skills**

Browser-based twins of products, prototypes and buildings, with sourced numbers, test benches and OpenUSD export.

</td>
</tr>
<tr>
<td colspan="3" valign="top">

#### [Video & Publishing](./plugins/video-publishing/README.md)
`video-publishing` · **5 skills**

Narrated films drawn in code, footage from 3D scenes, retro cel-anime art direction, and approval-gated publishing to YouTube and Google Play.

</td>
</tr>
</table>

### 🍁 Finance: Canadian corporate tax

<table>
<tr>
<td valign="top">

#### [Canadian Finance & Tax](./plugins/canadian-finance/README.md)
`canadian-finance` · **2 skills**

CCPC tax strategy (SR&ED, salary vs dividend, passive income, exit planning) and T2 return preparation from your own books. *Prepared for CPA review. Not tax advice.*

</td>
</tr>
</table>

## 🧭 All skills

<details open>
<summary><b>🛡️ Reliability & Shipping</b>: <code>reliability</code></summary>

| Skill | What it does |
|---|---|
| `operating-standard` | The standard to run every agentic task by: failure modes, accuracy rules, owner-only actions, and the bar for "done." |
| `verify-live-service` | Prove a live service actually works end to end, with literal evidence, not health checks. |
| `go-live-checklist` | Pre-launch checks before real money or real users: payments mode, mail delivery, deployed-code identity. |
| `audit-autonomy` | Find everything that can merge, deploy, delete, send or spend without a human, and judge its safeguards. |
| `soc2-standard` | Operate to SOC 2 criteria as an *unaudited* company, with the correct claim language and evidence. |
| `project-charter` | Charter a project on PMBOK 7 so progress is counted, and "done" is one falsifiable sentence. |
| `proof-of-done` | Check AI-built work against its goal with an independent checker and planted bugs. |
| `job-playbook` | Turn a recurring job into a playbook, toolbox and proof gate that an agent runs without you. |

</details>

<details>
<summary><b>🤖 AI Operator Fleet</b>: <code>operator-fleet</code></summary>

| Layer | Skill | What it does |
|---|---|---|
| Control | `chief-of-staff` | Tracks flow across the task queue, writes the daily and weekly briefs, dispatches work to lanes, chases stalls. |
| Lane | `hq-operator` | Strategy and OKRs, executive briefs, decision memos, company performance reporting. |
| Lane | `tech-operator` | Build, fix, deploy and run incidents, with an owner-gated production promote. |
| Lane | `finance-operator` | Cash, AR/AP, close prep and SOP-bound reconciliation; never moves money. |
| Lane | `legal-operator` | Contract and NDA review, compliance deadlines, policy drafts; never signs or files. |
| Lane | `sales-operator` | Pipeline reviews, evidence-based lead scoring, deal hygiene, outreach drafts. |
| Lane | `media-operator` | Content strategy, social drafts, campaigns and brand assets; never publishes. |
| Lane | `ai-engineer-operator` | Design and review AI operators from first principles, with a gate to clear before promotion. |
| Lane | `archivist-operator` | Filing standards, index audits, inbox triage, and catching dropped commitments. |
| Oversight | `decision-council` | Strategy, Risk and Finance counsel write a decision memo with recorded dissent. |
| Oversight | `inspectorate` | Read-only audit: re-checks figures, sweeps standards, reviews incidents, detects drift. |
| Oversight | `watchtower` | Market, competitor and threat intelligence, with every claim cited or marked UNVERIFIED. |
| Oversight | `growth-engine` | Scored lead lists, outreach drafts, campaign briefs and launch checklists. |

</details>

<details>
<summary><b>📣 Content & Growth</b>: <code>content-growth</code></summary>

| Skill | What it does |
|---|---|
| `social-content-engine` | Hook-first concepts, seamless loops and multi-format asset splits for Reels, TikTok, Shorts, X, LinkedIn and more. |
| `social-program-orchestrator` | Runs a social program end to end, from strategy and calendar to staged drafts, scheduling and measurement. |
| `print-book-writer` | A full nonfiction book in a human voice: fact-checked, style-measured, typeset to an exact page count. |

</details>

<details>
<summary><b>🛠️ Design & Build</b>: <code>design-build</code></summary>

| Skill | What it does |
|---|---|
| `industrial-designer` | An opinionated industrial designer and full-stack builder: briefs, critiques, feasibility, production-grade web. |
| `interior-design` | Layouts with real clearances, layered lighting specs, palettes, FF&E schedules and budget splits. |
| `pattern-studio` | Garment patterns as code, graded S–XL with French point grading, output as PDF, SVG/DXF and nests. |
| `device-builder` | An electronic device end to end: BOM, schematic, PCB, firmware, on-device UI and enclosure. |
| `blender-reference-modeling` | A reference-accurate, game-ready model in scripted Blender, proven by 1:1 overlay. |

</details>

<details>
<summary><b>🧊 Digital Twins</b>: <code>digital-twins</code></summary>

| Skill | What it does |
|---|---|
| `product-twin-builder` | A design-review twin from parametric CAD: exploded and section views, CMF, BOM and cost, DFM gates. |
| `prototype-twin-builder` | A simulation-ready prototype: sourced `twin.json`, OpenUSD physics, and a PASS / MARGINAL / FAIL test bench. |
| `bim-twin-builder` | A walkable BIM twin of a building: IFC registry, MEP systems, operations simulator, 4D/5D. |

</details>

<details>
<summary><b>🎬 Video & Publishing</b>: <code>video-publishing</code></summary>

| Skill | What it does |
|---|---|
| `coded-video` | A narrated short drawn entirely in code, from script to captioned 16:9 and 9:16 MP4s. |
| `film-from-3d` | A three.js or WebGL scene turned into an edited film, rendered frame by frame. |
| `retro-ova-style` | Late-80s cel-anime art direction, for coded animation or prompts. |
| `youtube-batch-publish` | One approved batch, uploaded private with publish times, then verified. |
| `play-store-upload` | A Git tag becomes a signed Google Play draft, with no stored Google key. |

</details>

<details>
<summary><b>🍁 Canadian Finance & Tax</b>: <code>canadian-finance</code></summary>

| Skill | What it does |
|---|---|
| `ccpc-tax-strategist` | SR&ED, CCPC status, salary vs dividend, passive-income grind, provincial credits and exit planning. |
| `t2-return-prep` | Books and receipts mapped to GIFI and T2 schedules, then entered in certified software up to, but never past, filing. |

</details>

## 💡 How skills work

```
 you: "is production actually working?"
          │
          ▼
 Claude reads every installed skill's description
          │
          ▼
 verify-live-service matches → its instructions load → the work follows them
```

Skills are **model-invoked**. You don't call them by name; you just ask for the thing ("are we ready to launch," "charter this project," "draft this week's posts") and the matching skill activates.

Any single skill also works on its own: copy its folder into `~/.claude/skills/` (for you) or a project's `.claude/skills/` (for a team).

## 🔏 Provenance

Authored by AKA IND Technologies Inc.; released through AI² Lab. Sanitized for public release: no private infrastructure, credentials, account identifiers or financials remain.

## ⚖️ License

MIT. See [LICENSE](./LICENSE). Use them, fork them, adapt them. Attribution appreciated, not required.

<div align="center">
<sub>Built by <a href="https://akaind.ca">AKA IND Technologies Inc.</a> · AI² Lab</sub>
</div>
