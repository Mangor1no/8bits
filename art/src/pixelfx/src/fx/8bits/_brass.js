// The snuffer's bell: brass that rings, and round it the lights go out.
import { cut, round, fit, fumes, ringOf, SMOKE } from "./_book.js";
export const BRASS = ["#3a2030", "#6B3D20", "#B2782C", "#EAB746", "#ffd873", "#FFEA9E", "#fffdf0"];
export const OUT = fit(["#38285a", "#54407e", "#231937", "#0f0a1a", "#07050e", "#EAB746", "#fff6cc"], 7);         // for an arc, from its tail to its edge: night, and the brass before it
export const DINGS = ["#fffdf0", "#FFEA9E", "#EAB746", "#B2782C"];
/** His pole goes right round him, so far out. */
export const snuffs = (w) => cut({ palette: BRASS, sparks: DINGS, area: true, deep: true, round: true, duration: 0.56, glint: 6, flicks: 6, shavings: 6, ...w,
  arcs: (deg) => [round(deg, { true: true, up: 8, ahead: 0, t0: -0.007, sweep: 0.17, hold: 0.06, trail: 0.22, even: true, hot: 0.1, ramp: OUT, k: 0.05, from: 106, to: -254, R: w.R, W: w.W, lines: [[4, 0.15, 0.97, 0.05], [w.W - 4, 0.3, 0.98, 0.02]] })],
  land({ R, f }) { f.puffs = ringOf(R, 26, w.R * 0.74, w.R * 0.2, { big: 0.86, long: 0.62, t0: 0.1 }); },
  ground(p, { t, C, f }) { if (f.puffs) fumes(p, f.puffs, t, C, { S: SMOKE, seed: 7, hot: 0.001 }); } });
export * from "./_book.js";
