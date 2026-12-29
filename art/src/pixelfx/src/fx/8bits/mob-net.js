// And there it lies: water leaps up round it. After a while it is hauled away.
import { Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, LIE, net, drops, floorRing, broken, throwsUp, SEA, WET, FOAM } from "./_sea.js";
export const meta = { name: "Net", desc: "A net falls flat with a splash, lies there with its corks round it, and is hauled away.", tags: ["ground", "impact", "8bits"], size: [104, 84], origin: [52, 52], duration: 1.2, loop: false, fps: 30, exportFps: 15, bg: "ground", cues: {}, options: { palette: SEA, seed: 70 } };
export function create(o) {
  const C = fit(o.palette, 7), W = fit(WET, 5), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 24, sparks: FOAM }), lights = new Lights(), wet = drops(R, 20, 30, { up: 150, out: 20 });
  lights.add(0, -2, 34, C[3], 0.34, 0.2);
  for (let i = 0; i < 16; i++) { const a = R.range(0, TAU); ps.spawn(P.SPARK, Math.cos(a) * 28, Math.sin(a) * 28 * LIE, Math.cos(a) * 40, -R.range(40, 130), R.range(0.14, 0.32)); }
  let t = 0;
  const lies = (p, half) => { const down = clamp(t / 0.09), go = smooth(0.86, 1.14, t); net(p, 0, 0, 34 * (0.9 + 0.1 * ease.outBack(down, 2.4)) * (1 - 0.3 * go), -3.9, 8 * (1 - down) + 1.4 * Math.max(0, Math.sin(t * 17)) * (1 - go) * (down >= 1 ? 1 : 0), { half, torn: go * 1.02, seed: o.seed }); };
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) { const u = t / 0.34; if (u < 1) floorRing(p, 0, 0, 24 + 14 * ease.outExpo(u), Math.max(1, 3.4 * (1 - u)), C, 5.8 - u * 3.6, broken(u, 7)); lies(p, -1); throwsUp(p, wet, t, W, -1); ps.draw(p, "back"); },
    draw(p) { lies(p, 1); throwsUp(p, wet, t, W, 1); ps.draw(p, "front"); lights.draw(p); },
  };
}
