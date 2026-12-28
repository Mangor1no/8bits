// Venom gets into somebody.
import { VENOM, puff, Particles, Lights, P, Rng, fit, clamp, ease, TAU, h01 } from "./_nightshade.js";
import { HIGH } from "./_stars.js";
export const meta = { name: "Venom hit", desc: "A green splash, drops fly, three bubbles rise and burst.", tags: ["impact", "venom", "8bits"], size: [64, 72], origin: [32, 48], duration: 0.5, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: { hit: 0 }, options: { palette: VENOM, seed: 77 } };
export function create(o) {
  const C = fit(o.palette, 7), lights = new Lights(), drops = Array.from({ length: 11 }, (_, i) => { const a = (i / 11) * TAU + 0.5 * h01(i), v = 46 + 62 * h01(i + 20); return [Math.cos(a) * v, Math.sin(a) * v * 0.8 - 26, 1 + (i % 3 === 0 ? 1 : 0)]; }); let t = 0;
  lights.add(0, -HIGH, 22, C[3], 0.5, 0.16);
  return {
    update(dt) { t += dt; lights.update(dt); },
    draw(p) {
      const u = (t + 0.02) / 0.14;                   // the splash: a blot with uneven arms
      if (u < 1) p.shade(-16, -HIGH - 14, 16, -HIGH + 14, (x, y) => { const Y = y + HIGH, a = Math.atan2(Y, x), r = Math.hypot(x, Y), R = 13 * ease.outExpo(clamp(u * 2)) * (0.62 + 0.38 * Math.pow(Math.abs(Math.sin(a * 3.5 + 0.7)), 1.6) * (0.7 + 0.5 * Math.sin(a * 2 + 1))), hole = 11 * clamp((u - 0.42) / 0.5); if (r > R || r < hole) return; return C[r > R - 1.2 ? 2 : r < R * 0.5 ? 6 : 4]; });
      for (const [vx, vy, s] of drops) { const v = t; if (v > 0.34) continue; const x = vx * v, y = -HIGH + vy * v + 190 * v * v; for (let j = 0; j < s; j++) for (let i = 0; i < s; i++) p.px(x + i, y + j, C[v < 0.12 ? 5 : 3]); p.px(x - Math.sign(vx) * 1, y - 1, C[2]); }
      for (let i = 0; i < 3; i++) { const v = (t - 0.06 - i * 0.07) / 0.28; if (v <= 0 || v >= 1.12) continue; const x = [-7, 6, -1][i] + 1.6 * Math.sin(v * 7 + i), y = -HIGH - 2 - 17 * v - i * 3, r = [2.4, 3, 2][i]; if (v < 1) p.shade(x - r - 1, y - r - 1, x + r + 1, y + r + 1, (px, py) => { const d = Math.hypot(px - x, py - y); if (d > r + 0.3 || d < r - 0.9) return; return C[py < y && px < x ? 5 : 3]; }); else for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) p.px(x + a * (r + 1), y + b * (r + 1), C[4]); if (v < 1) p.px(x - 1, y - 1, C[6]); }
      lights.draw(p);
    },
  };
}
