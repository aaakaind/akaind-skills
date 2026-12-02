# Solvers for the browser bench

Read this when building a rung. Each section gives the method, the code pattern, and the golden check the solver must pass before its numbers reach a test card. Run golden checks in node in the workspace, and again headless in the built page.

Contents: L0 mass · L1 kinematics · L2 dynamics (Rapier) · L3 structural · L4 thermal · L5 systems · L6 sensors · Campaign maths · Colour maps

## L0 Packaging and mass

- Mass properties come from `scripts/twin_to_usd.py --report mass.json` (analytic for primitives, divergence theorem for STL). The bench reads the report rather than recomputing.
- Fit and clearance: three.js `Box3` for coarse checks; oriented boxes or sampled surface points for anything rotated.
- Golden: box `I = m(b²+c²)/12` per axis; a closed tube mesh must match the analytic tube to < 1e-5 (verified 3e-7).

## L1 Kinematics

- Forward kinematics: compose joint transforms from the root, `T = T_parent · T_joint(q) · T_offset`. Use `THREE.Matrix4` in the bench.
- Sweeps: step each joint across its limits (1° or 1 mm), record minimum clearance between every non-adjacent part pair, and flag the worst pose. `scripts/example_bench_run.mjs` has a sampled-edge clearance sweep.
- Golden: planar 2-link arm tip at `x = L1 cos q1 + L2 cos(q1+q2)`, `y = L1 sin q1 + L2 sin(q1+q2)`.

## L2 Rigid-body dynamics (Rapier)

```js
import RAPIER from 'https://cdn.jsdelivr.net/npm/@dimforge/rapier3d-compat@0.21.0/+esm';
await RAPIER.init();
const world = new RAPIER.World({ x: 0, y: 0, z: -9.81 });   // Z-up to match twin.json and USD
world.timestep = 1 / 600;                                  // small steps for accuracy; render every Nth
const body = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(x, y, z));
world.createCollider(RAPIER.ColliderDesc.cuboid(hx, hy, hz).setDensity(rho), body);   // SI in, kg out
const j = world.createImpulseJoint(RAPIER.JointData.revolute(anchorA, anchorB, axis), bodyA, bodyB, true);
j.setLimits(lo, hi);                                       // radians; call AFTER creating the joint
j.configureMotorModel(RAPIER.MotorModel.ForceBased);       // stiffness in N m/rad, damping in N m s/rad
j.configureMotorPosition(target, stiffness, damping);
```

Verified with 0.21.0: setting `limits` on the JointData before creation is ignored, and the default motor model is acceleration-based, so stiffness has no physical unit until you switch to `ForceBased`.

- To match measured mass, set collider density from the part's measured mass ÷ collider volume, or use `setMassProperties`.
- Golden checks (all verified against Rapier 0.21.0):
  - Box resting on ground settles at half its height; mass = ρV.
  - Pendulum released horizontally, L = 1 m, g = 9.81: period 2.3678 s (large-amplitude, `T = 4K(sin(θ0/2))·√(L/g)`), measured 2.367 s at 1/600 s steps.
  - Revolute limit ±0.5 rad holds at 0.500.
  - Force-based position motor sag ≈ m·g·r / stiffness (4.32 kg, r = 0.5 m, k = 2000: 0.0106 rad expected, 0.0112 measured).

## L3 Structural

`assets/frame-fem.js` covers beams, frames and trusses (3D, 6 DOF per node, consistent UDL loads, Euler buckling, beam-theory stress sampled along each member). `scripts/test_frame_fem.mjs` holds 15 golden checks; all pass to machine precision.

