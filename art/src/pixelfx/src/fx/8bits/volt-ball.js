// Ball Lightning: it hangs in the air, crackles, and draws in what is round it.
import { bolt, strike, four, loop, fit, clamp, h01, Rng, TAU, VOLT } from "./_volt.js";
const N = 16, FPS = 20, UP = 24, r = 11.5, LIE = 0.6;
export const meta = { name: "Ball Lightning", desc: "A ball of glass and night with a white heart; its lightning runs out to the glass, and beyond it.", tags: ["loop", "lightning", "8bits"], size: [112, 104], origin: [56, 72], duration: N / FPS, loop: true, fps: 30, exportFps: FPS, bg: "ground", cues: {}, options: { palette: VOLT, seed: 8 } };
const bob = (k) => Math.round(1.6 * Math.sin((k / N) * TAU));
export function drawBack(p, t, o) {
  const C = fit(o.palette, 7), k = Math.floor(t * FPS + 0.01) % N, R = new Rng(o.seed * 7 + (k >> 1) * 31);
  p.glow(0, 0, 24, C[3], 0.55); p.glow(0, 0, 12, C[4], 0.4);
  const spin = ((k / N) * TAU) / 3; loop(p, (a, q) => [Math.cos(a) * q, Math.sin(a) * q * LIE], 14, 2, C, 4.4, (a) => (((a - spin) % (TAU / 3)) + TAU / 3) % (TAU / 3) < 1.3);        // its light on the ground: a ring in three pieces that goes round
  for (let i = 0; i < 9; i++) {                       // what it draws in, in three arms along the ground
    const u = (k / N + h01(i * 3 + 1)) % 1, d = 46 * (1 - u) + 11, a0 = (i / 9) * TAU + u * 2.3, long = 0.34 + 0.3 * u;
    for (let j = 0; j < 12; j++) { const a = a0 - (j / 12) * long, q = d + (j / 12) * 9, h = 4.6 * clamp(u * 3) * clamp((1 - u) * 6) - j * 0.24; if (h >= 1) p.px(Math.cos(a) * q, Math.sin(a) * q * LIE, C[clamp(Math.round(h), 1, 5)]); }
  }
  for (let i = 0; i < 2; i++) { const x = R.range(-15, 15), y = R.range(-3, 4); if (k % 4 < 3) { strike(p, bolt(R, x * 0.3, -UP + r - 2 + bob(k), x, y, { step: 6, forks: 0.3 }), 1.8 - (k % 2) * 0.6, 0.4, C, { cool: k % 2, light: 0.2 }); four(p, x, y, 4 - (k % 2) * 1.4, C, 6); } }          // down to the ground
}
export function draw(p, t, o) {
  const C = fit(o.palette, 7), k = Math.floor(t * FPS + 0.01) % N, y0 = -UP + bob(k), beat = 1 + 0.07 * Math.sin((k / N) * TAU * 2), big = r * beat;
  p.shade(-14, y0 - 14, 14, y0 + 14, (x, y) => { const d = Math.hypot(x, y - y0) / big; if (d > 1) return; const lit = (x + (y - y0) * 1.2) / big; return d > 0.9 ? (lit < -0.35 ? C[6] : lit < 0.5 ? C[4] : C[3]) : d > 0.76 ? (lit < -0.6 ? C[4] : C[2]) : d > 0.5 ? C[1] : C[2]; });
  const R = new Rng(o.seed + (k >> 1) * 53), turn = (k >> 1) * 0.4;
  for (let i = 0; i < 6; i++) { const a = turn + ((i + R.range(-0.25, 0.25)) / 6) * TAU; strike(p, bolt(R, 0, y0, Math.cos(a) * (big - 1), y0 + Math.sin(a) * (big - 1), { step: 4.4, forks: 0.25, wild: 0.5 }), 1.7 - (k % 2) * 0.5, 0.5, C, { light: 0.05 }); }
  for (let i = 0; i < 3; i++) { const a = R.range(0, TAU), b = a + R.range(-0.5, 0.5), l = big + R.range(8, 17); strike(p, bolt(R, Math.cos(a) * big, y0 + Math.sin(a) * big, Math.cos(b) * l, y0 + Math.sin(b) * l, { step: 5, forks: 0.4 }), 1.6 - (k % 2) * 0.7, 0.4, C, { cool: k % 2, light: 0.2 }); }
  four(p, 0, y0, 6.4 * beat, C, 6); four(p, 0, y0, 4.4, C, 6, Math.PI / 4, 1);
  p.shade(-5, y0 - 10, -1, y0 - 6, (x, y) => (Math.hypot((x + 5) / 2.6, (y - y0 + 7.4) / 1.5) < 1 ? C[6] : undefined)); p.glow(0, y0, 30, C[3], 0.36); p.glow(0, y0, 15, C[4], 0.24);
}
