// Venom Bloom withers: its petals fall, the vines draw back in.
import { VENOM, PETAL, FLAT, TALL, WIDE, onGround, flower, leaf, fit, clamp, ease, TAU, h01 } from "./_nightshade.js";
export const meta = { name: "Venom Bloom withers", desc: "The flower goes dark and drops its petals, and the vines draw back into the ground.", tags: ["venom", "ground", "8bits"], size: [124, 104], origin: [62, 66], duration: 0.5, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: VENOM, seed: 75 } };
export const drawBack = (p, t, o) => onGround(p, 1 - ease.inCubic(clamp((t - 0.04) / 0.4)), null, t < 0.08 ? 0 : 1);
export function draw(p, t, o) {
  const F = fit(PETAL, 5), k = clamp((t - 0.24) / 0.16); if (t < 0.12) flower(p, 1.02, 1, t < 0.06 ? 0 : 1); else if (k < 1) flower(p, 0.3 * (1 - k), 1 - k, 1);
  if (t > 0.1) for (let i = 0; i < 5; i++) { const u = clamp((t - 0.1 - i * 0.02) / 0.32); if (u >= 1) continue; const a = -Math.PI / 2 + (i * TAU) / 5, x = Math.cos(a) * (13 + 9 * u) + 3 * Math.sin(u * 7 + i), y = -TALL + Math.sin(a) * 9 + (TALL - Math.sin(a) * 3) * u * u; for (const e of [true, false]) leaf(p, x, y, a + u * (i % 2 ? 3 : -3), 8 * (1 - 0.5 * u), 4, [F[0], F[0], F[1], F[2]], e); }
}