- Model the load path, not the CAD. A bracket is a few members; a chassis is a frame. Split members into 4+ elements where mid-span results or buckling matter (`subdivide`).
- Supports are the biggest modelling choice. State them on the test card ("hinge locked in bending, free in yaw"). A free rotation with nothing resisting it throws the mechanism error; that is a modelling question, not a bug.
- Section conventions: local x runs i→j, local z follows global Z for non-vertical members, `b` along local y, `h` along local z. `twin_to_usd.py` uses the same rule (`section_axes`), so a rectTube part maps straight onto `sections.rectTube(b, h, t)`.
- Allowable stress = yield × process knock-down (`materials.json → knockdowns`: fdm 0.6, sla 0.85, metal_am 0.9). For welded 6061-T6 use `yield_welded` (103 MPa) anywhere within ~25 mm of a weld.
- Plates and shells are outside the frame solver. Use closed forms for early checks, e.g. clamped circular plate under uniform pressure: `w_max = q a⁴ / (64 D)`, `D = E h³ / (12(1−ν²))`. Anything with holes, fillets, contact or real 3D stress goes to the heavy tier (scikit-fem/gmsh or CalculiX).
- Fatigue (estimate only): steel endurance ≈ 0.5 × UTS before surface, size and reliability factors; aluminium has no endurance limit, so use S–N data at the design life. Always mark fatigue verdicts MARGINAL unless backed by data.
- Bolted joints: preload `F = T / (K d)`, K ≈ 0.2 for dry steel (assumed).

## L4 Thermal (lumped RC network)

- Nodes with capacity `C = m·cp`; links with resistance: conduction `R = L/(kA)`, convection `R = 1/(hA)`, radiation linearised `h_r = 4εσT³`.
- Typical h (assumed): still air 5–10 W/m²K, fan-forced 25–100, water 500+.
- Integrate with implicit Euler (stable at large steps): solve `(C/Δt + G)·T_new = C/Δt·T_old + Q`.
- Golden: one node, `T(t) = T∞ + (T0 − T∞) e^(−t/RC)`; steady state `ΔT = Q·R`. Two nodes in series must match the hand-solved steady state.
- Air and fluid flow (fans, ducts, aero, smoker draft) go to a CFD tool (OpenFOAM in the heavy tier) if the decision needs it.

## L5 Systems

- Power budget table: each load's continuous and peak draw, duty cycle, supply margin, battery runtime `Wh / average W`.
- DC motor: `V = R i + L di/dt + Ke ω`, `J dω/dt = Kt i − b ω − τ_load`. Golden: no-load speed `V/Ke` and mechanical time constant `R J / (Kt Ke)` for small L.
- Control: discrete PID at the firmware's real loop rate, with output saturation and integrator clamp. Firmware-in-the-loop: port the control function to JS (or compile C to WASM) and run it against the plant model each step.
- Vehicle electronics (OBD, CAN): replay logged frames into the model rather than inventing signals.

## L6 Sensors

- Browser: camera coverage and field-of-view checks with three.js cameras set from real intrinsics (`fov = 2·atan(sensor_height / (2·focal))`), occlusion by raycasting, lidar as a ray fan.
- Real sensor physics (noise models, RTX lidar, synthetic training data) is heavy tier: Omniverse RTX sensor simulation or Isaac Sim.

## Campaign maths

```js
// Seeded PRNG so every run repeats exactly.
const mulberry32 = (a) => () => {
  let t = (a += 0x6D2B79F5);
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
const normal = (rnd) => Math.sqrt(-2 * Math.log(1 - rnd())) * Math.cos(2 * Math.PI * rnd());
```

- One-at-a-time sensitivity: move each assumed input to both ends of its `range` (default ±25 % when no range is given), rerun, record which verdicts flip. This drives the MARGINAL rule.
- Tolerance Monte Carlo: sample toleranced dimensions as normal with σ = tol/3, n = 1,000+, report P(fail) with a Wilson 95 % interval. Run in a Web Worker.
- Variant compare: run the full campaign per variant and show a verdict matrix (tests × variants) with the governing margin in each cell.

## Colour maps

- Use a perceptual sequential map (viridis-like) for stress, temperature and displacement, with a legend stating units, min, max and the deformation scale factor (e.g. "×50").
- Show the allowable as a marked tick on the legend so red means "over the limit", not "highest value on screen".
