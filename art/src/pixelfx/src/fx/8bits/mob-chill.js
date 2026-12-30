// A ghost goes right through one: cold streams off it as it flies, and hangs there after it.
import { mass, noise2, fit, clamp, smooth, Particles, Lights, P, Rng, TAU, HUSH, BREATH, MOTES, GROUND } from "./_hush.js";
const RUN = 0.33, LONG = 0.58;                       // s: so long it flies, so long one sees anything of it
export const meta = { name: "Chill", desc: "Cold that streams away behind the ghost in long tongues, with a bright line along each side.", tags: ["8bits", "aura"], size: [148, 132], origin: [74, 78], duration: LONG, loop: false, fps: 30, exportFps: 24, bg: "ground", views: true, dirs: 8, cues: {}, options: { palette: HUSH, deg: 0, seed: 92 } };
export function create(o) {
  const C = fit(o.palette, 7), S = fit(BREATH, 5), R = new Rng(o.seed + Math.round(o.deg)), ps = new Particles({ rng: R, ground: () => 40, sparks: MOTES }), lights = new Lights();
  const a = (o.deg * Math.PI) / 180, x = Math.cos(a), y = Math.sin(a), rx = -y, ry = x * GROUND, near = y < -0.3;          // near: what streams behind it lies between it and us
  lights.add(-x * 14, -y * 14 - 10, 30, C[3], 0.4, 0.3);
  const tail = Array.from({ length: 30 }, (_, i) => { const q = i / 29, side = i % 3 - 1; return { d: 4 + 54 * q + R.range(-2, 2), s: side * 8 * (1 - q) ** 1.3 + R.range(-1.2, 1.2), up: 11 - q * 5 + R.range(-3, 3), R: 9.2 - q * 6.8, f: R.range(0, TAU) }; });
  const lines = [[-7, 8, 40, 1.6], [5, 13, 56, 1.8], [0, 19, 46, 1.2]];         // [to its right, up, how long, how thick]
  let t = 0;
  const all = (p) => {
    const grown = smooth(0, 0.09, t), off = smooth(RUN - 0.03, LONG, t), live = [];
    for (const l of tail) { const d = l.d * grown + off * 7, s = l.s + Math.sin(t * 22 + l.f) * 1.6; live.push({ x: -x * d + rx * s, y: -y * d + ry * s - l.up - off * 5, R: l.R * (0.55 + 0.45 * grown), w: 1 - Math.min(1, off * 1.06 + (l.d / 58) * 0.42), heat: 1.7 - (l.d / 58) * 1.2 }); }
    mass(p, live, t, C, { S, seed: 7, up: 1.1, thin: 0.1, flow: 30, wild: 3.4, relief: 2.6 });
    if (off < 0.9) for (const [side, up, long, th] of lines) { const from = 9 + off * 26, to = Math.max(from, long * grown * (1 - off * 0.3)); for (let d = from; d < to; d += 0.5) { const q = (d - from) / (long - 8), w = th * (1 - q), s = side * (1 - q * 0.8); for (let j = 0; j <= w; j += 0.5) p.px(-x * d + rx * s, -y * d + ry * s - up + j, C[clamp(Math.round(6.2 - q * 3.6 - off * 2), 2, 6)]); } }
  };
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); if (t < RUN) { const d = R.range(8, 34); ps.spawn(P.SPARK, -x * d + rx * R.range(-9, 9), -y * d - R.range(2, 22), -x * R.range(30, 90), -y * R.range(20, 60) - R.range(0, 30), R.range(0.1, 0.24)); } },
    drawBack(p) { if (!near) all(p); ps.draw(p, "back"); }, draw(p) { if (near) all(p); ps.draw(p, "front"); lights.draw(p); },
  };
}
