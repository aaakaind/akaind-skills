// frame-fem.js — 3D frame / truss finite elements for the prototype twin bench.
// Euler–Bernoulli beams, 6 DOF per node (ux uy uz rx ry rz), SI units throughout.
// ES module: works in the browser (import or inline in a Web Worker) and in node.
//
//   import { solveFrame, sections } from './frame-fem.js';
//   const r = solveFrame({ nodes, members, loads });
//
// nodes:   [{ id, x, y, z, fix?: [ux,uy,uz,rx,ry,rz] as 0/1 }]
// members: [{ id, i, j, E, G, sec, w?: [wx,wy,wz] N/m global, ref?: [x,y,z], truss?: bool, K?: number, yield?: Pa }]
//          sec = { A, Iy, Iz, J, cy, cz, round? } (use sections.*). Local x runs i→j; local z is the
//          part of `ref` (default global Z, or global X for vertical members) perpendicular to x;
//          local y = z × x. Iy resists bending in the x–z plane, Iz in the x–y plane.
// loads:   [{ node, F?: [Fx,Fy,Fz], M?: [Mx,My,Mz] }]
//
// Returns { disp, reactions, members, maxDisp, maxStress, governing } where members[id] has
// end forces (local, forces the nodes exert on the member), sampled internal forces, peak
// beam-theory stress, axial force (+ tension), Euler buckling capacity and FoS values.
// Stress is a beam-theory estimate (no stress concentrations, welds, holes, or local buckling).
// Dense solver: comfortable to ~300 nodes; run larger models in a Web Worker or the heavy tier.

const DOF = 6;

export const sections = {
  rect(b, h) {                       // solid rectangle, b along local y, h along local z
    const a = Math.max(b, h), c = Math.min(b, h);
    const J = a * c ** 3 * (1 / 3 - 0.21 * (c / a) * (1 - c ** 4 / (12 * a ** 4)));
    return { A: b * h, Iy: b * h ** 3 / 12, Iz: h * b ** 3 / 12, J, cy: b / 2, cz: h / 2 };
  },
  rectTube(b, h, t) {                // thin-walled rectangular tube (Bredt torsion)
    const bi = b - 2 * t, hi = h - 2 * t, bm = b - t, hm = h - t;
    return {
      A: b * h - bi * hi,
      Iy: (b * h ** 3 - bi * hi ** 3) / 12,
      Iz: (h * b ** 3 - hi * bi ** 3) / 12,
      J: 2 * t * bm ** 2 * hm ** 2 / (bm + hm),
      cy: b / 2, cz: h / 2,
    };
  },
  circle(d) {
    const I = Math.PI * d ** 4 / 64;
    return { A: Math.PI * d * d / 4, Iy: I, Iz: I, J: 2 * I, cy: d / 2, cz: d / 2, round: true };
  },
  tube(D, t) {                       // round tube, outer diameter D, wall t
    const d = D - 2 * t, I = Math.PI * (D ** 4 - d ** 4) / 64;
    return { A: Math.PI * (D * D - d * d) / 4, Iy: I, Iz: I, J: 2 * I, cy: D / 2, cz: D / 2, round: true };
  },
};

const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = (a) => { const l = Math.hypot(a[0], a[1], a[2]); return [a[0] / l, a[1] / l, a[2] / l]; };

function axes(pi, pj, ref) {
  const d = sub(pj, pi), L = Math.hypot(d[0], d[1], d[2]);
  if (!(L > 0)) throw new Error('zero-length member');
  const x = [d[0] / L, d[1] / L, d[2] / L];
  let r = ref || [0, 0, 1];
  if (Math.abs(dot(norm(r), x)) > 0.999) r = Math.abs(x[2]) > 0.999 ? [1, 0, 0] : [0, 0, 1];
  const rn = norm(r), k = dot(rn, x);
  const z = norm([rn[0] - k * x[0], rn[1] - k * x[1], rn[2] - k * x[2]]);
  const y = cross(z, x);
  return { L, R: [x, y, z] };        // rows = local axes in global coordinates
}

function localK(m, L) {
  const k = Array.from({ length: 12 }, () => new Float64Array(12));
  const { E, G } = m, { A, Iy, Iz, J } = m.sec;
  const s = (r, c, v) => { k[r][c] += v; if (r !== c) k[c][r] += v; };
  s(0, 0, E * A / L); s(6, 6, E * A / L); s(0, 6, -E * A / L);
  if (m.truss) return k;
  const a = 12 * E * Iz / L ** 3, b = 6 * E * Iz / L ** 2, c = 4 * E * Iz / L, d2 = 2 * E * Iz / L;
  s(1, 1, a); s(1, 5, b); s(1, 7, -a); s(1, 11, b);
  s(5, 5, c); s(5, 7, -b); s(5, 11, d2); s(7, 7, a); s(7, 11, -b); s(11, 11, c);
  const e = 12 * E * Iy / L ** 3, f = 6 * E * Iy / L ** 2, g = 4 * E * Iy / L, h = 2 * E * Iy / L;
  s(2, 2, e); s(2, 4, -f); s(2, 8, -e); s(2, 10, -f);
  s(4, 4, g); s(4, 8, f); s(4, 10, h); s(8, 8, e); s(8, 10, f); s(10, 10, g);
  s(3, 3, G * J / L); s(9, 9, G * J / L); s(3, 9, -G * J / L);
  return k;
}

