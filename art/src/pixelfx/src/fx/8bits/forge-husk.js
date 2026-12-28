// The Forge Titan's fire is out, and what is left of it burns away: embers go up, and it leaves a black place.
import { scorch, tongue, fit, Rng, clamp, smooth, h01, TAU, LIE, FORGE } from "./_forge.js";
export const meta = { name: "Its husk burns away", desc: "Small flames at its feet, embers up out of it, scorched earth.", tags: ["ground", "fire", "8bits"], size: [120, 116], origin: [60, 90], duration: 1.1, loop: false, softEnd: false, fps: 30, exportFps: 16, bg: "ground", cues: {}, options: { palette: FORGE, seed: 4 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed); let t = 0;
  const bits = Array.from({ length: 46 }, () => ({ x: R.range(-27, 27), y: -R.range(2, 52), t0: R.range(0, 0.5), life: R.range(0.3, 0.6), up: R.range(16, 40), k: R.range(0, TAU) })).map((b) => ({ ...b, t0: 0.02 + (1 - -b.y / 52) * 0.34 + b.t0 * 0.3 }));
  const fires = Array.from({ length: 9 }, (_, i) => { const a = (i / 9) * TAU + 0.3; return { x: Math.cos(a) * 21, y: Math.sin(a) * 21 * LIE, h: R.range(9, 16), t0: R.range(0.06, 0.24), k: i }; }).sort((a, b) => a.y - b.y);
  const lick = (p, half) => { for (const f of fires) { if ((f.y < 0 ? -1 : 1) !== half) continue; const u = (t - f.t0) / 0.6; if (u <= 0 || u >= 1) continue; const g = Math.min(1, u / 0.18) * (1 - smooth(0.45, 1, u)); if (g > 0.1) tongue(p, f.x, f.y, f.h * g, 4.6 * (0.6 + 0.4 * g), t * 2 + h01(f.k), f.k, C, 5.4); } };
  return {
    update(dt) { t += dt; },
    drawBack(p) { const gone = smooth(0.62, 1.08, t); if (gone < 1) scorch(p, 27 * clamp(0.6 + t * 2), 1 - t / 0.8, gone, C, o.seed); lick(p, -1); },
    draw(p) { lick(p, 1); for (const b of bits) { const u = (t - b.t0) / b.life; if (u < 0 || u >= 1) continue; const x = b.x + Math.sin(u * 5 + b.k) * 3, y = b.y - b.up * u; p.px(x, y, C[u < 0.3 ? 6 : u < 0.55 ? 5 : u < 0.8 ? 4 : 3]); if (u < 0.4) p.px(x, y + 1, C[4]); if (u < 0.6) p.glow(x, y, 5, C[3], 0.26); } },
  };
}
