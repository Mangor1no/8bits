// The Assassin's fox-fire: what his daggers and his foxes leave in the air and on the ground.
import { Particles, Lights, P, PF, Rng, fit, sparkle, clamp, smooth, ease, TAU, LIE, facing, rad, RED, WARM, loop, dust, cut, round } from "./_lio.js";

export const FOX = ["#4a0a16", "#8e1820", "#d0341f", "#f8662a", "#ff9c40", "#ffd890", "#ffffff"];      // fox-fire: the red of his cuts, but it burns
export const SHADE = ["#160a1c", "#2a1230", "#43203f", "#6a2c4a", "#8f3a4c", "#c8302a", "#ff8f5a"];      // the shadow he falls into: plum, with fire inside
const h01 = (n) => { const x = Math.sin(n * 91.7 + 17.3) * 43758.5453; return x - Math.floor(x); };
export { h01 };

/** A tongue of fire that stands on (x, y): h high, w wide to each side of its belly, its tip swaying; heat: how hot its heart is (6: white). lean: where its tip goes. */
export function flame(p, x, y, h, w, t, C, heat = 6, seed = 0, lean = 0) {
  if (h < 2 || heat < 0.5) return;
  const way = (q) => lean * q * q + (Math.sin(t * 19 + seed * 2.1 - q * 3.4) * 1.5 + Math.sin(t * 31 + seed * 5) * 0.8) * q * (h / 13);
  p.shade(x - w - 5 - Math.abs(lean), y - h - 1, x + w + 5 + Math.abs(lean), y + 1, (px, py) => {
    const q = (y - py) / h;
    if (q < 0 || q > 1) return;
    const hw = w * Math.min(1, (q + 0.16) / 0.34) * Math.pow(1 - q, 0.85), d = Math.abs(px - x - way(q));
    if (d > hw + 0.35) return;
    return C[clamp(Math.round(heat - (d / Math.max(0.8, hw)) * 2.4 - q * 2.2), 1, 6)];
  });
}

/** A band of fire through the points at(q), q from 0 (its tail) to 1 (its head): wide(q) px thick, its colour hot(q). */
export function ribbon(p, at, long, wide, hot, C) {
  const n = Math.max(2, Math.ceil(long * 1.6));
  for (let i = 0; i <= n; i++) {
    const q = i / n, [x, y] = at(q), r = wide(q) / 2;
    if (r <= 0.2) continue;
    for (let b = -Math.ceil(r); b <= Math.ceil(r); b++) for (let a = -Math.ceil(r); a <= Math.ceil(r); a++) {
      const d = Math.hypot(a, b);
      if (d > r + 0.2) continue;
      p.px(x + a, y + b, C[clamp(Math.round(hot(q) - (d / Math.max(0.7, r)) * 1.7), 1, 6)]);
    }
  }
}

/** One scratch of a claw, from (x0, y0) to (x1, y1): a hair at both ends, w px in the middle, bent by `bow`. run: how far it has got, gone: how much of its beginning is closed again. */
export function scratch(p, x0, y0, x1, y1, w, bow, run, gone, C, heat = 6) {
  const L = Math.hypot(x1 - x0, y1 - y0), nx = -(y1 - y0) / L, ny = (x1 - x0) / L, n = Math.ceil(L * 1.5);
  for (const rim of [1, 0]) for (let i = 0; i <= n; i++) {
    const q = i / n;
    if (q > run || q < gone) continue;
    const mid = Math.pow(Math.sin(Math.PI * Math.pow(q, 1.3)), 1.35), b = bow * Math.sin(Math.PI * q), hw = (w / 2) * mid * (1 - gone * 0.6) * (0.55 + 0.45 * clamp((heat - 2.4) / 3)) + rim * 0.9 * Math.min(1, mid * 3.2), x = x0 + (x1 - x0) * q + nx * b, y = y0 + (y1 - y0) * q + ny * b;
    if (hw < (rim ? 0.25 : 0.4)) continue;
    for (let s = -hw; s <= hw + 0.01; s += 0.5) p.px(x + nx * s, y + ny * s, C[clamp(Math.round(rim ? heat - 3.4 : heat - (Math.abs(s) / Math.max(0.6, hw)) * 1.8), 1, 6)]);
  }
}

