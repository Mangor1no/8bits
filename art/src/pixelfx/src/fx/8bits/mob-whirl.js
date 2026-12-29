// The scarecrow spins once round on its pole, the sickle far out; it loses straw as it does.
import { cut, round, straws, flies, STRAW, DUSK, SPARKS, fit, Rng } from "./_straw.js";
const S = fit(STRAW, 4), hay = straws(new Rng(66), 18, 0, -9, { r: 7, near: 40, far: 104, lo: 40, hi: 110, t0: 0.03 });
const W = cut({ name: "Sickle whirl", desc: "A cut right round it, and straw that flies off all round.", palette: DUSK, sparks: SPARKS, area: true, deep: true, round: true, seed: 66, size: [132, 112], origin: [66, 66], duration: 0.52, glint: 4, flicks: 5, shavings: 8,
  arcs: (deg, C) => [round(deg, { true: true, up: 8, ahead: 0, t0: -0.007, sweep: 0.17, hold: 0.05, trail: 0.2, even: true, hot: 0.2, ramp: C, k: 0.05, from: 112, to: -244, R: 35, W: 14, lines: [[5, 0.2, 0.96, 0.04], [10, 0.4, 0.98]] })],
  ground: (p, { t }) => flies(p, hay, t, S) });
export const meta = W.meta, create = W.create;
