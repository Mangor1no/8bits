// The hollow knight's sword goes right round before him, from far on his left to far on his right.
import { cut, round, ECLIPSE, VIOLET, VSPARK } from "./_book.js";
const W = cut({ name: "Hollow sweep", desc: "A great crescent with a white edge and night in its middle; violet runs after it.", palette: VIOLET, sparks: VSPARK, seed: 41, area: true, deep: true, size: [140, 120], origin: [70, 68], duration: 0.46, glint: 7, flicks: 7, shavings: 10,
  arcs: (deg) => [round(deg, { true: true, up: 9, ahead: 3, t0: -0.007, sweep: 0.075, hold: 0.05, trail: 0.18, hot: 0.12, ramp: ECLIPSE, k: 0.1, from: -116, to: 110, R: 43, W: 19, lines: [[6, 0.25, 0.95, 0.04], [13, 0.4, 0.98, 0.02], [19, 0.55, 0.99]] })] });
export const meta = W.meta, create = W.create;
