// The Archer's starlight: what his bow looses, and the stars that stay in the air behind it.
import { Particles, Lights, P, PF, Rng, fit, sparkle, clamp, smooth, ease, TAU, LIE, facing, rad, loop, dust } from "./_lio.js";

export const STARS = ["#171a52", "#34409c", "#5a74dc", "#8fb0ff", "#c6dcff", "#f0f6ff", "#ffffff"];
export const GILT = ["#ffffff", "#fff4cc", "#ffdf8c", "#8fb0ff"];
export const HIGH = 14;                             // how high up a body an arrow meets it
export const h01 = (n) => { const x = Math.sin(n * 91.7 + 17.3) * 43758.5453; return x - Math.floor(x); };
/** Where the point of his arrow is as he lets it go, from his feet, by the way he faces (python3 -m handdrawn.lio.points tells it). */
export const MOUTH = {
  shot: { 0: [17, -9], 45: [9, -2], 90: [-3, 1], 135: [-13, -2], 180: [-19, -11], 225: [-14, -20], 270: [8, -26], 315: [14, -19] },
  low: { 0: [22, -6], 45: [12, 3], 90: [-2, 6], 135: [-16, 3], 180: [-23, -7], 225: [-18, -18], 270: [8, -25], 315: [18, -18] },
  comet: { 0: [17, -8], 45: [8, 0], 90: [-4, 3], 135: [-13, 0], 180: [-18, -9], 225: [-13, -19], 270: [8, -26], 315: [14, -18] },
};

/** A four-pointed star, `long` px from its middle to its points (tall: how much longer up and down), white inside. turn: how far it is turned. */
export function four(p, x, y, long, C, heat = 6, turn = 0, tall = 1.2) {
  if (long < 0.6) return;
  if (long < 1.4) { p.px(x, y, C[clamp(Math.round(heat), 1, 6)]); return; }
  const n = Math.ceil(long * tall) + 1, ca = Math.cos(turn), sa = Math.sin(turn);
  for (let j = -n; j <= n; j++) for (let i = -n; i <= n; i++) {
    const q = Math.sqrt(Math.abs(i * ca + j * sa) / long) + Math.sqrt(Math.abs(-i * sa + j * ca) / (long * tall));
    if (q <= 1) p.px(x + i, y + j, C[clamp(Math.round(heat - (q < 0.62 ? 0 : q < 0.82 ? 1 : 2)), 1, 6)]);
  }
}

/** A straight streak of light, w0 px thick at its tail and w1 at its head: white along its middle, blue at its edges and behind. */
export function streak(p, x0, y0, x1, y1, w0, w1, C, heat = 6, cold = 2.4) {
  const L = Math.hypot(x1 - x0, y1 - y0); if (L < 1) return;
  const ux = (x1 - x0) / L, uy = (y1 - y0) / L, w = Math.max(w0, w1) / 2 + 1;
  p.shade(Math.min(x0, x1) - w, Math.min(y0, y1) - w, Math.max(x0, x1) + w, Math.max(y0, y1) + w, (px, py) => {
    const a = ((px - x0) * ux + (py - y0) * uy) / L; if (a < 0 || a > 1) return;
    const b = Math.abs((py - y0) * ux - (px - x0) * uy), hw = (w0 + (w1 - w0) * a) / 2; if (b > hw + 0.3) return;
    return C[clamp(Math.round(heat - (b / Math.max(0.7, hw)) * 2.2 - (1 - a) * cold), 1, 6)];
  });
}

/** A ring in the air that his arrow goes through: seen from the side it is a narrow upright loop, from the front a round one. */
export function hoop(p, x, y, deg, r, th, C, heat, keep) {
  const a = rad(deg), c = Math.cos(a), s = Math.sin(a), k = 0.22 + 0.3 * s * s;
  loop(p, (t, q) => [x + (-s * Math.cos(t) + c * k * Math.sin(t)) * q, y + (c * Math.cos(t) * 0.94 + s * k * Math.sin(t)) * q], r, th, C, heat, keep);
}
/** A ring on the ground. */
export const floorRing = (p, x, y, r, th, C, heat, keep) => loop(p, (a, q) => [x + Math.cos(a) * q, y + Math.sin(a) * q * LIE], r, th, C, heat, keep);
/** Rings break up as they go: into n pieces, from u = `whole` on. */
export const broken = (u, n = 5, whole = 0.32, off = 0.6) => (a) => u < whole || Math.sin(a * n + off) > u * 3.1 - 1.85;

