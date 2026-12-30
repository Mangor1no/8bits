// The drummer beats what is before him, with both sticks: they cross.
import { cut, round, DUSK, SPARKS } from "./_mob.js";
const arc = (deg, C, from, to, t0, tilt) => { const s = round(deg, { true: true, up: 12, ahead: 3, t0, sweep: 0.05, hold: 0.04, trail: 0.13, hot: 0.2, ramp: C, k: 0.1, from, to, R: 29, W: 9, lines: [[4, 0.3, 0.95, 0.03]] }); return { ...s, rot: s.rot + tilt }; };
const W = cut({ palette: DUSK, sparks: SPARKS, area: true, deep: true, name: "Both sticks", desc: "Two short crescents that cross in front of him, one a moment after the other.", seed: 96, size: [112, 100], origin: [56, 60], duration: 0.38, glint: 6, flicks: 8, shavings: 7, arcs: (deg, C) => [arc(deg, C, 74, -52, -0.007, 0.42), arc(deg, C, -74, 52, 0.035, -0.42)] });
export const meta = W.meta, create = W.create;
