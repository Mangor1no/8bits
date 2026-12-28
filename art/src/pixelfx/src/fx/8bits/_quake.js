// Frost Quake: he comes down with the axe and the ground tears open in a star. The cracks race out, glow, and half a second later ice bursts out
// of them, from him outwards. Nothing grows where he stands, and what stands before him is low. cues.rays: where the cracks run (it strikes along them).
import { Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, LIE, FROSTED, loop, teeth, tooth, dust, frozen, splinter, rad } from "./_lio.js";
const COLD = ["#ffffff", "#dcfbff", "#a6ecff", "#62c8f4"], FAR = 64, FLAT = 0.74, STEPS = 6, BURST = 0.5;
export function quake({ name, rays, seed }) {
  const G = new Rng(seed), half = (i) => rays > 6 && i % 2;               // (every second one of twelve is a short one)
  const ways = Array.from({ length: rays }, (_, i) => {
    const a = rad((i * 360) / rays + 14 + G.range(-6, 6)), far = FAR * (half(i) ? 0.7 : 1), pts = [[0, 0]];
    for (let j = 1; j <= STEPS; j++) { const r = (far * j) / STEPS, off = (j < STEPS ? 1 : 0.4) * G.range(-5, 5); pts.push([Math.round(Math.cos(a) * r - Math.sin(a) * off), Math.round((Math.sin(a) * r + Math.cos(a) * off) * FLAT)]); }
    return pts;
  });
  const near = new Map();                           // how far each place on the ground is from the nearest crack
  for (const pts of ways) for (let j = 1; j <= STEPS; j++) { const [ax, ay] = pts[j - 1], [bx, by] = pts[j]; for (let q = 0; q <= 1; q += 0.1) for (let y = -9; y <= 9; y++) for (let x = -13; x <= 13; x++) { const X = Math.round(ax + (bx - ax) * q) + x, Y = Math.round(ay + (by - ay) * q) + y, d = Math.hypot(x, y / 0.62), k = X * 1000 + Y; if (d < (near.get(k) ?? 99)) near.set(k, d); } }
  const ice = [];
  ways.forEach((pts, i) => { for (let q = 0.3; q < 1.02; q += 0.115) {
    const f = q * STEPS, j = Math.min(STEPS - 1, Math.floor(f)), [ax, ay] = pts[j], [bx, by] = pts[j + 1], x = ax + (bx - ax) * (f - j) + G.range(-4, 4), y = ay + (by - ay) * (f - j) + G.range(-3, 3), before = y > 0 && Math.abs(x) < 15;
    const h = (7 + 19 * smooth(0.25, 0.72, q)) * (q > 0.92 ? 0.55 : 1) * G.range(0.82, 1.18) * (before ? 0.6 : 1) * (half(i) ? 0.8 : 1);
    ice.push(tooth(x, y, h, BURST + q * 0.12 + G.range(0, 0.025), { lean: (x / FAR) * h * 0.5, life: 0.78 + G.range(0, 0.16) }));
    if (q > 0.45 && G.chance(0.6)) ice.push(tooth(x + G.range(-9, 9), y + G.range(2, 5), h * G.range(0.3, 0.48), BURST + 0.03 + q * 0.12, { lean: (x / FAR) * h * 0.2, life: 0.7 + G.range(0, 0.1) }));
  } });
  const meta = { name, desc: "The ground tears open in a star round him, and ice bursts out of the cracks from him outwards.", tags: ["ice", "aoe", "8bits"], size: [208, 190], origin: [104, 112], duration: 1.62, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: { rays: ways, bursts: BURST }, options: { palette: FROSTED, seed } };
  const create = (o) => {
    const C = fit(o.palette, 7), R = new Rng(o.seed + 1), ps = new Particles({ rng: R, ground: () => 60, sparks: COLD }), lights = new Lights(), flies = [];
    const throws = (t0, n, r) => { for (let i = 0; i < n; i++) { const a = R.range(0, TAU), v = R.range(40, 130), x = Math.cos(a) * r, y = Math.sin(a) * r * FLAT; flies.push({ t0, x, y, dx: Math.cos(a) * v, dy: Math.sin(a) * v * FLAT, up: R.range(90, 220), a: R.range(0, TAU), va: R.range(-14, 14), s: R.range(1.8, 4.4), life: R.range(0.5, 0.8) }); } };
    lights.add(0, 0, 44, C[4], 0.6, 0.2); throws(0, 12, 10); dust(R, ps, 16, 0, 0, 26, 0, 0, 4);
    for (let i = 0; i < 26; i++) { const a = R.range(0, TAU), v = R.range(90, 260); ps.spawn(P.SPARK, Math.cos(a) * 10, Math.sin(a) * 7, Math.cos(a) * v, Math.sin(a) * v * LIE - R.range(10, 90), R.range(0.16, 0.36)); }
    let t = 0, burst = false;
    const ground = (p) => {
      const run = ease.outCubic(clamp(t / 0.2)), gone = smooth(1.12, 1.56, t), hot = smooth(0.3, BURST, t) * (1 - smooth(BURST, BURST + 0.16, t));
      frozen(p, (FAR + 8) * (0.25 + 0.75 * run), gone, C, (x, y, n) => (near.get(Math.round(x) * 1000 + Math.round(y * LIE)) ?? 99) + n * 1.3 < 8.5);
      for (const pts of ways) for (let j = 1; j <= STEPS; j++) {
        const q = j / STEPS;
        if (q > run + 0.02 || q < gone * 1.05) continue;
        const [a, b] = pts[j - 1], [x, y] = pts[j], wide = q < 0.7;
        p.line(a, b + 1, x, y + 1, C[0]); if (wide) p.line(a, b - 1, x, y - 1, C[hot > 0.2 ? 5 : 1]);
        p.line(a, b, x, y, C[clamp(Math.round(4.6 - q * 1.6 + hot * 3 - gone * 3), 1, 6)]);
        if (hot > 0) p.glow((a + x) / 2, (b + y) / 2, 12, C[4], hot * 0.2);
      }
      const u = clamp(t / 0.3), w = clamp((t - BURST) / 0.34);
      if (u < 1) loop(p, (a, r) => [Math.cos(a) * r, Math.sin(a) * r * LIE], 10 + 36 * ease.outCubic(u), Math.max(1, 5 * (1 - u)), C, 6.4 - u * 4, (a) => u < 0.5 || Math.sin(a * 7 + 1) > u * 3 - 2.3);
      if (w > 0 && w < 1) loop(p, (a, r) => [Math.cos(a) * r, Math.sin(a) * r * FLAT], 22 + 56 * ease.outCubic(w), Math.max(1, 4 * (1 - w)), C, 6 - w * 4, (a) => w < 0.4 || Math.sin(a * 9 + 2) > w * 3 - 2.1);
    };
    const flying = (p, side) => { for (const b of flies) {
      const u = t - b.t0; if (u <= 0 || u >= b.life || (b.y + b.dy * 0.3 < 0 ? -1 : 1) !== side) continue;
      const down = (b.up * 2) / 560, q = Math.min(u, down), z = b.up * q - 280 * q * q; splinter(p, b.x + b.dx * q, b.y + b.dy * q - z, Math.max(1.2, b.s * clamp((b.life - u) / 0.14)), b.a + b.va * q, C);
    } };
    return {
      update(dt) {
        t += dt;
        if (!burst && t >= BURST) { burst = true; lights.add(0, -6, 84, C[4], 0.5, 0.24); for (const r of [26, 46]) throws(BURST, rays > 6 ? 14 : 10, r); for (let i = 0; i < 40; i++) { const [x, y] = R.pick(R.pick(ways).slice(2)); ps.spawn(P.SPARK, x, y, R.range(-60, 60) + x, -R.range(60, 260), R.range(0.16, 0.4)); } }
        ps.update(dt); lights.update(dt);
      },
      drawBack(p) { ground(p); teeth(p, ice, t, -1); flying(p, -1); ps.draw(p, "back"); },
      draw(p) { teeth(p, ice, t, 1); flying(p, 1); ps.draw(p, "front"); lights.draw(p); },
    };
  };
  return { meta, create };
}
