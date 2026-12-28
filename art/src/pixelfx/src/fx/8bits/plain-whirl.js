// The second: he only wanted back to where he was, and the sword goes on. Once round himself on one heel, and the heel digs itself in.
// The light keeps to the blade as he is drawn (novice.whirl): from behind his left side to before him in the first drawing, and in the next three all the way round.
import { cut, round, rolls, clods, throwsUp, fit, Rng, TAU, LIE, STEEL, EARTH, GLINT } from "./_plain.js";
const G = new Rng(3), soil = fit(EARTH, 5), bits = clods(G, 8, 0, 1, 0, 0, { wide: 74, up: 100, big: 1.5, t0: 0.05 });
const ring = Array.from({ length: 36 }, (_, i) => { const a = (i / 36) * TAU + G.range(-0.1, 0.1), far = G.range(7, 13); return { x: Math.cos(a) * 6, y: Math.sin(a) * 6 * LIE + 1, dx: Math.cos(a) * far, dy: Math.sin(a) * far * LIE, R: G.range(2.4, 3.9), up: G.range(0.2, 1.8), t0: 0.03 + ((i / 36) * 0.16), life: G.range(0.26, 0.42) }; });
const W = cut({
  name: "Plain whirl", desc: "The sword takes him once round himself: a ring of steel light, and earth ground up by his heel.", palette: STEEL, sparks: GLINT, seed: 8, size: [140, 120], origin: [70, 70], duration: 0.62, round: true, glint: 7, flicks: 8, shavings: 18, deep: true, apart: 26,
  arcs: (deg, C) => [round(deg, { true: true, from: -152, to: 66, R: 33, W: 9, t0: -0.012, sweep: 0.05, hold: 0.01, trail: 0.15, ramp: C, up: 12, k: 0 }),
    round(deg, { true: true, from: 70, to: 424, R: 35, W: 12, t0: 0.024, sweep: 0.13, hold: 0.03, trail: 0.2, even: true, hot: 0.25, ramp: C, up: 12, k: 0, lines: [[5, 0.25, 0.97, 0.05], [9.5, 0.45, 0.99]] })],
  ground(p, { t, C }) { throwsUp(p, bits, t, soil, 0, false); rolls(p, ring, t, C, 6); throwsUp(p, bits, t, soil, 0, true); },
});
export const meta = W.meta, create = W.create;
