// The nightshade breathes out: its pollen rolls over the ground to the edge of its field.
import { VENOM, WIDE, FLAT, puff, fit, clamp, ease, TAU, loop, h01 } from "./_nightshade.js";
const N = 26;
export const meta = { name: "Venom Bloom, a breath", desc: "A ring of glowing pollen rolls out over the ground, as far as the venom reaches.", tags: ["venom", "ground", "8bits"], size: [128, 96], origin: [64, 54], duration: 0.46, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: VENOM, seed: 73 } };
function rolls(p, t, C, near) {
  const u = (t + 0.02) / 0.4; if (u >= 1.12) return;
  for (let i = 0; i < N; i++) { const a = (i / N) * TAU + 0.5 * (h01(i + 3) - 0.5); if (Math.sin(a) >= 0 !== near) continue; const v = u - 0.2 * h01(i + 9); if (v <= 0 || v >= 1) continue; const r = 7 + (WIDE - 9) * (0.74 + 0.28 * h01(i + 27)) * ease.outCubic(v), x = Math.cos(a) * r, y = Math.sin(a) * r * FLAT - 2 - 3 * v; puff(p, x, y, (1.6 + 4.4 * h01(i + 15) ** 1.6) * Math.min(1, v * 5), C, 5.2 - v * 2.6, clamp((v - 0.45) / 0.55)); p.glow(x, y, 9, C[3], 0.24 * (1 - v)); }
}
export function drawBack(p, t, o) { const C = fit(o.palette, 7), u = (t + 0.02) / 0.4; if (u < 1) loop(p, (a, r) => [Math.cos(a) * r, Math.sin(a) * r * FLAT], 6 + (WIDE - 6) * ease.outCubic(u), 3.6 * (1 - u) + 0.8, C, 5.6 - u * 3.4, (a) => u < 0.6 || Math.sin(a * 7) > u * 3 - 2.6); rolls(p, t, C, false); }
export const draw = (p, t, o) => rolls(p, t, fit(o.palette, 7), true);
