// Ice breaking (Breaker's pillars, Icebreak, Blizzard's end), seen from above: a cold flash, then shards
// thrown out in every direction, each landing on its own patch of floor a short way off, glints and a breath of
// frost-mist. Nothing favours a side, so it reads the same whichever way the ice is hit.
import { Particles, Bits, Lights, P, B, Rng, fit, flare, clamp, TAU, WHITE } from "../../core/index.js";
import { ICE } from "./_pal.js";
export const meta = { name: "Ice burst", desc: "A block of ice shattering from above: a cold flash, shards scattering all round, glints, mist.",
  tags: ["ice", "8bits"], size: [120, 90], origin: [60, 62], duration: 1.2, loop: false, fps: 30, bg: "ground",
  options: { palette: ICE, reach: 34, tilt: 0.45, seed: 6 } };
export function create(o) {
  const C = fit(o.palette, 8), R = new Rng(o.seed), RE = o.reach, SY = o.tilt;
  const ps = new Particles({ rng: R, ground: () => 999, sparks: [WHITE, C[6], C[5], C[4]], haze: C[5] }), lights = new Lights();
  // shards land on the floor where they fall: one rigid-body set per depth band
  const bands = [-0.8, -0.3, 0.2, 0.7].map((d) => ({ g: d * RE * SY, bits: new Bits({ ground: () => d * RE * SY }) }));
  let t = 0, done = false;
  return {
    update(dt) {
      t += dt;
      if (!done) {
        done = true;
        lights.add(0, -10, 50, C[4], 0.8, 0.35); lights.add(0, -10, 24, WHITE, 0.7, 0.1);
        for (const b of bands)
          for (let i = 0; i < 6; i++) {
            const a = R.range(0, TAU), sp = R.range(40, 110), up = R.range(90, 190);
            b.bits.add({ kind: B.SHARD, x: R.range(-3, 3), y: b.g - R.range(8, 14), vx: Math.cos(a) * sp, vy: -up, g: 0.8, drag: 0.8,
              bounce: 0.25, life: R.range(0.7, 1.1), a: R.range(0, TAU), va: R.range(-22, 22), s: R.range(1.5, 3.2), c: R.pick([C[7], C[6], C[5]]) });
          }
        for (let i = 0; i < 16; i++) { const a = R.range(0, TAU), sp = R.range(60, 150); ps.spawn(P.SPARK, 0, -10, Math.cos(a) * sp, Math.sin(a) * sp * 0.6 - 40, R.range(0.15, 0.35)); }
        for (let i = 0; i < 6; i++) { const a = R.range(0, TAU); ps.spawn(P.VAPOUR, Math.cos(a) * 6, Math.sin(a) * 3, Math.cos(a) * 25, Math.sin(a) * 10 - 8, R.range(0.5, 0.8), C[6], R.range(3, 5)); }
      }
      if (t > 0.1 && t < 0.7 && R.chance(0.3)) { const a = R.range(0, TAU), d = R.range(4, RE); ps.spawn(P.STAR, Math.cos(a) * d, Math.sin(a) * d * SY - 2, 0, -4, R.range(0.2, 0.4), R.chance(0.5) ? WHITE : C[6], R.range(0.6, 1.6)); }
      ps.update(dt); lights.update(dt); for (const b of bands) b.bits.update(dt);
    },
    drawBack(p) { for (const b of bands) if (b.g < 0) b.bits.draw(p); ps.draw(p, "back"); },
    draw(p) {
      for (const b of bands) if (b.g >= 0) b.bits.draw(p);
      if (t < 0.16) { const a = t / 0.16; flare(p, 0, -10, 18 * (1 - a), 1 - a, C); p.glow(0, -10, 26, WHITE, 0.6 * (1 - a)); }
      ps.draw(p, "front"); lights.draw(p);
    },
  };
}
