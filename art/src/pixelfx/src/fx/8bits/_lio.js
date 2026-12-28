// What Lio's own blows leave in the air. These effects are not turned from one drawing: each direction is drawn by
// itself (meta.views; o.deg is the way he faces, 0 to the right, 90 down the screen), because a level swing is a flat
// ellipse on a ground seen at a slant, whichever way he strikes. What lies beyond him is drawn behind him, and the light
// stays off his face: he is what one looks at.
import { Particles, Lights, P, PF, Rng, fit, hex, sparkle, clamp, smooth, ease, TAU } from "../../core/index.js";
import { swing, smear, onSwing, travel, glowAlong } from "../melee/_lib.js";

export const LIE = 0.56;                            // how flat the ground lies in the picture
export const DAWN = ["#7a2e10", "#c8641c", "#f5a030", "#ffd050", "#ffec9c", "#fffbe6", "#ffffff"];
export const FROSTED = ["#1c2a66", "#2c58aa", "#3a8bd8", "#62c8f4", "#a6ecff", "#dcfbff", "#ffffff"];
export const RED = ["#4e0a18", "#8a1622", "#c8302a", "#f05a36", "#ff8f5a", "#ffd0a8", "#ffffff"];
export const WARM = ["#ffffff", "#fff0a8", "#ffc040", "#e0701c"];
const DUST = 0xffb8c8d8;
export const rad = (d) => (d * Math.PI) / 180;

/** The way he faces, on the screen: ahead, and to his right (as long as they look on the slanted ground). hidden: he stands right before what he strikes, so no light of it may lie on his back. */
export function facing(deg) {
  const a = rad(deg);
  return { x: Math.cos(a), y: Math.sin(a) * LIE, rx: -Math.sin(a), ry: Math.cos(a) * LIE, away: Math.sin(a) < -0.3, hidden: Math.sin(a) < -0.9, side: Math.abs(Math.cos(a)) > 0.9 ? Math.sign(Math.cos(a)) : 0 };
}

const flip = (s) => ({ ...s, cx: -s.cx, rot: -s.rot, a0: Math.PI - s.a0, dir: -s.dir });

/** A level swing round him, from `from` to `to` degrees (0 ahead, + to his right). Seen from his right side it would run
 * against the blade as it is drawn there (that comes down in front of him), so there it is the other side's, mirrored. */
export function round(deg, o) {
  if (deg === 0 && !o.true) return flip(round(180, o));
  const f = facing(deg), dir = o.to < o.from ? -1 : 1, c = Math.cos(rad(deg));
  const tilt = (o.tilt ?? 0) * (Math.abs(c) > 0.1 ? Math.sign(c) : 0);
  return swing({ cx: f.x * (o.ahead ?? 5), cy: f.y * (o.ahead ?? 5) - (o.up ?? 12), R: o.R, sy: o.sy ?? LIE + 0.04, rot: tilt, k: o.k ?? 0.14, a0: rad(deg + o.from), dir, span: rad(Math.abs(o.to - o.from)), ...timed(o) });
}
const timed = (o) => ({ W: o.W, t0: o.t0 ?? 0, sweep: o.sweep ?? 0.05, hold: o.hold ?? 0.05, trail: o.trail ?? 0.2, ramp: o.ramp, hot: o.hot ?? 0, lens: o.lens, even: o.even, lines: o.lines ?? [] });

/** A swing in the upright plane he looks along, `from` and `to` in degrees over the horizon ahead of him. It leans to his
 * right. Where his sword hand is the far one it stands out before him; from the other side it would cross his face, so there
 * it is mirrored. End-on it would be only a line: there it goes down round his sword hand's side. */
export function over(deg, o) {
  if (deg === 45 || deg === 315) return flip(over(180 - deg, o));
  if (deg === 90) return swing({ cx: -3, cy: -17, R: o.R * 0.9, sy: 0.72, rot: rad(78), a0: rad(o.from + 14), dir: -1, span: rad(Math.abs(o.to - o.from) - 22), ...timed({ ...o, W: o.W * 0.86 }) });
  if (deg === 270) return swing({ cx: 2, cy: -38, R: o.R * 0.62, sy: 0.96, rot: rad(100), a0: -rad(o.from + 14), dir: 1, span: rad(Math.abs(o.to - o.from) - 22), ...timed({ ...o, W: o.W * 0.7 }) });
  const f = facing(deg), c = Math.abs(Math.cos(rad(deg))), lean = o.lean ?? (c > 0.9 ? 0.3 : 0.62), high = 0.86;
  // the picture of a circle in that plane is an ellipse: find its axes
  const a = f.x, b = f.rx * lean, g = f.y, d = f.ry * lean - high;
  const E = (a + d) / 2, F = (a - d) / 2, G = (g + b) / 2, H = (g - b) / 2, Q = Math.hypot(E, H), S = Math.hypot(F, G);
  const a1 = Math.atan2(G, F), a2 = Math.atan2(H, E), th = (a2 - a1) / 2, phi = (a2 + a1) / 2, big = Q + S, small = Q - S, sg = small < 0 ? -1 : 1;
  return swing({ cx: f.x * (o.ahead ?? 6), cy: f.y * (o.ahead ?? 6) - (o.up ?? 12), R: o.R * big, sy: Math.max(0.12, Math.abs(small) / big), rot: phi, a0: sg * (rad(o.from) + th), dir: sg * (o.to < o.from ? -1 : 1), span: rad(Math.abs(o.to - o.from)), ...timed(o) });
}

