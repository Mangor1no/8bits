// The scarecrow comes down with its pole first, and all its straw flies.
import { Particles, Lights, P, Rng, fit, clamp, ease, TAU, LIE, clods, throwsUp, rolls, DUSK, SPARKS, STRAW, straws, flies } from "./_straw.js";
import { floorRing, broken, flash } from "./_book.js";
import { EARTH } from "./_plain.js";
export const meta = { name: "Straw burst", desc: "It lands: a ring runs out, earth jumps, and straw flies all round and lies there.", tags: ["ground", "impact", "8bits"], size: [120, 104], origin: [60, 66], duration: 0.7, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: DUSK, seed: 65 } };
export function create(o) {
  const C = fit(o.palette, 7), S = fit(STRAW, 4), E = fit(EARTH, 5), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 24, sparks: SPARKS }), lights = new Lights();
  lights.add(0, -3, 36, C[4], 0.5, 0.2);
  const hay = [...straws(R, 26, 0, -5, { near: 60, far: 128, lo: 50, hi: 140 }), ...straws(R, 20, 0, -10, { near: 14, far: 70, lo: 110, hi: 210 })], bits = clods(R, 12, 0, 0, 0, 0, { wide: 120, up: 170, big: 2.8 });
  const puffs = Array.from({ length: 18 }, (_, i) => { const a = (i / 18) * TAU + R.range(-0.2, 0.2), d = R.range(18, 26); return { x: Math.cos(a) * 9, y: Math.sin(a) * 9 * LIE, dx: Math.cos(a) * d, dy: Math.sin(a) * d * LIE, R: R.range(3.6, 5.8), up: R.range(1, 6), t0: R.range(0, 0.04), life: R.range(0.34, 0.52) }; });
  for (let i = 0; i < 14; i++) ps.spawn(P.SPARK, R.range(-5, 5), -2, R.range(-130, 130), -R.range(50, 190), R.range(0.14, 0.32));
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) { const u = t / 0.28; if (u < 1) floorRing(p, 0, 0, 9 + 27 * ease.outExpo(u), Math.max(1, 3.8 * (1 - u)), C, 6 - u * 4, broken(u, 6)); rolls(p, puffs, t, C, 3); throwsUp(p, bits, t, E, 0, false); flies(p, hay, t, S, -1); ps.draw(p, "back"); },
    draw(p) { const u = t / 0.11; if (u < 1) flash(p, 0, -3, 20 * (1 - u * 0.5), 9, C, 2, 6 - u * 2, 0.62); throwsUp(p, bits, t, E, 0, true); flies(p, hay, t, S, 1); ps.draw(p, "front"); lights.draw(p); },
  };
}
