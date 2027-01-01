// The spores hang over the grass for a while.
import { Rng, fit, clamp, smooth, TAU, LIE, mass, SPORE, SUNNY } from "./_meadow.js";
const LONG = 1.6;
export const meta = { name: "Spores that hang", desc: "A thin golden cloud, low over the grass: it drifts, glitters, and settles.", tags: ["ground", "8bits"], size: [84, 64], origin: [42, 38], duration: LONG, loop: false, fps: 24, exportFps: 12, bg: "ground", cues: {}, options: { palette: SUNNY, seed: 52 } };
export function create(o) {
  const C = fit(o.palette, 7), S = fit(SPORE, 5), R = new Rng(o.seed), all = Array.from({ length: 15 }, (_, i) => { const a = (i / 15) * TAU * 2.6, d = 27 * Math.sqrt((i + 0.5) / 15); return { x: Math.cos(a) * d, y: Math.sin(a) * d * LIE, R: R.range(3.4, 5.2), p: R.range(0, TAU) }; });
  const motes = Array.from({ length: 34 }, () => { const a = R.range(0, TAU), d = 29 * Math.sqrt(R.range(0, 1)); return { x: Math.cos(a) * d, y: Math.sin(a) * d * LIE, p: R.range(0, TAU), v: R.range(0.8, 1.6), c: 3 + R.int(0, 3) }; });
  let t = 0;
  return {
    update(dt) { t += dt; },
    drawBack(p) { const on = smooth(0, 0.18, t), off = smooth(LONG - 0.6, LONG, t); mass(p, all.map((l) => ({ x: l.x + 2 * Math.sin(t * 1.6 + l.p), y: l.y - 3 - 2 * off, R: l.R * on * (1 - 0.3 * off), w: 0.5 - 0.47 * off, heat: 0 })), t * 0.5, C, { seed: 3, S, up: 0.8, thin: 0.12, flow: 14, wild: 2.6, relief: 1.6 }); },
    draw(p) { const live = clamp(t / 0.1) * (1 - smooth(LONG - 0.4, LONG, t)); for (const m of motes) { if (Math.sin(m.p * 5 + t * 5 * m.v) < 0.5 - live * 0.7) continue; p.px(m.x + 3 * Math.sin(t * m.v + m.p), m.y - 5 - 4 * Math.sin(t * 1.3 * m.v + m.p * 2), C[m.c]); } },
  };
}
