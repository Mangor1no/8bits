// The second: round from his left to his right, low and broad. The air behind the axe freezes, and what falls out of it stands in the ground.
import { cut, round, teeth, tooth, facing, rad, dust, FROSTED, P, LIE, clamp, smooth } from "./_lio.js";
const FROM = -112, TO = 112, SWEEP = 0.075;
const PLAN = [[-92, 27, 7], [-64, 31, 10], [-38, 29, 8], [-12, 33, 13], [14, 30, 9], [40, 32, 12], [66, 29, 8], [92, 28, 10]];
const plans = {};
const plan = (deg) => plans[deg] ??= PLAN.map(([a, r, h], i) => { const b = rad(deg + a), x = Math.cos(b), y = Math.sin(b); return tooth(x * r, y * r * LIE, h, 0.02 + SWEEP * (a - FROM) / (TO - FROM) + (i % 2) * 0.012, { lean: x * h * 0.42, life: 0.3 + (i % 3) * 0.04 }); });
const W = cut({
  name: "Frost sweep", desc: "The axe goes round low from one side to the other; the air behind it freezes to a broad crescent, and teeth of ice spring up one after another under it.", palette: FROSTED, deep: true, sparks: ["#ffffff", "#dcfbff", "#a6ecff", "#62c8f4"], seed: 12, size: [152, 128], origin: [76, 74], duration: 0.6, glint: 9, flicks: 12, shavings: 20,
  arcs: (deg, C) => [round(deg, { true: true, from: FROM + 14, to: TO - 8, R: 25, W: 5, t0: 0.02, sweep: SWEEP, trail: 0.15, ramp: C.slice(0, 6), up: 10, k: 0.06 }),
    round(deg, { true: true, from: FROM, to: TO, R: 41, W: 18, t0: -0.005, sweep: SWEEP, hold: 0.045, trail: 0.2, hot: 0.34, ramp: C, up: 10, k: 0.06, lines: [[7, 0.25, 0.94, 0.05], [13, 0.4, 0.99], [18, 0.5, 0.9, 0.04]] })],
  land({ ps, R, f }) { dust(R, ps, 9, f.x * 20, f.y * 20, 20, 0, 0, 3.4); },
});
export const meta = W.meta;
export function create(o) {
  const c = W.create(o), T = plan(o.deg); let t = 0;
  return { update(dt) { t += dt; c.update(dt); }, drawBack(p) { teeth(p, T, t, -1); c.drawBack(p); }, draw(p) { teeth(p, T, t, 1); c.draw(p); } };
}
