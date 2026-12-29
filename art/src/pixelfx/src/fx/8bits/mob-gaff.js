// The net wraith thrusts with his gaff, and the grey water goes with it: a bow of it that opens to both sides.
import { Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, LIE, rad, throwsUp, mass, SEA, WET, FOAM } from "./_sea.js";
import { streak } from "./_book.js";
export const meta = { name: "Gaff", desc: "A thrust: a white line, and water that is thrown up to both sides of it.", tags: ["melee", "8bits"], size: [128, 128], origin: [64, 70], duration: 0.46, loop: false, fps: 30, exportFps: 24, bg: "ground", views: true, dirs: 8, cues: {}, options: { palette: SEA, deg: 0, seed: 71 } };
const LONG = 41, HALF = 19, HIGH = 9;               // px: so far past where he stands then, so far to either side of it; how high the gaff is
export function create(o) {
  const C = fit(o.palette, 7), S = fit(["#0e2c3e", "#17506a", "#2a8a94", "#58c4b8", "#a8ecdc"], 5), W = fit(WET, 5), R = new Rng(o.seed + Math.round(o.deg)), ps = new Particles({ rng: R, ground: () => 40, sparks: FOAM }), lights = new Lights();
  const a = rad(o.deg), x = Math.cos(a), y = Math.sin(a), rx = -y, ry = x * 0.62, wide = Math.abs(y) > 0.9 ? 1 : 1.12, away = y < -0.3, tip = [x * LONG, y * LONG - HIGH];
  lights.add(tip[0] * 0.8, tip[1] * 0.8, 24, C[3], away ? 0.2 : 0.4, 0.16);
  const wake = [], wet = [];
  for (const side of [-1, 1]) for (let i = 0; i < 9; i++) { const q = 0.2 + 0.78 * (i / 8); wake.push({ x: x * LONG * q, y: y * LONG * q, dx: rx * side * HALF * wide * (1.02 - q * 0.62) + x * 5, dy: ry * side * HALF * wide * (1.02 - q * 0.62) + y * 5, R: 6 - q * 1.6, t0: 0.012 + q * 0.03, life: 0.34 - q * 0.05, up: 5 * (1 - q * 0.4) }); }
  for (let i = 0; i < 18; i++) { const q = R.range(0.25, 1), s = i % 2 ? 1 : -1; wet.push({ x: x * LONG * q, y: y * LONG * q, vx: rx * s * R.range(16, 56) + x * 34, vy: ry * s * R.range(16, 56) + y * 34, up: R.range(50, 125), s: R.range(1.1, 2.2), t0: 0.02 + q * 0.03, life: R.range(0.26, 0.4) }); }
  for (let i = 0; i < 8; i++) { const b = a + R.range(-0.5, 0.5), v = R.range(80, 210); ps.spawn(P.SPARK, tip[0], tip[1], Math.cos(b) * v, Math.sin(b) * v * 0.8, R.range(0.1, 0.24), undefined, undefined, 0.03); }
  let t = 0.02;
  const all = (p) => {
    const live = []; for (const l of wake) { const u = (t - l.t0) / l.life; if (u <= 0 || u >= 1) continue; const g = 1 - (1 - u) ** 2.4; live.push({ x: l.x + l.dx * g, y: l.y + l.dy * g - 2 - l.up * Math.sin(Math.PI * Math.min(1, u * 1.2)), R: l.R * (0.8 + 0.3 * g), w: 1 - smooth(0.3, 0.95, u) * 0.96, heat: 6.4 * (1 - clamp(u / 0.42)) }); }
    mass(p, live, t * 0.6, C, { seed: 4, S, up: 1.15, thin: 0.12, flow: 40, wild: 2.4, relief: 2.6 });
    throwsUp(p, wet, t, W);
    const u = t / 0.2; if (u < 1) { const from = clamp(u * 1.7 - 0.7), to = ease.outExpo(clamp(u * 3)); streak(p, x * (4 + (LONG - 4) * from), y * (4 + (LONG - 4) * from) - HIGH, x * (4 + (LONG + 2) * to), y * (4 + (LONG + 2) * to) - HIGH, 1.6, 6.4 * (1 - u * 0.7), C, 6.4 - u * 2.4, 2.6); }
  };
  return { update(dt) { t += dt; ps.update(dt); lights.update(dt); }, drawBack(p) { if (away) all(p); ps.draw(p, "back"); }, draw(p) { if (!away) all(p); ps.draw(p, "front"); lights.draw(p); } };
}
