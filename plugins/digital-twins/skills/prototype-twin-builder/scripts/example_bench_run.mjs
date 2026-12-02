// Reference bench run: twin.json -> solver models -> test-card verdicts, for every variant.
// It is the pattern the browser bench follows (same functions, same verdict rule), runnable in node.
//   node scripts/example_bench_run.mjs [assets/example-twin.json]
//
// Verdict rule (see SKILL.md §4): evaluate at nominal, then with every assumed input that carries a
// `range` pushed to each end. Same outcome everywhere -> PASS or FAIL. Outcome flips -> MARGINAL,
// naming the input that flips it; that input is the next thing to measure.
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { solveFrame, sections, subdivide } from '../assets/frame-fem.js';

const here = dirname(fileURLToPath(import.meta.url));
const twinPath = process.argv[2] || join(here, '../assets/example-twin.json');
const base = JSON.parse(readFileSync(twinPath, 'utf8'));
const lib = JSON.parse(readFileSync(join(here, '../assets/materials.json'), 'utf8'));
const g = 9.81;

function applyVariant(twin, sel) {
  const t = structuredClone(twin);
  for (const [name, spec] of Object.entries(t.variants || {})) {
    const opt = spec.options[sel[name] ?? spec.default];
    for (const [path, value] of Object.entries(opt.set || {})) {
      const keys = path.split('.');
      let node = t;
      for (const k of keys.slice(0, -1)) node = Array.isArray(node) ? node.find((x) => x.id === k) : node[k];
      node[keys.at(-1)] = value;
    }
  }
  return t;
}

const mat = (t, id) => ({ ...(lib[id] || {}), ...(t.materials?.[id] || {}) });
const part = (t, id) => t.parts.find((p) => p.id === id);
const cmp = { '<=': (a, b) => a <= b, '>=': (a, b) => a >= b, '<': (a, b) => a < b, '>': (a, b) => a > b };

function partMass(t, p) {
  if (p.mass?.value != null) return p.mass.value;
  const gm = p.geom, rho = mat(t, p.material).density;
  if (gm.type === 'box') return rho * gm.size[0] * gm.size[1] * gm.size[2];
  if (gm.type === 'rectTube') return rho * (gm.b * gm.h - (gm.b - 2 * gm.t) * (gm.h - 2 * gm.t)) * gm.length;
  throw new Error(`mass for ${gm.type}: use twin_to_usd.py --report`);
}

// Metric functions: one per requirement metric this twin uses. `k` scales assumed loads.
function metrics(t, k) {
  const arm = part(t, 'arm'), cam = part(t, 'payload'), hinge = t.joints.find((j) => j.id === 'hinge');
  const m = mat(t, arm.material), gm = arm.geom;
  const sec = sections.rectTube(gm.b, gm.h, gm.t);
  const y0 = hinge.anchor[1], y1 = arm.pose.pos[1] + gm.length / 2;
  const model = {
    nodes: [{ id: 'H', x: 0, y: y0, z: 0, fix: [1, 1, 1, 1, 1, 1] }, { id: 'T', x: 0, y: y1, z: 0 }],
    members: [{ id: 'arm', i: 'H', j: 'T', E: m.E, G: m.G, sec, w: [0, 0, -m.density * sec.A * g], yield: m.yield }],
    loads: [{ node: 'T', F: [0, 0, -(partMass(t, cam) * g)] }],
  };
  for (const l of t.loads) model.loads.push({ node: 'T', F: l.F.map((v) => v * (l.src === 'assumed' ? k[l.id] ?? 1 : 1)) });
  subdivide(model, 'arm', 4);
  const r = solveFrame(model);
  const knock = lib.knockdowns[m.process || 'wrought'];
  // Swing clearance: sample the arm's edges over the hinge range against the wall plate box.
  const plate = part(t, 'plate'), ps = plate.geom.size, pc = plate.pose.pos;
  const lo = pc.map((c, i) => c - ps[i] / 2), hi = pc.map((c, i) => c + ps[i] / 2);
  const dBox = (p) => Math.hypot(...p.map((v, i) => Math.max(lo[i] - v, 0, v - hi[i])));
  let clear = Infinity;
  const [a0, a1] = hinge.limits;
  for (let deg = a0; deg <= a1; deg += 1) {
    const th = (deg * Math.PI) / 180, c = Math.cos(th), s = Math.sin(th);
    for (let q = 0; q <= 60; q++) for (const [dx, dz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
      const ly = (q / 60) * gm.length, lx = (dx * gm.b) / 2;   // arm-local point, hinge at origin
      clear = Math.min(clear, dBox([lx * c - ly * s, y0 + lx * s + ly * c, (dz * gm.h) / 2]));
    }
  }
  return {
    tip_deflection: -r.disp.T[2],
    fos_yield: (m.yield * knock) / r.maxStress.value,
    moving_mass: t.parts.filter((p) => p.body !== 'fixed').reduce((s, p) => s + partMass(t, p), 0),
    min_clearance: clear,
  };
}

function runCampaign(t) {
  const nominal = metrics(t, {});
  const swings = t.loads.filter((l) => l.src === 'assumed' && l.range)
    .flatMap((l) => l.range.map((f) => ({ id: l.id, f, m: metrics(t, { [l.id]: f }) })));
  return t.tests.map((test) => {
    const req = t.requirements.find((r) => r.id === test.req);
    const ok = (m) => cmp[req.cmp](m[req.metric], req.limit);
    const flips = swings.filter((s) => ok(s.m) !== ok(nominal));
    const verdict = flips.length ? 'MARGINAL' : ok(nominal) ? 'PASS' : 'FAIL';
    return { id: test.id, req: req.id, metric: req.metric, value: nominal[req.metric], limit: req.limit, cmp: req.cmp, verdict,
      flips: flips.map((s) => `${s.id} x${s.f}`).join(', ') };
  });
}

const fmt = (metric, v) => (metric === 'tip_deflection' || metric === 'min_clearance' ? `${(v * 1000).toFixed(2)} mm`
  : metric === 'moving_mass' ? `${v.toFixed(3)} kg` : v.toFixed(2));
for (const [name, spec] of Object.entries(base.variants || { base: { default: 'base', options: { base: {} } } })) {
  for (const opt of Object.keys(spec.options)) {
    const t = applyVariant(base, { [name]: opt });
    console.log(`\n${base.title} — ${name} = ${opt} (${spec.options[opt].label || opt})`);
    for (const r of runCampaign(t)) {
      console.log(`  ${r.id.padEnd(10)} ${r.req}  ${r.metric.padEnd(15)} ${fmt(r.metric, r.value).padStart(10)}  ${r.cmp} ${fmt(r.metric, r.limit).padEnd(9)} ${r.verdict}${r.flips ? `  (flips at ${r.flips})` : ''}`);
    }
  }
}
