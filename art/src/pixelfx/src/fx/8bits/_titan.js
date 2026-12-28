// What the Forge Titan does (handdrawn/titan.py): it comes down out of the sky, strikes, breathes fire, hops on two jets, and goes up. It is a stove that walks: out of it comes the Artificer's own fire, only more of it.
import { mass, flash, soil, fit, Rng, clamp, smooth, ease, facing, rad, TAU, LIE, FORGE, Particles, P, FSPARK, floorRing, broken, cracks, crack, h01, Lights } from "./_forge.js";

/** Where the middle of its open grate is as it breathes, from its feet, by the way it faces; and how high over the ground that is. */
export const BELLY = { 0: [20, -21], 45: [14, -16], 90: [0, -14], 135: [-14, -16], 180: [-20, -21], 225: [-14, -26], 270: [0, -28], 315: [14, -26] }, HIGH = 21;
/** Its breath on the ground: so long, so wide on each side of its middle for each pixel of its way, and how much shorter it looks up and down the picture (page/js/combat-titan.js strikes just there: TT_BREATH). */
export const BREATH = { long: 104, wide: 0.4, deep: 0.8 };

/** Dust that a weight drives out over the ground, from r0 to r1: low, one mass, torn to curls in the end. */
export const DUST = fit(["#8d6f58", "#ad8c6e", "#c9aa88", "#e0c6a2", "#f2e0c2"], 5);
export const rolls = (R, n, r0, r1, big, life = 0.6) => Array.from({ length: n * 2 }, (_, i) => { const a = ((i + R.range(-0.45, 0.45)) / (n * 2)) * TAU, c = Math.cos(a), s = Math.sin(a) * LIE, d = r1 * R.range(0.7, 1.08); return { c, s, r0: r0 * R.range(0.8, 1.2), r1: d, R: big * R.range(0.62, 1.1), t0: R.range(0, 0.05), life: life * R.range(0.62, 1), up: R.range(2, 7) }; });
export function dusty(p, list, half, t, C, seed) {
  const live = [];
  for (const l of list) { const u = (t + 0.02 - l.t0) / l.life; if (u < 0 || u >= 1 || (l.s < 0 ? -1 : 1) !== half) continue; const g = 1 - (1 - u) ** 3, d = l.r0 + (l.r1 - l.r0) * g; live.push({ x: l.c * d, y: l.s * d - 2 - l.up * g, R: l.R * (0.6 + 0.5 * g), w: 1 - smooth(0.3, 0.98, u) * 0.96, heat: 0 }); }
  mass(p, live, t * 0.4, C, { seed, S: DUST, up: 0.86, thin: 0.13, flow: 40, wild: 2.4 });
}

/** All its weight comes down here: a ring over the ground, cracks with fire down in them, earth that rolls out and is thrown up. r: how far; n: cracks; hot: how much fire is in it. */
export function weight(w) {
  const { r, n, hot = 1, rings = 2, clods = 14, dust = 14, big = 9, life = 0.62 } = w;
  const W = Math.ceil(r * 1.5 + 22), H = Math.ceil(r * 0.95 + 14), UP = w.up ?? 74;
  const meta = { name: w.name, desc: w.desc, tags: ["ground", "impact", "8bits"], size: [W * 2, H + UP], origin: [W, UP], duration: w.duration ?? life + 0.2, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: { hit: 0 }, options: { palette: FORGE, seed: w.seed ?? 5 } };
  function create(o) {
    const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: (x) => 2 + h01(Math.round(x)) * r * 0.45, sparks: FSPARK }), lights = new Lights(); let t = 0;
    const cr = Array.from({ length: n }, (_, i) => { const a = ((i + R.range(-0.28, 0.28)) / n) * TAU + 0.2; return crack(R, Math.cos(a) * 6, Math.sin(a) * 6 * LIE, Math.cos(a), Math.sin(a) * LIE, r * R.range(0.66, 1.02), 7, 0.42); });
    const earth = rolls(R, dust, r * 0.34, r * 0.98, big, life);
    if (hot) lights.add(0, -4, r * 0.8, C[3], 0.6 * hot, 0.2);
    for (let i = 0; i < clods; i++) { const a = R.range(0, TAU), v = R.range(50, 60 + r * 2.2); ps.spawn(P.GRIT, Math.cos(a) * r * 0.3, Math.sin(a) * r * 0.16, Math.cos(a) * v, -R.range(90, 170 + r), life, ["#5b4638", "#7d614c", "#ad8c6e"][i % 3], i % 3 ? 2 : 3, R.range(0, 0.04)); }
    for (let i = 0; i < r * 0.7; i++) { const a = R.range(0, TAU), v = R.range(90, 120 + r * 3.2); ps.spawn(P.SPARK, Math.cos(a) * 9, 0, Math.cos(a) * v, Math.sin(a) * v * 0.5 - R.range(10, 110), R.range(0.16, 0.42)); }
    soil(R, ps, Math.round(r * 0.5), 0, 0, r * 0.7, 0, 0, 3.6);
    return {
      t: () => t, C, R, cr,
      update(dt) { t += dt; ps.update(dt); lights.update(dt); },
      drawBack(p) {
        const gone = smooth(life * 0.62, life + 0.16, t), cold = Math.min(5, Math.floor(t * 8 / Math.max(0.5, hot)));
        cracks(p, cr, clamp((t + 0.045) / 0.09), gone, C.map((_, i) => C[Math.max(0, i - cold)]));
        for (let i = 0; i < rings; i++) { const u = (t + 0.02 - i * 0.055) / (0.3 + 0.05 * i); if (u > 0 && u < 1) floorRing(p, 0, 0, r * 0.25 + r * (1.0 - i * 0.2) * ease.outExpo(u), Math.max(1, (3.4 + r * 0.03 - i) * (1 - u)), C, 5.6 - u * 4.2, broken(u, 5, 0.3, i)); }
        dusty(p, earth, -1, t, C, o.seed); ps.draw(p, "back");
      },
      draw(p) { dusty(p, earth, 1, t, C, o.seed + 3); ps.draw(p, "front"); lights.draw(p); },
    };
  }
  return { meta, create };
}

