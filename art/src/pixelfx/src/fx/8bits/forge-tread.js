// The Forge Titan walks: a foot comes down, and earth rolls out from under its sole to both sides, low over the ground.
import { mass, fit, smooth, Rng, FORGE } from "./_forge.js";
import { DUST } from "./_titan.js";
export const meta = { name: "The Titan's tread", desc: "Earth rolls out from under its sole to both sides, low, and settles.", tags: ["ground", "8bits"], size: [80, 44], origin: [40, 28], duration: 0.5, loop: false, softEnd: false, fps: 30, exportFps: 12, bg: "ground", cues: {}, options: { palette: FORGE, seed: 7 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed); let t = 0;
  const earth = [-1, 1].flatMap((k) => Array.from({ length: 13 }, (_, i) => { const q = (i + R.range(0, 0.9)) / 13; return { k, far: 7 + 15 * q, y: R.range(-2.6, 3.4) * (1 - 0.5 * q), R: 5.6 - 2.2 * q + R.range(-0.5, 0.5), up: R.range(0.5, 3.4), t0: 0.05 * q, life: 0.5 - 0.1 * q }; }));
  return {
    update(dt) { t += dt; }, draw() {},
    drawBack(p) {
      const live = []; for (const l of earth) { const u = (t + 0.05 - l.t0) / l.life; if (u < 0 || u >= 1) continue; const g = 1 - (1 - u) ** 2.6; live.push({ x: l.k * (5 + (l.far - 5) * g), y: l.y - l.up * g - l.R * 0.3, R: l.R * (0.62 + 0.42 * g), w: 1 - smooth(0.34, 1, u) * 0.96, heat: 0 }); }
      mass(p, live, t * 0.4, C, { seed: o.seed, S: DUST, up: 0.8, thin: 0.06, flow: 24, wild: 1.5 });
    },
  };
}
