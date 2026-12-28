// The Forge Titan's fire takes, or it gives all it has: a flame shoots up out of a chimney. (No smoke of its own: what is so thin went up as a string of beads.)
import { jet, fit, Rng, Particles, P, FORGE, FSPARK } from "./_forge.js";
export const meta = { name: "Out of a chimney", desc: "A flame shoots up, comes off, and goes out in embers.", tags: ["fire", "8bits"], size: [48, 90], origin: [24, 80], duration: 0.42, loop: false, softEnd: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: FORGE, seed: 8 } };
const UP = [0, 0, 1, 5, 12, 20, 28], LONG = [26, 41, 43, 35, 25, 16, 9], WIDE = [5.4, 5.6, 5.2, 4.6, 3.8, 3, 2.2], HEAT = [7.4, 7, 6.2, 5.2, 4.4, 3.6, 2.8], WORN = [0, 0, 0.06, 0.2, 0.32, 0.42, 0.5];
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 99, sparks: FSPARK }); let t = 0;
  for (let i = 0; i < 9; i++) ps.spawn(P.SPARK, 0, -3, R.range(-46, 46), -R.range(90, 220), R.range(0.14, 0.34));
  for (let i = 0; i < 8; i++) ps.spawn(P.SPARK, R.range(-2, 2), -R.range(16, 46), R.range(-16, 24), -R.range(30, 84), R.range(0.26, 0.42), null, 1);
  return { update(dt) { t += dt; ps.update(dt); }, draw(p) { const k = Math.floor(t * 24 + 0.01); if (k < 7) jet(p, 0.4 * k, -UP[k], -Math.PI / 2 + 0.05 + 0.03 * k, LONG[k], WIDE[k], C, { heat: HEAT[k], worn: WORN[k], seed: o.seed + k, belly: k > 2 ? 0.5 : 0.42, light: 0.26 }); ps.draw(p, "front"); } };
}
