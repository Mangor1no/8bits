// What the shadow folk's blows leave behind. Their light is the last of the day: night violet where it is cold, then the red and the gold of a sun that is almost gone, and white-hot only at the edge. It is theirs alone.
import { mass } from "./_forge.js";
import { cut, round, over, rolls, clods, throwsUp, crack, cracks, dust, loop, fit, clamp, smooth, ease, Particles, Lights, P, PF, Rng, TAU, LIE } from "./_plain.js";
export const DUSK = ["#1c1236", "#43256e", "#8a3c92", "#dc5a78", "#ff9650", "#ffd792", "#fffaec"];
export const SMOKE = ["#150e24", "#231937", "#38285a", "#54407e", "#7a62a8"];                    // what they are made of
export const SPARKS = ["#fffaec", "#ffd792", "#ff9650", "#dc5a78"];
export const GOLD = ["#ffffff", "#fff0b0", "#ffce5a", "#f09030"];                               // what comes off one who is free

/** A cut round one of them, as far as its mark on the ground says. from, to: degrees, + to its right. */
export const mobCut = (w) => cut({ palette: DUSK, sparks: SPARKS, area: true, size: [128, 112], origin: [64, 66], duration: 0.42, glint: 5, flicks: 6, shavings: 8, deep: true, ...w,
  arcs: (deg, C) => [round(deg, { true: true, up: 9, ahead: 3, t0: -0.007, sweep: 0.06, hold: 0.045, trail: 0.17, hot: 0.22, ramp: C, k: 0.1, from: w.from, to: w.to, R: w.R, W: w.W ?? 13, lines: [[5, 0.25, 0.95, 0.04], [10, 0.45, 0.98]] })] });

/** Smoke that rolls away over the ground all round, from r to R px, as low as it can. */
export const ringOf = (R, n, r, far, o = {}) => Array.from({ length: n }, (_, i) => {
  const a = ((i + R.range(-0.3, 0.3)) / n) * TAU, v = far * R.range(0.75, 1.1);
  return { x: Math.cos(a) * r, y: Math.sin(a) * r * LIE, dx: Math.cos(a) * v, dy: Math.sin(a) * v * LIE, R: R.range(3.6, 6.2) * (o.big ?? 1), up: R.range(2, 8), t0: (o.t0 ?? 0) + R.range(0, 0.03), life: R.range(0.34, 0.56) * (o.long ?? 1) };
});
/** Smoke that goes low over the ground, tears, and is gone; hot: how long there is still fire in it (s). */
export function fumes(p, puffs, t, C, o = {}) {
  const live = [], S = fit(o.S ?? SMOKE, 5);
  for (const l of puffs) { const u = (t - l.t0) / l.life; if (u <= 0 || u >= 1) continue; const g = 1 - (1 - u) ** 2.6; live.push({ x: l.x + l.dx * g, y: l.y + l.dy * g - l.up * u - l.R * 0.3, R: l.R * (0.7 + 0.5 * g), w: 1 - smooth(0.1, 0.8, u) * 0.96, heat: 5.6 * (1 - clamp((t - l.t0) / (o.hot ?? 0.12))) }); }
  mass(p, live, t * 0.6, C, { seed: o.seed ?? 1, S, up: 1.15, thin: 0.11, flow: 46, wild: 3, relief: 2.4, light: o.light ?? 0 });
}
export * from "./_plain.js";
