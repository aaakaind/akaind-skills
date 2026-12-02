// Golden checks for assets/frame-fem.js against closed-form beam theory.
// Run: node scripts/test_frame_fem.mjs   (exit 1 on any failure)
// Every solver the bench uses needs checks like these; a twin is only as good as its solver.
import { solveFrame, sections, subdivide } from '../assets/frame-fem.js';

const E = 68.9e9, G = 26e9;                   // 6061-T6, handbook
const results = [];
function check(name, got, want, tol = 0.01) {
  const err = Math.abs(got - want) / Math.abs(want);
  results.push({ name, got, want, err, ok: err <= tol });
}
const FIX = [1, 1, 1, 1, 1, 1], PIN = [1, 1, 1, 0, 0, 0];

// 1. Cantilever, tip load in -Z: δ = PL³/3EI, root moment PL, σ = PL·c/I
{
  const sec = sections.rectTube(0.025, 0.025, 0.002), L = 0.6, P = 50;
  const r = solveFrame({
    nodes: [{ id: 'A', x: 0, y: 0, z: 0, fix: FIX }, { id: 'B', x: L, y: 0, z: 0 }],
    members: [{ id: 'arm', i: 'A', j: 'B', E, G, sec, yield: 276e6 }],
    loads: [{ node: 'B', F: [0, 0, -P] }],
  });
  check('cantilever tip deflection PL^3/3EI', -r.disp.B[2], (P * L ** 3) / (3 * E * sec.Iy));
  check('cantilever root moment PL', Math.abs(r.reactions.A[4]), P * L);
  check('cantilever peak stress PLc/I', r.members.arm.peakStress, (P * L * sec.cz) / sec.Iy);
}

// 2. Same beam pointing along +Y with load in -X: exercises the local-axis transform (Iz plane)
{
  const sec = sections.rect(0.02, 0.05), L = 1.2, P = 30;
  const r = solveFrame({
    nodes: [{ id: 'A', x: 0, y: 0, z: 0, fix: FIX }, { id: 'B', x: 0, y: L, z: 0 }],
    members: [{ id: 'm', i: 'A', j: 'B', E, G, sec }],
    loads: [{ node: 'B', F: [-P, 0, 0] }],
  });
  check('rotated cantilever lateral deflection PL^3/3EIz', -r.disp.B[0], (P * L ** 3) / (3 * E * sec.Iz));
}

// 3. Axial bar: δ = PL/EA
{
  const sec = sections.circle(0.01), L = 2, P = 1000;
  const r = solveFrame({
    nodes: [{ id: 'A', x: 0, y: 0, z: 0, fix: FIX }, { id: 'B', x: 0, y: 0, z: L }],
    members: [{ id: 'm', i: 'A', j: 'B', E, G, sec }],
    loads: [{ node: 'B', F: [0, 0, P] }],
  });
  check('axial bar PL/EA (vertical member)', r.disp.B[2], (P * L) / (E * sec.A));
  check('axial force reported as tension', r.members.m.axial, P);
}

// 4. Torsion: θ = TL/GJ
{
  const sec = sections.tube(0.03, 0.002), L = 1, T = 20;
  const r = solveFrame({
    nodes: [{ id: 'A', x: 0, y: 0, z: 0, fix: FIX }, { id: 'B', x: L, y: 0, z: 0 }],
    members: [{ id: 'm', i: 'A', j: 'B', E, G, sec }],
    loads: [{ node: 'B', M: [T, 0, 0] }],
  });
  check('torsion TL/GJ', r.disp.B[3], (T * L) / (G * sec.J));
}

// 5. Simply supported, UDL: mid-span δ = 5wL⁴/384EI, M_max = wL²/8 (2 elements)
{
  const sec = sections.rectTube(0.04, 0.04, 0.003), L = 2, w = 400;
  const model = {
    nodes: [{ id: 'A', x: 0, y: 0, z: 0, fix: [1, 1, 1, 1, 0, 0] }, { id: 'B', x: L, y: 0, z: 0, fix: [0, 1, 1, 0, 0, 0] }],
    members: [{ id: 'm', i: 'A', j: 'B', E, G, sec, w: [0, 0, -w] }],
  };
  const ids = subdivide(model, 'm', 2);
  const r = solveFrame({ ...model, samples: 21 });
  check('simply supported UDL mid-span 5wL^4/384EI', -r.disp[ids[1]][2], (5 * w * L ** 4) / (384 * E * sec.Iy));
  check('simply supported UDL max stress (wL^2/8)c/I', r.maxStress.value, ((w * L * L) / 8) * sec.cz / sec.Iy);
}