/** The blade's light: one smooth crescent, a hair where the blade came from and broad where it is; white at the edge,
 * then its colours in bands. It whips out, stands for a drawing or two, and its tail runs after it while it cools.
 * What is left then are lines: s.lines = [[how far inside the edge, from, to (of the swing)], ...]. */
export function crescent(p, s, t, half = 0) {
  const u = t - s.t0;
  if (u < 0) return;
  const R = s.ramp, n = R.length, life = s.sweep + s.hold + s.trail, head = s.even ? clamp(u / s.sweep) : ease.outExpo(clamp(u / s.sweep)), tail = smooth(s.sweep + s.hold, life, u), age = clamp(u / life);      // (even: he turns with it, so it goes no faster than he does)
  const U = s.span * head, T = s.span * tail, W = s.W * (1 - tail * 0.5) * (0.3 + 0.7 * head), cool = Math.max(0, (u - s.sweep - s.hold * 0.6) / (s.trail + s.hold * 0.4));
  for (const [at, from, to, late = 0] of s.lines) {   // drawn first: they lie inside the light, and outlast it
    const k = clamp((u - s.sweep * 0.5) / 0.04), gone = smooth(s.sweep + s.hold + late * 0.5, life + 0.05 + late, u), a = s.span * (from + (to - from) * gone), b = Math.min(U, s.span * to);
    if (k <= 0 || gone >= 1 || b - a < 0.04) continue;
    smear(p, s, a, b, s.W + 2, (uu, r, out) => {
      const v = (uu - a) / (b - a), w = 1.7 * Math.sin(Math.PI * Math.pow(v, 1.4)), q = Math.abs(s.R - at - r);
      if (q > w * 0.5 + 0.15) return;
      out.c = R[clamp(Math.round(n - 2 - cool * 3.4 - (1 - v) * 1.2), 1, n - 1)];
      out.a = 1;
    }, half);
  }
  if (tail < 1 && U - T > 0.01) {
    smear(p, s, T, U, W, (uu, r, out) => {
      const v = (uu - T) / (U - T), w = W * Math.pow(Math.sin(Math.PI * Math.pow(v, s.lens ? 1 : 2.3)), s.lens ? 0.8 : 0.62);
      if (w < 0.5) return;
      const q = (s.R - r) / w;
      if (q < 0 || q > 1) return;
      const rim = q < 0.2 + s.hot * (1 - cool) * 0.5 && cool < 0.55;
      out.c = R[n - 1 - (rim ? 0 : clamp(Math.round(q * (n - 2) * 0.86 + cool * 2.2 - v * 0.7 + 0.7 - s.hot * 1.2 * (1 - cool)), 1, n - 1))];
      out.a = Math.min(1, v / (s.lens ? 0.06 : 0.22));
    }, half);
    glowAlong(p, s, s.R - W * 0.35, T, U, 5 + W * 0.9, R[n - 4], (uu) => (0.2 + s.hot * 0.22) * (1 - age) * ((uu - T) / (U - T)), half, 0.3);
  }
}

export const flick = (R, ps, x, y, dx, dy, n, lo, hi, spread, life = 0.3) => {
  const a = Math.atan2(dy, dx);
  for (let i = 0; i < n; i++) { const b = a + R.range(-spread, spread), v = R.range(lo, hi); ps.spawn(P.SPARK, x, y, Math.cos(b) * v, Math.sin(b) * v * 0.8, R.range(life * 0.4, life)); }
};
/** Dust off the ground, going the way (vx, vy) more or less. */
export const dust = (R, ps, n, x, y, wide, vx, vy, big = 3.4) => {
  for (let i = 0; i < n; i++) ps.spawn(P.DUST, x + R.range(-wide, wide), y + R.range(-wide, wide) * 0.4, vx * R.range(0.2, 1) + R.range(-13, 13), vy * R.range(0.2, 1) - R.range(3, 14), R.range(0.28, 0.55), DUST, R.range(1.8, big), R.range(0, 0.05));
};

