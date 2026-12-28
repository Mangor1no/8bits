// Countermeasure: a Perfect Step. The blow that missed him has sprung the works.
import { cog, flash, fit, Particles, Lights, P, Rng, clamp, ease, TAU, FORGE, FSPARK } from "./_forge.js";
const HIGH = 14;
export const meta = { name: "Countermeasure", desc: "A red-hot cog springs open round them, whirls, and flies to pieces.", tags: ["impact", "fire", "8bits"], size: [116, 112], origin: [58, 70], duration: 0.5, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: { hit: 0 }, options: { palette: FORGE, seed: 35 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 16, sparks: FSPARK }), lights = new Lights(); let t = 0; lights.add(0, -HIGH, 44, C[3], 0.6, 0.24);
  for (let i = 0; i < 22; i++) { const a = R.range(0, TAU), v = R.range(80, 230); ps.spawn(P.SPARK, Math.cos(a) * 10, -HIGH + Math.sin(a) * 10, Math.cos(a) * v, Math.sin(a) * v * 0.9 - 20, R.range(0.16, 0.42)); }
  return { update(dt) { t += dt; ps.update(dt); lights.update(dt); }, drawBack(p) { ps.draw(p, "back"); }, draw(p) {
    const u = clamp((t + 0.03) / 0.34), k = Math.floor(t * 24 + 0.01); if (u < 1) cog(p, 0, -HIGH, 9 + 19 * ease.outExpo(u), 12, u * 4, C, { lie: 0.92, arms: 0, heat: 6 - u * 3, tall: 5, wear: clamp((u - 0.4) / 0.6), light: 0.14 });
    if (k < 3) flash(p, 0, -HIGH, [24, 18, 9][k], 9, C, o.seed + k, 6); ps.draw(p, "front"); lights.draw(p);
  } };
}
