// The Mage's staff can hold no more.
import { star } from "./_lio.js";
import { bolt, strike, fit, Rng, TAU, VOLT, VSPARK } from "./_volt.js";
const S = star({ name: "Volt ready", desc: "A star bursts at the head of his staff, arcs jump off it to all sides.", palette: VOLT, sparks: VSPARK, seed: 6, wide: 17, long: 17, glow: 0.42, behind: true });
export const meta = S.meta;
export function create(o) {
  const fx = S.create(o), C = fit(o.palette, 7), R = new Rng(o.seed + 3), arcs = [0, 1, 2].map((k) => Array.from({ length: 6 }, (_, i) => { const a = ((i + R.range(-0.3, 0.3)) / 6) * TAU, l = R.range(13, 24) * (1 - k * 0.2); return bolt(R, Math.cos(a) * 3, Math.sin(a) * 3, Math.cos(a) * l, Math.sin(a) * l, { step: 6, forks: 0.3 }); })); let t = 0;
  return { update(dt) { t += dt; fx.update(dt); }, drawBack(p) { fx.drawBack(p); }, draw(p) { const k = Math.floor(t * 24 + 0.01); if (k < 4) for (const b of arcs[k % 3]) strike(p, b, [2.6, 2, 1.4, 0.8][k], 0.4, C, { cool: k > 2 ? 1 : 0, worn: k > 2 ? 0.35 : 0, light: 0.2 }); fx.draw(p); } };
}