/** One cut of a dagger, low across him. side: 1 from his right to his left, -1 the other way. It ends where one sees it: before his face as he looks aside (END), past the back of his head as he looks away. */
const END = { 0: [54, 100], 180: [100, 54], 315: [108, 78], 225: [78, 108] };
export function claws({ side, up, ...w }) {
  const till = (deg) => (END[deg] ?? [78, 78])[side > 0 ? 0 : 1];
  return cut({
    deep: true, palette: RED, size: [120, 100], origin: [60, 62], duration: 0.34, glint: 6, flicks: 7, shavings: 6, ...w,
    arcs: (deg, C) => [round(deg, { true: true, from: side * 88, to: -side * (till(deg) - 14), R: 21, W: 4.6, t0: 0.006, sweep: 0.045, hold: 0.02, trail: 0.13, ramp: C.slice(0, 6), tilt: side * 0.1, up, k: 0.1 }),
      round(deg, { true: true, from: side * 104, to: -side * till(deg), R: 31, W: 8, t0: -0.007, sweep: 0.04, hold: 0.035, trail: 0.14, hot: 0.42, ramp: C, tilt: side * 0.1, up, k: 0.1, lines: [[6, 0.34, 0.96, 0.05]] })],
    land({ ps, R, C, end }) { for (let i = 0; i < 6; i++) ps.spawn(P.EMBER, end.x + R.range(-9, 5), end.y + R.range(-3, 3), end.dx * R.range(10, 70), end.dy * R.range(10, 70) - R.range(4, 26), R.range(0.18, 0.34), C[R.int(3, 5)]); },
  });
}

/** Both daggers at once. Open: from before him, where they were crossed, to his two sides, like a swallow's wings. shut: from his sides together before him, like jaws. */
const SHORT = { "45,-1": 92, "135,1": 92 };         // (there the end would lie on his hair)
export function wings({ R = 32, W = 9, up = 12, to = 118, shut = false, ...w }) {
  const one = (side) => cut({ deep: true, palette: RED, size: [132, 108], origin: [66, 66], duration: 0.36, glint: shut ? 4 : 6, flicks: 6, shavings: 5, ...w, seed: (w.seed ?? 5) + (side > 0 ? 0 : 9),
    arcs: (deg, C) => {
      const wide = SHORT[deg + "," + side] ?? to, [a, b, c, d] = shut ? [wide - 20, 14, wide, 3] : [6, wide - 16, -4, wide], t0 = w.t0 ?? -0.007;
      return [round(deg, { true: true, from: side * a, to: side * b, R: R - 10, W: W * 0.55, t0: t0 + 0.011, sweep: 0.05, hold: 0.02, trail: 0.13, ramp: C.slice(0, 6), up, k: 0.1 }),
        round(deg, { true: true, from: side * c, to: side * d, R, W, t0, sweep: 0.05, hold: 0.035, trail: 0.15, hot: 0.42, ramp: C, up, k: 0.1, lines: [[6, 0.3, 0.96, 0.05]] })];
    } });
  const [A, B] = [one(1), one(-1)];
  return { meta: { ...A.meta, name: w.name, desc: w.desc }, create(o) { const a = A.create(o), b = B.create({ ...o, seed: o.seed + 9 }); return { update(dt) { a.update(dt); b.update(dt); }, drawBack(p) { a.drawBack(p); b.drawBack(p); }, draw(p) { a.draw(p); b.draw(p); } }; } };
}

