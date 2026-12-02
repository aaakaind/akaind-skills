---
name: product-twin-builder
description: "Builds a design-review digital twin of a physical product from its parametric CAD: one browser artifact with a part registry, exploded and section views, measuring, CMF variants, assembly sequence, BOM and cost by route, DFM and fit gates, plus exports. Use when asked to review, detail, present, cost or prepare a hardware product for making, or for a product twin, exploded view, CMF study, BOM model or build sequence. To simulate loads or motion use prototype-twin-builder; for buildings use bim-twin-builder."
---

# Product Twin Builder

The industrial designer's twin. `bim-twin-builder` answers "how does this building run"; `prototype-twin-builder` answers "will it survive the load". This one answers the questions a designer asks every day between sketch and first article: what is in it, how does it go together, what does it weigh and cost, can we make it on our machines, and what does it look like in the other finish. It runs as one HTML artifact with no backend.

If the person has a house design language or brand skill, load it before writing the page and apply its type, colour tokens (light and dark) and marks. Spell the company and product names exactly as they do.

Every product twin ends in four things:

1. `product.json`, the part registry and single source of truth.
2. The twin page, published as an artifact.
3. Exports: BOM CSV, per-part STEP and STL, an assembly GLB, an OpenUSD stage, and a seed `twin.json` for `prototype-twin-builder`.
4. A gate report: what passed, what failed, and which numbers are still assumed.

## 0. Intake

Settle these before modelling. Ask once only for what changes the build; otherwise assume, and list the assumptions at the top of the reply.

- **Product and revision.** Which body, which rev. The twin shows one revision; older revs are a diff, not a second model.
- **Purpose.** Design review, CMF study, build instructions, costing, or a pitch. Purpose decides which mode gets the polish.
- **Source geometry.** Parametric CAD (e.g. CadQuery with a shared `params.py`, the `device-builder` layout) is the preferred source. STEP is second. A mesh with no history is last, and the twin then says dimensions are measured from mesh.
- **Make routes.** Name the in-house machines with their limits (e.g. an FDM printer: bed size such as 400 x 400 x 450 mm, max bed and nozzle temperature). Also name any outsourced print, CNC, sheet, moulding or extrusion route being compared.
- **Quantities.** The tiers to cost, usually 1, 10 and 100.

## 1. Rules that keep it precise

- **Geometry comes from CAD, never from hand-placed boxes in JavaScript.** A Python step builds every part from the same parameters the drawings use, tessellates it, and writes the registry. If a dimension changes, it changes in `params.py` and the twin is rebuilt.
- **Measure on the B-rep, draw the mesh.** Volume, surface area, bounding box and centre of gravity come from the solid. Tessellate at 0.02 to 0.05 mm chord tolerance for made parts; the mesh is only for display and picking.
- **Bought parts are modelled to their datasheet**, at the level a designer checks against: outline, mounting holes, connector positions, keep-outs, the shaft or glass that shows. A grey block is not a bought part. Record the datasheet and revision in `src`.
- **PCBs come from the board file.** Read placement, outline, holes and footprint extents from the ECAD tool (e.g. KiCad `pcbnew`), and use `kicad-cli pcb export svg` for copper and silk artwork on the board faces.
- **Units are millimetres, grams and degrees**, Z up, with the product's own datum stated (for a desk object: front-left corner on the desk plane). Convert to SI only at the hand-off to `prototype-twin-builder`.
- **Every number carries a source**: `cad`, `computed`, `measured`, `datasheet`, `quote` (with date), `handbook` or `assumed`. The page shows the tag beside the value. An unsourced number must look unsourced; people place orders from these screens.

## 2. Project layout

```
params.py                 the product's parameters (shared with schematic, PCB, enclosure)
twin/build_parts.py       CAD -> parts: solids, datasheet models, PCB from the board file
twin/build_registry.py    parts -> product.json + meshes.bin (positions, normals, indices)
twin/checks.py            interference, clearances, DFM per route, tolerance stacks
twin/export.py            BOM CSV, GLB, USD, seed twin.json
src/shell.html            tokens, markup, panels (no html/head/body: the artifact adds them)
src/01-core.js ... 09-boot.js   numbered modules, concatenated in order
build.py                  inline product.json and the mesh blob as base64, write dist/twin.html
test/run.mjs              Playwright harness
```

New twins use three.js as ES modules through an import map (pin an exact version from jsdelivr, `three` and `three/addons/`). Set `THREE.Object3D.DEFAULT_UP` to Z before creating cameras. Artifacts cannot serve `.glb` or `.bin` files, so the mesh blob is embedded as base64 in a `script type="application/octet-stream"` tag and decoded once at boot.

## 3. product.json

```json
{
  "product": "DESK-01 Organiser", "rev": "B", "date": "2026-11-10", "units": "mm-g", "datum": "front-left on desk plane",
  "parts": [{
    "id": "rail", "pn": "DESK01-M-001", "name": "Front rail", "qty": 1, "class": "made",
    "parent": "A100", "material": "walnut_ply", "process": "cnc_wood", "finish": "oil",
    "vol_mm3": 0, "area_mm2": 0, "mass_g": 0, "bbox": [0,0,0], "cog": [0,0,0],
    "mesh": {"off": 0, "verts": 0, "tris": 0},
    "step": "S40", "explode": [0, -1, 0.4],
    "cost": {"route_a": {"1": 0, "10": 0, "100": 0}},
    "src": {"mass_g": "computed", "cost": "assumed"}
  }],
  "assemblies": [{"id": "A100", "name": "Rail sub-assembly", "parent": "A000"}],
  "fasteners": [{"id": "F1", "pn": "M3x8 BHCS", "qty": 2, "joins": ["rail", "endcap_l"], "into": "insert", "torque_Nm": 0.6}],
  "steps": [{"id": "S40", "text": "Seat the spine board in the rail", "tool": "none", "time_s": 40}],
  "cmf": {"endcap": {"default": "ochre", "options": {"ochre": {}, "olive": {}, "signal": {}}}},
  "routes": {"route_a": {"name": "In-house FDM PETG", "labour_rate": null}},
  "checks": {"interference": [], "clearance": [], "dfm": [], "stacks": []},
  "assume": [{"key": "petg_density", "value": 1.27, "unit": "g/cm3", "src": "datasheet"}]
}
```

