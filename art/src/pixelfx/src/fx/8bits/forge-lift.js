// The Forge Titan hops: the fire under its feet strikes the ground, and rolls out over it.
import { mass, blast, flash, fit, Rng, clamp, smooth, TAU, LIE } from "./_forge.js";
const B = blast({ name: "The Titan's hop", desc: "Fire strikes the ground and runs out over it on all sides.", r: 17, high: 0.8, n: 0, lobes: 0, floor: 44, iron: 0, rays: 0, burnt: 26, life: 0.5, sparks: 26, seed: 61, duration: 0.66, size: [168, 116], origin: [84, 70] });
export const meta = B.meta;
export function create(o) {
  const fx = B.create(o), C = fit(o.palette, 7), R = new Rng(o.seed + 9); let t = 0;
  const out = Array.from({ length: 26 }, (_, i) => { const a = ((i + R.range(-0.4, 0.4)) / 26) * TAU; return { c: Math.cos(a), s: Math.sin(a) * LIE, r1: R.range(26, 47), R: R.range(7, 12), t0: R.range(0, 0.04), life: R.range(0.36, 0.58), hot: R.range(-0.5, 0.5) }; });
  const some = (p, half) => { const live = []; for (const l of out) { const u = (t + 0.03 - l.t0) / l.life; if (u < 0 || u >= 1 || (l.s < 0 ? -1 : 1) !== half) continue; const g = 1 - (1 - u) ** 2.6, d = 7 + (l.r1 - 7) * g; live.push({ x: l.c * d, y: l.s * d - 4 - 10 * u * u, R: l.R * (0.7 + 0.5 * g), w: 1 - smooth(0.4, 1, u) * 0.96, heat: 7.4 * (1 - clamp(u / 0.8) ** 1.2) + l.hot }); } mass(p, live, t, C, { seed: o.seed + half, up: 1.35, thin: 0.14, flow: 100, light: 0.1 }); };
  return { update(dt) { t += dt; fx.update(dt); }, drawBack(p) { fx.drawBack(p); some(p, -1); }, draw(p) { fx.draw(p); some(p, 1); } };
}
