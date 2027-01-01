// A toadling puffs: its hat goes flat, and all that was in it is out.
import { Lights, Rng, fit, ease, TAU, LIE, floorRing, broken, puffs, blown, SPORE, SUNNY } from "./_meadow.js";
export const meta = { name: "Puff", desc: "Golden spores roll out all round it, low over the ground, and glitter.", tags: ["ground", "8bits"], size: [112, 88], origin: [56, 56], duration: 0.74, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: SUNNY, seed: 51 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), lights = new Lights(), far = puffs(R, 20, 8, 33, { big: 1.15, up: 7, long: 1.25 }), near = puffs(R, 11, 4, 17, { big: 1.2, up: 13, t0: 0.05, long: 1.1 });
  const motes = Array.from({ length: 46 }, () => { const a = R.range(0, TAU), d = R.range(9, 40); return { x: Math.cos(a) * d, y: Math.sin(a) * d * LIE, up: R.range(5, 24), t0: R.range(0, 0.18), life: R.range(0.3, 0.56), c: 4 + R.int(0, 2), big: R.chance(0.35) }; });
  lights.add(0, -6, 30, C[3], 0.3, 0.3);
  let t = 0;
  return {
    update(dt) { t += dt; lights.update(dt); },
    drawBack(p) { const u = t / 0.34; if (u < 1) floorRing(p, 0, 0, 9 + 28 * ease.outExpo(u), Math.max(1, 3 * (1 - u)), C, 5.8 - u * 3.4, broken(u, 7)); blown(p, far, t, SPORE, 4); },
    draw(p) { blown(p, near, t, SPORE, 8); for (const m of motes) { const u = (t - m.t0) / m.life; if (u <= 0 || u >= 1) continue; const g = ease.outCubic(u), x = m.x * (0.3 + 0.7 * g), y = m.y * (0.3 + 0.7 * g) - m.up * g; p.px(x, y, C[m.c]); if (m.big && u < 0.7) p.px(x + 1, y, C[m.c - 1]); } lights.draw(p); },
  };
}
