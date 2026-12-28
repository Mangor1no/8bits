// His Step before he has a class: out of there with both feet at once. Earth where he jumps off, more of it where he comes down and slides. Placed where he set off; it runs the way he went.
import { fit, Rng, facing, clamp, rolls, clods, throwsUp, STEEL, EARTH } from "./_plain.js";
const FAR = 32, GONE = 0.22;                        // how far the Step takes him, and in what time
export const meta = { name: "Plain hop", desc: "Earth flies back from under both feet as he jumps, and rolls up ahead of them where he lands and slides.", tags: ["dash", "8bits"], size: [156, 124], origin: [78, 74], duration: 0.72, loop: false, fps: 30, exportFps: 24, bg: "ground", views: true, dirs: 8,
  cues: {}, options: { palette: STEEL, deg: 0, seed: 6 } };
export function create(o) {
  const C = fit(o.palette, 7), soil = fit(EARTH, 5), R = new Rng(o.seed + Math.round(o.deg)), f = facing(o.deg), foot = (d, s) => [f.x * d + f.rx * s, f.y * d + f.ry * s];
  const kick = (d, s, way, n, t0, wide, big) => { const [x, y] = foot(d, s); return Array.from({ length: n }, (_, i) => { const q = (i + R.range(0, 0.9)) / n, k = R.range(-1, 1), go = way * (3 + wide * q); return { x, y, dx: f.x * go + f.rx * k * (3 + 6 * q), dy: f.y * go + f.ry * k * (3 + 6 * q), R: big - 2 * q + R.range(-0.5, 0.5), up: R.range(0.2, 2.6), t0: t0 + 0.05 * q, life: R.range(0.3, 0.44) }; }); };
  const puffs = [...[-4, 4].flatMap((s) => kick(0, s, -1, 13, -0.02, 24, 4.3)), ...[-4, 4].flatMap((s) => kick(FAR - 2, s, 1, 12, GONE - 0.05, 17, 4.4))];
  const bits = [...clods(R, 7, 0, 0, -f.x * 130, (-f.y * 130) / 0.56, { wide: 60, up: 150, big: 1.7 }), ...clods(R, 5, f.x * FAR, f.y * FAR, f.x * 100, (f.y * 100) / 0.56, { wide: 60, up: 110, big: 1.6, t0: GONE - 0.02 })];
  let t = 0;
  return {
    update(dt) { t += dt; },
    drawBack(p) { rolls(p, puffs, t, C, 3); throwsUp(p, bits, t, soil, -1); },
    draw(p) { throwsUp(p, bits, t, soil, 1); },
  };
}
