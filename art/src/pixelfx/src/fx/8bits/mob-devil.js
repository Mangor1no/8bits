// The dune shade whirls along in a pillar of sand: it goes with it, and falls apart where it stops.
import { Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, LIE, mass, noise2, clods, throwsUp, NOON, SAND, GRAINS } from "./_sand.js";
const RUN = 0.36, LONG = 0.62, TURN = 21;           // s, rad a second
export const meta = { name: "Dust devil", desc: "Sand that whirls round it from the ground up, and two bright edges in it; it flies apart in the end.", tags: ["8bits", "aura"], size: [84, 84], origin: [42, 58], duration: LONG, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: NOON, seed: 89 } };
const wide = (z) => 13 + 9 * Math.pow(Math.abs(1 - z / 17), 1.5) + z * 0.05;                    // px: how far out it whirls so high up: far on the ground, close round the body, and wider again over its head
export function create(o) {
  const C = fit(o.palette, 7), S = fit(SAND, 5), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 20, sparks: GRAINS }), lights = new Lights(), bits = [];
  lights.add(0, -8, 34, C[3], 0.36, 0.4);
  for (let i = 0; i < 12; i++) bits.push(...clods(R, 1, 0, 0, 0, 0, { wide: 110, up: 110, big: 1.3, t0: i * 0.03 }));
  let t = 0;
  const ribbons = (p, half) => {
    const on = smooth(0, 0.05, t), off = smooth(RUN, LONG, t), far = 1 + off * 0.55;
    for (let z = 0; z <= 33; z += 1) {
      const r = wide(z) * far, n = Math.ceil(r * 3.4);
      for (let i = 0; i <= n; i++) {
        const f = -Math.PI / 2 + (i / n) * Math.PI, a = half > 0 ? f : Math.PI - f, x = Math.sin(f) * r, y = -z + Math.cos(a) * r * 0.46, w = Math.sin(2 * (a - t * TURN) + z * 0.42) + noise2(a * 2.2 - t * 9, z / 5, 3) * 0.7;
        const dense = (z < 9 ? 0.42 : z < 22 ? 0.86 : 0.6) + (1 - on) * 0.6 + off * 1.5; if (w < dense) continue;          // (over its body it is thin: the eyes stay to be seen)
        const lit = (w - dense) * 2.2 + 1.1 - Math.sin(f) * 0.9 - (half < 0 ? 1.4 : 0); p.px(x, y, S[clamp(Math.round(lit + 0.7), 0, 4)]);
      }
    }
    if (off < 0.5) for (const k of [0, 1]) for (let i = 0; i < 40; i++) {             // the knives: two edges that go round, each with its tail
      const q = i / 40, a = -t * TURN + k * Math.PI + q * 1.35, s = Math.sin(a); if ((s < 0 ? -1 : 1) !== half) continue;
      for (let j = 0; j < (q < 0.35 ? 3 : q < 0.7 ? 2 : 1); j++) p.px(Math.cos(a) * (21.5 - j), s * (21.5 - j) * LIE - 9, C[clamp(Math.round(6.4 - q * 4 - j * 1.2), 2, 6)]);
    }
  };
  const foot = (p, half) => {
    const live = [], off = smooth(RUN - 0.04, LONG, t); for (let i = 0; i < 18; i++) { const a = (i / 18) * TAU - t * 13, s = Math.sin(a), r = (17.5 + 2 * Math.sin(i * 2.1)) * (1 + off * 0.5); if ((s < 0 ? -1 : 1) === half) live.push({ x: Math.cos(a) * r, y: s * r * LIE - 1, R: (5.6 + 1.2 * Math.sin(i * 1.7)) * smooth(0, 0.07, t), w: 1 - off * 0.97, heat: 0 }); }
    mass(p, live, t, C, { S, seed: 2, up: 0.8, thin: 0.06, flow: 12, wild: 1.6, relief: 1.7 });
  };
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); if (t < RUN && R.chance(0.8)) { const a = R.range(0, TAU); ps.spawn(P.SPARK, Math.cos(a) * 20, Math.sin(a) * 11 - 8, -Math.sin(a) * 90, Math.cos(a) * 45 - 20, R.range(0.1, 0.24)); } },
    drawBack(p) { foot(p, -1); ribbons(p, -1); throwsUp(p, bits, t, S, -1); ps.draw(p, "back"); },
    draw(p) { foot(p, 1); ribbons(p, 1); throwsUp(p, bits, t, S, 1); ps.draw(p, "front"); lights.draw(p); },
  };
}
