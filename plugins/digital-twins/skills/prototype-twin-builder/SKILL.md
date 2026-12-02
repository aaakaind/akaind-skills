---
name: prototype-twin-builder
description: "Builds a simulation-ready digital twin of a product, machine, mechanism, robot or vehicle subsystem to test it before a physical prototype exists: twin.json with sourced numbers, an OpenUSD stage with physics, and a browser test bench with PASS / MARGINAL / FAIL verdicts. Use whenever asked to test, size, de-risk or prove out a design before printing, welding, machining or ordering stock, or mentions a digital twin, virtual prototype, test bench, SimReady, OpenUSD, Omniverse or Isaac Sim for a product. For design review, CMF, BOM, cost and build sequence use product-twin-builder; for buildings use bim-twin-builder."
---

# Prototype Twin Builder

A twin earns its place by answering questions a physical prototype would otherwise answer: sooner, cheaper, and with the reasons attached. So start from the questions, not the geometry. Every twin ends in four things:

1. `twin.json`, the single source of truth.
2. `twin.usda`, an OpenUSD stage with physics for Omniverse, Isaac Sim, Newton or usdview.
3. A browser test bench, published as an artifact.
4. Test cards with verdicts, the governing numbers, and the assumptions that could change them.

Before a physical unit exists this is a virtual prototype. It becomes a digital twin once it has been calibrated against measurements (§8). Use "twin" loosely in conversation, but the report says which one it is.

If the person has a house design language or brand skill, load it and apply it to the bench. Either way, define every colour as a token with light and dark themes.

## Bundled files

| File | Use |
|---|---|
| `assets/example-twin.json` | Worked example (wall-mounted camera arm, two tube variants). Copy its shape. |
| `assets/materials.json` | Material library with provenance, process knock-downs, default contact. |
| `assets/frame-fem.js` | 3D frame/truss FEM (ES module, browser and node). |
| `scripts/twin_to_usd.py` | twin.json to OpenUSD with UsdPhysics, plus a mass/CoG report. |
| `scripts/validate_twin.py` | Structure, provenance and coverage checks on twin.json; SimReady-style checks on the USD; prints the assumption register. |
| `scripts/test_frame_fem.mjs` | 15 golden checks for the FEM solver against closed-form theory. |
| `scripts/example_bench_run.mjs` | Reference campaign: twin.json to solver models to verdicts, for every variant. |
| `references/solvers.md` | Method, code and golden check for each rung, plus campaign maths. Read when building a rung. |
| `references/heavy-tier.md` | Workspace CPU solvers, a GPU workstation, Omniverse building blocks, result hand-back. Read when a card needs more than the browser. |

Workspace set-up: `pip install usd-core numpy` (add `--break-system-packages` in a managed sandbox). Scripts resolve the skill's own `assets/` by default. The node scripts need Node 22 or newer.

## 0. Intake: start from the questions

Settle these before modelling. Ask once (AskUserQuestion when available) only for what changes the build; otherwise assume, list the assumptions at the top of the reply, and record them in `twin.json`.

- **What it is and what it must do**, as numbers: loads, speeds, temperatures, mass, life, cost. If none are given, propose numbers and tag them `assumed`.
- **The decision the twin informs**: which material, which tube, which motor, print or don't print, order the stock or not. It goes in `purpose`, and the reply's first line answers it.
- **What exists**: CAD (STEP, STL or GLB from any CAD or generative-design tool, e.g. Onshape, Fusion, CadQuery), sketches, photos with a scale reference, a BOM, datasheets.
- **How it will be made**: FDM on the in-house printer (state its bed size), sheet metal, welding, machining, plywood. This sets the knock-downs, tolerances and the weld-zone strength.

## 1. Fidelity ladder

Pick the lowest rung that can answer each test card. Higher rungs cost more time, and they produce false confidence when their inputs are guesses.

| Rung | Question it answers | Browser bench | Heavy tier |
|---|---|---|---|
| L0 Packaging | Does it fit? What does it weigh, where is the CoG? | mass report, Box3/OBB clearance | — |
| L1 Kinematics | Range of motion, interference, linkage ratios | joint sweeps | — |
| L2 Dynamics | Joint forces, motor torque, tipping, drops, settling | Rapier 0.21 | MuJoCo, Isaac Sim, Newton |
| L3 Structural | Deflection, stress, buckling, rough fatigue | `frame-fem.js` + closed forms | scikit-fem, CalculiX, FEniCSx |
| L4 Thermal and flow | Temperatures, warm-up, cooling | lumped RC network | a CFD tool, e.g. OpenFOAM |
| L5 Systems | Power budget, motor sizing, control loops | motor and PID models, firmware in the loop | — |
| L6 Sensors | Coverage, occlusion, synthetic data | three.js cameras, ray fans | Omniverse RTX sensors, Isaac Sim |

