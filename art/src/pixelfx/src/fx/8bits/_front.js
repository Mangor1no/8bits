// A front that sweeps the whole arena (Avalanche's snow, Great Wave's water): a band as wide as the screen,
// churning puffs and spray along its leading edge, chunks tumbling ahead of it. The game moves it; this draws the
// band where it stands (y = 0 is the leading edge on the ground; dir 1 = it travels down the screen, -1 = up).
import { Particles, Bits, Lights, P, B, Rng, fit, clamp, smooth, fbm, TAU, WHITE } from "../../core/index.js";

export function front(o, look) {
  const C = fit(o.palette, 8), R = new Rng(o.seed), HW = o.width / 2, dir = o.dir;
  const ps = new Particles({ rng: R, ground: () => 999, sparks: [C[7], C[6], C[5], C[4]], haze: C[6] });
  const bits = new Bits({ ground: () => 6 }), lights = new Lights();
  let t = 0;
  const on = () => clamp(t / 0.15) * (1 - smooth(o.duration - 0.35, o.duration, t));
  return {
    update(dt) {
      t += dt;
      const k = on();
      // the body: big soft puffs boiling up along the whole edge
      for (let i = 0; i < 6 * k; i++) {
        const x = R.range(-HW, HW);
        ps.spawn(look.body, x, R.range(-4, 4), R.range(-12, 12), -R.range(15, 45), R.range(0.5, 0.9), R.chance(0.6) ? C[7] : C[6], R.range(4, 8));
      }
      // spray thrown ahead and up
      for (let i = 0; i < 5 * k; i++) {
        const x = R.range(-HW, HW);
        ps.spawn(look.spray, x, -R.range(4, 20), R.range(-30, 30), -R.range(60, 160) + dir * R.range(20, 60), R.range(0.3, 0.7), R.chance(0.5) ? WHITE : C[6], R.range(0.6, 1.6));
      }
      if (R.chance(0.5 * k)) bits.add({ kind: look.chunk, x: R.range(-HW, HW), y: -R.range(10, 30), vx: R.range(-30, 30), vy: -R.range(80, 160), g: 0.9, drag: 0.4, bounce: 0.3, life: R.range(0.5, 0.9), a: R.range(0, TAU), va: R.range(-15, 15), s: R.range(2, 4.5), c: R.pick([C[7], C[6], C[5]]) });
      ps.update(dt); bits.update(dt); lights.update(dt);
    },
    drawBack(p) {
      const k = on();
      // the mass behind the edge: a translucent wall of the element, brighter at its crest
      for (let x = -HW; x <= HW; x++) {
        // a rolling, lumpy crest: noise that churns as it goes, lower towards the ends
        const n = fbm(x * 0.045, t * 2.2, 3), end = Math.min(1, (HW - Math.abs(x)) / 24);
        const crest = (18 + 16 * (n + 0.5)) * (0.4 + 0.6 * end);
        for (let y = 0; y < crest; y++) {
          const u = y / crest, ripple = fbm(x * 0.12, y * 0.2 - t * 3, 9) > 0.18;
          p.blend(x, -y - 2, u > 0.88 || (ripple && u > 0.55) ? WHITE : u > 0.6 ? C[6] : u > 0.3 ? C[5] : C[4], k * (0.22 + 0.55 * u));
        }
        p.dot(x, -crest - 2, WHITE, k);
        if (fbm(x * 0.3, t * 4, 5) > 0.2) p.dot(x, -crest - 3, C[6], k);
      }
      ps.draw(p, "back");
    },
    draw(p) {
      const k = on();
      for (let x = -HW; x <= HW; x += 2) p.dot(x, 0, R.chance(0.3) ? WHITE : C[6], k * 0.9);   // the foam line on the ground
      ps.draw(p, "front");
      bits.draw(p);
      for (let x = -HW; x <= HW; x += 40) p.glow(x, -14, 36, C[5], 0.35 * k);
      lights.draw(p);
    },
  };
}
