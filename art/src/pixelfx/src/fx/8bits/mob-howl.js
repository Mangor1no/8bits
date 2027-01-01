// The frost wolf howls, and the cold goes out from it in a ring: where it has been, ice stands up out of the ground for a moment.
import { tooth, teeth } from "./_snow.js";
import { rung, GROUND } from "./_hush.js";
import { mass, broken, fit, clamp, smooth, Particles, Lights, P, Rng, TAU, COLD, SNOW, FLAKES } from "./_beast.js";
const ROLL = 0.62, FROM = 26, TO = 96, N = 42;
export const meta = { name: "Frost howl", desc: "A wall of powder rolls out over the ground, white at its edge; ice springs up where it goes by.", tags: ["ground", "aura", "8bits"], size: [244, 188], origin: [122, 100], duration: 0.86, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: COLD, seed: 120 } };
export function create(o) {
  const C = fit(o.palette, 7), S = fit(SNOW, 5), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 60, sparks: FLAKES }), lights = new Lights();
  const lobes = Array.from({ length: N }, (_, i) => ({ a: ((i + R.range(-0.3, 0.3)) / N) * TAU, d: R.range(-2.5, 2.5), R: R.range(5, 8), up: R.range(0.7, 1.25) }));
  const ice = [[42, 9], [64, 13], [86, 17]].flatMap(([d, n], k) => Array.from({ length: n }, (_, i) => { const a = ((i + (k % 2) * 0.5 + R.range(-0.22, 0.22)) / n) * TAU, c = Math.cos(a), q = d + R.range(-4, 4); return tooth(c * q, Math.sin(a) * q * GROUND, R.range(6, 11) * (i % 3 ? 1 : 1.35), ((q - FROM) / (TO - FROM)) * ROLL, { lean: c * 4, life: R.range(0.26, 0.36) }); }));
  let t = 0;
  const at = (late = 0) => { const k = (t - late) / ROLL; return k < 0 ? null : FROM + (TO - FROM) * Math.min(1, k) + Math.max(0, k - 1) * 12; };
  const crest = (p, half) => {
    const r = at(); if (r === null) return; const in_ = smooth(0, 0.07, t), off = smooth(ROLL - 0.02, 0.86, t), live = [];
    for (const l of lobes) { const s = Math.sin(l.a); if ((s < 0 ? -1 : 1) !== half) continue; const d = r - 4 + l.d; live.push({ x: Math.cos(l.a) * d, y: s * d * GROUND - 3 * l.up * in_, R: l.R * (0.6 + 0.4 * in_) * (1 + r / 260), w: 1 - off * 0.97, heat: 0 }); }
    mass(p, live, t, C, { S, seed: 3, up: 1.05, thin: 0.1, flow: 26, wild: 3, relief: 2.4 });
    const u = clamp((t - ROLL + 0.1) / 0.3), keep = (a) => (Math.sin(a) < 0 ? -1 : 1) === half && broken(u, 9)(a); if (u < 1) rung(p, r + 6, 4 * (1 - u * 0.7) * (0.5 + 0.5 * in_), C, 6.4 - u * 3, keep);
  };
  return {
    update(dt) { t += dt; ps.update(dt); const r = at(); if (t < ROLL) for (let i = 0; i < 3; i++) { const a = R.range(0, TAU); ps.spawn(P.SPARK, Math.cos(a) * r, Math.sin(a) * r * GROUND - R.range(2, 9), Math.cos(a) * R.range(40, 100), Math.sin(a) * R.range(24, 60) - R.range(20, 60), R.range(0.14, 0.3)); } },
    drawBack(p) { const u = clamp((t - ROLL) / 0.2), r = at(0.1); if (r !== null && r < TO + 4 && u < 1) rung(p, r, 1.6, C, 3.4, broken(0.3 + u * 0.7, 11)); teeth(p, ice, t, -1); crest(p, -1); ps.draw(p, "back"); },
    draw(p) { teeth(p, ice, t, 1); crest(p, 1); ps.draw(p, "front"); lights.draw(p); },
  };
}
