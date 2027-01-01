// A goose comes, and its feathers can hardly keep up.
import { wake, mass, fit, LINT, DOWN, DUSTY } from "./_meadow.js";
const D = fit(DOWN, 4);
const W = wake({ name: "Goose charge", desc: "Feathers fly off it and come down in its wake, and dust under its feet.", run: 0.82, life: 0.46, v: 200, wide: 11, every: 0.026, palette: DUSTY, seed: 54, size: [220, 200], origin: [110, 108],
  shed: (R, i) => ({ feather: i % 2 === 0, r: R.range(3.8, 5.8), high: R.range(9, 22), p: R.range(0, 6.28), v: R.range(5, 9) }),
  draw(p, live, t, C) {
    mass(p, live.filter(([q]) => !q.feather).map(([q, x, y, u]) => ({ x, y: y - 1 - 4 * u, R: q.r * (0.7 + 0.5 * u), w: 1.15 - u * 1.05, heat: 0 })), t * 0.4, C, { seed: 7, S: fit(LINT, 5), up: 0.84, thin: 0.1, flow: 20, wild: 2.4, relief: 2 });
    for (const [q, x, y, u] of live) {
      if (!q.feather) continue; const sway = Math.sin(u * q.v + q.p), fx = x + sway * 4, fy = y - q.high * (1 - u * u) - 2, tilt = Math.round(sway * 2);       // it rocks as it comes down
      if (u > 0.86 && Math.sin(u * 90) > 0) continue;
      for (let i = -2; i <= 2; i++) { const yy = fy + Math.round((i * tilt) / 4); p.px(fx + i, yy, D[i === -2 ? 1 : 3]); if (Math.abs(i) < 2) p.px(fx + i, yy + 1, D[1]); } p.px(fx + 3, fy + Math.round((3 * tilt) / 4), D[0]);
    }
  } });
export const meta = W.meta, create = W.create;
