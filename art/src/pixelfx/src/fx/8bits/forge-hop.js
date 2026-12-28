// Smoke Hop: a charge under his own feet throws him out of the way, and its smoke rolls out over the ground.
import { boil, blast, fit, Rng, TAU, LIE } from "./_forge.js";
const B = blast({ name: "Smoke Hop", desc: "Fire under his feet, and a ring of smoke that rolls out from there.", r: 13, high: 1.1, n: 0, floor: 30, iron: 2, rays: 7, burnt: 14, life: 0.5, seed: 52, duration: 0.7, size: [132, 112], origin: [66, 74] });
export const meta = B.meta;
export function create(o) {
  const fx = B.create(o), C = fit(o.palette, 7), R = new Rng(o.seed + 9); let t = 0;
  const rolls = Array.from({ length: 13 }, (_, i) => { const a = ((i + R.range(-0.25, 0.25)) / 13) * TAU, c = Math.cos(a), s = Math.sin(a) * LIE; return [c * 11, s * 11 - 4, R.range(6, 9), R.range(0, 0.03), R.range(0.46, 0.66), c * 23, s * 23, 4.4]; });
  const some = (half) => rolls.filter((l) => (l[1] + 4 < 0 ? -1 : 1) === half);
  return { update(dt) { t += dt; fx.update(dt); }, drawBack(p) { fx.drawBack(p); boil(p, some(-1), t, C, { seed: o.seed, rise: 9, light: 0.12 }); }, draw(p) { fx.draw(p); boil(p, some(1), t, C, { seed: o.seed + 2, rise: 9, light: 0.12 }); } };
}
