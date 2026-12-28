// He holds the attack and winds: each click of his winch turns the cogs under him by a tooth, and sparks fly where they meet.
import { cog, clicks, fit, h01, TAU, FORGE, FSPARK, LIE } from "./_forge.js";
const FPS = 20, N = 16, LIES = 0.6, WAY = 0.72, FAR = 24 + 9.4 + 3;
export const BIG = (k = 1) => [0, 0, 24 * k, 16], SMALL = (k = 1) => [Math.cos(WAY) * FAR, Math.sin(WAY) * FAR * LIES, 9 * k, 6];
const MEET = [Math.cos(WAY) * 26, Math.sin(WAY) * 26 * LIES];
export const meta = { name: "Forge gather", desc: "The cogs turn tooth by tooth, sparks fly, heat goes up.", tags: ["charge", "loop", "fire", "8bits"], size: [108, 92], origin: [48, 56], duration: N / FPS, loop: true, fps: 30, exportFps: FPS, bg: "ground", cues: {}, options: { palette: FORGE, seed: 5 } };
export function drawBack(p, t, o) {
  const C = fit(o.palette, 7), u = (t / meta.duration) * 4, f = u % 1, k = clicks(u), hot = (i, n, at) => Math.max(0, 2.2 - (((i + at) % n) + n) % n * 0.5) * (1 - f * 0.5);
  cog(p, ...BIG(), k, C, { arms: 4, heat: 3.7, bright: (i) => hot(i, 16, Math.floor(u) - 2) }); cog(p, ...SMALL(), -k + 0.3, C, { arms: 3, heat: 4, seed: 6 });
}
export function draw(p, t, o) {
  const C = fit(o.palette, 7), S = fit(FSPARK, 4), u = (t / meta.duration) * 4, n = Math.floor(u), f = u % 1;
  for (let i = 0; i < 9; i++) {                       // each click throws sparks off the teeth that meet
    const a = -1.5 + 2.6 * h01(n * 13 + i * 3.7) - 0.5, v = 60 + 110 * h01(n * 7 + i * 1.9), s = f * 0.2, x = MEET[0] + Math.cos(a) * v * s, y = MEET[1] + Math.sin(a) * v * s + 300 * s * s, l = 0.022; if (f > 0.35 + 0.6 * h01(i + n * 5)) continue;
    p.line(x - Math.cos(a) * v * l, y - (Math.sin(a) * v + 600 * s) * l, x, y, S[f < 0.3 ? 0 : f < 0.6 ? 1 : 2]); p.glow(x, y, 4, C[3], 0.24);
  }
  if (f < 0.3) p.glow(MEET[0], MEET[1], 14, C[4], 0.4 * (1 - f / 0.3));
  for (let i = 0; i < 14; i++) {                      // heat that goes up out of them
    const a = h01(i + 3) * TAU, q = 24 * (0.4 + 0.6 * h01(i + 40)), v = (t / meta.duration + h01(i + 80)) % 1, x = Math.cos(a) * q, y = Math.sin(a) * q * LIES; if (Math.abs(x) < 12 && (y < 0 || v > 0.25)) continue;
    p.px(x + Math.sin(v * 7 + i) * 1.6, y - v * 30, C[v < 0.35 ? 5 : v < 0.7 ? 4 : 3]); p.glow(x, y - v * 30, 4, C[3], 0.2 * (1 - v));
  }
}