/** Stars that hang in the air a while, twinkle and go out: [x, y, when, how long, how big]. */
export function hanging(p, list, t, C) {
  for (const [x, y, t0, life, long] of list) {
    const u = (t - t0) / life; if (u <= 0 || u >= 1) continue;
    const l = long * (u < 0.18 ? u / 0.18 : 1 - (u - 0.18) / 0.82) * (0.78 + 0.3 * Math.sin(u * 17 + x * 1.7 + y));
    four(p, x, y, l, C, 6 - u * 2.6); if (l > 1) p.glow(x, y, 3 + l * 2, C[3], 0.3 * (1 - u));
  }
}

/** Lines from star to star, as on a map of the sky. pts: [x, y]; run: how far they are drawn (0 to 1), heat: how bright. */
export function links(p, pts, run, C, heat = 4, shut = false) {
  const all = shut ? [...pts, pts[0]] : pts, n = all.length - 1;
  for (let i = 0; i < n; i++) {
    const k = clamp(run * n - i); if (k <= 0) break;
    const [x0, y0] = all[i], [x1, y1] = all[i + 1], m = Math.ceil(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)));
    for (let j = 0; j <= m * k; j++) p.px(x0 + ((x1 - x0) * j) / m, y0 + ((y1 - y0) * j) / m, C[clamp(Math.round(heat + (j > m * k - 3 && k < 1 ? 2 : 0)), 1, 6)]);
  }
}

/** Stars stream in to (x, y) from round it: u is how far on it is (0 to 1), n of them, from `wide` px off. */
export function drawnIn(p, x, y, t, over, n, wide, C, seed = 0, flat = 1) {
  for (let i = 0; i < n; i++) {
    const t0 = (i / n) * over * 0.6, u = (t - t0) / (over * 0.4); if (u <= 0 || u >= 0.86) continue;          // (they come one after the other: all at once they are a blot)
    const a = h01(seed + i * 3 + 1) * TAU + u * 1.1, r = wide * (0.7 + 0.5 * h01(seed + i * 3 + 2)) * Math.pow(1 - u, 0.8), X = x + Math.cos(a) * r, Y = y + Math.sin(a) * r * flat;
    if (Math.abs(X) < 13 && Y < -10 && Y > -37) continue;                       // (nothing across his face)
    p.line(X, Y, X + Math.cos(a - 0.4) * (2 + 5 * u), Y + Math.sin(a - 0.4) * (2 + 5 * u) * flat, C[clamp(Math.round(2 + u * 3), 1, 5)]);
    four(p, X, Y, 2.4 - 1.4 * u, C, 4 + u * 2);
  }
}

/** An arrow leaves the string: a star flashes at its point, it flies through rings of light, sparks go along, and small stars stay behind. lets: when (s); before that light gathers at its point (tips: where that is, a drawing each `every` s).
 * big: how much of it there is; rings; blast: what the string throws back behind him; floor: a ring under him so wide; dusty: dust off the ground, as he shoots from low. */
