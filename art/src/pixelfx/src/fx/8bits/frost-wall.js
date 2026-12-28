// A piece of the wall that Glacier Cleave leaves: it springs out of the ground, leans away from him and stands there. Each of the eight is another one, for the way it stands from him.
import { fit, hex, clamp, Rng, TAU, LIE, FROSTED, rad, tooth, teeth } from "./_lio.js";
const GROWS = 8, FPS = 24, N = 40;                  // its first drawings grow, the others go round: now and then a light runs up it
export const meta = { name: "Frost wall", desc: "A crag of ice bursts out of the ground and stands.", tags: ["ice", "8bits"], size: [64, 70], origin: [32, 54], duration: N / FPS, loop: true, fps: 30, exportFps: FPS, bg: "ground", views: true, dirs: 8,
  cues: { stands: GROWS }, options: { palette: FROSTED, deg: 0 } };
const built = {};
const crag = (deg) => built[deg] ??= (() => {
  const R = new Rng(300 + deg), out = Math.cos(rad(deg)), s = R.chance(0.5) ? 1 : -1, one = (x, y, h, t0, w) => tooth(x, y, h, t0, { lean: out * h * 0.2 + x * 0.34, w, life: 99 });
  return [one(-s * 7, -2, R.range(15, 19), 0.03, 8), one(s * 1, -1, R.range(27, 32), 0, 11.5), one(s * 8, 0, R.range(17, 22), 0.045, 8.5), one(-s * 4, 3, R.range(10, 13), 0.07, 7), one(s * 5, 4, R.range(6, 9), 0.09, 5.5), one(-s * 11, 1, R.range(5, 8), 0.1, 5), one(s * 13, 2, R.range(4, 7), 0.11, 4.5)];
})();
export function drawBack(p, t, o) {                 // the frozen ground it stands on
  const C = fit(o.palette, 7), wide = 17 * clamp(t / 0.12);
  for (let y = -9; y <= 9; y++) for (let x = -18; x <= 18; x++) { const d = Math.hypot(x, y / LIE), n = Math.sin(x * 0.9 + y * 1.3 + o.deg) * 1.8 + Math.sin(x * 0.4 - y * 0.8) * 1.4; if (d + n < wide - 1) p.dot(x, y + 1, hex(C[d + n > wide - 5 ? 4 : 3]), 0.55); }
}
export function draw(p, t, o) {
  const all = crag(o.deg), up = GROWS / FPS;
  if (t < up) { teeth(p, all, t); return; }
  const u = (t - up) / ((N - GROWS) / FPS);
  for (const [i, s] of [...all].sort((a, b) => a.y - b.y).entries()) { const g = clamp((u - 0.1 - i * 0.045) / 0.2); teeth(p, [{ ...s, t0: 0 }], g > 0 && g < 1 ? 0.0901 + g * 0.149 : 0.3); }
}