- Part numbers follow `<PRODUCT>-<M made | B bought | E electronic | F fastener>-<nnn>`.
- `class` is `made`, `bought`, `pcba` or `fastener`. Identical instances share one record with `qty` and a list of placements.
- Mass is volume times density for made parts and the datasheet figure for bought parts. If the datasheet gives none, estimate it, tag it `assumed`, and list it in the gate report.
- Leave a value `null` and tagged `assumed` rather than inventing a figure such as a labour rate.

## 4. Modes

**Model.** Assembly tree, pick a part to see its registry record, isolate, hide, x-ray, section plane on any axis, exploded view on a slider, and a measure tool that snaps to vertices and reports distance and the three axis deltas. Explode along each part's own assembly direction (`explode`), scaled by depth in the tree, so the explosion reads as the build in reverse.

**CMF.** Each variant group is a row of swatches. Switching one changes material, colour and finish on the affected parts, and updates mass and cost when the material changes. Show the active combination as a spec line that can be copied into a brief. This is where the one avant-garde move gets tested against the safe option.

**Build.** The assembly sequence as steps with tool, torque, time and a one-line instruction. A scrubber plays the build: parts arrive along their assembly direction, and the current step's parts are highlighted. Totals: step count, tool list, build time.

**Cost.** BOM roll-up by route and quantity tier: made parts, bought parts, electronics, fasteners, labour (only when a rate is given). A stacked bar per tier and a table that sorts by line cost, so the three parts that carry the budget are obvious. Every cost shows its source tag and date.

**Checks.** The gate report from section 5, each row a PASS, WARN or FAIL chip that selects the parts involved.

## 5. Gates

`twin/checks.py` computes these in the workspace on the solids and writes them into `product.json`; the page repeats the registry gates at boot and exposes `validate()`.

- **Registry.** Every part has a unique part number, class, material, process, mass and a source for each. Every part belongs to an assembly and to a build step. Total mass equals the sum of the parts.
- **Interference.** Pairwise boolean intersection of every solid: zero volume, except pairs declared as press fits or threads.
- **Clearance.** Named clearances (panel to pocket, knob to top surface, board to wall) meet their minimum.
- **Fasteners.** Every fastener has two joined parts, something to thread into, a counterbore or head seat, and a straight tool path.
- **DFM per route.** FDM on the in-house printer: fits the bed in the stated orientation, minimum wall, overhang area beyond 45 degrees, first-layer contact. MJF: fits the build box, minimum wall, trapped powder. CNC: internal corner radii against cutter size, depth to diameter. Moulding: draft on walls along the pull, uniform wall.
- **Tolerance stacks.** For each named fit, list the contributors with their process tolerance, and report worst case and RSS against the fit's limits.
- **Page budget.** Draw calls and triangles reported; a phone has to orbit it.
- **Theme.** Every colour the script reads comes from a CSS token defined in light and dark.
- **Provenance.** Every `assume` entry has a `src`; the count of `assumed` values is in the report header.

A gate that cannot be computed is reported NOT RUN, never PASS.

## 6. Testing

- Run the Python checks first; stop on any FAIL that is not a declared design issue.
- Playwright with `--use-gl=angle --use-angle=swiftshader`, libraries vendored from `node_modules`, non-local requests aborted. Wait for the loading flag, call `window.__twin.validate()`, then drive every mode through the debug handle: `setMode`, `explode(t)`, `section(axis, t)`, `select(id)`, `setCMF(group, option)`, `step(i)`, `stopCam()`.
- Screenshot each mode in light and dark, and the phone layout at 400 x 860. Look at the screenshots; a black part means missing normals.
- Check the page's BOM total against the CSV total to the cent.
- Run checks in the style of `bim-twin-builder/scripts/check_usd.py` on the USD: units, up axis, default prim, one prim per part, part number on each.

## 7. Hand-offs

- **Simulation:** `export.py` writes a seed `twin.json` (SI, Z up) with each part as a mesh, its mass and centre of gravity, ready for `prototype-twin-builder` to add joints, loads and test cards.
- **Electronics and firmware:** `device-builder` (design-build pack) owns the schematic, board and firmware; this skill reads its outputs.
- **Renders and film:** the GLB and USD go to Blender (`blender-reference-modeling` in the design-build pack) or your render pipeline.
- **A product inside a building twin:** reference the USD under an Xform with `rotateX = -90` (buildings are Y up).
- **IP:** do not publish a twin of an unfiled design outside the account. The artifact is private by default; say so when a design application is still open.

## 8. Ship

- Load your page-design guidance (e.g. the `artifact-design` skill) before publishing. Run `python3 build.py` and publish `dist/twin.html`; republish to the same artifact on every change.
- Send `product.json`, the BOM CSV, the GLB and the USD as files.
- Reply with what the twin shows, one line of gate results (passed, warned, failed, assumed count, draw calls, triangles), and the one design issue most worth fixing next.