## 2. twin.json: one source of truth

The bench and the USD are both generated from `twin.json`. Never hand-edit the USD or the page's embedded data; they drift and nobody notices until a result disagrees. Copy the structure of `assets/example-twin.json`:

```json
{
  "twin": "1.0", "name": "WallArm", "units": "SI", "upAxis": "Z",
  "purpose": "Pick the arm tube section before ordering stock",
  "assumptions": ["Service load of 50 N covers an installer leaning on the arm"],
  "parts": [{ "id": "arm", "material": "al6061_t6", "body": "dynamic", "label": "arm",
              "geom": { "type": "rectTube", "b": 0.025, "h": 0.025, "t": 0.002, "length": 0.6, "axis": "Y" },
              "pose": { "pos": [0, 0.34, 0] } }],
  "joints": [{ "id": "hinge", "type": "revolute", "parent": "plate", "child": "arm",
               "anchor": [0, 0.04, 0], "axis": [0, 0, 1], "limits": [-90, 90] }],
  "loads": [{ "id": "L1", "part": "payload", "F": [0, 0, -50], "src": "assumed", "range": [0.8, 1.3] }],
  "requirements": [{ "id": "R1", "text": "Tip deflection 3 mm or less", "metric": "tip_deflection", "limit": 0.003, "cmp": "<=" }],
  "tests": [{ "id": "T-STR-001", "req": "R1", "rung": "L3", "method": "frame-fem", "setup": "Cantilever from hinge...", "result": null }],
  "variants": { "arm_section": { "default": "A", "options": {
      "A": { "label": "25x25x2", "set": { "parts.arm.geom.b": 0.025 } },
      "B": { "label": "30x30x2", "set": { "parts.arm.geom.b": 0.03, "parts.arm.geom.h": 0.03 } } } } }
}
```

Conventions:
- SI everywhere (m, kg, s, N, Pa, K), Z-up, right-handed. Joint limits in degrees (revolute) or metres (prismatic), which is what USD expects; convert to radians for Rapier. Anchors are world points.
- `body` is `fixed`, `dynamic` or `kinematic`. Geometry types: `box`, `cylinder`, `sphere`, `tube` (D, t), `rectTube` (b, h, t) and `mesh` (STL file plus scale).
- For prisms, `h` runs along global Z (the gravity direction) unless the prism is vertical. `frame-fem.js` uses the same rule, so a part maps straight onto `sections.rectTube(b, h, t)`.
- Variant patches use dotted paths whose list segments match by id: `parts.arm.geom.b`.

**Provenance.** Every material, load, measured mass and drive carries `src`: `measured`, `datasheet`, `handbook`, `code`, `computed` or `assumed`, plus `ref` where there is one. The bench shows these as badges, and `validate_twin.py` prints every `assumed` input as the assumption register. People make purchase and safety calls from these screens, so an unsourced number has to look unsourced. Give assumed inputs a plausible `range` (a multiplier); without one, sensitivity runs use ±25 %.

## 3. OpenUSD stage

```
python3 scripts/twin_to_usd.py twin.json -o twin.usda --report mass.json [--variant arm_section=B] [--usdc]
python3 scripts/validate_twin.py twin.json twin.usda
```

The stage is Z-up, in metres and kilograms, with a PhysicsScene. Each part gets RigidBodyAPI and MassAPI (mass, CoM, principal inertia from geometry × density, or scaled to a measured mass), a collider with a mesh approximation, a UsdPreviewSurface look, a physics material, `SemanticsLabelsAPI:class`, and `twin:*` attributes carrying ids and provenance. Joints are written X-aligned, with limits and DriveAPI, and the validator confirms both joint frames land on the same world point and axis.

OpenUSD is what Omniverse, Isaac Sim, Newton, usdview and Blender read. It is how the twin travels to the workstation (`references/heavy-tier.md`) and into a `bim-twin-builder` building. Buildings are Y-up and products are Z-up, and USD will not convert between them, so wrap the product reference in an Xform with `rotateX = -90`.

## 4. Test cards and verdicts

Each card has an id (`T-STR-001`), a requirement, a rung, a method, a setup in plain words (supports, load path, what is simplified), a result with units, a margin, and a verdict:

- Evaluate at nominal, then with each assumed input that has a `range` pushed to both ends.
- **PASS** or **FAIL** when the outcome holds across all of those runs.
- **MARGINAL** when it flips. Name the input that flips it; that input is the next thing to measure.
- **NOT RUN** until a solver with passing golden checks has produced the number.

Campaign order: nominal, then sensitivity on assumed inputs, then variants (a verdict matrix of tests × variants), then tolerance Monte Carlo where fits or stack-ups matter. `scripts/example_bench_run.mjs` implements this. On the example it finds 25×25×2 fails stiffness (4.02 mm against a 3 mm limit) and 30×30×2 passes (2.24 mm); both clear the wall plate and pass yield with a factor above 9.

