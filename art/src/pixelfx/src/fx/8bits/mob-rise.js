// A shadow comes up out of the ground: a pool of night opens, smoke runs in to it, and embers fly up.
import { Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, LIE, DUSK, SPARKS, fumes } from "./_mob.js";
export const meta = { name: "Out of the ground", desc: "A pool of night opens, smoke runs in to it, and embers fly up.", tags: ["smoke", "8bits"], size: [96, 80], origin: [48, 56], duration: 0.8, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: DUSK, seed: 33 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 20, sparks: SPARKS }), lights = new Lights();
  lights.add(0, -4, 24, C[4], 0.4, 0.5);
  const puffs = Array.from({ length: 9 }, (_, i) => { const a = (i / 9) * TAU + R.range(-0.2, 0.2); return { x: Math.cos(a) * 21, y: Math.sin(a) * 21 * LIE, dx: -Math.cos(a) * 13, dy: -Math.sin(a) * 13 * LIE, R: R.range(3, 4.8), up: R.range(1, 6), t0: R.range(0, 0.12), life: R.range(0.4, 0.62) }; });
  for (let i = 0; i < 16; i++) { const a = R.range(0, TAU), r = R.range(3, 12); ps.spawn(P.EMBER, Math.cos(a) * r, Math.sin(a) * r * LIE, Math.cos(a) * 8, -R.range(24, 80), R.range(0.3, 0.62), undefined, undefined, R.range(0, 0.4)); }
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) {
      const r = 14 * ease.outBack(clamp(t / 0.16)) * (1 - smooth(0.52, 0.78, t));
      if (r > 1) for (let y = -Math.ceil(r * LIE); y <= Math.ceil(r * LIE); y++) for (let x = -Math.ceil(r); x <= Math.ceil(r); x++) { const d = Math.hypot(x / r, y / (r * LIE)); if (d <= 1.03) p.px(x, y, d > 0.88 ? C[4] : d > 0.7 ? C[2] : d > 0.45 ? C[1] : C[0]); }
      fumes(p, puffs, t, C, { seed: 6, hot: 0.02 }); ps.draw(p, "back");
    },
    draw(p) { ps.draw(p, "front"); lights.draw(p); },
  };
}
