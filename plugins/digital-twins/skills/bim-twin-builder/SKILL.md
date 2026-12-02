---
name: bim-twin-builder
description: "Builds or extends a walkable BIM digital twin of a building or facility as a single-page three.js artifact: IFC-classed element registry, MEP as connected systems, an operations simulator, 4D/5D construction sequencing and cost, IFC import and OpenUSD export. Use whenever asked for a building, campus, hospital, plant, shop, HQ or facility model, a BIM or facility twin, an MEP or systems walkthrough, construction sequencing, or to open a building in Omniverse or Isaac Sim, even if BIM is never mentioned. For simulating a product or machine use prototype-twin-builder; for design review, CMF, BOM and build sequence of a product use product-twin-builder."
---

# BIM Twin Builder

Use this to build or extend a browser BIM "digital twin" of a building (hospital, plant, office, school, workshop, campus). It runs in one HTML artifact with no backend. A representative reference build: a 3-storey general hospital, ~3,700 elements, with MEP, simulator and 4D/5D. Its numbers below are the scale to plan for.

If the person has a house design language or brand skill, load it and apply it. Either way, define every colour as a CSS token with light and dark themes.

Products belong to two sibling skills: `product-twin-builder` for design review (part registry, exploded view, CMF, build sequence, BOM and cost, DFM gates) and `prototype-twin-builder` for simulating machines, vehicles and mechanisms. The two share the batcher, test harness and OpenUSD conventions, so a machine twin can be placed inside a building twin (§9).

## 0. Intake

Settle these before writing code. Ask once if the person is present; if not, assume, and list the assumptions at the top of the reply.

- **Building**: type and use, storeys, rough footprint or GFA.
- **Location**: city or lat/long. It drives the sun path, the simulator's climate defaults, and which code to cite (the national and local building and electrical codes for that jurisdiction).
- **Scope**: architecture only, plus structure, plus MEP, plus simulator, plus 4D/5D. Each layer is real work; ship fewer layers well rather than all of them thin.
- **Source material**: an `.ifc` file (import it, §9), plans or sketches, photos, or nothing (author procedurally).
- **Purpose**: operations training, design review, construction sequencing, or a client pitch. Purpose decides which mode gets the polish.

## 1. Project layout

```
src/shell.html                 CSS tokens, markup, panels (no <html>/<head>/<body>: the artifact adds them)
src/01-core.js                 helpers, LEVELS, CATS (IFC class, UniFormat, colour), element registry E(), batcher
src/02-materials.js            procedural canvas textures, MAT{} via std()
src/03-building.js             rooms, walls, doors, structure, stairs, elevators
src/04-furnish.js              furniture, equipment, roof, site
src/05-*.js                    domain extras (e.g. anatomy lab)
src/06-app.js                  renderer, modes, picking, walk physics, tour, animate loop
src/07-ui.js                   panels, properties, schedules, inputs
src/08-mep.js ... 084-*.js     MEP registry, floors, rooms, core, central plant
src/09-sim.js 091 092 095      simulator, systems view, 4D/5D, systems UI
src/097-usd.js                 OpenUSD / CSV / JSON export (§9)
src/098-validate.js            validation gates (§7)
src/099-boot.js                boot() and window.__twin debug handle (always last)
build.py                       concatenate sorted src/0*.js into one IIFE: dist/x.html, or test.html with local libs
scripts/check_usd.py           (bundled with this skill) checks an exported .usda, converts to .usdc
```

- File names sort lexically: `08-` comes before `081-`, and `099-boot.js` runs last.
- three.js r128 is pinned on purpose. The build concatenates into one IIFE that uses the UMD global `THREE`, and three.js dropped UMD builds in r160. Moving to ES modules is a migration (import map, `three/addons/` controls, colour-management renames), not a drive-by edit. Extend this codebase on r128; start new standalone twins on modules.
- Load the r128 UMD build from cdnjs and OrbitControls from `cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js`.
- The test build points at `/node_modules`. Serve it with `python3 -m http.server`, restarted from a `srv.sh` that checks with curl first.

## 2. Core patterns that scale

**Batcher.** All static geometry goes into buckets keyed `lvl|cat|mat`, one mesh each. That keeps it to roughly 800 draw calls for 700k triangles.
- `E({cat, name, family, type, props, ifc, uf, sys, equip, guid})` returns an element id. Keep a supplied IFC GlobalId in `guid`; generate one otherwise.
- `box()`, `geo()`, `cylBetween()` append triangles and record an `eid` per triangle in `b.triA`.
- Picking reads `b.triA[faceIndex]`.
- Hiding an element zeroes its vertex range.

**BIM data.**
- Every category has an IFC class and a UniFormat code.
- An element can override them with `el.ifc` and `el.uf`.
- The properties panel shows instance properties, identity data (GUID, IFC class, level, UniFormat), System, live simulator rows, and 4D/5D rows.

**Modes.**
- Model: level stack, layers, sections, x-ray, exploded levels, schedules (rooms, quantity take-off, equipment).
- Walk: collision grid, surfaces, auto doors, elevators, minimap.
- Tour.
- Domain lab.
- Systems.

