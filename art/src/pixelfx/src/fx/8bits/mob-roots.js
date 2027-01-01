// The treant's roots come up under him, close, and pull.
import { Particles, Lights, P, Rng, fit, clamp, ease, TAU, LIE, root, clods, throwsUp, floorRing, broken, flash, SOIL } from "./_beast.js";
import { BARK, LEAF, MOTE } from "./_thorn.js";
export const meta = { name: "Root grab", desc: "Seven roots shoot up out of the ground in a ring, curl shut over its middle, and are pulled back in.", tags: ["ground", "impact", "8bits"], size: [92, 92], origin: [46, 62], duration: 0.66, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: LEAF, seed: 122 } };
export function create(o) {
  const C = fit(o.palette, 7), B = fit(BARK, 5), S = fit(SOIL, 5), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 20, sparks: MOTE }), lights = new Lights(), bits = clods(R, 14, 0, 0, 0, 0, { wide: 92, up: 180, big: 2.7 });
  const all = Array.from({ length: 7 }, (_, i) => { const a = ((i + R.range(-0.16, 0.16)) / 7) * TAU + 0.2, c = Math.cos(a), s = Math.sin(a), d = R.range(13.5, 16.5); return { x: c * d, y: s * d * LIE, tall: R.range(17, 24) * (s > 0.4 ? 0.66 : 1), wide: R.range(1.9, 2.6), curl: -c * R.range(11, 15) + (Math.abs(c) < 0.3 ? 5 : 0), t0: R.range(-0.01, 0.03), life: R.range(0.5, 0.6) }; }).sort((p, q) => p.y - q.y);
  lights.add(0, -4, 26, C[3], 0.4, 0.2);
  for (let i = 0; i < 10; i++) ps.spawn(P.SPARK, R.range(-9, 9), -3, R.range(-90, 90), -R.range(40, 150), R.range(0.12, 0.3));
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) { const u = t / 0.24; if (u < 1) floorRing(p, 0, 0, 8 + 13 * ease.outExpo(u), Math.max(1, 3 * (1 - u)), S, 4.4 - u * 2, broken(u, 6)); for (const l of all) if (l.y < 0) root(p, l, t, B, C[5]); throwsUp(p, bits, t, S, 0, false); ps.draw(p, "back"); },
    draw(p) { for (const l of all) if (l.y >= 0) root(p, l, t, B, C[5]); throwsUp(p, bits, t, S, 0, true); ps.draw(p, "front"); lights.draw(p); },
  };
}
