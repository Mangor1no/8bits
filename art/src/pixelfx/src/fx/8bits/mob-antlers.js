// The stag rakes: every point of its antlers draws a line of its own.
import { cut, round } from "./_mob.js";
import { straws, flies, BLADES, fit, Rng, DUSK, SPARKS } from "./_beast.js";
const hay = straws(new Rng(118), 14, 0, -6, { r: 9, near: 30, far: 96, lo: 40, hi: 130, t0: 0.03 }), S = fit(BLADES, 4);
const W = cut({ name: "Antlers", desc: "Five thin crescents, one inside the other, go across before it, and torn grass flies.", palette: DUSK, sparks: SPARKS, area: true, deep: true, seed: 118, size: [156, 132], origin: [78, 78], duration: 0.5, glint: 5, flicks: 9, shavings: 10,
  arcs: (deg, C) => [[25, 3.4, 0.03], [32, 4.2, 0.015], [40, 6.2, -0.007]].map(([R, w, t0]) => round(deg, { true: true, up: 9, ahead: 3, t0, sweep: 0.065, hold: 0.045, trail: 0.17, hot: 0.26, ramp: C, k: 0.1, from: 84, to: -84, R, W: w, lines: R > 39 ? [[11, 0.22, 0.97, 0.05], [19, 0.3, 0.95, 0.05]] : [] })),
  ground: (p, { t }) => flies(p, hay, t, S) });
export const meta = W.meta, create = W.create;
