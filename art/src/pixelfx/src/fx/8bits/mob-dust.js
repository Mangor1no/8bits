// A hedgehog comes rolling: dust and grass stay behind it.
import { wake, blown, flies, mass, fit, LINT, BLADES, DUSTY, SOIL } from "./_meadow.js";
const G = fit(BLADES, 4), E = fit(SOIL, 5);
const W = wake({ name: "Rolling", desc: "Dust rolls up behind it and lies down again, and it throws up grass and crumbs of earth.", run: 0.56, life: 0.3, v: 250, wide: 5, every: 0.02, palette: DUSTY, seed: 53, size: [200, 180], origin: [100, 96],
  shed: (R) => ({ r: R.range(4.6, 7.2), up: R.range(2, 7), fly: R.range(8, 22), x: R.range(-7, 7), crumb: R.int(0, 3) }),
  draw(p, live, t, C) {
    mass(p, live.map(([q, x, y, u]) => ({ x, y: y - 1 - q.up * u, R: q.r * (0.7 + 0.5 * u), w: 1.15 - u * 1.05, heat: 0 })), t * 0.4, C, { seed: 6, S: fit(LINT, 5), up: 0.84, thin: 0.1, flow: 20, wild: 2.4, relief: 2 });
    for (const [q, x, y, u] of live) { if (q.crumb > 1) continue; const z = q.fly * 4 * u * (1 - u), c = q.crumb ? G[2] : E[1]; p.px(x + q.x * u, y - z, c); p.px(x + q.x * u + 1, y - z, c); if (!q.crumb) p.px(x + q.x * u, y - z - 1, E[3]); }
  } });
export const meta = W.meta, create = W.create;
