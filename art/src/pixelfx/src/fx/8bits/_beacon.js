// Beacon: "all six Beacons blaze, gold, orange, blue-green, ice blue, red, silver, and their beams meet over Wickhaven". Here they meet over him: six beams come down from all round, his light answers with a
// pillar, and six lights go round him on a ring for as long as it lasts. They keep their colours in every rank: they are not his, they were given to him.
import { Particles, Lights, P, PF, Rng, fit, clamp, smooth, ease, TAU, LIE, DAWN, WARM, loop, sparkle, h01, flame } from "./_sun.js";
export const SIX = [
  ["#7a4a10", "#d08c24", "#ffd050", "#fff4b8", "#ffffff"], ["#6e2408", "#d85016", "#ff9440", "#ffdca8", "#ffffff"], ["#0e4a50", "#16948e", "#4cd4bc", "#c8fbec", "#ffffff"],
  ["#24509c", "#4aa4ea", "#94e0ff", "#e2fbff", "#ffffff"], ["#6e1018", "#d02c30", "#ff6a58", "#ffd0c0", "#ffffff"], ["#4a5478", "#94a0c4", "#d2dcf0", "#f4f8ff", "#ffffff"],
].map((c) => fit(c, 5));
export const WIDE = 30, TURN = 6, HIGH = 9;         // px: the ring they go round on; s: once round; px: how high over the ground they are
const way = (i, turn) => (i / 6) * TAU + turn + 0.35;
/** One of them: a small flame of its colour over the ground, and its light under it. */
export function lamp(p, i, a, r, z, k, t) {
  const hid = Math.sin(a) < 0 ? Math.exp(-(((Math.cos(a) * r) / 14) ** 2)) : 0; z -= 8 * hid;                // (right behind him it goes low, or he has a flame in his hair, and gives no light on it)
  const C = SIX[i], x = Math.round(Math.cos(a) * r), y = Math.round(Math.sin(a) * r * LIE), h = (7 + 1.4 * Math.sin(t * TAU * 1.5 + i * 2.1)) * k, lean = Math.sin(t * TAU + i * 1.7) * 1.1; if (k < 0.15) return;
  for (let q = -2; q <= 2; q++) p.px(x + q, y, Math.abs(q) < 2 ? C[2] : C[1]);
  for (let j = 0; j < h + 2; j++) { const v = j / (h + 2), w = Math.round(v < 0.28 ? 1.4 + v * 3 : 2.5 * Math.pow(1 - (v - 0.28) / 0.72, 0.8)), d = Math.round(lean * v * v); for (let q = -w; q <= w; q++) p.px(x + q + d, y - z - j + 2, C[w && Math.abs(q) === w ? (v < 0.6 ? 1 : 2) : v < 0.5 ? 4 : 3]); }
  p.glow(x, y - z, 11, C[1], 0.42 * k * (1 - hid)); p.glow(x, y, 7, C[1], 0.25 * k * (1 - hid));
}
/** The ring on the ground, with the rays of a compass between the lights. half: -1 what lies beyond him, 1 what is on this side. */
export function ground(p, r, k, turn, C) {
  if (k <= 0) return;
  loop(p, (a, q) => [Math.cos(a) * q, Math.sin(a) * q * LIE], r, 1.4, C, 2.2 + 2.4 * k);
  loop(p, (a, q) => [Math.cos(a) * q, Math.sin(a) * q * LIE], r - 6, 1, C, 1.2 + 1.8 * k, (a) => Math.sin(a * 18 + turn * 6) > -0.1);
  for (let i = 0; i < 12; i++) { const a = turn + (i / 12) * TAU, l = i % 2 ? 3 : 6; for (let q = 0; q < l; q += 0.5) p.px(Math.cos(a) * (r + 2 + q), Math.sin(a) * (r + 2 + q) * LIE, C[clamp(Math.round(3.6 * k - q * 0.4), 1, 6)]); }
}
export function rise() {
  const MEET = 0.26, LIFE = 1.0, TOP = -52, FAR = 96;
  const meta = { name: "Beacon, the six beams", desc: "Six beams of six colours come down from all round and meet over him; his own light answers with a pillar, and a ring with six lights opens at his feet.", tags: ["light", "aura", "8bits"], size: [230, 250], origin: [115, 196], duration: LIFE, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: { meet: MEET }, options: { palette: DAWN, sparks: WARM, seed: 6 } };
  const create = (o) => {
    const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 60, sparks: o.sparks }), lights = new Lights(); let t = 0, met = false;
    const beam = (p, i) => {                         // from so far away and so high, to over his head: it shoots there, stands, and runs out into the light
      const a = (-166 + 30.4 * i) * TAU / 360, C6 = SIX[[1, 3, 0, 4, 5, 2][i]], x0 = Math.cos(a) * FAR, y0 = TOP - 8 + Math.sin(a) * FAR * 0.92, head = ease.outCubic(clamp(t / MEET)), tail = ease.inCubic(clamp((t - MEET - 0.1) / 0.24)); if (tail >= 1) return;
      const n = Math.ceil(Math.hypot(x0, TOP - y0) * 1.6), dx = -x0, dy = TOP - y0, L = Math.hypot(dx, dy), nx = -dy / L, ny = dx / L;
      for (let j = Math.floor(n * tail); j < n * head; j++) { const v = j / n, w = (0.5 + 1.7 * v) * (t > MEET ? 1.25 : 1); for (let q = -w; q <= w; q += 0.5) p.px(x0 + dx * v + nx * q, y0 + dy * v + ny * q, C6[clamp(Math.round(4.4 - (Math.abs(q) / w) * 2.4 - (1 - v) * 1.6), 0, 4)]); }
      p.glowLine(x0 + dx * tail, y0 + dy * tail, x0 + dx * head, y0 + dy * head, 7, C6[1], 0.34 * (1 - tail));
    };
    return {
      update(dt) {
        t += dt; ps.update(dt); lights.update(dt);
        if (!met && t >= MEET) {
          met = true; lights.add(0, TOP, 62, C[2], 0.7, 0.34); lights.add(0, 0, 46, C[2], 0.4, 0.4);
          for (let i = 0; i < 48; i++) { const a = R.range(0, TAU), v = R.range(60, 250), c = SIX[i % 6]; ps.spawn(i % 2 ? P.SPARK : P.MOTE, 0, TOP, Math.cos(a) * v, Math.sin(a) * v * 0.7, R.range(0.2, 0.55), i % 2 ? undefined : c[2], i % 2 ? undefined : R.range(0.8, 1.6), 0, PF.BACK); }
          for (let i = 0; i < 22; i++) { const a = R.range(0, TAU), r = R.range(8, WIDE); ps.spawn(P.MOTE, Math.cos(a) * r, Math.sin(a) * r * LIE, 0, -R.range(20, 80), R.range(0.4, 0.8), SIX[i % 6][2], R.range(0.7, 1.3), R.range(0, 0.25), Math.sin(a) < 0 ? PF.BACK : 0); }
        }
      },
      drawBack(p) {
        const v = t - MEET, open = ease.outBack(clamp((v - 0.02) / 0.22), 1.3), gone = smooth(0.32, 0.66, v);
        if (v > 0) {
          ground(p, WIDE * open, clamp(v / 0.08), t * TAU / TURN, C);
          const w = 13 * ease.outBack(clamp((v + 0.03) / 0.07), 2) * (1 - gone);                  // the pillar: it stands behind him, and thins out from above
          if (w > 0.6) { const far = 150; for (let y = -far; y <= 0; y++) { const q = -y / far, hw = w * (1 - q * 0.35) * (y > -5 ? 1 + ((5 + y) / 5) ** 2 * 0.3 : 1); for (let x = -Math.ceil(hw); x <= Math.ceil(hw); x++) { const d = Math.abs(x) / hw; if (d > 1 || (q > 0.55 && h01(y * 3 + x * 17 + Math.floor(t * 24)) < (q - 0.55) * 2.3)) continue; p.px(x, y, C[clamp(Math.round(6.3 - d * d * 3 - q * 1.6 - gone * 2), 1, 6)]); } } p.glowLine(0, 0, 0, -110, 24, C[2], 0.4 * (1 - gone)); }
          for (let i = 0; i < 6; i++) { const a = way(i, (t - LIFE) * TAU / TURN); if (Math.sin(a) < 0) lamp(p, i, a, WIDE * open, HIGH, clamp((v - 0.05) / 0.12), t); }
        }
        for (let i = 0; i < 6; i++) beam(p, i);
        if (v > -0.02 && v < 0.26) sparkle(p, 0, TOP, 34 * ease.outBack(clamp((v + 0.02) / 0.06)) * (1 - clamp(v / 0.26)), C[6], C[4], 0.7);
        ps.draw(p, "back");
      },
      draw(p) { const v = t - MEET, open = ease.outBack(clamp((v - 0.02) / 0.22), 1.3); if (v > 0) for (let i = 0; i < 6; i++) { const a = way(i, (t - LIFE) * TAU / TURN); if (Math.sin(a) >= 0) lamp(p, i, a, WIDE * open, HIGH, clamp((v - 0.05) / 0.12), t); } ps.draw(p, "front"); lights.draw(p); },
    };
  };
  return { meta, create };
}
export function stays() {
  const meta = { name: "Beacon, the six lights", desc: "Six lights, one of each Beacon, go round him on a ring over the ground, and small bits of their light rise and come to him.", tags: ["light", "aura", "loop", "8bits"], size: [96, 84], origin: [48, 54], duration: TURN, loop: true, fps: 12, exportFps: 12, bg: "ground", cues: {}, options: { palette: DAWN, seed: 6 } };
  const paint = (p, t, o, back) => {
    const C = fit(o.palette, 7), turn = (t / TURN) * TAU;
    if (back) { ground(p, WIDE, 0.8 + 0.2 * Math.sin(t * TAU / 1.5), turn, C); p.glow(0, 0, 34, C[2], 0.2 + 0.05 * Math.sin(t * TAU / 1.5)); }
    for (let i = 0; i < 6; i++) { const a = way(i, turn); if (Math.sin(a) < 0 === back) lamp(p, i, a, WIDE, HIGH, 1, t); }
    for (let i = 0; i < 24; i++) {                     // what they give him
      const life = 1.5, u = ((t / life) + h01(i)) % 1, a = h01(i + 40) * TAU + turn, r = (WIDE - 7) * (1 - u * 0.62), z = 3 + 25 * u * u, y = Math.sin(a) * r * LIE - z, x = Math.cos(a) * r; if ((Math.sin(a) < 0) !== back || (!back && y < -15 && Math.abs(x) < 11)) continue;
      const c = SIX[i % 6]; p.px(x, y, c[u < 0.2 ? 2 : u < 0.75 ? 3 : 2]); if (u < 0.6) p.px(x, y + 1, c[1]);
    }
  };
  return { meta, drawBack: (p, t, o) => paint(p, t, o, true), draw: (p, t, o) => paint(p, t, o, false) };
}
/** The time is up: each of them flares up once more, and flies home, on a curl round him and away over the hills, with a line of its light behind it. (They have gone round once and a sixth by then, or twice less a sixth: so each begins a place further on.) */
export function leaves() {
  const LIFE = 0.75, DIP = 0.12;
  const meta = { name: "Beacon, the six fly home", desc: "The six lights flare up, part to their own sides and shoot home like falling stars, each to its own Beacon; the ring runs out.", tags: ["light", "aura", "8bits"], size: [250, 220], origin: [125, 160], duration: LIFE, loop: false, softEnd: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: DAWN, seed: 6 } };
  const TO = [1.62, 0.98, 0.44, 0.02, -0.3, -0.62];          // rad: how far each goes round on its way: to the side that it stands on, the one before him past his boots, so none crosses his face
  const at = (i, u) => { const e = Math.pow(clamp(u), 1.7), a = way(i, TAU / 6 + TO[i] * Math.min(1, e * 1.5)), r = WIDE + 74 * e, z = HIGH + (i ? 92 : 80) * Math.pow(e, i ? 1.35 : 1.7); return [Math.cos(a) * r, Math.sin(a) * r * LIE - z, Math.sin(a)]; };
  const paint = (p, t, o, back) => {
    const C = fit(o.palette, 7), u = (t - DIP) / (LIFE - DIP), out = clamp(u / 0.55);
    if (back) { ground(p, WIDE + 12 * ease.outCubic(out), 0.9 * (1 - out), (t / TURN) * TAU, C); if (out < 1) p.glow(0, 0, 34, C[2], 0.22 * (1 - out)); }
    for (let i = 0; i < 6; i++) {
      const c = SIX[i];
      if (u <= 0) { const a = way(i, TAU / 6 + (t / TURN) * TAU); if (Math.sin(a) < 0 === back) { lamp(p, i, a, WIDE, HIGH, 1.25, t); const x = Math.round(Math.cos(a) * WIDE), y = Math.round(Math.sin(a) * WIDE * LIE) - HIGH; for (let j = 0; j < 5; j++) for (let q = -1; q <= 1; q++) if (Math.abs(q) + Math.max(0, j - 3) < 2) p.px(x + q, y - j + 1, c[4]); } continue; }
      const n = 26, len = 0.3 * Math.min(1, u * 2.4), left = clamp((1 - u) / 0.22), H = at(i, u); if (H[2] < 0 !== back) continue;
      for (let j = n; j >= 0; j--) {                 // the line of light behind it: broad and bright at its head, thin and broken at its end
        const v = j / n, w = u - v * len; if (w < 0 || (v > 0.55 && h01(j * 7 + i * 31 + Math.floor(t * 24)) < (v - 0.55) * 1.7)) continue;
        const A = at(i, w), B = at(i, Math.max(0, w - len / n)), tone = clamp(Math.round((4.2 - v * 3.6) * (0.5 + 0.5 * left)), 0, 4), broad = 1.5 * (1 - v) * left; p.line(A[0], A[1], B[0], B[1], c[tone]); if (broad > 0.5) { p.line(A[0], A[1] + 1, B[0], B[1] + 1, c[Math.max(1, tone - 1)]); if (broad > 1) p.line(A[0], A[1] - 1, B[0], B[1] - 1, c[Math.max(1, tone - 1)]); }
      }
      if (left > 0.25) { const r = u < 0.35 ? 3 : left > 0.6 ? 2 : 1; for (let y = -r; y <= r; y++) for (let x = -r; x <= r; x++) if (Math.abs(x) + Math.abs(y) <= r) p.px(H[0] + x, H[1] + y, c[Math.abs(x) + Math.abs(y) < r ? 4 : 3]); }
      p.glow(H[0], H[1], 12, c[1], 0.5 * left);
    }
  };
  return { meta, drawBack: (p, t, o) => paint(p, t, o, true), draw: (p, t, o) => paint(p, t, o, false) };
}
