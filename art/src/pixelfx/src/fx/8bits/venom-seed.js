// Venom Bloom comes up where his arrow went into the ground: vines run out over it, a bud rises, and it bursts open.
import { VENOM, WIDE, FLAT, TALL, onGround, flower, puff, Particles, Lights, P, Rng, fit, clamp, ease, TAU, loop, dust } from "./_nightshade.js";
const OPENS = 0.29;
export const meta = { name: "Venom Bloom comes up", desc: "Vines run out over the ground as far as its venom reaches, a bud rises on its stem and bursts into a star.", tags: ["venom", "ground", "8bits"], size: [124, 104], origin: [62, 66], duration: 0.42, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: { opens: OPENS }, options: { palette: VENOM, seed: 71 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 40, sparks: ["#ffffff", "#efffb4", "#88c83a"] }), lights = new Lights(); let t = 0, opened = false;
  lights.add(0, -4, 30, C[3], 0.7, 0.14); dust(R, ps, 9, 0, 1, 6, 0, 0, 3.4);
  return {
    update(dt) {
      t += dt; ps.update(dt); lights.update(dt);
      if (!opened && t >= OPENS) { opened = true; lights.add(0, -TALL, 40, C[3], 0.8, 0.16); for (let i = 0; i < 24; i++) { const a = R.range(0, TAU), v = R.range(40, 170); ps.spawn(i % 3 ? P.MOTE : P.SPARK, Math.cos(a) * 5, -TALL, Math.cos(a) * v, Math.sin(a) * v * 0.7 - 20, R.range(0.2, 0.5), C[R.int(3, 5)], R.range(0.8, 1.6)); } }
    },
    drawBack(p) { const run = ease.outCubic(clamp((t + 0.03) / 0.28)); onGround(p, run); const u = (t - OPENS + 0.02) / 0.2; if (u > 0 && u < 1) loop(p, (a, r) => [Math.cos(a) * r, Math.sin(a) * r * FLAT], 8 + (WIDE - 8) * ease.outCubic(u), 3.4 * (1 - u) + 1, C, 6 - u * 3); ps.draw(p, "back"); },
    draw(p) {
      const up = clamp((t - 0.06) / 0.16), v = t - OPENS; if (up > 0) flower(p, v < 0 ? 0.32 * up : v < 0.05 ? 1.2 : v < 0.1 ? 1.08 : 1, ease.outBack(up));
      if (v >= 0 && v < 0.09) { const k = 1 - v / 0.09; puff(p, 0, -TALL, 9 * k, C, 6); } ps.draw(p, "front"); lights.draw(p);
    },
  };
}
