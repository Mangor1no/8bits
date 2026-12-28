// Contagion: somebody full of venom dies, and it goes on to whoever stands near.
import { VENOM, PETAL, FLAT, puff, leaf, Particles, Lights, P, Rng, fit, clamp, ease, TAU, loop, h01 } from "./_nightshade.js";
const FAR = 34;
export const meta = { name: "Contagion", desc: "It bursts: petals and puffs of pollen fly out all round, over a ring on the ground.", tags: ["impact", "venom", "8bits"], size: [116, 100], origin: [58, 62], duration: 0.7, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: { hit: 0 }, options: { palette: VENOM, seed: 79 } };
export function create(o) {
  const C = fit(o.palette, 7), F = fit(PETAL, 5), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 20, sparks: ["#ffffff", "#efffb4", "#88c83a"] }), lights = new Lights(); let t = 0;
  lights.add(0, -12, 44, C[3], 0.8, 0.24); for (let i = 0; i < 26; i++) { const a = R.range(0, TAU), v = R.range(50, 190); ps.spawn(i % 3 ? P.MOTE : P.SPARK, 0, -12, Math.cos(a) * v, Math.sin(a) * v * 0.7 - 20, R.range(0.2, 0.55), C[R.int(3, 5)], R.range(0.8, 1.6)); }
  const flies = (p, near) => { for (let i = 0; i < 24; i++) { const a = (i / 24) * TAU + 0.6 * h01(i); if (Math.sin(a) >= 0 !== near) continue; const u = (t + 0.02) / (0.4 + 0.3 * h01(i + 5)); if (u >= 1) continue; const r = FAR * (0.42 + 0.66 * h01(i + 11)) * ease.outExpo(u); puff(p, Math.cos(a) * r, Math.sin(a) * r * FLAT - 11 * (1 - u) - 3 - 6 * u, 2.2 + 6 * h01(i + 17) ** 1.7, C, 6 - u * 3.6, clamp((u - 0.4) / 0.6)); } };
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) { for (const late of [0, 0.08]) { const u = (t - late + 0.02) / 0.36; if (u > 0 && u < 1) loop(p, (a, r) => [Math.cos(a) * r, Math.sin(a) * r * FLAT], 6 + (FAR - late * 120) * ease.outExpo(u), 4.4 * (1 - u) + 0.8, C, 6 - u * 4); } flies(p, false); ps.draw(p, "back"); },
    draw(p) {
      flies(p, true); if (t < 0.1) puff(p, 0, -12, 15 * (1 - t / 0.13), C, 6);
      for (let i = 0; i < 5; i++) { const u = (t + 0.01) / 0.6; if (u >= 1) continue; const a = -Math.PI / 2 + (i * TAU) / 5, r = 8 + 30 * ease.outExpo(u), x = Math.cos(a) * r, y = -12 + Math.sin(a) * r * 0.7 + 22 * u * u; for (const e of [true, false]) leaf(p, x, y, a + u * (i % 2 ? 5 : -5), 9 * (1 - 0.6 * u), 4, [F[0], F[1], F[2], F[3]], e); }
      ps.draw(p, "front"); lights.draw(p);
    },
  };
}
