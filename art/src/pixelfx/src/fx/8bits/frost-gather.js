// While he holds his blow back: the cold comes to him along the ground, and the ground freezes round his feet.
import { fit, clamp, TAU, LIE, FROSTED, tooth, teeth } from "./_lio.js";
export const meta = { name: "Frost gather", desc: "Frost creeps in to him over the ground, snow streams in through the air, and a ring of ice grows round his feet.", tags: ["charge", "loop", "ice", "8bits"], size: [116, 104], origin: [58, 70], duration: 0.8, loop: true, fps: 30, exportFps: 20, bg: "ground",
  cues: {}, options: { palette: FROSTED, seed: 1 } };
const h01 = (n) => { const x = Math.sin(n * 91.7 + 17.3) * 43758.5453; return x - Math.floor(x); };
const RING = Array.from({ length: 11 }, (_, i) => { const a = (i / 11) * TAU + 0.2, r = 15 + 4 * h01(i + 7), x = Math.cos(a) * r; return tooth(x, Math.sin(a) * r * LIE, 4 + 5 * h01(i + 31), 0, { lean: x * 0.16, w: 3.4 }); });
function gather(p, t, o, back) {
  const C = fit(o.palette, 7), T = t / 0.8, half = back ? -1 : 1;
  for (let i = 0; i < 9; i++) {                     // frost that creeps in, branching: thin far out, white as it comes
    const a = (i / 9) * TAU + 0.35, u = (T + h01(i + 3)) % 1, r1 = 44 - 30 * u, r0 = Math.min(46, r1 + 7 + 9 * Math.sin(Math.PI * u));
    if ((Math.sin(a) < 0) !== back || u > 0.93) continue;
    const pt = (r, s) => [Math.cos(a) * r - Math.sin(a) * s, (Math.sin(a) * r + Math.cos(a) * s) * LIE], zig = (r) => Math.sin(r * 0.55 + i) * 1.6;
    for (let r = r0; r > r1; r -= 2) { const [x0, y0] = pt(r, zig(r)), [x1, y1] = pt(r - 2, zig(r - 2)); p.line(x0, y0, x1, y1, C[clamp(Math.round(2 + 4 * (r0 - r) / (r0 - r1)), 1, 6)]); }
    for (const [q, s] of [[0.35, 5], [0.7, -4]]) { const r = r1 + (r0 - r1) * q, [x0, y0] = pt(r, zig(r)), [x1, y1] = pt(r + 4, zig(r) + s); p.line(x0, y0, x1, y1, C[3]); }
    const [x, y] = pt(r1, zig(r1)); p.glow(x, y, 6, C[4], 0.22 * u);
  }
  for (let i = 0; i < 20; i++) {                   // and snow
    const a = h01(i + 11) * TAU, u = (h01(i + 50) + T) % 1, r = 46 * (1 - u * u) + 6, z = 8 + 26 * h01(i + 90) * u + 5 * u;
    if ((Math.sin(a) < 0) !== back || u < 0.08 || u > 0.94) continue;
    const x = Math.cos(a + u * 0.7) * r, y = Math.sin(a + u * 0.7) * r * LIE - z, big = i % 3 === 0;
    p.px(x, y, C[clamp(Math.round(3 + u * 3.4), 2, 6)]);
    if (big) for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) p.px(x + dx, y + dy, C[clamp(Math.round(1.6 + u * 3), 1, 5)]);
    p.glow(x, y, 4, C[4], 0.16 * u);
  }
  RING.forEach((s, i) => teeth(p, [{ ...s, h: s.h * (0.9 + 0.1 * Math.sin(TAU * (T + i / 11))), life: 99 }], 0.09 + 0.15 * ((T * 2 + i / 11) % 2), half));      // a glint goes round it
  if (!back) p.glow(0, 0, 24, C[3], 0.14 + 0.05 * Math.sin(TAU * T));
}
export const drawBack = (p, t, o) => gather(p, t, o, true);
export const draw = (p, t, o) => gather(p, t, o, false);
