# Design & Build

Five [Claude](https://claude.com/claude-code) skills for designing physical things and then actually producing them — part of the [AKA IND](https://akaind.ca) skills marketplace. MIT-licensed.

Each one turns "describe a design" into real, checkable output: dimensioned plans, graded patterns with fit checks, a device with a PCB that passes DRC and firmware that builds, a 3D model proven against its reference by 1:1 overlay. Opinions are stated, assumptions are labelled, and nothing is called done on a failing check.

| Skill | What it does |
|---|---|
| `industrial-designer` | An opinionated industrial designer and full-stack developer: asks for aesthetic direction first, writes briefs, critiques with form/function/user/production and Nielsen's heuristics, scores feasibility, and builds production-grade web products. |
| `interior-design` | Room layouts with real clearances, layered lighting specs (CCT, CRI, circuits), palettes, biophilic patterns, FF&E schedules, budget splits and a fresh trend radar of what is falling out and emerging. |
| `pattern-studio` | Drafts garment sewing patterns as code, runs fit checks, grades S–XL with French point grading, and outputs tiled/A0 PDFs, SVG/DXF cut files, nested sheets and grade-rule books. |
| `device-builder` | Builds an electronic device end to end as real files: brief, architecture, verified BOM, schematic-as-code with ERC, KiCad PCB with DRC, firmware, on-device UI and simulator, parametric enclosure, 3D viewer and validation. |
| `blender-reference-modeling` | Builds a reference-accurate, game-ready model in headless Blender: trace and calibrate the reference, block then subdivide, place details on the real surface, prove it by 1:1 overlay, export and re-import the GLB. |

## Install

```
/plugin marketplace add aaakaind/akaind-skills
/plugin install design-build@akaind
```

Skills are model-invoked: Claude activates the right one when your request matches its description — e.g. "critique this product design," "lay out this living room," "grade this jacket pattern S–XL," "build me a desk sensor with a screen," "model this car in Blender from these blueprints." You can also copy any single skill folder from `skills/` into your `~/.claude/skills/` directory.

## License

MIT — see [LICENSE](../../LICENSE). By AKA IND Technologies Inc., released through AI² Lab.
