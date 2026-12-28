// Let go of half-way: the chop with all the cold that he had gathered. A row of ice runs on ahead of the axe.
import { cut, over, dust, teeth, tooth, clear, cracks, crack, FROSTED, P, Rng, clamp, smooth, ease, beside } from "./_lio.js";
const HIT = 0.05, ROW = [[17, 4, 10], [22, -5, 13], [28, 3, 18], [34, -3, 21], [40, 5, 15], [45, -2, 10]];
const plans = {};
const plan = (f) => plans[f.x + "," + f.y] ??= (() => {
  const R = new Rng(8), at = (d, s) => [f.x * d + f.rx * s, f.y * d + f.ry * s];
  return { teeth: ROW.map(([d, s, h], i) => { const [x, y] = at(d, clear(f, s, i)); return tooth(x, y, h, HIT + i * 0.022, { lean: f.x * h * 0.3 + f.rx * s * 0.6, life: 0.5 + (i % 2) * 0.05 }); }),
    lines: [[0, 48], [-0.5, 26], [0.55, 28], [-1.2, 15], [1.2, 16]].map(([a, long]) => crack(R, ...at(a ? 24 : 10, 0), f.x * Math.cos(a) + f.rx * Math.sin(a), f.y * Math.cos(a) + f.ry * Math.sin(a), f.hidden ? Math.min(long, 28) : long, a ? 4 : 8, a ? 0.34 : 0.2)) };
})();
const W = cut({
  name: "Frost cleave", desc: "The axe comes down with all the cold it had gathered; the ground opens ahead of it, and a row of ice stands up, each tooth taller than the last.", palette: FROSTED, sparks: ["#ffffff", "#dcfbff", "#a6ecff", "#62c8f4"], seed: 13, upright: true, size: [172, 164], origin: [86, 100], duration: 0.82, glint: 11, flicks: 12, shavings: 14,
  arcs: (deg, C) => [over(deg, { from: 120, to: 4, R: 24, W: 6, t0: 0.02, ramp: C.slice(0, 5) }), over(deg, { from: 150, to: -24, R: 39, W: 19, t0: -0.007, hot: 0.5, ramp: C, hold: 0.06, lines: [[8, 0.3, 0.95, 0.05], [14, 0.45, 0.98]] })],
  land({ ps, lights, R, C, f }) {
    for (const d of f.hidden ? [] : [22, 34, 44]) lights.add(f.x * d, f.y * d, f.away ? 15 : 25, C[4], f.away ? 0.2 : 0.42, 0.28);
    for (let i = 0; i < 26; i++) { const d = R.range(16, 46); ps.spawn(P.SPARK, beside(R, f, f.x * d), f.y * d, f.x * R.range(0, 90) + R.range(-60, 60), -R.range(60, 210), R.range(0.2, 0.46)); }
    dust(R, ps, 12, f.x * 28, f.y * 28, 15, 0, 0, 4);
  },
  ground(p, { t, C, f }) {
    if (t < HIT) return;
    const u = t - HIT, L = plan(f);
    cracks(p, L.lines, ease.outCubic(clamp(u / 0.13)), smooth(0.34, 0.66, u), C);
    teeth(p, L.teeth, t);
  },
});
export const meta = W.meta, create = W.create;
