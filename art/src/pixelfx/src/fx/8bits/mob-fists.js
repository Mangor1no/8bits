// Both fists of the snow shade in the ground: the floor splits, ice breaks out of it all round, and snow jumps.
import { Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, LIE, crack, clods, throwsUp, floorRing, broken, flash, teeth, tooth, powder, blows, SNOW, COLD, FLAKES } from "./_snow.js";
export const meta = { name: "Both fists", desc: "The floor splits in a star, ice stands up out of it in a ring, snow jumps and rolls out.", tags: ["ground", "impact", "8bits"], size: [104, 96], origin: [52, 62], duration: 0.72, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: COLD, seed: 64 } };
export function create(o) {
  const C = fit(o.palette, 7), S = fit(SNOW, 5), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 22, sparks: FLAKES }), lights = new Lights();
  lights.add(0, -3, 34, C[3], 0.5, 0.2);
  const lines = Array.from({ length: 8 }, (_, i) => { const a = ((i + 0.5) / 8) * TAU + R.range(-0.2, 0.2); return crack(R, 0, 0, Math.cos(a), Math.sin(a) * LIE, i % 2 ? R.range(16, 21) : R.range(24, 29), 6, 0.6); });
  const ice = Array.from({ length: 11 }, (_, i) => { const a = ((i + R.range(-0.2, 0.2)) / 11) * TAU, d = i % 2 ? R.range(20, 24) : R.range(13, 17), c = Math.cos(a); return tooth(c * d, Math.sin(a) * d * LIE, (i % 2 ? R.range(7, 10) : R.range(10, 14)) * (Math.sin(a) > 0.3 ? 0.72 : 1), R.range(0, 0.04) + d * 0.0012, { lean: c * 4.5, life: R.range(0.44, 0.6) }); });
  const lumps = clods(R, 14, 0, -2, 0, 0, { wide: 112, up: 190, big: 2.8 }), puffs = powder(R, 16, 9, 28);
  for (let i = 0; i < 14; i++) ps.spawn(P.SPARK, R.range(-7, 7), -2, R.range(-120, 120), -R.range(50, 190), R.range(0.14, 0.34));
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) {
      const run = ease.outExpo(clamp(t / 0.08)), gone = smooth(0.4, 0.68, t), hot = 1 - smooth(0.06, 0.4, t);
      for (const pts of lines) for (let i = 1, n = pts.length - 1; i <= n; i++) { const q = i / n; if (q > run + 0.02 || q < gone * 1.05) continue; const [a, b] = pts[i - 1], [c, d] = pts[i], w = q < 0.45 ? 1 : 0; p.line(a, b - 1, c, d - 1, C[clamp(Math.round(5 * hot + 1.6 - q * 1.4), 1, 6)]); for (let k = 0; k <= w; k++) p.line(a, b + k, c, d + k, C[0]); }
      const u = t / 0.26; if (u < 1) floorRing(p, 0, 0, 8 + 22 * ease.outExpo(u), Math.max(1, 3.2 * (1 - u)), C, 6 - u * 3.8, broken(u, 6));
      blows(p, puffs, t, C, 5); teeth(p, ice, t, -1); throwsUp(p, lumps, t, S, 0, false); ps.draw(p, "back");
    },
    draw(p) { const u = t / 0.11; if (u < 1) flash(p, 0, -3, 17 * (1 - u * 0.5), 8, C, 4, 6 - u * 2, 0.66); teeth(p, ice, t, 1); throwsUp(p, lumps, t, S, 0, true); ps.draw(p, "front"); lights.draw(p); },
  };
}
