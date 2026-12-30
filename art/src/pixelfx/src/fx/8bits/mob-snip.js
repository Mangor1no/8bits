// The page has gone as far as it will: it cuts the air there, and turns.
import { sheet, PAPER, streak, fit, clamp, smooth, Particles, P, Rng, TAU, VIOLET, VSPARK } from "./_page.js";
export const meta = { name: "Snip", desc: "Two thin white cuts that cross, and scraps of paper that sail down.", tags: ["impact", "8bits"], size: [60, 52], origin: [30, 30], duration: 0.38, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: VIOLET, seed: 98 } };
export function create(o) {
  const C = fit(o.palette, 7), S = fit(PAPER, 5), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 14, sparks: VSPARK }), bits = Array.from({ length: 6 }, (_, i) => ({ a: (i / 6) * TAU + R.range(-0.3, 0.3), v: R.range(26, 60), s: R.range(1, 1.9), w: R.range(8, 15) })); let t = 0;
  for (let i = 0; i < 8; i++) { const a = R.range(0, TAU), v = R.range(60, 150); ps.spawn(P.SPARK, 0, -10, Math.cos(a) * v, Math.sin(a) * v * 0.6, R.range(0.08, 0.2)); }
  return { update(dt) { t += dt; ps.update(dt); }, draw(p) {
    for (const b of bits) { const g = 1 - Math.exp(-t * 7), q = 1 - smooth(0.24, 0.38, t), s = b.s * q; if (s < 0.5) continue; const x = Math.cos(b.a) * b.v * g * 0.5 + Math.sin(t * b.w) * 1.5, y = -10 + Math.sin(b.a) * b.v * g * 0.3 + t * 26; for (let j = 0; j <= Math.round(s * 0.7); j++) for (let i = 0; i <= Math.round(s); i++) p.px(x + i, y + j, S[clamp(3 + (j ? -1 : 1), 1, 4)]); }
    [[1, 0], [-1, 0.03]].forEach(([d, late]) => { const u = (t - late) / 0.15; if (u < 0 || u >= 1) return; const a = clamp(u * 3.4 + 0.3), b = clamp(u * 1.5 - 0.5), at = (k) => [d * (-15 + 30 * k), -17 + 14 * k]; streak(p, ...at(b), ...at(a), 0.6, 2.8 * (1 - u * 0.6), C, 6.4 - u * 2.4); });
    ps.draw(p);
  } };
}