## 3. MEP as connected systems

- Define `SYS` with name, family, colour, `IfcDistributionSystemEnum`, flow direction (+1 supply, -1 return) and real-finish material.
- Draw every run from its source outward with `pipeRun` / `ductRun` / `vRun`. Each segment is registered in `FLOW[sys]` with `d0` (distance from the source), so overlays can animate it and the validator can prove it connects.
- Fix a plenum layout table before routing: z offset and height for each main (RA, EA, SA, hydronic, trays, sprinkler, gas, domestic water). Risers get fixed x/z.
- Split vertical runs per storey so levels hide and explode cleanly.
- Register equipment (`eqReg(tag, eid, kind, pos)`) and HVAC zones (VAV per room with qmin, qmax and reheat), plus panels, fire alarm devices and Wi-Fi access points.
- Check clashes with a bounding-box query. Ceilings are 2.7–3.0 m, but any room above 3.0 m (a lobby at 3.3 m) needs its branch duct and VAV lifted above the ceiling. The clash gate (§7) catches this; still walk the lobby and corridors looking up before shipping.

## 4. Systems view (the operations twin)

**Ghost architecture.** Swap non-MEP meshes to shared transparent `MeshBasicMaterial`s (wall ~0.09, slab ~0.14, glass 0.05, ground 0.55 opacity). Keep the original in `userData.mat0`.
- Hide ceilings, furniture, equipment, floors and doors.
- Turn off sun shadows.
- Exclude ghosted meshes from picking.
- Dim the ghost colours at night.

**Flow overlays.** Build one `ShaderMaterial` mesh per (system, level) with a per-vertex `aD` attribute. The bands move as `fract(vD/period - uT)`. Advance `uT` by visual speed × rate × direction. Set `uOn` per level from the simulator.

**Heat maps.** Use one vertex-coloured quad per zone (temperature, pressure, occupancy, airflow). Convert colour stops to linear.

**Lighting from the simulator.**
- Compute sun position from latitude, day and hour. The sky gradient, exposure and fog follow it.
- Scale `envMapIntensity` with daylight, otherwise nights look lit by the IBL.
- Lamp materials take emissive intensity and a colour drop from branch power.

**Effects.** Use point sprites through a small `ShaderMaterial` with per-particle size and alpha: smoke, flame, sprinkler spray, generator exhaust.
- Reuse an existing `PointLight` for the fire glow. Adding a light recompiles every shader.

**Equipment tags.** Draw HTML labels with status dots, avoid overlaps, and cap the count at about 46.

## 5. Simulator (indicative, for teaching cause and effect)

- **Zones:** lumped thermal model per zone with gains from lights, equipment, people, solar and envelope UA, and implicit integration.
- **Air:** VAV between qmin and qmax with reheat. AHU mixing with energy recovery.
- **Plant:** chiller staging with COP vs outdoor temperature, boilers, pumps, domestic hot water, medical gases, network clients.
- **Power:** utility, generators, then ATS-V / ATS-D / ATS-C. Vital ≤ 10 s, delayed vital at 30 s, conditional at 60 s if capacity allows. Retransfer after 5 min, cooldown after 10 min. These timings are a typical healthcare essential-electrical-system pattern; cite the governing standard for the jurisdiction (e.g. CSA Z32 in Canada, NFPA 99/110 in the US) and adjust.
- **Scenarios:** power failure, fire on an upper floor (smoke control, elevator recall, sprinkler, fire pump), chiller trip (use a 300 s anti-recycle timer so the effect shows), backbone fibre cut with a diverse path.
- **History** every 5 sim-minutes for sparklines.

**Provenance.** Keep every simulator constant (U-values, gains, COP curves, ATS timings, flow rates) in one `ASSUME` table with a `src` field: `code` (with clause), `datasheet`, `handbook`, or `assumed`. The properties panel and dashboard show the tag next to each value. People make real decisions from these screens, so a number nobody sourced must look like an assumption, the same rule as cost in §6.

The dashboard shows:
- KPIs.
- Branch bar.
- Sparklines.
- SVG one-line, network and air diagrams. Colour them through CSS variables via `style=`, not attributes.
- Event log.

## 6. 4D / 5D

**Activity table.** Each activity has an id, name, start, duration and UniFormat group.
- Map each element to an activity and a sub-window by category and level.
- Treat existing topography as always present.

**Per-vertex install days.** Store `aDay = (start, finish)` per vertex, with an x-position sweep so long slabs "pour" west to east.
- Patch every batch material once, lazily, through `onBeforeCompile`: discard if `vDay.x > uDay`, tint ochre while `uDay < vDay.y`.
- Use shared uniform objects and `customProgramCacheKey`.
- Give all batch meshes a patched `MeshDepthMaterial` (RGBA packing) as `customDepthMaterial`.
- Doors, elevator cars and lab models turn on by date.