/** Claw marks across whoever he meets: marks = [[where it begins, where it ends (px from the middle of the body), how wide, when], ...]. rays: how many sparks; ring: how big the ring that jumps out of it. */
const HIGH = 14;                                    // how high up a body his blows land
export function mauled({ marks, thins = 0, rays = 12, ring = 0, star = 9, close = 0.1, hold = 0.06, fires = 0, fan = 1.1, ...w }) {
  const views = w.views ?? false, last = Math.max(...marks.map((m) => m[3]));
  const meta = { name: w.name, desc: w.desc, tags: ["impact", "fire", "8bits"], size: w.size ?? [116, 104], origin: w.origin ?? [58, 64], duration: w.duration ?? 0.42, loop: false, fps: 30, exportFps: 24, bg: "ground", ...(views ? { views: true, dirs: 8 } : {}), cues: {}, options: { palette: RED, deg: 0, seed: w.seed } };
  function create(o) {
    const C = fit(o.palette, 7), F = fit(FOX, 7), R = new Rng(o.seed + Math.round(o.deg)), f = facing(o.deg), ps = new Particles({ rng: R, ground: () => 24, sparks: WARM }), lights = new Lights(), way = rad(o.deg);
    const lines = marks.map(([a, b, wide, t0]) => ({ a, b, wide, t0 }));
    lights.add(0, -HIGH, 24 + ring * 0.5, C[4], 0.5, 0.16);
    const burn = Array.from({ length: fires }, (_, i) => { const a = (i / fires) * TAU + 0.5, r = 15 + 8 * h01(i + 4); return { x: Math.cos(a) * r, y: Math.sin(a) * r * LIE, t0: 0.05 + 0.05 * h01(i + 9), h: 11 + 7 * h01(i + 30), w: 3.4 + h01(i + 50), i, life: 0.26 + 0.18 * h01(i + 70) }; }).sort((a, b) => a.y - b.y);
    let t = 0, flew = false;
    return {
      update(dt) {
        t += dt;
        if (!flew && t > last * 0.6) {
          flew = true;
          for (let i = 0; i < rays; i++) { const a = views ? way + (i % 2 ? 1 : -1) * R.range(0.15, fan) : R.range(0, TAU), v = R.range(80, 240); ps.spawn(P.SPARK, 0, -HIGH, Math.cos(a) * v, Math.sin(a) * v * 0.75 - R.range(0, 40), R.range(0.12, 0.32)); }
          for (let i = 0; i < rays * 0.7; i++) { const a = R.range(0, TAU), v = R.range(14, 60); ps.spawn(P.EMBER, Math.cos(a) * 5, -HIGH + Math.sin(a) * 4, Math.cos(a) * v + f.x * 20 * views, Math.sin(a) * v * 0.7 - 14, R.range(0.24, 0.5), F[R.int(3, 5)]); }
        }
        ps.update(dt); lights.update(dt);
      },
      drawBack(p) {
        for (const q of burn) { const u = (t - q.t0) / q.life; if (u > 0 && u < 1) { flame(p, q.x, q.y, q.h * ease.outBack(clamp(u / 0.25)) * (1 - smooth(0.4, 1, u) * 0.85), q.w * (1 - u * 0.6), t, F, 6.6 - u * 3.6, q.i); p.glow(q.x, q.y - 5, 12, F[3], 0.24 * (1 - u)); } }
      },
      draw(p) {
        const u = (t - last) / 0.2;
        if (ring && u > 0 && u < 1) loop(p, (a, r) => [Math.cos(a) * r, -HIGH + Math.sin(a) * r * 0.86], 6 + ring * ease.outExpo(u), Math.max(1, 3.4 * (1 - u)), C, 6 - u * 4, (a) => u < 0.3 || Math.sin(a * 5 + 0.6) > u * 3.2 - 1.9);
        for (const m of lines) {
          const v = t - m.t0, gone = clamp((t - last - hold) / close) ** 1.5;
          if (v > -0.001 && gone < 1) scratch(p, m.a[0], m.a[1] - HIGH, m.b[0], m.b[1] - HIGH, m.wide * (v < 0.05 ? 1.15 : 1) * (1 - thins * clamp((v - 0.05) / 0.18)), m.wide * 0.55, ease.outExpo(clamp((v + 0.012) / 0.035)), gone, C, 6 - clamp((t - last - hold * 0.4) / 0.12) * 2.6);
        }
        if (t < 0.12) { const k = t / 0.12; sparkle(p, 0, -HIGH, star * ease.outBack(clamp(t / 0.03)) * (1 - k), C[6], C[5], 0.7); }
        ps.draw(p); lights.draw(p);
      },
    };
  }
  return { meta, create };
}

