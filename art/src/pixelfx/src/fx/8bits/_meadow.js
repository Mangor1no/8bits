// What the creatures of the meadow throw about: dew, earth, feathers, spores. None of the Night's smoke is in it and none of its violet: it is a fine day, and nobody is really hurt.
import { Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, LIE, clods, throwsUp, mass, floorRing, broken, flash } from "./_book.js";
import { hanging, streak, rad } from "./_stars.js";
import { straws, flies } from "./_straw.js";
export const DEW = ["#1b4a86", "#2c74ba", "#4fa6e2", "#8ad2f4", "#c4edfc", "#effbff", "#ffffff"], DROPS = ["#2c74ba", "#4fa6e2", "#8ad2f4", "#d4f3fd", "#ffffff"], BEADS = ["#ffffff", "#effbff", "#c4edfc", "#8ad2f4"];
export const SOIL = ["#4a2c20", "#6e4630", "#966648", "#bd8c60", "#dcb488"], DUSTY = ["#6e4630", "#966648", "#bd8c60", "#dcb488", "#f0d8ae", "#fbeecf", "#fffaf0"], CRUMBS = ["#fbeecf", "#f0d8ae", "#dcb488", "#966648"];
export const LINT = ["#c9b48e", "#e0cfa8", "#f2e6c8", "#fcf6e4", "#ffffff"], SUNNY = ["#b06a1f", "#e0922c", "#f7bd3e", "#ffdc74", "#fff0b0", "#fffbe2", "#ffffff"], GLEAMS = ["#ffffff", "#fff0b0", "#ffdc74", "#f7bd3e"];
export const DOWN = ["#8f93b4", "#c3c8de", "#eef0f8", "#ffffff"], SPORE = ["#b98a3c", "#d9ac50", "#f0cc74", "#fbe6a6", "#fff8dc"], BLADES = ["#3f6a34", "#5e8c3e", "#88b04e", "#b9d672"];

/** Puffs that roll out over the ground from r0 to r1 px, and thin out. */
export const puffs = (R, n, r0, r1, o = {}) => Array.from({ length: n }, (_, i) => {
  const a = ((i + R.range(-0.3, 0.3)) / n) * TAU, v = (r1 - r0) * R.range(0.74, 1.02);
  return { x: Math.cos(a) * r0, y: Math.sin(a) * r0 * LIE, dx: Math.cos(a) * v, dy: Math.sin(a) * v * LIE, R: R.range(3.2, 5.2) * (o.big ?? 1), up: R.range(1, o.up ?? 8), t0: (o.t0 ?? 0) + R.range(0, 0.03), life: R.range(0.32, 0.54) * (o.long ?? 1) };
});
export function blown(p, list, t, S, seed = 1) {
  const live = [];
  for (const l of list) { const u = (t - l.t0) / l.life; if (u <= 0 || u >= 1) continue; const g = 1 - (1 - u) ** 2.6; live.push({ x: l.x + l.dx * g, y: l.y + l.dy * g - l.up * g - l.R * 0.3, R: l.R * (0.66 + 0.42 * g), w: 1 - smooth(0.14, 0.84, u) * 0.97, heat: 0 }); }
  mass(p, live, t * 0.4, fit(DUSTY, 7), { seed, S: fit(S, 5), up: 0.86, thin: 0.09, flow: 24, wild: 2.4, relief: 2 });
}
const base = (w, palette) => ({ name: w.name, desc: w.desc, tags: ["ground", "impact", "8bits"], size: w.size, origin: w.origin, duration: w.long ?? 0.62, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette, seed: w.seed } });