/** A closed line through at(a), a from 0 to a full turn: th px thick inwards from it, its colours from the edge in. keep(a) says which part. */
export function loop(p, at, r, th, C, heat, keep = () => true) {
  const n = Math.ceil(r * TAU * 1.5);
  for (let j = 0; j < n; j++) {
    const a = (j / n) * TAU;
    if (!keep(a)) continue;
    for (let q = Math.ceil(th) - 0.5; q >= 0; q -= 0.5) {
      if (q > th) continue;
      const [x, y] = at(a, Math.max(0, r - q));
      p.px(x, y, C[clamp(Math.round(heat - (q / Math.max(1, th)) * 3), 0, 6)]);
    }
  }
}

/** One cut or more: the blade's light in the air, its glint where it stops, and what flies off it. arcs(deg, ramp): the swings, the main one last. ground: what it leaves on the ground, ahead of him, or round him (round: then it lies under him). */
export function cut(w) {
  const meta = { name: w.name, desc: w.desc, tags: ["melee", "slash", "8bits"], size: w.size ?? [132, 116], origin: w.origin ?? [66, 70], duration: w.duration ?? 0.46, loop: false, fps: 30, exportFps: 24, bg: "ground",
    views: true, dirs: 8, cues: w.cues ?? {}, options: { palette: w.palette, sparks: w.sparks ?? WARM, deg: 0, seed: w.seed ?? 3 } };
  const create = (o) => {
    const C = fit(o.palette, 7), R = new Rng(o.seed + Math.round(o.deg)), ps = new Particles({ rng: R, ground: () => 26, sparks: o.sparks }), lights = new Lights();
    const f = facing(o.deg), arcs = w.arcs(o.deg, C), main = arcs[arcs.length - 1], end = travel({ ...main, R: main.R - main.W * 0.3 }, main.span), flat = !w.upright;
    const spawn = ps.spawn.bind(ps);                // what flies off beyond him flies behind him
    ps.spawn = (k, x, y, vx, vy, life, col, size, delay = 0, flag = 0) => spawn(k, x, y, vx, vy, life, col, size, delay, flag | ((flat ? y < main.cy : f.away) ? PF.BACK : 0));
    let t = 0, landed = false;
    const glint = (p) => {
      const g = t - main.t0 - main.sweep * 0.7;
      if (g > 0 && g < 0.14) sparkle(p, end.x, end.y, (w.glint ?? 7) * ease.outBack(Math.min(1, g / 0.05)) * (1 - g / 0.14), C[6], C[4], !flat && f.away ? 0.2 : 0.45);
    };
    return {
      update(dt) {
        t += dt;
        if (!landed && t >= main.t0 + main.sweep) {
          landed = true;
          flick(R, ps, end.x, end.y, end.dx, end.dy, w.flicks ?? 9, 90, 260, 0.6);
          for (let i = 0; i < (w.shavings ?? 12); i++) {
            const [x, y] = onSwing(main, main.R, main.span * R.range(0.35, 1)), ox = x - main.cx, oy = y - main.cy, l = Math.hypot(ox, oy) || 1, v = R.range(24, 90);
            ps.spawn(P.MOTE, x, y, (ox / l) * v, (oy / l) * v - 8, R.range(0.18, 0.36), C[4 + R.int(0, 1)], 0.6);
          }
          if (flat || !f.hidden) lights.add(end.x, end.y, f.away ? 18 : 26, C[3], !flat && f.away ? 0.2 : 0.4, 0.18);
          w.land?.({ ps, lights, R, C, f, end, main });
        }
        ps.update(dt); lights.update(dt);
      },
      drawBack(p) {
        if (f.away || w.round) w.ground?.(p, { t, C, f });
        if (flat) for (const s of arcs) crescent(p, s, t, -1); else if (f.away) { for (const s of arcs) crescent(p, s, t); glint(p); }
        if (f.hidden) p.glow = () => {};
        ps.draw(p, "back");
        delete p.glow;
      },
      draw(p) {
        if (!f.away && !w.round) w.ground?.(p, { t, C, f });
        if (flat) for (const s of arcs) crescent(p, s, t, 1); else if (!f.away) for (const s of arcs) crescent(p, s, t);
        if (flat || !f.away) glint(p);
        ps.draw(p, "front"); lights.draw(p);
      },
    };
  };
  return { meta, create };
}

export { Particles, Lights, P, PF, Rng, fit, hex, sparkle, clamp, smooth, ease, TAU, onSwing, travel, glowAlong, smear };
