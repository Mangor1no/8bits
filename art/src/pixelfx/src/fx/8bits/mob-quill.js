// The ink shade cuts with its quill as with a sabre, from its left to its right, and the ink flies off it.
import { cut, round, fit, Rng, spouts, throwsInk, INKED, VIOLET, VSPARK, rad } from "./_book.js";
import { facing } from "./_lio.js";
const W = cut({ name: "Quill cut", desc: "A crescent of wet ink with a violet edge; drops of it fly on.", palette: VIOLET, sparks: VSPARK, seed: 46, area: true, deep: true, size: [132, 116], origin: [66, 68], duration: 0.44, glint: 4, flicks: 3, shavings: 5,
  arcs: (deg) => [round(deg, { true: true, up: 10, ahead: 3, t0: -0.007, sweep: 0.06, hold: 0.045, trail: 0.17, hot: 0.05, ramp: INKED, k: 0.12, from: -84, to: 88, R: 34, W: 14, lines: [[5, 0.25, 0.95, 0.04], [11, 0.45, 0.98]] })],
  land({ R, f }) { f.ink = spouts(R, 9, 30, { at: Array.from({ length: 9 }, (_, i) => Math.atan2(f.y / 0.56, f.x) + (-0.9 + 2.5 * (i / 8)) + R.range(-0.1, 0.1)), near: 26, far: 74, lo: 40, hi: 100, big: 0.72 }); for (const s of f.ink) { s.y -= 8; s.t0 = 0.03; } },
  ground(p, { t, C, f }) { if (f.ink) throwsInk(p, f.ink, t, C); } });
export const meta = W.meta, create = W.create;