/** Water jumps up, r px wide: a ring runs out, drops fly and fall. */
export function splash(w) {
  const r = w.r, meta = base(w, DEW), create = (o) => {
    const C = fit(o.palette, 7), S = fit(DROPS, 5), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 18, sparks: BEADS }), lights = new Lights();
    const drops = [...clods(R, w.n, 0, 0, 0, 0, { wide: r * 4, up: w.up, big: w.big ?? 2 }), ...clods(R, Math.round(w.n * 0.7), 0, -2, 0, 0, { wide: r * 1.6, up: w.up * 1.3, big: (w.big ?? 2) * 0.8, t0: 0.03 })], green = w.grass ? straws(R, w.grass, 0, -3, { near: 20, far: 90, lo: 60, hi: 130 }) : [];
    lights.add(0, -4, r, C[4], 0.3, 0.16);
    for (let i = 0; i < w.n; i++) { const a = R.range(0, TAU), v = R.range(30, 110); ps.spawn(P.SPARK, Math.cos(a) * 4, Math.sin(a) * 2 - 3, Math.cos(a) * v, Math.sin(a) * v * 0.5 - R.range(40, 130), R.range(0.14, 0.34)); }
    let t = 0;
    const crown = (p, half) => {                                                                // a crown of water that stands up, opens and falls
      const u = t / 0.24; if (u >= 1) return; const R1 = r * (0.28 + 0.42 * ease.outCubic(u)), high = r * 0.62 * Math.sin(Math.PI * Math.min(1, u * 1.15 + 0.1));
      for (let i = 0; i < 26; i++) { const a = (i / 26) * TAU, s = Math.sin(a); if ((s < 0 ? -1 : 1) !== half) continue; const k = high * (0.62 + 0.38 * Math.sin(i * 2.4 + 0.6)), x = Math.cos(a) * R1, y = s * R1 * LIE, n = Math.max(1, Math.round(k)); for (let j = 0; j < n; j++) { const q = j / n, xx = x + Math.cos(a) * q * 3.4; p.px(xx, y - j, C[clamp(Math.round(2.4 + q * 3.4 - (half < 0 ? 1 : 0)), 1, 6)]); if (q < 0.55) p.px(xx + 1, y - j, C[clamp(Math.round(2 + q * 2), 1, 6)]); } }
    };
    return {
      update(dt) { t += dt; ps.update(dt); lights.update(dt); },
      drawBack(p) { for (const late of [0, 0.09]) { const u = (t - late) / 0.3; if (u > 0 && u < 1) floorRing(p, 0, 0, r * (0.3 + 0.7 * ease.outExpo(u)), Math.max(1, 2.8 * (1 - u)), C, 5.6 - u * 3 - late * 12, broken(u, 6, 0.4, late * 20)); } crown(p, -1); throwsUp(p, drops, t, S, 0, false); flies(p, green, t, fit(BLADES, 4), -1); ps.draw(p, "back"); },
      draw(p) { crown(p, 1); throwsUp(p, drops, t, S, 0, true); flies(p, green, t, fit(BLADES, 4), 1); ps.draw(p, "front"); lights.draw(p); },
    };
  };
  return { meta, create };
}
/** Earth flies up, r px wide, and grass with it. */
export function earth(w) {
  const r = w.r, meta = base(w, DUSTY), create = (o) => {
    const C = fit(o.palette, 7), S = fit(SOIL, 5), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 18, sparks: CRUMBS }), bits = clods(R, w.n, 0, 0, 0, 0, { wide: r * 3.6, up: w.up, big: w.big ?? 2.8 }), rolled = puffs(R, 15, r * 0.3, r * 0.92, { big: 0.5 + r / 50, up: 6 }), green = straws(R, w.grass ?? 8, 0, -3, { near: 20, far: r * 4, lo: 70, hi: 160 });
    for (let i = 0; i < w.n; i++) { const a = R.range(0, TAU), v = R.range(30, 110); ps.spawn(P.SPARK, Math.cos(a) * 4, Math.sin(a) * 2 - 2, Math.cos(a) * v, Math.sin(a) * v * 0.5 - R.range(40, 140), R.range(0.14, 0.32)); }
    let t = 0;
    return {
      update(dt) { t += dt; ps.update(dt); },
      drawBack(p) { const u = t / 0.26; if (u > 0.06 && u < 1) floorRing(p, 0, 0, r * (0.34 + 0.66 * ease.outExpo(u)), Math.max(1, 3 * (1 - u)), C, 6 - u * 3.6, broken(u, 6)); blown(p, rolled, t, LINT, o.seed); throwsUp(p, bits, t, S, 0, false); flies(p, green, t, fit(BLADES, 4), -1); ps.draw(p, "back"); },
      draw(p) { throwsUp(p, bits, t, S, 0, true); flies(p, green, t, fit(BLADES, 4), 1); ps.draw(p, "front"); },
    };
  };
  return { meta, create };
}
/** What one who runs leaves behind it: it stays where it was, while whoever made it goes on at v px a second. shed(R, at): one of them, made `at` s after it set off. */
export function wake(w) {
  const meta = { name: w.name, desc: w.desc, tags: ["8bits", "aura"], size: w.size, origin: w.origin, duration: w.run + w.life, loop: false, fps: 30, exportFps: 24, bg: "ground", views: true, dirs: 8, cues: {}, options: { palette: w.palette, deg: 0, seed: w.seed } };
  const create = (o) => {
    const C = fit(o.palette, 7), R = new Rng(o.seed + Math.round(o.deg)), a = rad(o.deg), x = Math.cos(a), y = Math.sin(a), all = Array.from({ length: Math.round(w.run / w.every) }, (_, i) => ({ at: i * w.every, side: R.range(-1, 1), ...w.shed(R, i) })), away = y < -0.3;
    let t = 0;
    const draw = (p) => { const ahead = Math.min(t, w.run), live = []; for (const q of all) { const u = (t - q.at) / (q.life ?? w.life); if (u <= 0 || u >= 1) continue; const back = (ahead - Math.min(q.at, ahead)) * w.v + 4, px = -x * back - y * q.side * w.wide, py = -y * back * 1 + x * q.side * w.wide * LIE; live.push([q, px, py, u]); } w.draw(p, live, t, C, x, y); };
    return { update(dt) { t += dt; }, drawBack(p) { if (!away) draw(p); }, draw(p) { if (away) draw(p); } };
  };
  return { meta, create };
}
export { hanging, streak, straws, flies, rad, Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, LIE, clods, throwsUp, mass, floorRing, broken, flash };