export function loose(w) {
  const { mouth, big = 1, rings = 1, lets = 0, tips, every = 0.07, blast = 0, floor = 0, dusty = 0 } = w;
  const meta = { name: w.name, desc: w.desc, tags: ["shot", "star", "8bits"], size: w.size ?? [128, 116], origin: w.origin ?? [64, 72], duration: w.duration ?? 0.4, loop: false, fps: 30, exportFps: 24, bg: "ground", views: true, dirs: 8, cues: { loose: lets }, options: { palette: STARS, deg: 0, seed: w.seed ?? 1 } };
  function create(o) {
    const C = fit(o.palette, 7), R = new Rng(o.seed + Math.round(o.deg)), ps = new Particles({ rng: R, ground: () => 60, sparks: GILT }), lights = new Lights();
    const a = rad(o.deg), ux = Math.cos(a), uy = Math.sin(a), f = facing(o.deg), [mx, my] = mouth[o.deg], stars = [];
    let t = 0, off = false;
    const goes = () => {
      off = true; lights.add(mx + ux * 5, my + uy * 5, 20 + 14 * big, C[3], 0.36 + 0.14 * big, 0.12 + 0.05 * big);
      for (let i = 0; i < 8 * big; i++) { const b = a + R.range(-0.36, 0.36), v = R.range(110, 250 + 60 * big); ps.spawn(P.SPARK, mx, my, Math.cos(b) * v, Math.sin(b) * v, R.range(0.1, 0.2 + 0.05 * big)); }
      for (let i = 0; i < 3 + 3 * big; i++) { const d = R.range(4, 15 + 17 * big), s = R.range(-1, 1) * (5 + 4 * big); stars.push([mx + ux * d - uy * s, my + uy * d + ux * s, t + d * 0.0014, R.range(0.2, 0.3 + 0.06 * big), R.range(1.6, 2.4 + 0.7 * big)]); }
      for (let i = 0; i < blast; i++) { const b = a + Math.PI + (i % 2 ? 1 : -1) * R.range(0.1, 0.75), v = R.range(50, 190); ps.spawn(i % 3 ? P.MOTE : P.SPARK, -ux * 8, -9 - uy * 6, Math.cos(b) * v, Math.sin(b) * v * 0.7 - 10, R.range(0.2, 0.42), C[R.int(2, 5)], R.range(0.6, 1.4), 0, uy > -0.3 ? PF.BACK : 0); }          // (behind him: as he looks at us that is beyond him)
      if (dusty) for (const s of [-1, 1]) dust(R, ps, dusty, mx + ux * 4 - uy * s * 5, 1 + uy * 8, 4, ux * 80 - uy * s * 30, uy * 44 + ux * s * 16, 2.8);
      if (floor) dust(R, ps, 14, 0, 2, 9, 0, 0, 3.6);
    };
    const ahead = (p) => {
      const v = t - lets;
      if (v < 0) {
        const [x, y] = tips ? tips[o.deg][Math.min(tips[o.deg].length - 1, Math.floor(t / every))] : [mx, my], u = clamp(t / lets);
        drawnIn(p, x, y, t, lets, Math.round(8 + 6 * big), 16 + 8 * big, C, o.seed); four(p, x, y, (1.6 + 5 * u * u) * Math.sqrt(big), C, 6, 0, 1); p.glow(x, y, 7 + 12 * u, C[3], 0.2 + 0.24 * u); return;
      }
      for (let i = rings - 1; i >= 0; i--) {
        const u = (v + 0.02 - i * 0.028) / (0.15 + 0.04 * big); if (u <= 0 || u >= 1) continue;
        const d = 3 + i * (7 + 5 * big) + (5 + 5 * big) * ease.outExpo(u);
        hoop(p, mx + ux * d, my + uy * d, o.deg, 3 + (5 + 3.4 * big - i * 1.2) * ease.outExpo(u), Math.max(1, 1.5 * big * (1 - u) + 0.6), C, 6 - u * 3.6, broken(u, 4, 0.36, i + 0.5));
      }
      const k = clamp((v + 0.03) / 0.035), back = clamp((v - 0.02) / 0.07), far = 13 + 11 * big;
      if (back < 1) streak(p, mx - ux * 5 + ux * far * back, my - uy * 5 + uy * far * back, mx + ux * far * k, my + uy * far * k, 0.6, 1.4 + 1.5 * big, C, 6);
      const life = 0.1 + 0.04 * big;
      if (v < life) { const l = (6 + 5.4 * big) * ease.outBack(clamp((v + 0.02) / 0.03)) * (1 - v / life); if (big > 1.3) four(p, mx, my, l * 0.66, C, 4, Math.PI / 4, 1); four(p, mx, my, l, C); }
      hanging(p, stars, t, C);
    };
    const quiet = (p, draw) => { const glow = p.glow; if (f.hidden) p.glow = () => {}; draw(p); if (f.hidden) p.glow = glow; };        // (no light on his back)
    if (lets <= 0) goes();
    return {
      update(dt) { t += dt; if (!off && t >= lets) goes(); ps.update(dt); lights.update(dt); },
      drawBack(p) {
        const v = t - lets, u = (v + 0.02) / 0.3;
        if (floor && u > 0 && u < 1) floorRing(p, 0, 0, 7 + floor * ease.outExpo(u), Math.max(1, 3.4 * (1 - u)), C, 6 - u * 4, broken(u));
        if (f.away) quiet(p, (q) => { ahead(q); ps.draw(q, "front"); }); ps.draw(p, "back");
      },
      draw(p) { if (!f.away) { ahead(p); ps.draw(p, "front"); } if (!f.hidden) lights.draw(p); },
    };
  }
  return { meta, create };
}

/** What an arrow does to whoever it meets: light goes in on one side and out on the other, a star flashes there, sparks fly on ahead. long: how far the streak goes, ring: how wide the ring that jumps out round the way it flew,
 * round: one like a wheel as well; floor: one on the ground; star: how big the star; stay: how many small ones stay. */
