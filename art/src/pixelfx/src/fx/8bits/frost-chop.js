// The Breaker's first blow: the axe comes down from over his shoulder, and the ground breaks where it lands.
import { cut, over, dust, teeth, tooth, clear, cracks, crack, FROSTED, P, Rng, clamp, smooth, ease, beside } from "./_lio.js";
const HIT = 0.05, OUT = { sparks: ["#ffffff", "#dcfbff", "#a6ecff", "#62c8f4"] };
const plans = {};
const plan = (f, o) => {                            // where the ice stands up: not two of it alike, the tallest where he struck
  const R = new Rng(o.seed), at = (d, s) => [f.x * d + f.rx * s, f.y * d + f.ry * s];
  return { teeth: [[27, 0, 15, 0], [21, 9, 9, 0.02], [22, -9, 10, 0.03], [34, 6, 9, 0.04], [35, -5, 7, 0.05]].map(([d, s, h, late], i) => { const [x, y] = at(d, clear(f, s, i)); return tooth(x, y, h, HIT + late, { lean: f.rx * s * 0.45 + f.x * 2, life: 0.36 + h * 0.008 }); }),
    lines: [-1.1, -0.45, 0.2, 0.8, 1.5].map((a, i) => crack(R, ...at(25, 0), f.x * Math.cos(a) + f.rx * Math.sin(a), f.y * Math.cos(a) + f.ry * Math.sin(a), [15, 20, 24, 18, 13][i], 4)) };
};
const W = cut({
  name: "Frost chop", desc: "The axe comes down from over his shoulder; the ground cracks where it lands, and teeth of ice stand up out of it.", palette: FROSTED, ...OUT, seed: 11, upright: true, size: [152, 148], origin: [76, 92], duration: 0.62, glint: 8, flicks: 8, shavings: 9,
  arcs: (deg, C) => [over(deg, { from: 136, to: -20, R: 34, W: 16, t0: -0.007, hot: 0.32, ramp: C, hold: 0.045, trail: 0.17, lines: [[7, 0.35, 0.95, 0.04], [12, 0.5, 0.98]] })],
  land({ ps, lights, R, C, f }) {
    const x = f.x * 27, y = f.y * 27;
    if (!f.hidden) lights.add(x, y, f.away ? 16 : 30, C[4], f.away ? 0.2 : 0.5, 0.2);
    for (let i = 0; i < 15; i++) ps.spawn(P.SPARK, beside(R, f, x + R.range(-6, 6)), y, f.x * R.range(-20, 90) + R.range(-70, 70), -R.range(60, 190), R.range(0.18, 0.4));
    dust(R, ps, 8, x, y, 10, 0, 0, 3.6);
  },
  ground(p, { t, C, f }) {
    if (t < HIT) return;
    const u = t - HIT, L = plans[f.x + "," + f.y] ??= plan(f, { seed: 5 });
    cracks(p, L.lines, ease.outCubic(clamp(u / 0.1)), smooth(0.26, 0.5, u), C);
    teeth(p, L.teeth, t);
  },
});
export const meta = W.meta, create = W.create;
