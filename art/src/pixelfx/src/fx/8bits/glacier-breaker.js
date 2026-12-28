// Glacier Breaker, the Breaker's full blow: he comes down with the axe, and the ground round him breaks open in a ring of ice.
// He stands in the middle of it, so nothing grows where he stands, and what stands before him is low.
import { Particles, Lights, P, B, Rng, fit, clamp, smooth, ease, TAU, LIE, FROSTED, loop, teeth, tooth, cracks, crack, dust, frozen } from "./_lio.js";
import { Bits } from "../../core/index.js";
const COLD = ["#ffffff", "#dcfbff", "#a6ecff", "#62c8f4"], REACH = 38;      // (as far as it strikes)
export const meta = { name: "Glacier breaker", desc: "Where he comes down the ground breaks open: cracks race out, two rings of ice stand up round him one after the other, and broken ice rains down.", tags: ["ice", "aoe", "8bits"],
  size: [240, 190], origin: [120, 118], duration: 1.3, loop: false, fps: 30, exportFps: 24, bg: "ground", options: { palette: FROSTED, seed: 11 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 40, sparks: COLD }), lights = new Lights();
  const shards = [-0.8, -0.35, 0.3, 0.8].map((d) => ({ g: d * REACH * LIE, bits: new Bits({ ground: () => d * REACH * LIE }) }));
  const ring = (n, r, lo, hi, t0, life) => Array.from({ length: n }, (_, i) => {
    const a = ((i + R.range(-0.24, 0.24)) / n) * TAU + r, q = r * R.range(0.93, 1.07), x = Math.cos(a) * q, y = Math.sin(a) * q * LIE, front = clamp((y / (r * LIE) - 0.1) / 0.9), h = R.range(lo, hi) * (1 - 0.45 * front * (Math.abs(x) < 15 ? 1 : 0.4));
    return tooth(x, y, h, t0 + R.range(0, 0.03), { lean: (x / r) * h * 0.42, life: life + R.range(0, 0.12) });
  });
  const ice = [...ring(9, 22, 11, 16, 0.015, 0.72), ...ring(15, 35, 15, 25, 0.075, 0.82)];
  const lines = Array.from({ length: 11 }, (_, i) => { const a = (i / 11) * TAU + R.range(-0.16, 0.16); return crack(R, Math.cos(a) * 7, Math.sin(a) * 7 * LIE, Math.cos(a), Math.sin(a) * LIE, R.range(34, 50), 6, 0.3); });
  lights.add(0, 0, 66, C[4], 0.6, 0.34); lights.add(0, -4, 34, C[6], 0.7, 0.1);
  for (let i = 0; i < 46; i++) { const a = R.range(0, TAU), v = R.range(70, 240); ps.spawn(P.SPARK, Math.cos(a) * 12, Math.sin(a) * 12 * LIE, Math.cos(a) * v, Math.sin(a) * v * LIE - R.range(30, 170), R.range(0.2, 0.5)); }
  for (const b of shards) for (let i = 0; i < 6; i++) { const a = R.range(0, TAU), v = R.range(40, 120); b.bits.add({ kind: B.SHARD, x: Math.cos(a) * 14, y: b.g - R.range(4, 12), vx: Math.cos(a) * v, vy: -R.range(110, 230), g: 0.9, drag: 0.8, bounce: 0.3, life: R.range(0.7, 1.1), a: R.range(0, TAU), va: R.range(-20, 20), s: R.range(1.6, 3.4), c: R.pick(COLD) }); }
  dust(R, ps, 18, 0, 0, 30, 0, 0, 4.2);
  let t = 0, snow = 0;
  const ground = (p) => {
    const run = ease.outCubic(clamp(t / 0.16)), gone = smooth(0.62, 1.1, t);
    frozen(p, REACH * (0.35 + 0.65 * run), gone, C);
    cracks(p, lines, run, gone, C);
    const u = clamp(t / 0.34);
    if (u < 1) loop(p, (a, r) => [Math.cos(a) * r, Math.sin(a) * r * LIE], 14 + 42 * ease.outCubic(u), Math.max(1, 5 * (1 - u)), C, 6.4 - u * 4, (a) => u < 0.5 || Math.sin(a * 8 + 1) > u * 3 - 2.3);
  };
  return {
    update(dt) {
      t += dt;
      if (t > 0.2 && t < 0.95 && t > snow) { snow = t + 0.03; const a = R.range(0, TAU), d = R.range(6, REACH); ps.spawn(P.STAR, Math.cos(a) * d, Math.sin(a) * d * LIE - R.range(6, 40), R.range(-6, 6), 26, R.range(0.25, 0.5), R.chance(0.5) ? "#ffffff" : C[4], R.range(0.6, 1.5)); }
      ps.update(dt); lights.update(dt); for (const b of shards) b.bits.update(dt);
    },
    drawBack(p) { ground(p); teeth(p, ice, t, -1); for (const b of shards) if (b.g < 0) b.bits.draw(p); ps.draw(p, "back"); },
    draw(p) { teeth(p, ice, t, 1); for (const b of shards) if (b.g >= 0) b.bits.draw(p); ps.draw(p, "front"); lights.draw(p); },
  };
}
