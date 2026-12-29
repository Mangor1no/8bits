// The powder imp's keg goes up, and the powder imp with it.
import { Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, LIE, boil, ball, flash, nails, fly, scorch, floorRing, broken, staves, strewn, SMOKE, PLANK, FORGE, FSPARK } from "./_slag.js";
export const meta = { name: "Keg", desc: "A great ball of fire that goes to violet smoke; two rings run out, staves and hoops fly, the ground is black.", tags: ["ground", "explosion", "fire", "8bits"], size: [180, 156], origin: [90, 108], duration: 0.94, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: { hit: 0 }, options: { palette: FORGE, seed: 87 } };
export function create(o) {
  const C = fit(o.palette, 7), S = fit(SMOKE, 5), W = fit(PLANK, 4), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 26, sparks: FSPARK }), lights = new Lights();
  lights.add(0, -12, 82, C[3], 0.95, 0.3); lights.add(0, -12, 46, C[5], 0.6, 0.14);
  const fire = ball(R, 0, -13, 24, 10, 0.62, { high: 1.25, out: 0.62 }), low = Array.from({ length: 12 }, (_, i) => { const a = (i / 12) * TAU + R.range(-0.2, 0.2); return [Math.cos(a) * 15, Math.sin(a) * 15 * LIE - 3, R.range(6, 9.5), R.range(0, 0.02), R.range(0.36, 0.52), Math.cos(a) * 25, Math.sin(a) * 25 * LIE, 6.8]; });
  const burning = nails(R, 18, 47, 12, { near: 0.62 }), wood = staves(R, 13);
  for (let i = 0; i < 40; i++) { const a = R.range(0, TAU), v = R.range(90, 300); ps.spawn(P.SPARK, 0, -10, Math.cos(a) * v, Math.sin(a) * v * 0.66 - R.range(30, 150), R.range(0.2, 0.5)); }
  for (let i = 0; i < 14; i++) { const a = R.range(0, TAU); ps.spawn(P.EMBER, Math.cos(a) * 16, -14 + Math.sin(a) * 12, Math.cos(a) * 26, -R.range(14, 60), R.range(0.4, 0.8), C[4], R.chance(0.3) ? 2 : 1, 0.12); }
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) {
      if (t > 0.03) scorch(p, 34 * ease.outExpo(clamp(t / 0.16)), 1 - smooth(0.1, 0.6, t), smooth(0.66, 0.94, t), C, 3);
      for (const [late, wide, th, heat] of [[0, 45, 6, 6.6], [0.06, 40, 3.4, 5]]) { const u = (t + 0.02 - late) / 0.34; if (u > 0 && u < 1) floorRing(p, 0, 0, 12 + (wide - 12) * ease.outExpo(u), Math.max(1, th * (1 - u)), C, heat - u * 4, broken(u, 7)); }
      boil(p, low.filter((l) => l[1] < -3), t, C, { seed: 3, S, rise: 5, light: 0 }); strewn(p, wood, t, C, W, -1); fly(p, burning, t, C, -1); ps.draw(p, "back");
    },
    draw(p) {
      const k = Math.floor(t * 24 + 0.01); boil(p, fire, t, C, { seed: 2, S, rise: 16, light: 0.3 }); boil(p, low.filter((l) => l[1] >= -3), t, C, { seed: 5, S, rise: 5, light: 0 });
      if (k < 2) flash(p, 0, -12, [48, 33][k], 13, C, 3 + k, 6.4, 0.82); strewn(p, wood, t, C, W, 1); fly(p, burning, t, C, 1); ps.draw(p, "front"); lights.draw(p);
    },
  };
}
