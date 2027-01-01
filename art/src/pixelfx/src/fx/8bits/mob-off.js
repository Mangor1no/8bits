// It has had enough and is off home: a puff of fluff, and the stars that it saw.
import { Particles, Lights, P, Rng, fit, clamp, ease, TAU, floorRing, broken, hanging, puffs, blown, LINT, SUNNY, GLEAMS } from "./_meadow.js";
export const meta = { name: "Off home", desc: "A puff, a ring of light over the grass, and a few stars that hang in the air.", tags: ["smoke", "8bits"], size: [108, 100], origin: [54, 68], duration: 0.8, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: SUNNY, seed: 48 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 20, sparks: GLEAMS }), lights = new Lights(), round = puffs(R, 13, 5, 19, { big: 1.15, up: 12 });
  const stars = Array.from({ length: 7 }, (_, i) => { const a = -Math.PI * (0.06 + 0.88 * (i / 6)), d = R.range(17, 29); return [Math.cos(a) * d, Math.sin(a) * d * 0.9 - 9, 0.06 + R.range(0, 0.16), R.range(0.34, 0.54), R.range(2.6, 4.4)]; });
  lights.add(0, -10, 28, C[4], 0.5, 0.3);
  for (let i = 0; i < 16; i++) { const a = R.range(0, TAU), v = R.range(40, 130); ps.spawn(P.SPARK, Math.cos(a) * 5, -9 + Math.sin(a) * 6, Math.cos(a) * v, Math.sin(a) * v * 0.8 - 40, R.range(0.16, 0.38)); }
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) { const u = clamp(t / 0.34); if (u < 1) floorRing(p, 0, 0, 7 + 24 * ease.outCubic(u), Math.max(1, 3.4 * (1 - u)), C, 5.6 - u * 3.4, broken(u, 6)); blown(p, round, t, LINT, 5); ps.draw(p, "back"); },
    draw(p) { hanging(p, stars, t, C); ps.draw(p, "front"); lights.draw(p); },
  };
}
