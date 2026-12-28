// Storm Rune: it turns, and small arcs run over it.
import { circle, crackle, fit, TAU, VOLT } from "./_volt.js";
const N = 16, FPS = 16;
export const meta = { name: "Storm Rune", desc: "The circle turns one way, the star in it the other.", tags: ["ground", "loop", "lightning", "8bits"], size: [90, 68], origin: [45, 34], duration: N / FPS, loop: true, fps: 30, exportFps: FPS, bg: "ground", cues: {}, options: { palette: VOLT, seed: 9 } };
export function drawBack(p, t, o) {
  const C = fit(o.palette, 7), u = t / meta.duration, k = Math.floor(t * FPS + 0.01) % N;
  circle(p, 33, C, { turn: (u * TAU) / 11, spin: (-u * TAU) / 7, heat: 3.9 + 0.8 * Math.sin(u * TAU), signs: 11, points: 7, skip: 3, seed: 9, bold: 1.4 });
  if (k % 4 < 2) crackle(p, o.seed, k >> 1, 3, (R) => { const a = R.range(0, TAU), b = a + R.range(0.5, 1.1), q = 33 * R.range(0.5, 1); return [Math.cos(a) * q, Math.sin(a) * q * 0.6, Math.cos(b) * q, Math.sin(b) * q * 0.6]; }, C, 1.2, k % 2);
}
export function draw() {}
