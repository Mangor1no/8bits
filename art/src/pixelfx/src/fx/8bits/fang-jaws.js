// The Pack Hunt's end of whoever has little left: a fox's jaws of light close on it.
import { Particles, Lights, P, Rng, fit, sparkle, clamp, ease, TAU, WARM, loop, flame, RED, FOX } from "./_fox.js";
const UP = 16, TEETH = [[-20, 8, 3], [-13, 17, 4.4], [-6, 8, 3], [0, 6.5, 2.6], [6, 8, 3], [13, 17, 4.4], [20, 8, 3]];      // [where along the jaw, how long, half as wide at its root]
export const meta = { name: "Pack Hunt, the end", desc: "Two rows of fangs of light snap shut, and what was between them burns away.", tags: ["impact", "fire", "fox", "8bits"], size: [136, 136], origin: [68, 88], duration: 0.72, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: { hit: 0.1 }, options: { palette: RED, deg: 0, seed: 94 } };
export function create(o) {
  const C = fit(o.palette, 7), F = fit(FOX, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 28, sparks: WARM }), lights = new Lights(), SHUT = 0.1;
  let t = 0, bit = false;
  const jaw = (p, s, gap, u) => {                   // s: -1 the upper one, 1 the lower one; u: how far it has burnt away
    const gum = (x) => s * (gap + 11 - 0.018 * x * x);                                                             // it is bowed, as a jaw is
    for (let x = -27; x <= 27; x++) {               // the gum, a band of fire
      const y = gum(x), hw = 4.6 * Math.pow(Math.max(0, 1 - Math.abs(x) / 28), 0.45) * (1 - u);
      for (let b = -hw; b <= hw; b++) p.px(x, y - UP + s * (b + 1), C[clamp(Math.round(5.4 - (Math.abs(b) / Math.max(1, hw)) * 2.6 - u * 3), 1, 6)]);
    }
    for (const [x0, long, wide] of TEETH) {         // and its fangs, white-hot, each with a dark rim
      const L = long * (1 - u * 0.9), y0 = gum(x0);
      for (const rim of [1, 0]) for (let q = 0; q <= L + rim * 1.6; q += 0.5) {
        const w = wide * Math.pow(Math.max(0, 1 - q / (L + rim * 1.6)), 0.8) + rim * 0.9; if (w < 0.3) continue;
        for (let b = -w; b <= w; b += 0.5) p.px(x0 + b, y0 - UP - s * q, C[rim ? 2 : clamp(Math.round(6 - Math.abs(b) / Math.max(1, w) * 0.9 - u * 3), 2, 6)]);
      }
    }
  };
  return {
    update(dt) {
      t += dt;
      if (!bit && t > SHUT) {
        bit = true; lights.add(0, -UP, 48, C[4], 0.8, 0.26);
        for (let i = 0; i < 34; i++) { const a = R.range(0, TAU), v = R.range(100, 270); ps.spawn(P.SPARK, 0, -UP, Math.cos(a) * v, Math.sin(a) * v * 0.6 - R.range(0, 30), R.range(0.14, 0.36)); }
        for (let i = 0; i < 28; i++) { const a = R.range(0, TAU), v = R.range(14, 70); ps.spawn(P.EMBER, Math.cos(a) * 14, -UP + Math.sin(a) * 9, Math.cos(a) * v, -R.range(16, 80), R.range(0.35, 0.62), F[R.int(3, 5)]); }
      }
      ps.update(dt); lights.update(dt);
    },
    drawBack(p) { ps.draw(p, "back"); },
    draw(p) {
      const k = clamp(t / SHUT), gap = t < SHUT ? 19 * (1 - Math.pow(k, 2.4)) + 1 : 1 - 2 * Math.sin(clamp((t - SHUT) / 0.09) * Math.PI), u = clamp((t - SHUT - 0.13) / 0.2);
      if (u < 1) { jaw(p, 1, gap, u ** 1.4); jaw(p, -1, gap, u ** 1.4); }
      const v = (t - SHUT) / 0.3;
      if (v > 0 && v < 1) loop(p, (a, r) => [Math.cos(a) * r, -UP + Math.sin(a) * r * 0.86], 14 + 40 * ease.outExpo(v), Math.max(1, 5 * (1 - v)), C, 6 - v * 4, (a) => v < 0.3 || Math.sin(a * 5 + 0.6) > v * 3.2 - 1.9);
      if (t > SHUT && t < SHUT + 0.14) { const q = (t - SHUT) / 0.14; sparkle(p, 0, -UP, 24 * ease.outBack(clamp(q * 4)) * (1 - q), C[6], C[5], 0.85); }
      for (let i = 0; i < 6; i++) { const w = clamp((t - SHUT - 0.05 - 0.02 * i) / 0.4), x = [-17, 11, -4, 18, 3, -11][i]; if (w > 0 && w < 0.86) flame(p, x, 2 + (i % 3) * 2 - 3, 24 * Math.sin(Math.PI * Math.min(1, w * 1.3 + 0.12)), 5, t, F, 6.6 - w * 3.6, i, x * 0.2); }
      ps.draw(p, "front"); lights.draw(p);
    },
  };
}
