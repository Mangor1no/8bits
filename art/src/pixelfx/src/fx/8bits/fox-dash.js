// Fox Step / Fang Dash (Assassin): a streak of fox-fire along the dash, drawn facing right (the game picks one of
// eight directions): a white-hot line that burns down, flames and sparks peeling off it, embers drifting after.
import { Particles, Lights, P, PF, Rng, fit, clamp, TAU, WHITE } from "../../core/index.js";
import { BLOOD } from "./_pal.js";
export const meta = { name: "Fox dash", desc: "A streak of fox-fire along a dash: a white-hot line, flames peeling off it, embers.",
  tags: ["fire", "dash", "8bits"], size: [150, 80], origin: [20, 56], duration: 0.9, loop: false, fps: 30, bg: "ground", dirs: 8,
  options: { palette: BLOOD, length: 72, seed: 8 } };
export function create(o) {
  const C = fit(o.palette, 8), R = new Rng(o.seed), L = o.length, Y = -12;
  const ps = new Particles({ rng: R, ground: () => 8, sparks: [WHITE, C[6], C[5], C[4]] }), lights = new Lights();
  let t = 0, head = 0;
  const RUN = 0.14;
  return {
    update(dt) {
      t += dt;
      const h0 = head; head = L * clamp(t / RUN);
      for (let x = h0; x < head; x += 1.5) {
        ps.spawn(P.FIRE, x, Y + R.range(-3, 3), -R.range(10, 40), -R.range(10, 40), R.range(0.25, 0.45), 0, R.range(2, 4), 0, PF.SMOKES);
        if (R.chance(0.6)) ps.spawn(P.SPARK, x, Y, R.range(-60, 30), R.range(-90, 20), R.range(0.2, 0.45));
        if (R.chance(0.25)) ps.spawn(P.EMBER, x, Y, R.range(-10, 10), -R.range(10, 30), R.range(0.5, 0.9), C[5]);
      }
      if (t < RUN) lights.add(head, Y, 34, C[5], 0.5, 0.2);
      ps.update(dt); lights.update(dt);
    },
    draw(p) {
      const burn = clamp((t - RUN) / 0.25);
      if (burn < 1) {
        const tail = L * burn;
        p.beam(tail, Y, head, Y, 2.5 * (1 - burn) + 0.5, C[5], 1);
        p.line(tail, Y, head, Y, WHITE, 1 - burn * 0.5);
        p.glowLine(tail, Y, head, Y, 10, C[5], 0.6 * (1 - burn));
      }
      ps.draw(p, "front");
      lights.draw(p);
    },
  };
}
