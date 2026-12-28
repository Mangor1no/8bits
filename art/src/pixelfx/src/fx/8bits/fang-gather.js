// While he holds his blow back, crouched: fox-fire comes to him. Small flames float round him, one after another, and draw closer; the ground smoulders under him.
import { flame, FOX, h01, fit, clamp, TAU, LIE } from "./_fox.js";
export const meta = { name: "Fang gather", desc: "Seven fox-fires float round him in a ring and draw closer, embers stream in along the ground, and the ground smoulders at his feet.", tags: ["charge", "loop", "fire", "8bits"], size: [116, 108], origin: [58, 72], duration: 0.8, loop: true, fps: 30, exportFps: 20, bg: "ground",
  cues: {}, options: { palette: FOX, seed: 1 } };
const N = 7;
function gather(p, t, o, back) {
  const C = fit(o.palette, 7), T = t / 0.8;
  for (let i = 0; i < 16; i++) {                    // what smoulders streams in
    const a = h01(i + 11) * TAU, u = (h01(i + 50) + T) % 1, r = 44 * (1 - u) ** 0.8 + 7, turn = a + u * 0.9;
    if ((Math.sin(turn) < 0) !== back || u < 0.06 || u > 0.95) continue;
    const x = Math.cos(turn) * r, y = Math.sin(turn) * r * LIE - 2 - 5 * h01(i + 90) * u, c = C[clamp(Math.round(2 + u * 4), 2, 6)];
    p.line(x, y, x + Math.cos(turn - 0.3) * (2 + 3 * u), y + Math.sin(turn - 0.3) * (2 + 3 * u) * LIE, c); p.glow(x, y, 4, C[3], 0.16 * u);
  }
  const ring = Array.from({ length: N }, (_, i) => { const a = TAU * ((i + T) / N) + 0.3, r = 27 + 3 * Math.sin(TAU * (T + i * 0.37)); return { a, x: Math.cos(a) * r, y: Math.sin(a) * r * LIE, z: 3 + 2.5 * Math.sin(TAU * (T + i * 0.61)), i }; }).sort((a, b) => a.y - b.y);
  for (const q of ring) {                           // the fires themselves: each goes on to where the next one was
    if ((Math.sin(q.a) < 0) !== back) continue;
    const big = 0.86 + 0.14 * Math.sin(TAU * (2 * T + q.i * 0.3));
    p.glow(q.x, q.y - q.z - 4, 11, C[3], 0.34);
    flame(p, q.x, q.y - q.z, 12 * big, 3.6 * big, TAU * T / 19 * 2, C, 6.8, q.i, Math.sin(q.a) * 3);
  }
  if (!back) p.glow(0, 0, 22, C[3], 0.13 + 0.05 * Math.sin(TAU * T));
}
export const drawBack = (p, t, o) => gather(p, t, o, true);
export const draw = (p, t, o) => gather(p, t, o, false);