// Consistent nodal loads for a uniform local load wl = [wx, wy, wz] (N/m).
function feq(wl, L, truss) {
  const f = new Float64Array(12);
  const [wx, wy, wz] = wl;
  f[0] = f[6] = wx * L / 2;
  f[1] = f[7] = wy * L / 2;
  f[2] = f[8] = wz * L / 2;
  if (!truss) {
    f[5] = wy * L * L / 12; f[11] = -wy * L * L / 12;
    f[4] = -wz * L * L / 12; f[10] = wz * L * L / 12;
  }
  return f;
}

const toLocal = (R, v) => [dot(R[0], v), dot(R[1], v), dot(R[2], v)];
const toGlobal = (R, v) => [0, 1, 2].map((c) => R[0][c] * v[0] + R[1][c] * v[1] + R[2][c] * v[2]);

function solveDense(K, F) {          // Gaussian elimination with partial pivoting
  const n = F.length, A = K.map((r) => Float64Array.from(r)), b = Float64Array.from(F);
  const scale = Math.max(...A.map((r, i) => Math.abs(r[i]))) || 1;
  for (let c = 0; c < n; c++) {
    let p = c;
    for (let r = c + 1; r < n; r++) if (Math.abs(A[r][c]) > Math.abs(A[p][c])) p = r;
    if (Math.abs(A[p][c]) < 1e-12 * scale) throw Object.assign(new Error('singular stiffness: the structure is a mechanism or is not restrained'), { dof: c });
    if (p !== c) { [A[p], A[c]] = [A[c], A[p]]; [b[p], b[c]] = [b[c], b[p]]; }
    for (let r = c + 1; r < n; r++) {
      const m = A[r][c] / A[c][c];
      if (m === 0) continue;
      for (let k = c; k < n; k++) A[r][k] -= m * A[c][k];
      b[r] -= m * b[c];
    }
  }
  const x = new Float64Array(n);
  for (let r = n - 1; r >= 0; r--) {
    let s = b[r];
    for (let k = r + 1; k < n; k++) s -= A[r][k] * x[k];
    x[r] = s / A[r][r];
  }
  return x;
}

