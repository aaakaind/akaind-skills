# Digital Twins

Three [Claude](https://claude.com/claude-code) skills for building digital twins that run in a single browser page and export to OpenUSD — part of the [AKA IND](https://akaind.ca) skills marketplace. MIT-licensed.

A twin is only useful if people can trust its numbers, so every one of these tags each value with its source (measured, datasheet, handbook, code, computed or assumed), runs validation gates on every build, and reports a gate it could not compute as NOT RUN rather than PASS. The three share conventions, so a product twin can seed a simulation twin and a machine can be placed inside a building.

| Skill | What it does |
|---|---|
| `product-twin-builder` | A design-review twin of a physical product from parametric CAD: part registry, exploded and section views, measuring, CMF variants, assembly sequence, BOM and cost by route, DFM and fit gates, and BOM/STEP/GLB/USD exports. |
| `prototype-twin-builder` | A simulation-ready virtual prototype of a product, machine or mechanism: `twin.json` with sourced numbers, an OpenUSD stage with physics, and a browser test bench with PASS / MARGINAL / FAIL verdicts. Ships a golden-checked 3D frame FEM solver, USD exporter and validator. |
| `bim-twin-builder` | A walkable BIM twin of a building or facility: IFC-classed element registry, MEP as connected systems, an operations simulator, 4D/5D sequencing and cost, IFC import and OpenUSD export, with a bundled USD checker. |

## Install

```
/plugin marketplace add aaakaind/akaind-skills
/plugin install digital-twins@akaind
```

Skills are model-invoked: Claude activates the right one when your request matches its description — e.g. "make an exploded-view twin of this enclosure with a BOM," "will this 25×25 tube arm be stiff enough before I order stock," "build a walkable model of this clinic with its HVAC." You can also copy any single skill folder from `skills/` into your `~/.claude/skills/` directory. The bundled scripts need Python 3 with `usd-core` and `numpy`, and Node 22+.

## License

MIT — see [LICENSE](../../LICENSE). By AKA IND Technologies Inc., released through AI² Lab.
