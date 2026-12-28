// Pinning Shot: his arrow stands in their shadow, and holds them by it. Stars round their feet, joined by lines, and from each a thread of light to them.
import { STARS, four, links, h01, fit, clamp, TAU, LIE } from "./_stars.js";
const LONG = 1, N = 6, FAR = [25, 19, 26, 21, 24, 18];
export const meta = { name: "Pinned", desc: "An arrow of light stands in the ground at their feet; six stars round it, joined by lines like a picture in the sky, hold them with threads of light.", tags: ["loop", "star", "8bits"], size: [96, 88], origin: [48, 58], duration: LONG, loop: true, fps: 30, exportFps: 12, bg: "ground", cues: {}, options: { palette: STARS, seed: 1 } };
const ring = Array.from({ length: N }, (_, i) => { const a = (i * TAU) / N + 0.62 + 0.3 * (h01(i + 8) - 0.5); return [Math.cos(a) * FAR[i], Math.sin(a) * FAR[i] * LIE]; });
function thread(p, [x, y], i, T, C) {               // it hangs, and something runs along it to him
  const tx = x * 0.22, ty = -13 + 5 * h01(i + 2), n = 20, run = (T + i * 0.23) % 1;
  for (let k = 0; k <= n; k++) { const q = k / n, X = x + (tx - x) * q, Y = y + (ty - y) * q + 4.5 * Math.sin(Math.PI * q) + 0.6 * Math.sin(TAU * (T * 2 + q)) * Math.sin(Math.PI * q); p.px(X, Y, C[Math.abs(q - run) < 0.09 ? 6 : 3]); }
}
export function drawBack(p, t, o) {
  const C = fit(o.palette, 7), T = t / LONG;
  p.glow(0, 0, 26, C[2], 0.26); links(p, ring, 1, C, 3.4 + 0.6 * Math.sin(TAU * T), true);
  ring.forEach((q, i) => { if (q[1] < 0) { thread(p, q, i, T, C); four(p, ...q, 3 + 0.8 * Math.sin(TAU * (T + i * 0.4)), C); p.glow(...q, 8, C[3], 0.34); } });
}
export function draw(p, t, o) {
  const C = fit(o.palette, 7), T = t / LONG;
  ring.forEach((q, i) => { if (q[1] >= 0) { thread(p, q, i, T, C); four(p, ...q, 3 + 0.8 * Math.sin(TAU * (T + i * 0.4)), C); p.glow(...q, 8, C[3], 0.34); } });
  const X = 2, Y = 8, L = 25, wx = -0.4, wy = -0.917, at = (d, s = 0) => [X + wx * d - wy * s, Y + wy * d + wx * s];         // the arrow: its point is in the ground, before them
  for (let s = -5; s <= 5; s++) p.px(X + s, Y + 1, C[Math.abs(s) < 3 ? 1 : 0]);
  for (let d = 0; d <= L + 2; d += 0.5) for (let s = -2; s <= 2; s += 0.5) p.px(...at(d, s), C[0]);          // (a dark edge all round it, or it is lost among the lines)
  for (let d = L - 7; d <= L + 2; d += 0.5) for (const s of [-3.6, 3.6]) p.px(...at(d, s), C[0]);
  for (let d = L - 6; d <= L; d += 0.5) for (const s of [-1, 1]) { p.px(...at(d + 0.6, s * 1.6), C[4]); p.px(...at(d + 1.4, s * 2.6), C[3]); }
  for (let d = 0; d <= L; d += 0.5) for (const s of [-0.5, 0.5]) p.px(...at(d, s), C[d < 6 ? 6 : (d + 40 - T * 20) % 20 < 4 ? 6 : 5]);
  p.glow(...at(9), 13, C[3], 0.4); four(p, X, Y, 3 + 1.4 * Math.max(0, Math.sin(TAU * T * 2)), C, 6, 0, 0.8);
}
