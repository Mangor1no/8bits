// The rune that he leaves behind as he blinks: it turns, and small arcs run over it.
import { circle, crackle, fit, TAU, VOLT } from "./_volt.js";
const N = 16, FPS = 16;
export const meta = { name: "The rune that he leaves behind as he blinks", desc: "The circle turns one way, the star in it the other.", tags: ["ground", "loop", "lightning", "8bits"], size: [68, 54], origin: [34, 27], duration: N / FPS, loop: true, fps: 30, exportFps: FPS, bg: "ground", cues: {}, options: { palette: VOLT, seed: 4 } };
export function drawBack(p, t, o) {
  const C = fit(o.palette, 7), u = t / meta.duration, k = Math.floor(t * FPS + 0.01) % N;
  circle(p, 22, C, { turn: (u * TAU) / 7, spin: (-u * TAU) / 5, heat: 3.9 + 0.8 * Math.sin(u * TAU), signs: 7, points: 5, skip: 2, seed: 4, bold: 0.6 });
  if (k % 4 < 2) crackle(p, o.seed, k >> 1, 2, (R) => { const a = R.range(0, TAU), b = a + R.range(0.5, 1.1), q = 22 * R.range(0.5, 1); return [Math.cos(a) * q, Math.sin(a) * q * 0.6, Math.cos(b) * q, Math.sin(b) * q * 0.6]; }, C, 1.2, k % 2);
}
export function draw() {}
