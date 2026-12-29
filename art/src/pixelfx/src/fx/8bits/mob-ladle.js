// The slag imp swings its ladle round: that leaves its glow in the air, and what was still in it flies on.
import { cut, round, spits, slags, FORGE, FSPARK } from "./_slag.js";
const W = cut({ name: "Hot ladle", desc: "A crescent of red heat, and drops of slag that fly on out of it and lie there glowing.", palette: FORGE, sparks: FSPARK, area: true, deep: true, seed: 81, size: [136, 116], origin: [68, 68], duration: 0.54, glint: 5, flicks: 6, shavings: 6,
  arcs: (deg, C) => [round(deg, { true: true, up: 8, ahead: 3, t0: -0.007, sweep: 0.06, hold: 0.045, trail: 0.17, hot: 0.3, ramp: C, k: 0.1, from: 80, to: -82, R: 30, W: 12, lines: [[5, 0.25, 0.95, 0.04], [10, 0.45, 0.98]] })],
  land({ R, f, end }) { f.drops = spits(R, 16, end.x, end.y + 6, { at: Math.atan2(end.dy, end.dx), half: 0.95, near: 34, far: 120, lo: 20, hi: 95, h: 6, big: 1.9, t0: 0.05 }); },
  ground(p, { t, C, f }) { if (f.drops) slags(p, f.drops, t, C); } });
export const meta = W.meta, create = W.create;
