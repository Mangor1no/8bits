// The ink that stays where it burst up: whoever stands in it is in the Book.
import { Rng, fit, clamp, smooth, ease, pool, INK, VIOLET, LIE } from "./_book.js";
const LONG = 2.5;
export const meta = { name: "Ink pool", desc: "Ink that stands on the ground: it shimmers, rings run over it, bubbles come up; then it dries.", tags: ["ground", "8bits"], size: [64, 44], origin: [32, 24], duration: LONG, loop: false, fps: 24, exportFps: 12, bg: "ground", softEnd: false, cues: {}, options: { palette: VIOLET, seed: 48 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), up = Array.from({ length: 13 }, (_, i) => { const a = R.range(0, 6.28), d = R.range(2, 20); return { x: Math.cos(a) * d, y: Math.sin(a) * d * LIE, t0: 0.1 + i * 0.165, s: R.range(1.4, 2.8) }; });
  let t = 0;
  return {
    update(dt) { t += dt; },
    drawBack(p) {
      const r = 26 * ease.outBack(clamp(t / 0.16), 1.2) * (1 - smooth(LONG - 0.34, LONG, t)); pool(p, r, t, C, 3);
      for (const b of up) { const u = (t - b.t0) / 0.34; if (u <= 0 || u >= 1 || t > LONG - 0.4) continue; if (u < 0.75) { const s = b.s * ease.outCubic(u / 0.75); for (let j = -Math.ceil(s); j <= 0; j++) for (let i = -Math.ceil(s); i <= Math.ceil(s); i++) if (i * i + j * j <= s * s + 0.4) p.px(b.x + i, b.y + j, i + j < -s * 0.6 ? INK[4] : INK[2]); } else for (const [i, j] of [[-3, -2], [3, -2], [0, -4]]) p.px(b.x + i, b.y + j, INK[4]); }
    },
    draw() {},
  };
}
