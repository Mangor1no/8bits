// The Artificer has wound up all that his crossbow can hold.
import { star } from "./_lio.js";
import { jet, fit, Rng, TAU, FORGE, FSPARK } from "./_forge.js";
const S = star({ name: "Forge ready", desc: "The point of his bolt turns white-hot, and fire jumps off it.", palette: FORGE, sparks: FSPARK, seed: 6, wide: 17, long: 17, glow: 0.42, behind: true });
export const meta = S.meta;
export function create(o) {
  const fx = S.create(o), C = fit(o.palette, 7), R = new Rng(o.seed + 3), at = Array.from({ length: 6 }, (_, i) => [((i + R.range(-0.25, 0.25)) / 6) * TAU, R.range(11, 18)]); let t = 0;
  return { update(dt) { t += dt; fx.update(dt); }, drawBack(p) { fx.drawBack(p); }, draw(p) { const k = Math.floor(t * 24 + 0.01); if (k < 4) for (const [a, l] of at) jet(p, Math.cos(a) * 2, Math.sin(a) * 2, a, l * [0.8, 1, 0.8, 0.5][k], 3.2, C, { heat: [7, 6, 4.8, 3.4][k], worn: [0, 0, 0.35, 0.65][k], seed: o.seed + a, light: 0.1 }); fx.draw(p); } };
}
