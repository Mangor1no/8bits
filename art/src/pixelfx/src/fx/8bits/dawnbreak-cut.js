// Dawnbreaker Cut. "Step in, turn the wrist, cut upward like the sun rising."
import { cut, over, DAWN, P } from "./_lio.js";
const up = (s) => ({ ...s, a0: s.a0 + s.dir * s.span, dir: -s.dir });      // the way of a stroke that comes down, the other way round
const W = cut({ name: "Dawnbreaker Cut", desc: "A stroke from the ground up over his head, white-hot at its edge, and the light of a morning flies up from it.", palette: DAWN, seed: 9, upright: true, size: [168, 160], origin: [84, 104], duration: 0.6, glint: 12, flicks: 16, shavings: 18,
  arcs: (deg, C) => [up(over(deg, { from: 96, to: -30, R: 27, W: 6, t0: 0.03, ramp: C.slice(0, 5) })), up(over(deg, { from: 112, to: -42, R: 40, W: 17, t0: 0, sweep: 0.06, hold: 0.07, trail: 0.24, hot: 0.45, ramp: C, lines: [[7, 0.2, 0.92, 0.06], [12.5, 0.35, 0.97]] }))],
  land({ ps, R, f, end }) { for (let i = 0; i < 18; i++) ps.spawn(P.SPARK, end.x + R.range(-8, 8), end.y + R.range(-3, 5), R.range(-60, 60) + f.x * 40, -R.range(50, 170), R.range(0.2, 0.44)); },
});
export const meta = W.meta, create = W.create;
