// Whoever has heard the drum: a beat goes off under its feet, and light runs up it.
import { fit, clamp, smooth, ease, broken, Rng, TAU, DUSK, rung } from "./_drum.js";
export const meta = { name: "Quick step", desc: "A small ring under its feet, and seven quick strokes of light that run up round it.", tags: ["8bits", "aura"], size: [48, 52], origin: [24, 38], duration: 0.42, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: DUSK, seed: 95 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), up = Array.from({ length: 7 }, (_, i) => { const a = ((i + 0.5) / 7) * TAU + 0.2; return { x: Math.cos(a) * 12, y: Math.sin(a) * 6.6, t0: R.range(0, 0.1), long: R.range(6, 10), way: R.range(10, 17) }; }); let t = 0;
  const strokes = (p, half) => { for (const l of up) { const u = (t - l.t0) / 0.28; if ((l.y < 0 ? -1 : 1) !== half || u <= 0 || u >= 1) continue; const z = l.way * ease.outCubic(u), long = l.long * Math.sin(Math.PI * Math.min(1, u * 1.1 + 0.08)); for (let j = 0; j < long; j++) { const c = C[clamp(Math.round(6.4 - (j / long) * 3.4 - u * 1.6), 2, 6)]; p.px(l.x, l.y - z - long + j, c); if (j < long * 0.5) p.px(l.x + 1, l.y - z - long + j + 1, C[3]); } } };
  return { update(dt) { t += dt; }, drawBack(p) { const u = t / 0.26; if (u < 1) rung(p, 5 + 9 * ease.outExpo(u), Math.max(1, 2.6 * (1 - u)), C, 5.8 - u * 3, broken(u, 5)); strokes(p, -1); }, draw(p) { strokes(p, 1); const k = 0.3 * (1 - smooth(0.05, 0.3, t)); if (k > 0) p.glow(0, -4, 16, C[4], k); } };
}
