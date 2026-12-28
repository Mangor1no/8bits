// The fox of fox-fire (art/src/handdrawn/fox.py draws it): its drawings, and the fire on it. One body, two coats: fire, and the shadow that he himself turns into for a Step.
import { FOX_ROWS } from "./_fox-drawings.js";
import { flame, ribbon, h01, FOX, SHADE, fit, clamp, TAU, facing } from "./_fox.js";

const COAT = { o: "#4a0a16", a: "#8e1820", b: "#d0341f", c: "#f8662a", d: "#ff9c40", e: "#ffc468", w: "#ff9c40", x: "#ffd890", y: "#fff6dc", s: "#4a0a16", t: "#8e1820", u: "#b4281e", n: "#2a0712", m: "#8e1820", E: "#ffffff", F: "#ffe27a" };
const NIGHT = { o: "#120716", a: "#1e0d24", b: "#2c1532", c: "#3a1c3e", d: "#4c2648", e: "#5e3050", w: "#6a2c4a", x: "#a03a44", y: "#f05a36", s: "#120716", t: "#1e0d24", u: "#2c1532", n: "#120716", m: "#c8302a", E: "#ffffff", F: "#ffb060" };
export const DIRS = ["right", "down-right", "down", "down-left", "left", "up-left", "up", "up-right"];
export const way = (deg) => DIRS[Math.round((((deg % 360) + 360) % 360) / 45) % 8];

/** Drawing i of an action, the ground under it at (x, y). fast: how much its fire streams behind it (0 to 1). night: in its coat of shadow. */
export function fox(p, action, i, deg, x, y, t, { fast = 0, night = false, fire = 1 } = {}) {
  const all = FOX_ROWS[action][way(deg)], [dx, dy, rows, [tip, tail, nape, rump]] = all[i % all.length], C = fit(night ? SHADE : FOX, 7), f = facing(deg);
  const back = (q) => [-f.x * q, -f.y * q];
  if (fire > 0) {
    const [bx, by] = back(1), long = (10 + 9 * fast) * fire;
    if (fast) for (const [m, s, w] of [[tip, 1, 5.4], [tail, 2, 3.6], [nape, 3, 3]]) {            // it streams off the tail, and off the back
      const L = long * (0.7 + 0.3 * h01(s + Math.floor(t * 24)));
      ribbon(p, (q) => [x + m[0] + bx * L * (1 - q) + (1 - q) * 2.6 * Math.sin(t * 44 + s * 2 + q * 4) * f.rx, y + m[1] + by * L * (1 - q) - (1 - q) * 2 + (1 - q) * 2.6 * Math.sin(t * 44 + s * 2 + q * 4) * Math.max(0.4, Math.abs(f.ry))], L, (q) => w * (0.15 + 0.85 * q) * (s === 1 ? 1 : 0.8), (q) => 1.6 + q * 4.2, C);
    } else {
      flame(p, x + tip[0], y + tip[1] + 3, 11 * fire, 3, t, C, 6.4, 1);
      flame(p, x + tail[0], y + tail[1] + 3, 7.5 * fire, 2.2, t, C, 5.2, 4);
      flame(p, x + nape[0], y + nape[1] + 3, 6.5 * fire, 2, t, C, 5, 7);
    }
  }
  p.sprite(rows, night ? NIGHT : COAT, x + dx, y + dy);
  p.glow(x + tip[0], y + tip[1], night ? 7 : 12, C[night ? 5 : 4], 0.3); p.glow(x + (nape[0] + rump[0]) / 2, y + (nape[1] + rump[1]) / 2, night ? 12 : 20, C[night ? 4 : 3], night ? 0.14 : 0.22);
}

/** One that goes on: so many drawings of an action in so many seconds, eight directions. */
export function goes(w) {
  const seconds = w.seconds;
  const meta = { name: w.name, desc: w.desc, tags: ["fire", "fox", ...(w.once ? [] : ["loop"]), "8bits"], size: w.size ?? [108, 96], origin: w.origin ?? [54, 62], duration: seconds, loop: !w.once, softEnd: w.once ? false : undefined, fps: 30, exportFps: w.fps ?? 24, bg: "ground", views: true, dirs: 8, cues: {}, options: { palette: w.night ? SHADE : FOX, deg: 0, seed: w.seed ?? 1 } };
  const N = w.drawings;
  return { meta, draw(p, t, o) {
    const T = t / seconds, i = N[Math.min(N.length - 1, Math.floor(T * N.length + 1e-6))], f = facing(o.deg), C = fit(o.palette, 7), [action, k] = Array.isArray(i) ? i : [w.action, i];
    for (let q = 0; q < (w.embers ?? 7); q++) {      // embers that it leaves behind it
      const u = (h01(q + 5) + T) % 1, far = (w.fast ? 12 + 26 * u : 3 + 6 * u), s = (h01(q + 20) - 0.5) * 14, x = w.fast ? -f.x * far + f.rx * s : (h01(q + 60) - 0.5) * 26 + 2 * Math.sin(u * 5 + q), y = (w.fast ? -f.y * far + f.ry * s : 0) - 6 - 9 * h01(q + 40) - 10 * u * (w.fast ? 0.5 : 1.8);
      p.px(x, y, C[clamp(Math.round(5.6 - u * 4), 1, 6)]); p.glow(x, y, 3, C[4], 0.2 * (1 - u));
    }
    // (its fire has to come round with the loop)
    fox(p, action, k, o.deg, 0, 0, (Math.round(T * (w.beats ?? 12)) % (w.beats ?? 12)) * TAU / 19 * 0.5, { fast: w.fast ?? 0, night: w.night, fire: w.fire ?? 1 });
  } };
}
