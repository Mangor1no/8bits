// The slag imp's glob comes down: it bursts in a crown of slag.
import { Particles, Lights, P, Rng, fit, clamp, ease, TAU, LIE, flash, floorRing, broken, spits, slags, spouts, spews, fumes, ringOf, SMOKE, FORGE, FSPARK } from "./_slag.js";
export const meta = { name: "Slag lands", desc: "It bursts: a white flash, a crown of slag that shoots up and falls, drops all round, a ring of heat.", tags: ["ground", "impact", "fire", "8bits"], size: [104, 92], origin: [52, 60], duration: 0.7, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: FORGE, seed: 83 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 20, sparks: FSPARK }), lights = new Lights();
  lights.add(0, -5, 38, C[3], 0.8, 0.28);
  const crown = [...spouts(R, 12, 6, { near: 64, far: 112, lo: 88, hi: 140, big: 1.05, front: 0.7 }), ...spouts(R, 4, 2, { near: 8, far: 26, lo: 150, hi: 190, big: 1.2 })], drops = spits(R, 24, 0, 0, { near: 40, far: 96, lo: 50, hi: 170, big: 1.9 }), dark = ringOf(R, 13, 10, 13, { t0: 0.05 });
  for (let i = 0; i < 16; i++) { const a = R.range(0, TAU), v = R.range(60, 170); ps.spawn(P.SPARK, Math.cos(a) * 5, Math.sin(a) * 3 - 3, Math.cos(a) * v, Math.sin(a) * v * 0.5 - R.range(30, 130), R.range(0.16, 0.38)); }
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) { const u = t / 0.28; fumes(p, dark, t, C, { S: SMOKE, seed: 9, hot: 0.2 }); if (u < 1) floorRing(p, 0, 0, 8 + 18 * ease.outExpo(u), Math.max(1, 4 * (1 - u)), C, 6.2 - u * 4, broken(u, 6)); slags(p, drops, t, C, -1); spews(p, crown, t, C, -1); ps.draw(p, "back"); },
    draw(p) { const u = t / 0.11; if (u < 1) flash(p, 0, -4, 22 * (1 - u * 0.45), 9, C, 5, 6 - u * 1.6, 0.7); slags(p, drops, t, C, 1); spews(p, crown, t, C, 1); ps.draw(p, "front"); lights.draw(p); },
  };
}
