// Snow as the snow shade has it: packed hard, white in the light, blue in its shade. What it strikes bursts in lumps and powder, and a cold ring runs out.
import { Particles, Lights, P, Rng, fit, clamp, ease, TAU, LIE, clods, throwsUp, floorRing, broken, flash, mass, smooth } from "./_book.js";
export const SNOW = ["#4a5f96", "#7391c4", "#a4c2e4", "#dcebf7", "#ffffff"];
export const COLD = ["#23325f", "#3f5488", "#5f80bc", "#8fb4e0", "#c6e0f4", "#eef7ff", "#ffffff"];
export const FLAKES = ["#ffffff", "#eef7ff", "#c6e0f4", "#8fb4e0"];
/** Powder that rolls out over the ground from r0 to r1 px. */
export const powder = (R, n, r0, r1, o = {}) => Array.from({ length: n }, (_, i) => {
  const a = ((i + R.range(-0.3, 0.3)) / n) * TAU, v = (r1 - r0) * R.range(0.74, 1.02);
  return { x: Math.cos(a) * r0, y: Math.sin(a) * r0 * LIE, dx: Math.cos(a) * v, dy: Math.sin(a) * v * LIE, R: R.range(3.6, 5.8) * (o.big ?? 1), up: R.range(2, 10), t0: (o.t0 ?? 0) + R.range(0, 0.03), life: R.range(0.34, 0.56) };
});
export function blows(p, puffs, t, C, seed = 1) {
  const live = [];
  for (const l of puffs) { const u = (t - l.t0) / l.life; if (u <= 0 || u >= 1) continue; const g = 1 - (1 - u) ** 2.6; live.push({ x: l.x + l.dx * g, y: l.y + l.dy * g - l.up * g - l.R * 0.3, R: l.R * (0.66 + 0.42 * g), w: 1 - smooth(0.14, 0.84, u) * 0.97, heat: 0 }); }
  mass(p, live, t * 0.4, C, { seed, S: fit(SNOW, 5), up: 0.86, thin: 0.09, flow: 24, wild: 2.4, relief: 2.4 });
}
/** The ball bursts, r px wide. */
export function burst(w) {
  const r = w.r, meta = { name: w.name, desc: w.desc, tags: ["ground", "impact", "8bits"], size: w.size, origin: w.origin, duration: 0.62, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: COLD, seed: w.seed } };
  const create = (o) => {
    const C = fit(o.palette, 7), S = fit(SNOW, 5), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 20, sparks: FLAKES }), lights = new Lights(), lumps = clods(R, w.lumps, 0, -4, 0, 0, { wide: r * 4, up: w.up, big: w.big, t0: 0.05 }), puffs = powder(R, 17, r * 0.34, r * 0.94, { big: 0.55 + r / 60, t0: 0.03 });
    lights.add(0, -4, r * 1.1, C[3], 0.44, 0.18);
    for (let i = 0; i < w.lumps; i++) { const a = R.range(0, TAU), v = R.range(50, 150); ps.spawn(P.SPARK, Math.cos(a) * 5, Math.sin(a) * 3 - 5, Math.cos(a) * v, Math.sin(a) * v * 0.5 - R.range(30, 130), R.range(0.14, 0.34)); }
    let t = 0;
    return {
      update(dt) { t += dt; ps.update(dt); lights.update(dt); },
      drawBack(p) { const u = t / 0.26; if (u > 0.1 && u < 1) floorRing(p, 0, 0, r * (0.34 + 0.66 * ease.outExpo(u)), Math.max(1, 3.4 * (1 - u)), C, 6 - u * 3.6, broken(u, 6)); blows(p, puffs, t, C, o.seed); throwsUp(p, lumps, t, S, 0, false); ps.draw(p, "back"); },
      draw(p) { const u = t / 0.12; if (u < 1) flash(p, 0, -5, r * 0.62 * (1 - u * 0.45), 9, C, o.seed, 6 - u * 2, 0.74); throwsUp(p, lumps, t, S, 0, true); ps.draw(p, "front"); lights.draw(p); },
    };
  };
  return { meta, create };
}
export * from "./_book.js";
