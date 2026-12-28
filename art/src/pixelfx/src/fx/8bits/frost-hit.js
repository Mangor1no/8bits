// What a blow of the Breaker's does to whoever it meets: a cold flash, and ice that flies off away from him. No smoke: it hung in his face.
import { Particles, Lights, P, Rng, fit, sparkle, clamp, ease, TAU, LIE, FROSTED, facing, rad, loop, splinter } from "./_lio.js";
const COLD = ["#ffffff", "#dcfbff", "#a6ecff", "#62c8f4"], HIGH = 14;       // (how high the blow lands)
export const meta = { name: "Frost hit", desc: "A cold flash where the axe lands, and splinters of ice that fly off the way it went.", tags: ["impact", "ice", "8bits"], size: [136, 116], origin: [68, 72], duration: 0.6, loop: false, fps: 30, exportFps: 24, bg: "ground",
  views: true, dirs: 8, cues: {}, options: { palette: FROSTED, deg: 0, seed: 21 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed + Math.round(o.deg)), f = facing(o.deg), ps = new Particles({ rng: R, ground: () => 30, sparks: COLD }), lights = new Lights(), way = rad(o.deg);
  const ice = [];                                   // splinters that turn as they fly, and lie where they fall
  lights.add(f.x * 3, -HIGH + f.y * 3, 30, C[4], 0.55, 0.16);
  for (let i = 0; i < 12; i++) { const a = way + (i % 2 ? 1 : -1) * R.range(0.34, 1.05), v = R.range(60, 160);      // (to both sides: he may be coming straight after them)
     ice.push({ dx: Math.cos(a) * v, dy: Math.sin(a) * v * LIE, up: R.range(60, 170), a: R.range(0, TAU), va: R.range(-16, 16), s: i < 5 ? R.range(3.4, 4.8) : R.range(1.8, 2.8), life: R.range(0.36, 0.56) }); }
  for (let i = 0; i < 18; i++) { const a = way + R.range(-0.95, 0.95), v = R.range(80, 260); ps.spawn(P.SPARK, 0, -HIGH, Math.cos(a) * v, Math.sin(a) * v * 0.7 - R.range(0, 50), R.range(0.12, 0.32)); }
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    draw(p) {
      const u = clamp(t / 0.2), k = clamp(t / 0.15);
      if (u < 1) loop(p, (a, r) => [f.x * 4 * u + Math.cos(a) * r, -HIGH + f.y * 4 * u + Math.sin(a) * r * 0.86], 4 + 13 * ease.outExpo(u), Math.max(1, 3.4 * (1 - u)), C, 6 - u * 3.4, (a) => u < 0.35 || Math.sin(a * 5 + 0.6) > u * 3.2 - 1.9);
      if (k < 1) {                                  // the flash lies across the way of the blow
        const l = 17 * ease.outBack(Math.min(1, t / 0.04)) * (1 - k), ax = -f.y / LIE, ay = f.x;
        sparkle(p, 0, -HIGH, l * 0.66, C[6], C[5], 0.7);
        for (const s of [1, -1]) for (let q = 0; q <= l; q += 0.5) { const w = (1 - q / l) * 2.2; for (let z = -w; z <= w; z += 0.5) p.px(ax * s * q + f.x * z, -HIGH + ay * s * q * 0.9 + f.y * z, C[z * z < w * w * 0.4 ? 6 : 5]); }
      }
      for (const b of ice) {
        if (t >= b.life) continue;
        const z = HIGH + b.up * t - 300 * t * t, down = (b.up + Math.sqrt(b.up * b.up + 1200 * HIGH)) / 600, q = Math.min(t, down), left = clamp((b.life - t) / 0.12);
        splinter(p, b.dx * q, b.dy * q - Math.max(0, z), Math.max(1.2, b.s * left), b.a + b.va * q, C);
      }
      ps.draw(p); lights.draw(p);
    },
  };
}
