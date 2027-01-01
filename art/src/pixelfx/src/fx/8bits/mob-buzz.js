// A bumblebee darts: its hum hangs in the air behind it.
import { wake, SUNNY } from "./_meadow.js";
const W = wake({ name: "Dart", desc: "Three thin lines behind it in the air, and a little gold dust out of its coat.", run: 0.33, life: 0.24, v: 380, wide: 7, every: 0.011, palette: SUNNY, seed: 56, size: [220, 200], origin: [110, 112],
  shed: (R, i) => ({ side: [-0.8, 0, 0.8, 0.3][i % 4] + (i % 4 === 3 ? R.range(-0.9, 0.5) : 0), line: i % 4 !== 3, high: [13, 10, 13, 12][i % 4], p: R.range(0, 6.28) }),
  draw(p, live, t, C, x, y) {
    for (const [q, px, py, u] of live) {
      if (!q.line) { p.px(px + Math.sin(q.p) * 4, py - q.high + 14 * u * u, C[5]); continue; }
      if (u > 0.62) continue; const long = 17 * (1 - u); for (let i = 0; i < long; i++) p.px(px - x * i, py - y * i - q.high, C[i < long * 0.35 ? 5 : i < long * 0.7 ? 4 : 3]);
    }
  } });
export const meta = W.meta, create = W.create;
