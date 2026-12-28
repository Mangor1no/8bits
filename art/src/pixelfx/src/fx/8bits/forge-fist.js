// The Forge Titan strikes, and the piston in its arm goes off with it: this is what comes out in front of its hammer. (0, 0) is the hammer's face; the ground is LOW px below it.
import { shot, floorRing, broken, fit, Particles, P, Rng, clamp, ease, rad, LIE, FORGE, FSPARK, SOOT, soil, facing, boil } from "./_forge.js";
const LOW = 15, mouth = Object.fromEntries([0, 45, 90, 135, 180, 225, 270, 315].map((d) => [d, [0, 0]]));
const W = shot({ name: "The Titan's blow", desc: "Fire and three rings of heat out of the front of its hammer, a ring over the ground below.", mouth, big: 2.3, vents: 1, rings: 3, heels: 0, seed: 14, duration: 0.5, size: [220, 200], origin: [110, 104] });
export const meta = W.meta;
export function create(o) {
  const fx = W.create(o), C = fit(o.palette, 7), R = new Rng(o.seed + 40 + Math.round(o.deg)), a = rad(o.deg), ux = Math.cos(a), uy = Math.sin(a), f = facing(o.deg), ps = new Particles({ rng: R, ground: () => LOW + R.range(0, 6), sparks: FSPARK }); let t = 0;
  const fire = Array.from({ length: 8 }, (_, i) => { const b = a + R.range(-0.6, 0.6), d = R.range(16, 40); return [ux * 5 + R.range(-3, 3), uy * 5 + R.range(-3, 3), R.range(5, 9.5), 0.02 + R.range(0, 0.03), R.range(0.28, 0.46), Math.cos(b) * d, Math.sin(b) * d * 0.8, R.range(5.4, 6.8)]; });
  for (let i = 0; i < 9; i++) { const b = a + R.range(-0.9, 0.9), v = R.range(70, 190); ps.spawn(P.GRIT, ux * 6, uy * 6, Math.cos(b) * v, Math.sin(b) * v * 0.5 - R.range(40, 130), 0.46, i % 2 ? SOOT[3] : SOOT[1], 2, 0.03); }
  soil(R, ps, 14, ux * 6, LOW, 8, ux * 90, uy * 46, 4);
  const ring = (p) => { const u = (t + 0.02) / 0.28; if (u < 1) floorRing(p, ux * 8, LOW + uy * 5, 8 + 28 * ease.outExpo(clamp(u)), Math.max(1, 3.4 * (1 - u)), C, 5.4 - u * 4, broken(u)); };
  const burst = (p) => boil(p, fire, t, C, { seed: o.seed, rise: 11, light: f.hidden ? 0 : 0.2 });
  return { update(dt) { t += dt; fx.update(dt); ps.update(dt); }, drawBack(p) { ring(p); if (f.away) burst(p); fx.drawBack(p); ps.draw(p, "back"); }, draw(p) { if (!f.away) burst(p); fx.draw(p); ps.draw(p, "front"); } };
}
