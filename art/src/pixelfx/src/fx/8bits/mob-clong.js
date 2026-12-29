// The snuffer's bell comes down over a flame. It rings: two rings of brass light run out; then the dark comes up from under it.
import { Particles, Lights, P, Rng, fit, clamp, ease, TAU, LIE, floorRing, broken, flash, fumes, ringOf, clods, throwsUp, SMOKE, BRASS, DINGS } from "./_brass.js";
export const meta = { name: "Clong", desc: "A bell strikes the floor: two rings of brass light run out, then the light goes out in dark smoke.", tags: ["ground", "impact", "8bits"], size: [104, 84], origin: [52, 52], duration: 0.72, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: BRASS, seed: 69 } };
export function create(o) {
  const C = fit(o.palette, 7), S = fit(["#191424", "#262137", "#393252", "#584f7a", "#8a7aa8"], 5), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 20, sparks: DINGS }), lights = new Lights(), dark = ringOf(R, 15, 7, 17, { t0: 0.07, long: 1.05 }), bits = clods(R, 11, 0, 0, 0, 0, { wide: 100, up: 165, big: 2.6 });
  lights.add(0, -4, 36, C[4], 0.62, 0.2);
  for (let i = 0; i < 18; i++) { const a = R.range(0, TAU), v = R.range(70, 180); ps.spawn(P.SPARK, Math.cos(a) * 5, Math.sin(a) * 3 - 3, Math.cos(a) * v, Math.sin(a) * v * 0.5 - R.range(20, 110), R.range(0.12, 0.3)); }
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) {
      fumes(p, dark, t, C, { S: SMOKE, seed: 6, hot: 0.001 });
      for (const [late, far, wide, heat] of [[0, 26, 4.4, 6.2], [0.085, 25, 3, 5.4]]) { const u = (t - late) / 0.3; if (u > 0 && u < 1) floorRing(p, 0, 0, 8 + (far - 8) * ease.outExpo(u), Math.max(1, wide * (1 - u)), C, heat - u * 3.4, broken(u, 7)); }
      throwsUp(p, bits, t, S, 0, false); ps.draw(p, "back");
    },
    draw(p) { const u = t / 0.13; if (u < 1) flash(p, 0, -3, 22 * (1 - u * 0.5), 10, C, 3, 6 - u * 2, 0.6); throwsUp(p, bits, t, S, 0, true); ps.draw(p, "front"); lights.draw(p); },
  };
}
