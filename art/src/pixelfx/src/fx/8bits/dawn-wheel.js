// Three or more stand round him: he goes round once with his blade at full stretch, and the light behind it closes to a ring.
// It turns as he does (the page's cbWheel): from his right, past what he faces, all the way round and a little on.
import { cut, round, loop, facing, clamp, ease, dust, P, TAU, LIE, DAWN } from "./_lio.js";
const TURN = 0.28;                                  // how long he turns
const W = cut({
  name: "Dawn wheel", desc: "The blade goes once round him at full stretch; its light closes to a ring, bursts outward over the ground and breaks up into sparks.", palette: DAWN, seed: 9, size: [148, 128], origin: [74, 74],
  duration: 0.74, round: true, glint: 11, flicks: 14, shavings: 34,
  arcs: (deg, C) => [round(deg, { true: true, from: 70, to: -276, R: 27, W: 5, t0: 0.02, sweep: TURN, hold: 0.02, trail: 0.16, even: true, ramp: C.slice(0, 6), up: 11, k: 0 }),
    round(deg, { true: true, from: 90, to: -300, R: 43, W: 16, t0: 0, sweep: TURN, hold: 0.05, trail: 0.22, even: true, hot: 0.4, ramp: C, up: 11, k: 0, lines: [[6, 0.2, 0.96, 0.05], [11.5, 0.35, 0.99], [17, 0.5, 0.92, 0.04]] })],
  ground(p, { t, C }) {                             // the ring that runs out as it closes
    const u = clamp((t - TURN * 0.8) / 0.3);
    if (u > 0 && u < 1) loop(p, (a, r) => [Math.cos(a) * r, Math.sin(a) * r * LIE], 34 + 24 * ease.outCubic(u), 3.4 * (1 - u), C, 5.6 - u * 3.6, (a) => u < 0.45 || Math.sin(a * 7 + 1) > u * 3 - 2.2);
  },
  land({ ps, lights, R, C }) {
    lights.add(0, -6, 52, C[3], 0.42, 0.3);
    for (let i = 0; i < 26; i++) { const a = R.range(0, TAU), v = R.range(70, 190); ps.spawn(P.SPARK, Math.cos(a) * 36, Math.sin(a) * 36 * LIE - 8, Math.cos(a) * v, Math.sin(a) * v * LIE - R.range(0, 50), R.range(0.16, 0.38)); }
    dust(R, ps, 16, 0, 0, 34, 0, 0, 3.6);
  },
});
export const meta = W.meta, create = W.create;
