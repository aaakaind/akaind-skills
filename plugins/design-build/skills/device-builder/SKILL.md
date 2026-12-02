---
name: device-builder
description: "Builds a complete electronic device end to end as real files: brief, system architecture and power budget, verified-part BOM, schematic-as-code with ERC, KiCad PCB with DRC and fab outputs, firmware that builds, on-device UI with an HTML simulator, parametric enclosure with interference check, a 3D assembly viewer, and a validation and cost report. Use when asked to design or build a gadget, device, instrument, controller, sensor box or any custom electronics product, or any single stage of one (\"just the PCB\", \"just the case\", \"pick the parts\")."
---

# Device Builder — full-stack device build

Takes a device idea to a buildable package: every stage produces a real file, not a description. It uses the **industrial-designer** skill (same pack) for the physical and system thinking; load it with the Skill tool before Stage 1. If a UI design skill is installed, use it for every screen as well.

Default user: the person asking (e.g. an internal bench tool for their own studio) unless the request names another.

## Non-negotiables

- **Real parts only.** Every component has a manufacturer part number verified by web search for current stock and lifecycle (Active, not NRND/EOL) at a real distributor (e.g. LCSC, DigiKey, Mouser). No invented MPNs.
- **The board drives the case, the case constrains the board.** Board outline, mounting holes and connector positions live in one shared `params.py`; schematic, PCB and enclosure scripts all import it.
- **Pre-certified radio modules** (e.g. ESP32-S3-WROOM, nRF52840 modules) over chip-down RF, unless the user asks otherwise. It keeps FCC/ISED/CE realistic.
- **Every stage ends with a check that runs**: ERC, DRC, interference check, firmware build, screenshot. Report failures honestly; never mark a stage done on a failing check.
- **Bounded polish**: build fully, verify once, fix in one batch, confirm once. Don't loop on cosmetic tweaks.

## Default aesthetic (a preset; override on request)