/** The way he flew: the ground burns along it, and flames stand up where he went by and die one after the other. Placed where he set off; far: how far he goes, gone: in what time. air: how high he goes in the
 * middle of it (a leap). */
export function trail(w) {
  const { far: FAR, gone: GONE, air = 0, big = 1, dense = 1 } = w;
  const meta = { name: w.name, desc: w.desc, tags: ["dash", "fire", "8bits"], size: w.size, origin: w.origin, duration: w.duration ?? 0.62, loop: false, fps: 30, exportFps: 24, bg: "ground", views: true, dirs: 8, cues: {}, options: { palette: w.palette ?? FOX, deg: 0, seed: w.seed } };
  function create(o) {
    const C = fit(o.palette, 7), R = new Rng(o.seed + Math.round(o.deg)), f = facing(o.deg), ps = new Particles({ rng: R, ground: () => 60, sparks: WARM }), lights = new Lights();
    const far = (t) => FAR * clamp(t / GONE), up = (d) => air * 4 * clamp(d / FAR) * (1 - clamp(d / FAR)), at = (d, s, z = 0) => [f.x * d + f.rx * s, f.y * d + f.ry * s - z];
    const fires = [], n = Math.round((FAR / 10) * dense);
    for (let i = 0; i < n; i++) { const d = 1 + (FAR - 9) * (i / (n - 1)), s = (dense > 1 && i % 3 === 2 ? 0 : i % 2 ? 1 : -1) * (4 + 2.5 * h01(i + 3)) * Math.sqrt(dense), [x, y] = at(d, s); fires.push({ x, y, t0: GONE * (d / FAR) + 0.03, h: (13 + 6 * h01(i + 20)) * big, w: (3.6 + 1.2 * h01(i + 40)) * big, i, life: 0.28 + 0.16 * h01(i + 60) }); }
    fires.sort((a, b) => a.y - b.y);
    dust(R, ps, 9, 0, 0, 6, -f.x * 50, -f.y * 50, 3.4);
    let t = 0, shed = 0;
    const fuse = (p) => {                           // the ground burns along his way
      const head = far(t) - 2, after = clamp((t - GONE * 0.8) / 0.22), tail = head * after, L = head - tail;
      if (L > 3 && !air) ribbon(p, (q) => at(tail + L * q, Math.sin((tail + L * q) * 0.35 + o.seed) * 1.6, 1), L, (q) => 0.8 + 2.6 * Math.pow(q, 0.7) * (1 - after * 0.6), (q) => 2.4 + q * 4 - after * 2.6, C);
    };
    return {
      update(dt) {
        t += dt;
        while (shed < far(t)) {                     // embers come off him
          shed += 4;
          const s = R.range(-10, 10), [x, y] = at(shed, s, R.range(4, 18) + up(shed));
          ps.spawn(P.EMBER, x, y, -f.x * R.range(10, 40) + R.range(-14, 14), -f.y * R.range(10, 40) - R.range(8, 34), R.range(0.26, 0.55), C[R.int(3, 5)], 1, 0, f.away ? 0 : PF.BACK);
        }
        ps.update(dt); lights.update(dt);
      },
      drawBack(p) {
        fuse(p);
        for (const q of fires) {
          const u = (t - q.t0) / q.life;
          if (u <= 0 || u >= 0.86) continue;       // (it is out before it is a crumb)
          flame(p, q.x, q.y, q.h * ease.outBack(clamp(u / 0.25)) * (1 - smooth(0.4, 1, u) * 0.85), q.w * (1 - u * 0.6), t, C, 6.6 - u * 3.6, q.i, -f.x * 4);
          p.glow(q.x, q.y - 5, 12, C[3], 0.26 * (1 - u));
        }
        if (f.hidden) p.glow = () => {};
        ps.draw(p, "back"); delete p.glow;
      },
      draw(p) { ps.draw(p, "front"); lights.draw(p); },
    };
  }
  return { meta, create };
}

export { Particles, Lights, P, PF, Rng, fit, sparkle, clamp, smooth, ease, TAU, LIE, facing, rad, RED, WARM, loop, dust };
