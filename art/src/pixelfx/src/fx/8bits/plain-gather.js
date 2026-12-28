// He holds the sword up, and lights come to it: small ones, like fireflies on a summer evening. He hasn't asked them to.
import { fit, clamp, facing, TAU, LIE, DAWN } from "./_plain.js";
export const meta = { name: "Plain gather", desc: "Little lights drift in from all around, up to the blade that he holds over his head, and it begins to glow.", tags: ["charge", "loop", "8bits"], size: [116, 112], origin: [58, 82], duration: 1.2, loop: true, fps: 30, exportFps: 20, bg: "ground", views: true, dirs: 8,
  cues: {}, options: { palette: DAWN, deg: 0, seed: 1 } };
const h01 = (n) => { const x = Math.sin(n * 91.7 + 17.3) * 43758.5453; return x - Math.floor(x); }, N = 22;
/** Where the middle of his blade is: over his right shoulder, and that is on the left of the picture as long as he looks more or less at us. */
export const blade = (deg) => [[45, 90, 135, 0].includes(deg) ? -13 : 13, -40];
/** The lights pass behind him, all of them: none across his face. */
export const drawBack = (p, t, o) => {
  const C = fit(o.palette, 7), T = t / 1.2, [bx, by] = blade(o.deg);
  for (let i = 0; i < N; i++) {                      // each comes in a curve of its own, slow at first, and is gone into the blade
    const u = (h01(i) + T) % 1; if (u < 0.04) continue;
    const spot = (v) => { const c = v * v, q = 44 * (1 - v) ** 0.8, b = h01(i + 40) * TAU + v * 1.9 * (i % 2 ? 1 : -1); return [bx * c + Math.cos(b) * q, by * c + Math.sin(b) * q * LIE - (6 + 18 * h01(i + 80)) * (1 - c) - Math.sin(v * 9 + i) * 2 * (1 - v)]; };
    const [x, y] = spot(u), [x1, y1] = spot(Math.max(0, u - 0.05)), glow = 0.5 + 0.5 * Math.sin(TAU * (T * 2 + h01(i + 7))), heat = clamp(2 + u * 3.4 + glow * 1.2, 1, 6);
    p.line(x1, y1, x, y, C[Math.round(clamp(heat - 2, 1, 6))]); p.px(x, y, C[Math.round(heat)]); if (i % 3 === 0) p.px(x + 1, y, C[Math.round(clamp(heat - 1, 1, 6))]);
    p.glow(x, y, 5 + 3 * glow, C[3], 0.16 + 0.16 * glow);
  }
};
export const draw = (p, t, o) => { const C = fit(o.palette, 7), s = Math.sin((TAU * t) / 1.2), [bx, by] = blade(o.deg); p.glow(bx, by, 15 + 2 * s, C[3], 0.3 + 0.08 * s); p.glow(bx, by - 6, 8, C[4], 0.24); };