## 5. The browser test bench

Small twins are one HTML file. Large ones use the shell, numbered `src/` files and `build.py` layout from `bim-twin-builder`.

```html
<script type="importmap">{ "imports": {
  "three": "https://cdn.jsdelivr.net/npm/three@0.186.1/build/three.module.js",
  "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.186.1/examples/jsm/" } }</script>
<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import RAPIER from 'https://cdn.jsdelivr.net/npm/@dimforge/rapier3d-compat@0.21.0/+esm';
THREE.Object3D.DEFAULT_UP.set(0, 0, 1);   // Z-up, before creating cameras or controls
await RAPIER.init();
</script>
```

This stack, with `frame-fem.js` inlined as a module, was smoke-tested in headless Chromium with no errors and gave the same beam result as node.

- **Panels:** a part tree with mass and provenance badges; a viewport with exploded view, section plane, x-ray, deformed shape at a stated scale, and colour maps with the allowable marked on the legend; test cards with Run buttons and verdict chips; plots; a variant switcher with the verdict matrix; a Report tab; exports (twin.json, mass report, results CSV, STL/GLB through the three.js exporters).
- **Data:** embed `twin.json` as `<script type="application/json" id="twin">` so the page and the workspace scripts read the same object. If measurements should be logged from the shop floor and kept, load the `artifact-capabilities` skill for persistent state.
- **Debug handle:** expose `window.__twin` with `runAll()`, `run(id)`, `setVariant(name, option)`, `results()` and `stopCam()`.
- **Performance:** step physics at a fixed rate (1/600 s for accuracy) independent of rendering, run sweeps and Monte Carlo in a Blob Web Worker, and merge static geometry.

## 6. Handoffs

- **Geometry:** your CAD tool, plus any lightweighting or lattice tool. If another tool applies its own process knock-downs or safety gate, align it with this skill's (FDM 0.6, SLA 0.85, metal AM 0.9) so verdicts agree; if they don't, find out why before shipping either.
- **Flow:** a CFD tool. **Renders:** Blender or your render pipeline. **Crash:** explicit FEA. **Buildings:** `bim-twin-builder`.
- **Design review of the same product:** `product-twin-builder` (part registry, exploded view, CMF, build sequence, BOM and cost, DFM gates). Its `export.py` writes a seed `twin.json` with meshes, masses and centres of gravity; start from that when one exists.
- **Heavier physics, FEA, CFD, sensors:** `references/heavy-tier.md`.

## 7. Safety and honesty

- A twin informs a decision; it does not certify anything. For anything that carries people, stores energy (springs, pressure, batteries, EV high voltage), lifts loads overhead, or burns fuel, the report header says physical testing and a qualified engineer's sign-off are still required, and no verdict is phrased as "safe".
- Units and provenance go everywhere a number appears.
- When an assumed input decides a verdict, say so in the report's first line, not a footnote.
- Beam-theory stress ignores holes, fillets, welds and local buckling. Say so on structural cards, and use `yield_welded` within about 25 mm of a weld on 6061.

## 8. Twin-to-physical loop

When a prototype exists:
- Log measurements into `twin.json` with `src: "measured"` and the date: mass, deflection at a known load, temperatures, cycle times, failure loads.
- Build a correlation table (test, predicted, measured, error). Calibrate one parameter at a time (effective modulus of a printed part, joint damping, friction) and record where each calibrated value came from.
- A rung is validated only where prediction and measurement agree within the card's tolerance. Until then the report says "virtual prototype"; after, "digital twin, validated for L0 and L3" (or whichever rungs).
- Measure the cheapest things first: the assumption register, ordered by how many verdicts each item can flip.

## 9. Testing the twin itself

- `node scripts/test_frame_fem.mjs`: all 15 golden checks pass, or nothing structural ships.
- Every other solver in use passes its golden check from `references/solvers.md`.
- `validate_twin.py` passes on twin.json and the USD.
- Headless page: Playwright with `--use-gl=angle --use-angle=swiftshader`, vendored libraries, non-local requests aborted. Call `__twin.runAll()` and match the node results within 1e-6 relative; screenshot each mode; check the phone layout at 400×860.

## 10. Ship

- Load any house design-language skill and your page-design guidance (e.g. `artifact-design`) before writing the page. Publish the bench (e.g. as an artifact); send twin.json, twin.usda (plus .usdc when large), the mass report and results CSV as files.
- The reply's first line answers the decision, e.g. "Order 30×30×2: 25×25×2 deflects 4.0 mm against a 3 mm limit." Then one line of validation (golden checks, validator), then one next step, usually the cheapest measurement that would settle a MARGINAL.
- If a written report is wanted, produce it as a document.
