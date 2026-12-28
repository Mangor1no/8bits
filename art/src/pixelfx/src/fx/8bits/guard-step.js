// The Knight's Step: he goes behind his shield, and light breaks off it like water off a bow. Placed where he set off; it runs the way he went.
import { Particles, Lights, P, Rng, fit, clamp, ease, facing, round, crescent, dust, DAWN, WARM } from "./_lio.js";
const FAR = 32, GONE = 0.22;                        // how far the Step takes him, and in what time
export const meta = { name: "Guard step", desc: "A bow of light goes before the shield, bright streaks run along the way he went, and dust stands where he set off.", tags: ["dash", "8bits"], size: [156, 124], origin: [78, 74], duration: 0.5, loop: false, fps: 30, exportFps: 24, bg: "ground", views: true, dirs: 8,
  cues: {}, options: { palette: DAWN, deg: 0, seed: 6 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed + Math.round(o.deg)), f = facing(o.deg), ps = new Particles({ rng: R, ground: () => 3, sparks: WARM }), lights = new Lights();
  lights.add(f.x * FAR * 0.7, f.y * FAR * 0.7, 26, C[3], 0.34, 0.24);
  dust(R, ps, 12, 0, 0, 6, -f.x * 52, -f.y * 52, 3.8);
  for (let i = 0; i < 8; i++) ps.spawn(P.SPARK, f.x * 6, f.y * 6 - 3, f.x * R.range(20, 160) + R.range(-50, 50), f.y * R.range(20, 160) - R.range(20, 90), R.range(0.15, 0.32));
  const lines = Array.from({ length: 9 }, (_, i) => ({ s: ((i - 4) / 4) * 10 + R.range(-0.8, 0.8), z: 2 + ((i * 5) % 9) * 2.9, t0: ((i * 4) % 9) * 0.006, len: R.range(20, 34), fat: i % 2 === 0 }));
  let t = 0;
  const far = () => FAR * (1 - Math.pow(1 - clamp(t / GONE), 2));   // where he is: the page and the game move him so
  const streaks = (p, back) => {
    for (const l of lines) {
      if ((f.y > 0.3 || (!f.away && l.s * f.ry < 0)) !== back) continue;      // they lie where he was: beyond him as he comes, on this side of him as he goes
      const u = (t - l.t0) / 0.28;
      if (u <= 0 || u >= 1) continue;
      const head = far() - 4, tail = Math.max(-6, head - l.len) + Math.min(l.len, head + 6) * clamp((u - 0.45) / 0.55), x = f.rx * l.s, y = f.ry * l.s - l.z, col = (v) => C[clamp(Math.round(1.6 + v * 4.4 - u * 3), 0, 6)];
      p.line(x + f.x * tail, y + f.y * tail, x + f.x * head, y + f.y * head, col);
      if (l.fat && u < 0.6) p.line(x + f.x * (tail + (head - tail) * 0.45), y + f.y * (tail + (head - tail) * 0.45) + 1, x + f.x * head, y + f.y * head + 1, (v) => col(0.45 + v * 0.3));
    }
  };
  const bow = (p, half) => {
    const d = far() + 6, k = t / 0.24;
    if (k >= 1) return;
    for (const [R1, W1, up] of [[19, 6, 3], [17, 5, 15]]) crescent(p, { ...round(o.deg, { true: true, from: -72, to: 72, R: R1, W: W1 * (1 - k * 0.4), up, ahead: 0, k: 0, t0: -0.06 - t * 0.2, sweep: 0.05, hold: 0.05, trail: 0.24, ramp: C, lens: true }), cx: f.x * (d + 1), cy: f.y * (d + 1) - up }, t, half);
  };
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) { bow(p, -1); streaks(p, true); ps.draw(p, "back"); },
    draw(p) { streaks(p, false); bow(p, 1); ps.draw(p, "front"); lights.draw(p); },
  };
}
