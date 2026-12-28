// The Knight's full charge: the first light of a morning, going along the ground as far as it can. It goes on for ever:
// the page and the game carry it along.
import { fit, clamp, TAU, facing, round, smear, onSwing, LIE, DAWN } from "./_lio.js";

export const meta = { name: "Dawn wave", desc: "A great crescent of morning light runs along the ground, white at its front, its gold torn into tongues behind it.", tags: ["projectile", "light", "8bits"], size: [150, 132], origin: [75, 78], duration: 0.4, loop: true, fps: 30, exportFps: 20,
  bg: "ground", views: true, dirs: 8, cues: {}, options: { palette: DAWN, deg: 0, seed: 1 } };

const h01 = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
function wave(p, t, o, half) {
  const C = fit(o.palette, 7), f = facing(o.deg), T = t / 0.4;
  const one = (R, W, back, up, from, heat, tongues) => {
    const s = round(o.deg, { true: true, from: -from, to: from, R, W, up, ahead: back, k: 0, sy: LIE + 0.08 });
    smear(p, s, 0, s.span, W * 1.7, (u, r, out) => {
      const v = u / s.span, body = Math.pow(Math.sin(Math.PI * v), 0.75), g = v * tongues, i = Math.floor(g), frac = g - i;
      // each tongue is torn off further back as it goes: long in the middle, thin at its end
      const beat = 0.5 + 0.5 * Math.sin(TAU * (T + h01(i))), long = (0.72 + 0.98 * Math.pow(Math.sin(Math.PI * frac), 0.8) * (0.45 + 0.55 * beat)) * body, q = (s.R - r) / (W * long);
      if (body * W < 0.9 || q < 0 || q > 1) return;
      const edge = (s.R - r) / (W * body);
      out.c = C[clamp(Math.round(heat - (edge < 0.2 ? 0 : 0.6 + edge * 3.1)), 1, 6)];
      out.a = 1;
    }, half);
    for (let u = 0.15; u < s.span; u += 0.22) { const [x, y] = onSwing(s, R - W * 0.4, u), a = s.a0 + s.dir * u; if ((Math.sin(a) < 0 ? -1 : 1) === half) p.glow(x, y, 9 + W * 0.5, C[3], 0.17 * Math.sin((Math.PI * u) / s.span)); }
  };
  if (half < 0) { p.glow(f.x * 10, f.y * 10, 34, C[2], 0.22); }                 // its light on the ground under it
  one(25, 6, -26, 8, 58, 4.4, 5);                                                 // one comes after it
  one(34, 13, -17, 9, 72, 6.6, 7);
  for (let i = 0; i < 22; i++) {                                                  // what it leaves behind: streaks along the ground, and sparks that rise
    const s = h01(i) * 1.7 - 0.85, u = (h01(i + 40) + T) % 1, d = 6 - 22 * s * s - 34 * u, z = i % 3 ? 5 + 12 * h01(i + 70) + 8 * u : 1, x = f.x * d + f.rx * 32 * s, y = f.y * d + f.ry * 32 * s - z, k = 1 - u;
    if ((s * f.ry >= 0 ? 1 : -1) !== half) continue;
    const l = (i % 3 ? 3 : 9) * k;
    p.line(x, y, x - f.x * l, y - f.y * l, C[clamp(Math.round(5.6 - u * 4.4), 1, 6)]);
    if (i % 3) p.glow(x, y, 4, C[3], 0.16 * k);
  }
}
export const drawBack = (p, t, o) => wave(p, t, o, -1);
export const draw = (p, t, o) => wave(p, t, o, 1);