export function struck(w) {
  const { big = 1, long = 22, ring = 0, round = 0, floor = 0, star = 11, stay = 3, sparks = 10, fan = 0.55 } = w;
  const meta = { name: w.name, desc: w.desc, tags: ["impact", "star", "8bits"], size: w.size ?? [116, 104], origin: w.origin ?? [58, 66], duration: w.duration ?? 0.42, loop: false, fps: 30, exportFps: 24, bg: "ground", views: true, dirs: 8, cues: { hit: 0 }, options: { palette: w.palette ?? STARS, deg: 0, seed: w.seed ?? 1 } };
  function create(o) {
    const C = fit(o.palette, 7), R = new Rng(o.seed + Math.round(o.deg)), ps = new Particles({ rng: R, ground: () => 26, sparks: w.sparkle ?? GILT }), lights = new Lights();
    const a = rad(o.deg), ux = Math.cos(a), uy = Math.sin(a), stars = [];
    lights.add(0, -HIGH, 20 + 13 * big, C[3], 0.4 + 0.12 * big, 0.12 + 0.06 * big);
    for (let i = 0; i < sparks; i++) { const b = a + R.range(-fan, fan), v = R.range(90, 230 + 50 * big); ps.spawn(P.SPARK, 0, -HIGH, Math.cos(b) * v, Math.sin(b) * v * 0.9 - R.range(0, 30), R.range(0.12, 0.26 + 0.05 * big)); }
    for (let i = 0; i < sparks * 0.5; i++) { const b = R.range(0, TAU), v = R.range(16, 70); ps.spawn(P.MOTE, Math.cos(b) * 4, -HIGH + Math.sin(b) * 4, Math.cos(b) * v + ux * 30, Math.sin(b) * v * 0.7 - 12 + uy * 20, R.range(0.2, 0.42), C[R.int(3, 5)], R.range(0.6, 1.2)); }
    for (let i = 0; i < stay; i++) { const d = R.range(6, 12 + 11 * big), s = R.range(-1, 1) * (7 + 5 * big); stars.push([ux * d - uy * s, -HIGH + uy * d * 0.8 + ux * s, 0.03 + i * 0.022, R.range(0.22, 0.34 + 0.04 * big), R.range(1.8, 2.6 + 0.8 * big)]); }
    let t = 0;
    return {
      update(dt) { t += dt; ps.update(dt); lights.update(dt); },
      drawBack(p) { const u = t / 0.3; if (floor && u < 1) floorRing(p, 0, 0, 7 + floor * ease.outExpo(u), Math.max(1, (2 + big) * (1 - u)), C, 6 - u * 4, broken(u)); ps.draw(p, "back"); },
      draw(p) {
        const u = (t + 0.02) / (0.18 + 0.05 * big), go = clamp((t + 0.025) / 0.03), gone = clamp((t - 0.045) / (0.06 + 0.02 * big));
        if (ring && u < 1) hoop(p, ux * 5 * ease.outExpo(u), -HIGH + uy * 5 * ease.outExpo(u), o.deg, 4 + ring * ease.outExpo(u), Math.max(1, (1.4 + big) * (1 - u)), C, 6 - u * 3.8, broken(u, 4));
        if (round && u < 1) loop(p, (b, q) => [Math.cos(b) * q, -HIGH + Math.sin(b) * q * 0.86], 5 + round * ease.outExpo(u), Math.max(1, (1.6 + big) * (1 - u)), C, 6 - u * 4, broken(u));
        if (gone < 1) streak(p, ux * (-long * 0.7 + long * 1.7 * gone), -HIGH + uy * (-long * 0.7 + long * 1.7 * gone), ux * long * go, -HIGH + uy * long * go, 0.8, 2 + 1.6 * big, C, 6);
        const life = 0.1 + 0.04 * big;
        if (t < life) { const l = star * ease.outBack(clamp((t + 0.02) / 0.04)) * (1 - t / life); if (big > 1.3) four(p, 0, -HIGH, l * 0.66, C, 4, Math.PI / 4, 1); four(p, 0, -HIGH, l, C); }
        hanging(p, stars, t, C); ps.draw(p, "front"); lights.draw(p);
      },
    };
  }
  return { meta, create };
}

export { Particles, Lights, P, PF, Rng, fit, sparkle, clamp, smooth, ease, TAU, LIE, facing, rad, loop, dust };
