// Both boughs of a treant in the ground: it splits, earth and leaves jump, and dust runs out all round.
import { Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, LIE, clods, throwsUp, floorRing, broken, flash, straws, flies, crack, SOIL, DUSTY, BLADES, EARTHY } from "./_beast.js";
import { puffs, blown } from "./_meadow.js";
import { MOTE } from "./_thorn.js";
export const meta = { name: "Two boughs", desc: "The ground splits in a star, clods and leaves jump high, a wall of dust rolls out.", tags: ["ground", "impact", "8bits"], size: [144, 132], origin: [72, 88], duration: 0.78, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: DUSTY, seed: 123 } };
export function create(o) {
  const C = fit(o.palette, 7), S = fit(SOIL, 5), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 30, sparks: MOTE }), lights = new Lights();
  lights.add(0, -3, 40, C[4], 0.5, 0.2);
  const lines = Array.from({ length: 9 }, (_, i) => { const a = ((i + 0.5) / 9) * TAU + R.range(-0.18, 0.18); return crack(R, 0, 0, Math.cos(a), Math.sin(a) * LIE, i % 2 ? R.range(18, 24) : R.range(29, 35), 7, 0.6); });
  const lumps = [...clods(R, 22, 0, -2, 0, 0, { wide: 138, up: 240, big: 3.4 }), ...clods(R, 10, 0, -2, 0, 0, { wide: 60, up: 300, big: 3, t0: 0.02 })], rolled = puffs(R, 20, 12, 36, { big: 1.25, up: 10, long: 1.15 }), green = straws(R, 22, 0, -5, { near: 30, far: 150, lo: 90, hi: 230 });
  for (let i = 0; i < 18; i++) ps.spawn(P.SPARK, R.range(-9, 9), -2, R.range(-150, 150), -R.range(60, 210), R.range(0.14, 0.34));
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) {
      const run = ease.outExpo(clamp(t / 0.08)), gone = smooth(0.46, 0.74, t), hot = 1 - smooth(0.05, 0.3, t);
      for (const pts of lines) for (let i = 1, n = pts.length - 1; i <= n; i++) { const q = i / n; if (q > run + 0.02 || q < gone * 1.05) continue; const [a, b] = pts[i - 1], [c, d] = pts[i], w = q < 0.5 ? 1 : 0; p.line(a, b - 1, c, d - 1, hot > 0.3 ? C[clamp(Math.round(6 * hot), 2, 6)] : S[3]); for (let k = 0; k <= w; k++) p.line(a, b + k, c, d + k, S[0]); }
      const u = t / 0.28; if (u < 1) floorRing(p, 0, 0, 10 + 25 * ease.outExpo(u), Math.max(1, 3.8 * (1 - u)), C, 6 - u * 3.4, broken(u, 7));
      blown(p, rolled, t, EARTHY, 5); throwsUp(p, lumps, t, S, 0, false); flies(p, green, t, fit(BLADES, 4), -1); ps.draw(p, "back");
    },
    draw(p) { const u = t / 0.1; if (u < 1) flash(p, 0, -3, 20 * (1 - u * 0.5), 8, C, 4, 6.2 - u * 2, 0.62); throwsUp(p, lumps, t, S, 0, true); flies(p, green, t, fit(BLADES, 4), 1); ps.draw(p, "front"); lights.draw(p); },
  };
}