**Cost.** Use indicative category shares normalised to 90 %, plus 8 % general requirements and 2 % site prep.
- Distribute each category's cost by an element quantity proxy (largest dimension plus half the middle one).
- Build daily spend, then a cumulative S-curve.
- The rate is an editable $/m² assumption, labelled as such. Never present it as a sourced figure.

The UI shows a date slider with play, a Gantt with a today marker, active activities, the S-curve, a UniFormat budget-vs-to-date table, and 4D rows in properties.

## 7. Validation gates

Write `validate()` in `098-validate.js`. It returns a list of failures; the test build calls it at boot and the harness fails on any entry. These problems are invisible until someone walks the model (the lobby duct clash in the reference build is the example), so the machine checks them every build.

- **Registry:** every element has a unique GUID, an IFC class, a UniFormat code and a level.
- **Systems:** every `FLOW` segment's `d0` increases away from its source and every segment connects back to one; every occupied room has a VAV zone; every equipment tag resolves to an element.
- **Clashes:** zero hard clashes between MEP and structure, and between MEP and ceilings.
- **Budget:** boot draw calls about 1,000 or fewer, with the triangle count reported. A phone has to walk it.
- **Theme:** every colour JS reads comes from a CSS token defined in both light and dark.
- **4D/5D:** every element maps to an activity, and the S-curve ends at 100 %.
- **Provenance:** every `ASSUME` entry has a `src`.

## 8. Testing (headless, swiftshader)

- Use a Playwright harness with `--use-gl=angle --use-angle=swiftshader`. Route-abort non-localhost requests, wait for `#loading` to hide, then run step files that call `window.__twin`.
- Run `window.__twin.validate()` first and stop on failures.
- Expose `stopCam()`. Camera animations run on frame dt, so they barely move headless.
- Check boot draw calls and triangle count.
- Systems mode: home view, single-level isolate, heat map, each scenario (advance with `simStep(1)` loops and `updateFx`), night in solid and ghost.
- Construct mode at several dates.
- Property panels.
- Regression of model, walk (look up in tall rooms) and lab.
- Phone at 400×860 with `is_mobile`. Emulate reduced motion so CSS sheets finish transitioning.
- Export one level to USDA from the harness and run `python3 scripts/check_usd.py` on it.
- Syntax-check the built bundle with `new Function(...)` in node.

## 9. Interchange: IFC in, OpenUSD out

**IFC import.** When the person supplies an `.ifc`, import it rather than redrawing it by hand.
- Load web-ifc's IIFE build, `https://cdn.jsdelivr.net/npm/web-ifc@0.0.78/web-ifc-api-iife.js` (global `WebIFC`), and call `SetWasmPath('https://cdn.jsdelivr.net/npm/web-ifc@0.0.78/', true)` before `Init()`.
- Open the model, stream geometry with `StreamAllMeshes`, and feed each placed mesh into the batcher through `E()` with the file's GlobalId, IFC class and storey.
- Keep the file's GUIDs. They are the link back to the architect's model, and a re-export must round-trip them.
- web-ifc is pre-1.0 and its API moves; check its current docs before relying on a detail.

**OpenUSD export.** OpenUSD is what Omniverse, Isaac Sim, usdview and Blender open, and it is how `prototype-twin-builder` drops a machine into this building. `097-usd.js` writes USDA text:
- Stage metadata `metersPerUnit = 1`, `upAxis = "Y"` (three.js is Y-up), `defaultPrim = "Building"`.
- One `Mesh` per batch bucket at `/Building/<Level>/<cat>_<mat>` with points, `faceVertexCounts`, `faceVertexIndices`, `displayColor`, and a uniform `int[] primvars:eid`, so every face maps back to its element.
- An element catalog at `/Building/Elements/E_<id>` with custom attributes and OpenUSD semantics labels, which Omniverse tools read for labelling:

```usda
def "E_1042" (
    prepend apiSchemas = ["SemanticsLabelsAPI:ifc"]
)
{
    custom token ifc:class = "IfcWall"
    custom string ifc:globalId = "2O2Fr$t4X7Zf8NOew3FLOH"
    custom token uniformat = "B2010"
    custom token level = "L2"
    custom token system = ""
    token[] semantics:labels:ifc = ["IfcWall"]
}
```

- Offer export by level or category. A whole hospital as USDA runs to tens of MB; convert it to binary in the workspace with `python3 scripts/check_usd.py in.usda --to-usdc`.
- Run `scripts/check_usd.py` on every export before handing it over. It checks units, up-axis, defaultPrim, `eid` coverage and labels, and prints prim counts.

Also export the schedules (rooms, quantity take-off, equipment) as CSV and the raw registry as JSON.

## 10. Ship

- Load your page-design guidance (e.g. the `artifact-design` skill) before publishing.
- Run `python3 build.py`, then publish `dist/x.html` to the same artifact URL. For an artifact from an earlier conversation, read it with the Artifact tool first and publish with its URL.
- Reply with one line on what changed, one line of validation results (gates passed, draw calls, triangles), and one next step.
- Cite sources for code claims (standard and clause).
