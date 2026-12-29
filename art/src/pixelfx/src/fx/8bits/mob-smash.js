// And from over his shoulder straight down before him.
import { cut, over, ECLIPSE, VIOLET, VSPARK } from "./_book.js";
const W = cut({ name: "Hollow smash", desc: "Straight down from over his shoulder: a white edge, night in its middle.", palette: VIOLET, sparks: VSPARK, seed: 42, area: true, upright: true, size: [124, 116], origin: [62, 72], duration: 0.42, glint: 7, flicks: 6, shavings: 7,
  arcs: (deg) => [over(deg, { from: 150, to: -24, R: 34, W: 15, up: 14, t0: -0.007, sweep: 0.06, hold: 0.045, trail: 0.16, hot: 0.12, ramp: ECLIPSE, lines: [[6, 0.3, 0.95, 0.04], [12, 0.5, 0.98]] })] });
export const meta = W.meta, create = W.create;