/** Its breath. when: "open" (it begins), "loop" (it goes on), "out" (the last of it). One part takes over from the other: a lick of fire comes out of its grate every so often, flies down onto the ground, spreads, and burns out there. */
export function breath(w) {
  const T = 0.375, LIFE = 0.42, N = 27, { long: L, wide, deep } = BREATH, now = (t0) => (w.when === "open" ? t0 >= 0 : w.when === "out" ? t0 < 0 : true);
  const meta = { name: w.name, desc: w.desc, tags: ["fire", "breath", ...(w.when === "loop" ? ["loop"] : []), "8bits"], size: [300, 300], origin: [150, 160], duration: T, loop: w.when === "loop", softEnd: false, fps: 32, exportFps: 16, bg: "ground", views: true, dirs: 8, cues: {}, options: { palette: FORGE, deg: 0, seed: 4 } };
  function create(o) {
    const C = fit(o.palette, 7), R = new Rng(o.seed + o.deg), a = rad(o.deg), c = Math.cos(a), s = Math.sin(a), [mx, my] = BELLY[o.deg], f = facing(o.deg); let t = 0;
    const at = (d, v, z) => [mx + d * c - v * s, my + HIGH + d * s * deep + v * c * LIE - z], down = (d, r) => Math.max(r * 0.55, HIGH * (1 - d / (L * 0.5)));
    const own = Array.from({ length: N }, (_, i) => ({ t0: ((i + R.range(0, 0.8)) / N) * T, far: L * R.range(0.72, 1.03), v: (((i * 0.618) % 1) * 2 - 1) * R.range(0.7, 1), r: R.range(0.74, 1.16), hot: R.range(-0.6, 0.6) }));
    const licks = own.flatMap((l) => [-2, -1, 0, 1].map((k) => ({ ...l, t0: l.t0 + k * T }))).filter((l) => now(l.t0));
    const flies = Array.from({ length: 20 }, () => ({ t0: R.range(0, T), v: R.range(-1.1, 1.1), d: R.range(0.7, 1.2), up: R.range(4, 26) })).flatMap((l) => [-1, 0].map((k) => ({ ...l, t0: l.t0 + k * T }))).filter((l) => now(l.t0));
    return {
      update(dt) { t += dt; },
      draw(p) {
        const glow = p.glow; if (f.hidden) p.glow = () => {};
        const live = [], k = Math.floor(t * 16 + 0.01);
        const from = w.when === "out" ? L * 0.6 * clamp((t + 0.04) / 0.15) : 0, to = L * 0.6 * (w.when === "open" ? clamp((t + 0.07) / 0.16) : 1);          // its hot middle, right out of the grate
        for (let i = 0; i <= 12; i++) { const d = (i / 12) * L * 0.6; if ((from && d <= from) || d > to) continue; const q = d / L, r = (4.4 + 13 * q) * (0.92 + 0.16 * h01(o.seed + i * 3.1 + (k % 6) * 7.7)), [x, y] = at(d, (h01(i * 5.3 + (k % 6) * 3.3) - 0.5) * wide * d * 0.6, down(d, r)); live.push({ x, y, R: r, heat: 7.4 - q * 3.4 }); }
        for (const l of licks) {
          const u = (t + 0.02 - l.t0) / LIFE; if (u < 0 || u >= 1) continue;
          const d = l.far * (1 - (1 - u) ** 1.7), q = d / L, r = (3.6 + 12.5 * Math.pow(q, 0.8)) * l.r, [x, y] = at(d, l.v * wide * d, down(d, r) + 16 * u * u * u);
          live.push({ x, y, R: r, w: 1 - smooth(0.6, 1, u) * 0.94, heat: 7.4 * (1 - clamp(u) ** 1.5) + l.hot });
        }
        mass(p, live, t, C, { seed: o.seed, up: 1.6, thin: 0.14, flow: 120, wild: 3.4 });
        if (to > 0 && from < 6) flash(p, mx + c * 3, my + s * 2, (k % 2 ? 11 : 9), 9, C, o.seed + (k % 6), 6, 0.9);
        for (const l of flies) { const u = (t + 0.02 - l.t0) / T; if (u < 0 || u >= 1) continue; const go = (q) => at(L * l.d * (0.2 + 0.8 * q), l.v * wide * L * (0.2 + 0.8 * q), 6 + l.up * 4 * q * (1 - q)), [x, y] = go(u), [x1, y1] = go(Math.max(0, u - 0.09)); p.line(x1, y1, x, y, C[u < 0.45 ? 5 : u < 0.75 ? 4 : 3]); }
        for (let i = 0; i < 5; i++) { const d = L * (0.06 + 0.18 * i), [x, y] = at(d, 0, 4); if (live.some((l) => Math.hypot(l.x - x, l.y - y) < 22)) p.glow(x, y, 20 + i * 3, C[3], 0.27 - i * 0.02); }
        p.glow = glow;
      },
    };
  }
  return { meta, create };
}
export * from "./_forge.js";