export function solveFrame({ nodes, members, loads = [], samples = 11 }) {
  const idx = new Map(nodes.map((n, k) => [n.id, k]));
  const N = nodes.length * DOF;
  const K = Array.from({ length: N }, () => new Float64Array(N));
  const F = new Float64Array(N);
  const P = (n) => [n.x, n.y, n.z];
  const pre = [];

  for (const m of members) {
    const ni = nodes[idx.get(m.i)], nj = nodes[idx.get(m.j)];
    if (!ni || !nj) throw new Error(`member ${m.id}: unknown node`);
    const { L, R } = axes(P(ni), P(nj), m.ref);
    const kl = localK(m, L);
    const wl = m.w ? toLocal(R, m.w) : [0, 0, 0];
    const fl = feq(wl, L, m.truss);
    const map = [];
    for (let e = 0; e < 2; e++) for (let d = 0; d < DOF; d++) map.push(idx.get(e ? m.j : m.i) * DOF + d);
    // K_global = T^T k T with T = blockdiag(R,R,R,R)
    const T = (r, c) => (Math.floor(r / 3) === Math.floor(c / 3) ? R[r % 3][c % 3] : 0);
    const kt = Array.from({ length: 12 }, () => new Float64Array(12));
    for (let r = 0; r < 12; r++) for (let c = 0; c < 12; c++) {
      let s = 0; const b0 = Math.floor(c / 3) * 3;
      for (let q = b0; q < b0 + 3; q++) s += kl[r][q] * T(q, c);
      kt[r][c] = s;
    }
    for (let r = 0; r < 12; r++) {
      const b0 = Math.floor(r / 3) * 3;
      for (let c = 0; c < 12; c++) {
        let s = 0;
        for (let q = b0; q < b0 + 3; q++) s += T(q, r) * kt[q][c];
        K[map[r]][map[c]] += s;
      }
      let fg = 0;
      for (let q = b0; q < b0 + 3; q++) fg += T(q, r) * fl[q];
      F[map[r]] += fg;
    }
    pre.push({ m, L, R, kl, fl, wl, map });
  }

  for (const l of loads) {
    const k = idx.get(l.node);
    if (k === undefined) throw new Error(`load on unknown node ${l.node}`);
    (l.F || [0, 0, 0]).forEach((v, d) => (F[k * DOF + d] += v));
    (l.M || [0, 0, 0]).forEach((v, d) => (F[k * DOF + 3 + d] += v));
  }

  const free = [];
  nodes.forEach((n, k) => { for (let d = 0; d < DOF; d++) if (!(n.fix && n.fix[d])) free.push(k * DOF + d); });
  // Truss-only nodes have no rotational stiffness: pin those DOFs so the matrix stays solvable.
  const hasBeam = new Set();
  for (const m of members) if (!m.truss) { hasBeam.add(m.i); hasBeam.add(m.j); }
  const freeDofs = free.filter((g) => g % DOF < 3 || hasBeam.has(nodes[Math.floor(g / DOF)].id));
  const Kr = freeDofs.map((r) => freeDofs.map((c) => K[r][c]));
  const xr = solveDense(Kr, freeDofs.map((r) => F[r]));
  const U = new Float64Array(N);
  freeDofs.forEach((g, k) => (U[g] = xr[k]));

  const disp = {}, reactions = {};
  let maxDisp = { node: null, value: 0 };
  nodes.forEach((n, k) => {
    const u = Array.from(U.slice(k * DOF, k * DOF + DOF));
    disp[n.id] = u;
    const t = Math.hypot(u[0], u[1], u[2]);
    if (t > maxDisp.value) maxDisp = { node: n.id, value: t };
    if (n.fix && n.fix.some(Boolean)) {
      const r = [];
      for (let d = 0; d < DOF; d++) {
        let s = -F[k * DOF + d];
        for (let c = 0; c < N; c++) s += K[k * DOF + d][c] * U[c];
        r.push(n.fix[d] ? s : 0);
      }
      reactions[n.id] = r;
    }
  });

  const out = {};
  let maxStress = { member: null, value: 0 };
  for (const { m, L, R, kl, fl, wl, map } of pre) {
    const ug = map.map((g) => U[g]);
    const ul = [];
    for (let b = 0; b < 4; b++) ul.push(...toLocal(R, ug.slice(b * 3, b * 3 + 3)));
    const f = Array.from({ length: 12 }, (_, r) => kl[r].reduce((s, v, c) => s + v * ul[c], 0) - fl[r]);
    const Fi = f.slice(0, 3), Mi = f.slice(3, 6);
    const sec = m.sec, along = [];
    let peak = { value: 0, x: 0 };
    for (let s = 0; s < samples; s++) {
      const x = (L * s) / (samples - 1);
      const Ncut = Fi[0] + wl[0] * x;                       // + = compression at end i convention
      const T = Mi[0];
      const My = Mi[1] + x * Fi[2] + (x * x / 2) * wl[2];
      const Mz = Mi[2] - x * Fi[1] - (x * x / 2) * wl[1];
      const Vy = Fi[1] + wl[1] * x, Vz = Fi[2] + wl[2] * x;
      let sig = Math.abs(Ncut) / sec.A;
      if (!m.truss) {
        sig += sec.round
          ? (Math.hypot(My, Mz) * sec.cy) / sec.Iy
          : (Math.abs(My) * sec.cz) / sec.Iy + (Math.abs(Mz) * sec.cy) / sec.Iz;
      }
      const tau = m.truss ? 0 : (Math.abs(T) * Math.max(sec.cy, sec.cz)) / sec.J;
      const vm = Math.sqrt(sig * sig + 3 * tau * tau);
      along.push({ x, N: -Ncut, T, My, Mz, Vy, Vz, vm });
      if (vm > peak.value) peak = { value: vm, x };
    }
    const axial = -Fi[0];                                    // + tension, − compression
    const Imin = Math.min(sec.Iy, sec.Iz);
    const Pcr = (Math.PI ** 2 * m.E * Imin) / ((m.K || 1) * L) ** 2;
    const res = {
      L, axes: R, endI: f.slice(0, 6), endJ: f.slice(6, 12), along, peakStress: peak.value, peakAt: peak.x,
      axial, Pcr, bucklingFoS: axial < 0 ? Pcr / -axial : Infinity,
      yieldFoS: m.yield ? m.yield / peak.value : null,
    };
    out[m.id] = res;
    if (peak.value > maxStress.value) maxStress = { member: m.id, value: peak.value, x: peak.x };
  }

  const fos = Object.entries(out).flatMap(([id, r]) => [
    r.yieldFoS != null ? { member: id, mode: 'yield', fos: r.yieldFoS } : null,
    Number.isFinite(r.bucklingFoS) ? { member: id, mode: 'buckling', fos: r.bucklingFoS } : null,
  ]).filter(Boolean);
  const governing = fos.reduce((a, b) => (a && a.fos <= b.fos ? a : b), null);
  return { disp, reactions, members: out, maxDisp, maxStress, governing };
}

// Split a member into n elements (needed for accurate mid-span deflection and buckling shapes).
export function subdivide(model, memberId, n) {
  const m = model.members.find((q) => q.id === memberId);
  const a = model.nodes.find((q) => q.id === m.i), b = model.nodes.find((q) => q.id === m.j);
  const ids = [m.i];
  for (let k = 1; k < n; k++) {
    const id = `${memberId}#${k}`, t = k / n;
    model.nodes.push({ id, x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t, z: a.z + (b.z - a.z) * t });
    ids.push(id);
  }
  ids.push(m.j);
  model.members = model.members.filter((q) => q !== m);
  for (let k = 0; k < n; k++) model.members.push({ ...m, id: `${memberId}.${k}`, i: ids[k], j: ids[k + 1] });
  return ids;
}