// 6. Fixed–fixed, UDL: mid-span δ = wL⁴/384EI
{
  const sec = sections.rectTube(0.04, 0.04, 0.003), L = 2, w = 400;
  const model = {
    nodes: [{ id: 'A', x: 0, y: 0, z: 0, fix: FIX }, { id: 'B', x: L, y: 0, z: 0, fix: FIX }],
    members: [{ id: 'm', i: 'A', j: 'B', E, G, sec, w: [0, 0, -w] }],
  };
  const ids = subdivide(model, 'm', 2);
  const r = solveFrame(model);
  check('fixed-fixed UDL mid-span wL^4/384EI', -r.disp[ids[1]][2], (w * L ** 4) / (384 * E * sec.Iy));
}

// 7. Cantilever, UDL: tip δ = wL⁴/8EI (single element, consistent loads are exact at nodes)
{
  const sec = sections.rectTube(0.03, 0.03, 0.002), L = 1, w = 100;
  const r = solveFrame({
    nodes: [{ id: 'A', x: 0, y: 0, z: 0, fix: FIX }, { id: 'B', x: L, y: 0, z: 0 }],
    members: [{ id: 'm', i: 'A', j: 'B', E, G, sec, w: [0, 0, -w] }],
  });
  check('cantilever UDL tip wL^4/8EI', -r.disp.B[2], (w * L ** 4) / (8 * E * sec.Iy));
}

// 8. L-shaped space frame (bending + torsion through the transform):
//    δ = P b³/3EI + P a³/3EI + P b² a/GJ
{
  const sec = sections.tube(0.025, 0.002), a = 0.8, b = 0.5, P = 40;
  const r = solveFrame({
    nodes: [{ id: 'A', x: 0, y: 0, z: 0, fix: FIX }, { id: 'B', x: a, y: 0, z: 0 }, { id: 'C', x: a, y: b, z: 0 }],
    members: [{ id: 'ab', i: 'A', j: 'B', E, G, sec }, { id: 'bc', i: 'B', j: 'C', E, G, sec }],
    loads: [{ node: 'C', F: [0, 0, -P] }],
  });
  const I = sec.Iy, J = sec.J;
  check('L-frame tip deflection (bending + torsion)', -r.disp.C[2], (P * b ** 3) / (3 * E * I) + (P * a ** 3) / (3 * E * I) + (P * b * b * a) / (G * J));
}

// 9. Pinned 2-bar truss (equilateral): member force = P / (2 sin 60°), compression
{
  const sec = sections.circle(0.012), s = 1, h = Math.sin(Math.PI / 3), P = 1000;
  const r = solveFrame({
    nodes: [{ id: 'A', x: 0, y: 0, z: 0, fix: [1, 1, 1, 0, 0, 0] }, { id: 'B', x: s, y: 0, z: 0, fix: [1, 1, 1, 0, 0, 0] },
      { id: 'C', x: s / 2, y: 0, z: h, fix: [0, 1, 0, 0, 0, 0] }],
    members: [{ id: 'ac', i: 'A', j: 'C', E, G, sec, truss: true }, { id: 'bc', i: 'B', j: 'C', E, G, sec, truss: true }],
    loads: [{ node: 'C', F: [0, 0, -P] }],
  });
  check('truss member compression P/(2 sin60)', -r.members.ac.axial, P / (2 * Math.sin(Math.PI / 3)));
  check('Euler buckling FoS = Pcr/N', r.members.ac.bucklingFoS, ((Math.PI ** 2 * E * sec.Iy) / (s ** 2)) / (P / (2 * Math.sin(Math.PI / 3))));
}

// 10. Mechanism is reported, not silently solved
{
  let msg = '';
  try {
    solveFrame({
      nodes: [{ id: 'A', x: 0, y: 0, z: 0, fix: PIN }, { id: 'B', x: 1, y: 0, z: 0 }],
      members: [{ id: 'm', i: 'A', j: 'B', E, G, sec: sections.circle(0.01) }],
      loads: [{ node: 'B', F: [0, 0, -1] }],
    });
  } catch (e) { msg = e.message; }
  results.push({ name: 'unrestrained structure throws a readable error', got: msg ? 1 : 0, want: 1, err: msg ? 0 : 1, ok: /mechanism/.test(msg) });
}

let fail = 0;
for (const r of results) {
  if (!r.ok) fail++;
  console.log(`${r.ok ? 'PASS' : 'FAIL'}  ${r.name.padEnd(48)} got ${Number(r.got).toPrecision(6)}  want ${Number(r.want).toPrecision(6)}  err ${(r.err * 100).toFixed(3)}%`);
}
console.log(`${results.length - fail}/${results.length} golden checks passed`);
process.exit(fail ? 1 : 0);
