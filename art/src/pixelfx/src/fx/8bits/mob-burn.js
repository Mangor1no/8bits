// A shadow is let go: its smoke burns off from the outside in, gold flies out of it, and a ring of light runs over the ground.
import { Particles, Lights, P, Rng, fit, clamp, ease, TAU, LIE, loop, fumes, ringOf, DUSK, GOLD } from "./_mob.js";
export const meta = { name: "Let go", desc: "Its smoke burns off: gold sparks, a ring over the ground, and the last of the smoke rolls away.", tags: ["smoke", "8bits"], size: [120, 116], origin: [60, 80], duration: 0.8, loop: false, fps: 30, exportFps: 24, bg: "ground",
  cues: {}, options: { palette: DUSK, seed: 31 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 22, sparks: GOLD }), lights = new Lights(), puffs = ringOf(R, 13, 6, 21, { long: 0.9 });
  lights.add(0, -12, 34, C[5], 0.6, 0.3);
  for (let i = 0; i < 22; i++) { const a = R.range(0, TAU), v = R.range(50, 170); ps.spawn(P.SPARK, Math.cos(a) * 6, -12 + Math.sin(a) * 7, Math.cos(a) * v, Math.sin(a) * v * 0.8 - 40, R.range(0.16, 0.4)); }
  for (let i = 0; i < 20; i++) { const a = R.range(0, TAU); ps.spawn(P.EMBER, Math.cos(a) * R.range(2, 9), -R.range(2, 24), Math.cos(a) * R.range(6, 34), -R.range(24, 78), R.range(0.4, 0.74), undefined, undefined, R.range(0, 0.22)); }
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) {
      const u = clamp(t / 0.32);
      if (u < 1) loop(p, (a, r) => [Math.cos(a) * r, Math.sin(a) * r * LIE], 8 + 30 * ease.outCubic(u), Math.max(1, 4 * (1 - u)), C, 6 - u * 4, (a) => u < 0.45 || Math.sin(a * 6 + 1) > u * 3 - 2.1);
      fumes(p, puffs, t, C, { seed: 5, hot: 0.16 }); ps.draw(p, "back");
    },
    draw(p) { ps.draw(p, "front"); lights.draw(p); },
  };
}
