// The Forge Titan brings both its fists down: the ground breaks into a star, and all along its rays the fire comes up.
import { weight, tongue, boil, flash, clamp, smooth, ease, h01, LIE, TAU } from "./_titan.js";
const W = weight({ name: "The Titan's slam", desc: "Nine cracks run out, and along each of them flames shoot up, one after the other.", r: 66, n: 9, hot: 1.5, rings: 2, clods: 18, dust: 10, big: 8, life: 0.66, duration: 0.86, seed: 31, up: 84 });
export const meta = W.meta;
export function create(o) {
  const fx = W.create(o), C = fx.C, R = fx.R, fires = [];
  fx.cr.forEach((pts, i) => { for (let j = 1; j < pts.length; j++) for (const q of [0, 0.5]) { const [x0, y0] = pts[j - 1], [x, y] = pts[j], u = (j - 1 + q) / (pts.length - 1); fires.push({ x: x0 + (x - x0) * q + R.range(-1.4, 1.4), y: y0 + (y - y0) * q + 1, t0: 0.015 + u * 0.15, h: (25 - 14 * u) * R.range(0.72, 1.12), w: 7 - 2.6 * u, k: i * 7 + j * 3 + q }); } });
  fires.sort((a, b) => a.y - b.y);
  const heart = Array.from({ length: 6 }, (_, i) => { const a = (i / 6) * TAU; return [Math.cos(a) * 7, Math.sin(a) * 4 - 4, R.range(6, 9), 0, R.range(0.3, 0.44), Math.cos(a) * 15, Math.sin(a) * 8 - 3, 7.4]; });
  const burn = (p, half) => { const t = fx.t(); for (const f of fires) { if ((f.y < 0 ? -1 : 1) !== half) continue; const u = (t + 0.02 - f.t0) / 0.42; if (u <= 0 || u >= 1) continue; const grown = u < 0.22 ? ease.outBack(u / 0.22, 2.2) : 1 - smooth(0.4, 1, u); if (grown > 0.08) tongue(p, f.x, f.y, f.h * grown, f.w * (0.6 + 0.4 * grown), t * 2.2 + h01(f.k), f.k, C, 6.2 - u * 2.4); } };
  return {
    update(dt) { fx.update(dt); },
    drawBack(p) { fx.drawBack(p); burn(p, -1); },
    draw(p) { const t = fx.t(), k = Math.floor(t * 24 + 0.01); boil(p, heart, t, C, { seed: o.seed, rise: 10, light: 0.2 }); if (k < 2) flash(p, 0, -5, [30, 21][k], 11, C, o.seed + k, 6, 0.62); burn(p, 1); fx.draw(p); },
  };
}
