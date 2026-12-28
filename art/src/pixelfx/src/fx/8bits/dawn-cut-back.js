// The second: back again and up, from his left hip to over his right shoulder. More light than in the first.
import { cut, round, DAWN } from "./_lio.js";
const W = cut({
  name: "Dawn cut, back", desc: "The second cut comes back and rises: wider than the first, with an echo of itself inside it.", palette: DAWN, deep: true, seed: 5, glint: 9, flicks: 12, shavings: 16, duration: 0.5,
  arcs: (deg, C) => [round(deg, { from: -64, to: 84, R: 23, W: 5, t0: 0.025, trail: 0.16, ramp: C.slice(0, 6), tilt: -0.2, up: 12 }),
    round(deg, { from: -100, to: 104, R: 38, W: 15, t0: -0.007, hot: 0.4, ramp: C, tilt: -0.2, up: 13, lines: [[6, 0.25, 0.94, 0.05], [11, 0.4, 0.99], [16, 0.5, 0.9, 0.04]] })],
});
export const meta = W.meta, create = W.create;
