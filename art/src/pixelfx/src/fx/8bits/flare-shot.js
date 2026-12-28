// Flare Slash from the bow, the staff or the crossbow: the piece of the sun's edge flies off by itself, its flames blown back by its speed. It goes on for ever: the page and the game carry it along.
import { fit, clamp, TAU, LIE, DAWN, rad, h01 } from "./_sun.js";
export const meta = { name: "Flare shot", desc: "A crescent of the sun's edge flies ahead, white-hot in front, with flames streaming back from it and two thin arcs after it.", tags: ["projectile", "light", "8bits"], size: [100, 92], origin: [50, 60], duration: 0.4, loop: true, fps: 30, exportFps: 20, bg: "ground", views: true, dirs: 8, cues: {}, options: { palette: DAWN, deg: 0, seed: 3 } };
const HIGH = 14, R = 17, HALF = 72, THICK = 8.5;
function shot(p, t, o, half) {
  const C = fit(o.palette, 7), T = t / 0.4, SY = LIE + 0.2, a0 = rad(o.deg), ca = Math.cos(a0), sa = Math.sin(a0), at = (a, r, back) => [ca * back + Math.cos(a) * r, -HIGH + sa * SY * back + Math.sin(a) * r * SY];
  const mine = (a) => (Math.sin(a) < -0.01 ? -1 : 1) === half, off = (a) => { let d = ((a - a0) * 180) / Math.PI; d = ((d + 540) % 360) - 180; return d; };
  if (half < 0) p.glow(0, 0, 20, C[2], 0.16);        // its light on the ground under it
  if (half < 0) for (const [back, r, tone, wide, gap] of [[-34, R - 7, 3, 42, 0.42], [-27, R - 4, 4, 54, 0.2]]) {          // two thin arcs run after it, one worn thinner than the other: behind all who stand there, or they lie on his face as he lets it go
    const n = Math.ceil(r * TAU * 1.6);
    for (let j = 0; j < n; j++) { const a = (j / n) * TAU, d = off(a); if (Math.abs(d) >= wide || h01(Math.floor(d / 9) * 3 + back) < gap * (Math.abs(d) / wide)) continue; const [x, y] = at(a, r, back); p.px(x, y, C[tone]); if (Math.abs(d) < wide * 0.45) p.px(x - ca, y - sa * SY, C[tone]); }
  }
  // the crescent: broad in the middle, a point at both ends; its inner edge is torn into flames, blown back, each with a beat of its own
  const n = Math.ceil(R * TAU * 1.6);
  for (let j = 0; j < n; j++) {
    const a = (j / n) * TAU, d = off(a) / HALF; if (Math.abs(d) >= 1 || !mine(a)) continue;
    const g = (d + 1) * 3.5, i = Math.floor(g), v = g - i, beat = 0.5 + 0.5 * Math.sin(TAU * (T * (1 + (i % 2)) + h01(i + 3))), body = Math.pow(Math.cos(d * 1.57), 0.7), th = THICK * body, jag = (4 + 7 * beat) * body * Math.pow(1 - Math.abs(v * 2 - 1), 0.9);
    const [x, y] = at(a, R, -14);
    for (let q = 0; q < th + jag; q += 0.5) { const k = q < th ? (q / th) * 2.3 : 2.4 + ((q - th) / Math.max(1, jag)) * 2.2; p.px(x - ca * q, y - sa * SY * q, C[clamp(Math.round(6.4 - k), 1, 6)]); }
  }
  const [x, y] = at(a0, R - 2, -14); if (half > 0) { p.glow(x, y, 18, C[2], 0.42); p.glow(x, y, 9, C[4], 0.3); }
  if (half < 0) for (let i = 0; i < 10; i++) { const u = (T + h01(i + 20)) % 1, s = (h01(i + 30) - 0.5) * 30, d = -14 - 30 * u, X = ca * d - sa * s, Y = -HIGH + (sa * d + ca * s) * SY - 5 * u; p.line(X, Y, X - ca * 4 * (1 - u), Y - sa * SY * 4 * (1 - u), C[clamp(Math.round(5.4 - u * 4), 1, 6)]); }
}
export const drawBack = (p, t, o) => shot(p, t, o, -1);
export const draw = (p, t, o) => shot(p, t, o, 1);
