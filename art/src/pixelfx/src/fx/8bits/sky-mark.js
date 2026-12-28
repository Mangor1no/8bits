// The Mark: a star of his stands over whoever a Starshot went through. It is placed over their head.
import { STARS, GILT, four, h01, fit, clamp, TAU } from "./_stars.js";
export const meta = { name: "Mark", desc: "A star in a turning ring of four small ones.", tags: ["loop", "star", "8bits"], size: [40, 40], origin: [20, 20], duration: 1.2, loop: true, fps: 30, exportFps: 12, bg: "ground", cues: {}, options: { palette: STARS, seed: 1 } };
export function draw(p, t, o) {
  const C = fit(o.palette, 7), T = t / 1.2, beat = Math.pow(Math.max(0, Math.sin(TAU * T * 2)), 6), y = Math.round(1.2 * Math.sin(TAU * T));
  for (let i = 0; i < 4; i++) { const a = (TAU / 4) * (T + i), x = Math.cos(a) * 8.5, Y = y + Math.sin(a) * 8.5 * 0.42; p.px(x, Y, C[Math.sin(a) < 0 ? 3 : 5]); p.px(x - Math.cos(a + 1.57), Y - Math.sin(a + 1.57) * 0.42, C[Math.sin(a) < 0 ? 2 : 3]); }
  p.glow(0, y, 11, C[3], 0.36 + 0.24 * beat); four(p, 0, y, 5.6 + 1.6 * beat, C, 6, 0, 1.24);
}
