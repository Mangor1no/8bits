// Before he has a class, the first swing: from as far behind his shoulder as it goes, and on past him till it has pulled him round.
import { cut, round, STEEL, GLINT } from "./_plain.js";
const W = cut({
  name: "Plain cut", desc: "Plain steel in daylight: a wide, thin crescent that goes much further round him than it should.", palette: STEEL, sparks: GLINT, seed: 4, size: [140, 120], origin: [70, 72], duration: 0.56, glint: 6, flicks: 7, shavings: 12, deep: true, apart: 26,
  arcs: (deg, C) => [round(deg, { true: true, from: 126, to: -132, R: 34, W: 12, t0: -0.007, sweep: 0.12, hold: 0.03, trail: 0.2, ramp: C, hot: 0.2, tilt: 0.1, lines: [[5, 0.25, 0.95, 0.05], [9.5, 0.4, 0.98]] })],
});
export const meta = W.meta, create = W.create;
