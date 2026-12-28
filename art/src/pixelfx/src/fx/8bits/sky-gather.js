// While the Archer holds his arrow back: a star of the sky's eight winds turns on the ground under him, and stars come up out of it to his bow.
import { STARS, four, floorRing, links, h01, fit, clamp, TAU, LIE } from "./_stars.js";
const LONG = 0.8, N = 8, WIDE = 30;
export const meta = { name: "Sky gather", desc: "A compass of eight stars, joined by thin lines, turns on the ground under him; small stars rise from it and stream in.", tags: ["charge", "loop", "star", "8bits"], size: [104, 104], origin: [52, 74], duration: LONG, loop: true, fps: 30, exportFps: 20, bg: "ground",
  cues: {}, options: { palette: STARS, seed: 1 } };
const at = (a, r) => [Math.cos(a) * r, Math.sin(a) * r * LIE];
function rising(p, T, C, back) {                    // what comes up: each on its own way, in from the ring and up to the bow
  for (let i = 0; i < 14; i++) {
    const u = (h01(i + 40) + T) % 1, a = h01(i + 7) * TAU + u * 1.3, r = WIDE * (1 - 0.72 * u ** 1.4); if (Math.sin(a) < 0 !== back) continue;
    const [x, y] = at(a, r), z = 26 * u ** 1.6, Y = y - z; if (!back && Math.abs(x) < 12 && Y < -12) continue;
    p.line(x, Y + 1, x, Y + 2 + 5 * u, C[clamp(Math.round(4 - u * 2), 1, 4)]); four(p, x, Y, (1.2 + 1.8 * Math.sin(Math.PI * u)), C, 6 - u); p.glow(x, Y, 5, C[3], 0.22 * Math.sin(Math.PI * u));
  }
}
export function drawBack(p, t, o) {
  const C = fit(o.palette, 7), T = t / LONG, turn = (TAU / N) * T, stars = Array.from({ length: N }, (_, i) => at(turn + (i * TAU) / N, WIDE));
  p.glow(0, 0, 34, C[2], 0.2 + 0.05 * Math.sin(TAU * T));
  floorRing(p, 0, 0, WIDE + 3, 1, C, 2); floorRing(p, 0, 0, WIDE - 11, 1, C, 2, (a) => Math.sin(a * 16 - turn * 16) > 0);
  links(p, Array.from({ length: N }, (_, i) => stars[(i * 3) % N]), 1, C, 2.6, true);                    // from each star to the third one on
  stars.forEach(([x, y], i) => { four(p, x, y, (i % 2 ? 2.4 : 3.8) + 0.8 * Math.sin(TAU * (T + i * 0.37)), C, 6, 0, 1); p.glow(x, y, 7, C[3], 0.3); });
  rising(p, T, C, true);
}
export const draw = (p, t, o) => rising(p, t / LONG, fit(o.palette, 7), false);
