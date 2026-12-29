// Two knives, one from each side: they cross before it.
import { cut, round, NOON, GRAINS, rad } from "./_sand.js";
/** The same arc, turned by a (rad) round the point right before it: so the two cross there. */
const aslant = (s, deg, a) => { const x = Math.cos(rad(deg)) * s.R, y = Math.sin(rad(deg)) * s.R * s.sy, c = Math.cos(a), d = Math.sin(a); return { ...s, rot: s.rot + a, cx: s.cx + x - (x * c - y * d), cy: s.cy + y - (x * d + y * c) }; };
const W = cut({ name: "Crossed knives", desc: "Two crescents that cross before it, one over the other.", palette: NOON, sparks: GRAINS, area: true, deep: true, seed: 88, size: [136, 116], origin: [68, 68], duration: 0.46, glint: 6, flicks: 8, shavings: 9,
  arcs: (deg, C) => [aslant(round(deg, { true: true, up: 9, ahead: 2, t0: -0.007, sweep: 0.05, hold: 0.06, trail: 0.16, hot: 0.22, ramp: C, k: 0.1, from: 78, to: -72, R: 32, W: 9, lines: [[4, 0.3, 0.95, 0.04]] }), deg, 0.42), aslant(round(deg, { true: true, up: 9, ahead: 2, t0: 0.022, sweep: 0.05, hold: 0.045, trail: 0.17, hot: 0.26, ramp: C, k: 0.1, from: -78, to: 72, R: 32, W: 10, lines: [[5, 0.25, 0.95, 0.04], [9, 0.45, 0.98]] }), deg, -0.42)] });
export const meta = W.meta, create = W.create;