Use the person's house design language if they have one. Otherwise this preset works well for instruments and bench tools — Charles & Ray Eames warmth and honesty of material, crossed with brutalist mass and avant-garde form:
- Exposed structure: visible fasteners, a single honest parting line, the PCB or a window onto it shown rather than hidden.
- Material: bead-blasted aluminium or dense matte polymer + one warm natural accent (moulded ply, walnut, cork, or an Eames-palette colour block: ochre, red-orange, olive, off-white).
- Form: one strong primitive (slab, cylinder, wedge), generous radii only where the hand touches, hard edges elsewhere.
- UI: high-contrast, mono or grotesk type (use the person's brand typefaces when the target supports custom fonts), instrument-like, no decorative gradients.

The industrial-designer skill normally asks for aesthetic direction first; a stated preset answers it. Ask only if the user signals a different direction.

Every brief includes a **trend read**: which device-design elements are falling out of trend and why, and what is emerging, so the design lands with early adopters.

## Pipeline

Create a task list with one item per stage. Work in `device-<slug>/`.

### 1. Brief
Industrial-designer brief format: Problem (one sentence), User, Constraints (process, budget tier, volume, environment), Aesthetic, Success Criteria, Out of Scope, plus the trend read. Generate 2–3 genuinely different concept directions, recommend one. Ask the user to pick only if they are present and the choice is expensive; otherwise state the pick and continue.
Output: `01-brief.md`

### 2. System architecture
Block diagram (MCU, power path, sensors, display, inputs, comms, storage, debug). Power budget table (active/sleep current per block, battery life or supply sizing). Interface map (which bus, which pins).
Output: `02-architecture.md`, `params.py` (board size, hole positions, connector edges, display cutout, button positions, wall thickness).

### 3. Components & BOM
Search for each part; record MPN, manufacturer, distributor part #, package, qty, unit cost at 10 and 100, stock, one alternate. Prefer your assembler's stocked/basic parts for passives (e.g. JLCPCB Basic parts). Mandatory supporting parts: decoupling per datasheet, USB ESD (e.g. USBLC6-2), reverse-polarity / input protection, test points, SWD/UART header or USB-JTAG.
Output: `03-bom.csv`, cost roll-up in `03-bom.md`.

### 4. Schematic
Write the circuit as code (e.g. SKiDL, `pip install skidl`), generating a KiCad netlist. Follow each IC datasheet reference circuit; cite the datasheet section in a comment. Run ERC; zero errors.
Output: `hw/schematic.py`, `hw/<device>.net`, ERC log, and a rendered schematic SVG/PDF (KiCad if available, otherwise a clean block-level SVG labelled as such).

### 5. PCB
KiCad 8/9 project. Check for `kicad-cli` (install KiCad if allowed); if KiCad cannot be installed, generate the board with a Python KiCad file writer and say DRC was not run.
- Outline, holes, connector positions from `params.py`.
- 2-layer default, 4-layer for USB HS / dense RF / >40 nets on small boards. Use your fab's default stackup and rules (typical low-cost fab minimum 0.127 mm track/space; design at 0.2 mm).
- Placement: connectors on edges, decoupling within 2 mm of pins, RF module antenna over board edge with keepout, ground pour both sides, stitched.
- Routing: autoroute (e.g. Freerouting via DSN/SES export), then hand-fix power and USB pairs (90 Ω diff).
- `kicad-cli pcb drc`; zero errors.
- Fab outputs: Gerbers, drill, pick-and-place CSV, assembler-format BOM, STEP of the populated board.
Output: `hw/pcb/` + `hw/fab/<device>-fab.zip` + top/bottom renders.

### 6. Firmware
PlatformIO (Arduino or ESP-IDF framework) or Zephyr for nRF, or the toolchain the person already uses. Pin map generated from the schematic net names, not retyped. Board bring-up test (blink, each peripheral probe, current measurement mode), then the app. UI on a small-display library (e.g. LVGL) for screens. Build it; zero errors.
Output: `fw/` (builds with one command, e.g. `pio run`).

### 7. UI
Design at the exact display resolution and pixel density. Tokens (colour, type scale, spacing, motion) in one file shared by the firmware UI theme and the HTML simulator. Cover every state: boot, idle, active, error, low battery, charging, no connection, OTA update. Physical inputs map 1:1 to on-screen affordances (knob = focus ring, long-press = back).
Build an HTML simulator of the screen at 1:1 with keyboard/mouse standing in for the physical inputs, and publish it (e.g. as an artifact). If a companion app is in scope, it follows the same tokens.
Output: `ui/tokens.json`, `ui/simulator.html`, `fw/ui/` screens.

### 8. Enclosure
Parametric CAD as code (e.g. CadQuery, `pip install cadquery`), driven entirely from `params.py`. Design for the stated process:
- FDM: ≥2 mm walls, no supports on cosmetic faces, heat-set insert bosses (M2.5/M3), 0.2 mm clearance.
- SLA / MJF: 1.5 mm walls, 0.1–0.15 mm clearance.
- CNC aluminium: tool-radius-aware inside corners, 1.5 mm min wall, one setup per half where possible.
- Injection: 1–2° draft, uniform 1.5–2.5 mm walls, ribs ≤60% wall, snap fits with calculated strain.
Include: PCB bosses at hole positions, connector cutouts with 0.3 mm margin, display window, button plungers or knob shaft, light pipes, vents if power > 1 W, gasket groove if outdoor.
Run an interference check between the populated-board STEP and the case solids; report any overlap volume.
Output: `mech/case.py`, `mech/*.step`, `mech/*.stl`, `mech/drawings/` (dimensioned 2D views as SVG/PDF).

### 9. 3D model & viewer
Assemble case + board + knob/buttons into one GLB (e.g. STEP via CadQuery → STL → trimesh → GLB; colour by CMF). Publish a browser viewer (e.g. Three.js): orbit, exploded view slider, part list with click-to-highlight, section plane, CMF toggle.
Output: `mech/<device>-assembly.glb`, viewer page.

### 10. Validation
- Industrial-designer feasibility scorecard (appearance, safety, function, serviceability, budget, production, market) with go/no-go.
- Check summary: ERC, DRC, interference, firmware build, UI states screenshot pass.
- Cost: BOM + PCB/PCBA + enclosure at 1, 10, 100 units.
- Compliance notes: module certifications inherited, what still needs testing (unintentional radiator, battery UN38.3 shipping if Li-ion).
- Open risks, ranked.
Output: `10-validation.md`.

### 11. Package
`README.md` (what it is, build steps, flashing, assembly order with fastener list), folder tree below, license header per the project's chosen license when releasing publicly. Deliver: viewer + simulator as published pages, the build summary as a document, and `device-<slug>.zip` as a file.

```
device-<slug>/
  01-brief.md  02-architecture.md  03-bom.csv  03-bom.md  10-validation.md  README.md
  params.py
  hw/   schematic.py  <device>.net  pcb/  fab/
  fw/   platformio.ini  src/  ui/
  ui/   tokens.json  simulator.html
  mech/ case.py  *.step  *.stl  drawings/  <device>-assembly.glb
```

## Scope control

If the user asks for one stage only ("just the case", "just the PCB"), run that stage plus the stages it depends on in minimal form (always `params.py`). If a tool cannot be installed in the workspace, say which stage it blocks and deliver everything else.
