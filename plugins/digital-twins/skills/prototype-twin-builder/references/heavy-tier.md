# Heavy tier: workspace CPU and a GPU workstation

Read this when a test card needs more than the browser bench: contact-rich dynamics, real 3D stress (holes, fillets, plates, contact), flow, sensor physics, or large sweeps. The browser bench stays the front end; heavy runs feed it result CSVs.

Every tool here moves fast. Before writing install or run commands for the person, look up the current docs (Context7 or the web). Never paste commands from memory.

## Where things run

| Need | Claude's workspace (CPU, now) | A GPU workstation (e.g. a desktop with a 16 GB RTX-class card) |
|---|---|---|
| 3D solid FEA, plates, contact | scikit-fem + meshio (pip-installable, CPU only) | CalculiX, FEniCSx; GPU solvers if needed |
| Meshing | scikit-fem built-in meshes; meshio for import. pip `gmsh` installs but needs `libGLU.so.1`, which minimal sandboxes often lack | gmsh |
| Articulated / contact dynamics | MuJoCo (`pip install mujoco`) | Isaac Sim / Isaac Lab, Newton, PhysX |
| Flow, aero, draft | none beyond hand calcs | OpenFOAM (Linux or WSL2) |
| Sensor physics, synthetic data | none | Omniverse RTX sensor simulation, Isaac Sim |
| AI surrogate of a slow solver | none | PhysicsNeMo |
| Crash | none | explicit FEA (e.g. OpenRadioss, LS-DYNA) |

Know the workstation's VRAM (16 GB is a common ceiling). Large Isaac Sim scenes or big Warp/Newton batches can exceed it; check each tool's requirements.

## Omniverse building blocks (as listed on NVIDIA's developer pages, late 2026)

Named so the skill can point at them. Look up current usage before relying on any of them.

- **Scene and assets:** OpenUSD; `ovstage` (shared scene layer), `ovstorage` (asset sync), `usd-exchange`, `usd-optimize`, `usd-validation-nvidia`, `usd-search`.
- **Getting into USD:** `usd-convert-asset`, `urdf-usd-converter`, `mujoco-usd-converter`, `usd-convert-gsplat`; agent skill "CAD to SimReady"; `usd-agents` for assigning physics, materials and textures.
- **Simulation-ready spec:** SimReady Foundation (capabilities such as Units, Rigid Bodies and Colliders, Collider Approximations, Joints and Articulations, Physics Materials, Semantic Labels; versioned features and profiles), validated with the Omniverse Asset Validator.
- **Physics:** `ovphysx` (USD-native physics), PhysX, Newton (open source, built on NVIDIA Warp and OpenUSD), Warp (`pip install warp-lang`), PhysicsNeMo.
- **Rendering and sensors:** `ovrtx` (RTX rendering and sensor simulation), `ovstream`, `ovui` (review apps, CI screenshot checks).
- **Blueprints worth reading:** "Digital Twin for Interactive Fluid Simulation"; "Agent Skills for Synthetic Data Generation".

`scripts/twin_to_usd.py` writes the standard UsdPhysics schemas these tools read: RigidBodyAPI, MassAPI, CollisionAPI with MeshCollisionAPI approximations, PhysicsMaterialAPI, Revolute/Prismatic/Fixed joints with DriveAPI, a PhysicsScene, Z-up, metres and kilograms, and `SemanticsLabelsAPI:class` labels. `scripts/validate_twin.py` is a quick subset of the SimReady checks; run the official validator on the workstation before a big Isaac Sim campaign.

## Handing a run to the workstation

1. Export `twin.usda` (and `.usdc` for large scenes) and the variant selections.
2. Write a `RUNBOOK.md` beside it: which test cards this run answers, tool and version, exact commands (from current docs), expected outputs, and what "done" looks like.
3. The run returns `results.csv` with one row per test case and metric:

```
test_id,variant,metric,value,units,solver,solver_version,mesh_or_step,notes
T-STR-003,B,peak_von_mises,48.2e6,Pa,scikit-fem,12.0.2,"h=1.5 mm, 212k tets","fillet r=3 included"
```

4. The bench imports the CSV, attaches it to the test cards with the solver noted, and recomputes verdicts. Keep the browser estimate beside the heavy result; when they disagree by more than about 20 %, investigate before trusting either.

## Mesh and step convergence

A heavy result without a convergence check is a guess. Run at least two mesh sizes (or time steps) and report the change in the governing metric. Under 5 % is fine; otherwise refine again and say so on the card.
