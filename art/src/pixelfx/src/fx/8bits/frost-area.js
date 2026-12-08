// Frost Comet's landing for a top-down 3/4 camera (8bits): a frost sigil marks the ground, then the hit blooms
// over a whole AREA of floor (an ellipse, not a line): frost spreads, crystals punch up across it back to front,
// rings race out, shards land on their own patch of floor, snow falls, and it all melts away.
import { Particles, Bits, Lights, P, B, Rng, fit, crystal, band, flare, clamp, smooth, ease, rand, TAU, WHITE, hex } from "../../core/index.js";

export const meta = {
  name: "Frost area",
  desc: "A frost sigil on the ground, then an area of ice: frost spreading, crystals punching up across it, rings racing out, a slow melt.",
  tags: ["ice", "aoe", "impact", "top-down", "one-shot"],
  size: [300, 220], origin: [150, 150], duration: 4, loop: false, fps: 30, bg: "ground", export: false,
  options: { palette: ["#151a3d", "#212f6b", "#2c58aa", "#3a8bd8", "#62c8f4", "#a6ecff", "#dcfbff", "#ffffff"], reach: 96, tilt: 0.45, hit: 0.62, seed: 5 },
};

const SPREAD = 0.5, HOLD = 2.3, MELT = 0.8;
const RINGS = [
  { q: [0.05, 0.3], h: [26, 36], w: [10, 13], n: 6, kids: 2 },
  { q: [0.34, 0.62], h: [14, 22], w: [7, 9], n: 11, kids: 1 },
  { q: [0.66, 0.95], h: [6, 12], w: [4, 6], n: 16, kids: 0 },
];

export function create(o) {
  const C = fit(o.palette, 8), REACH = o.reach, SY = o.tilt, HIT = o.hit;
  const DIM = [C[0], C[0], C[1], C[2], C[3], C[4], C[5], C[6]];
  const R = new Rng(o.seed);
  const ps = new Particles({ rng: R, ground: () => 60, sparks: [C[7], C[6], C[5], C[4]], haze: C[5] });
  const fall = new Particles({ rng: R, ground: () => 999, sparks: [C[7], C[6], C[5]], haze: C[5] });
  const lights = new Lights();
  // shards land on the floor where they fall: one rigid-body set per depth band
  const DEPTHS = [-0.8, -0.4, 0, 0.4, 0.8].map((d) => d * REACH * SY);
  const shards = DEPTHS.map((g) => ({ g, bits: new Bits({ ground: () => g }) }));
  const front = (t) => (t < HIT ? 0 : REACH * (1 - Math.pow(1 - clamp((t - HIT) / SPREAD), 3)));
  const reachedAt = (d) => HIT + SPREAD * (1 - Math.cbrt(1 - Math.min(1, d / REACH)));
  const sites = [];
  RINGS.forEach((ring) => {
    const N = Math.max(3, Math.round(ring.n * Math.min(1, REACH / 96))), HK = 0.7 + 0.3 * Math.min(1, REACH / 96);
    for (let i = 0; i < N; i++) {
      const a = ((i + R.range(0.15, 0.85)) / N) * TAU, q = R.range(...ring.q), d = q * REACH;
      const x = Math.cos(a) * d, y = Math.sin(a) * d * SY, h = R.range(...ring.h) * HK * (1 + 0.15 * Math.sin(a)), w = R.range(...ring.w) * (0.8 + 0.2 * HK);
      const out = Math.cos(a) >= 0 ? 1 : -1, parts = [{ dx: 0, h, w, lean: out * h * R.range(0.08, 0.25) }];
      for (let k = 0; k < ring.kids; k++) {
        const s = k % 2 ? -out : out, kh = h * R.range(0.4, 0.62);
        parts.unshift({ dx: s * R.range(0.3, 0.5) * w, h: kh, w: w * 0.62, lean: s * kh * R.range(0.35, 0.6) });
      }
      sites.push({ x, y, d, h, t0: reachedAt(d) + R.range(0, 0.04), up: false, parts, phase: R.next(), melt: R.range(0, 0.25) });
    }
  });
  sites.sort((a, b) => a.y - b.y);
  let t = 0, hit = false;
  const sink = (s) => smooth(HOLD + s.melt, HOLD + s.melt + MELT, t);

  const drawCrystals = (p, back) => {
    for (const s of sites) {
      if (!s.up || s.y < 0 !== back) continue;
      const m = sink(s);
      if (m >= 1) continue;
      const g = ease.outBack(clamp((t - s.t0) / 0.1), 2.6), white = t < s.t0 + 0.035, sw = (((t - s.t0) * 0.7 + s.phase * 3) % 1.6) / 0.5;
      for (const q of s.parts) crystal(p, s.x + q.dx, s.y, q.h * g * (1 - m), q.w * (1 - m * 0.3), q.lean * g * (1 - m), s.y < -8 ? DIM : C, { white, glint: sw <= 1 ? sw : -1 });
    }
  };
  // the frosted floor: an ellipse of frost that spreads with the wave, a white crust at its edge, flecks of rime
  const frost = (p) => {
    const fr = front(t), out = 1 - smooth(HOLD - 0.1, HOLD + MELT + 0.2, t);
    if (fr <= 0 || out <= 0) return;
    for (let y = Math.floor(-fr * SY) - 1; y <= Math.ceil(fr * SY) + 1; y++)
      for (let x = Math.floor(-fr) - 1; x <= Math.ceil(fr) + 1; x++) {
        const d = Math.hypot(x + 0.5, (y + 0.5) / SY), q = d / REACH;
        if (d > fr) continue;
        const edge = fr - d, h = rand(x * 7 + 3, y * 13 + 1);
        if (edge < 1.5 && fr < REACH * 0.99) { p.blend(x, y, WHITE, 0.9 * out); continue; }
        if (h < 0.045 * (1 - q) * out) { p.px(x, y, h < 0.015 ? WHITE : C[6]); continue; }
        const rim = q > 0.85 ? (1 - q) / 0.15 : 1;
        p.blend(x, y, q < 0.4 ? C[5] : C[4], out * rim * (0.42 - 0.24 * q));
      }
  };
  // the sigil while the comet falls: a ring, a six-point star and runes, drawn flat on the floor
  const sigil = (p) => {
    if (t >= HIT + 0.08) return;
    const k = clamp(t / HIT), r = 10 + 18 * ease.outCubic(k), spin = t * 1.6, a = t < HIT ? 0.35 + 0.65 * k : 1 - (t - HIT) / 0.08;
    band(p, 0, 0, r, SY, 1.2, a, C, () => true, false);
    band(p, 0, 0, r * 0.72, SY, 0.6, a * 0.8, C, () => true, false);
    for (let i = 0; i < 6; i++) {
      const a0 = spin + (i * TAU) / 6, a1 = spin + ((i + 2) * TAU) / 6;
      p.line(Math.cos(a0) * r * 0.72, Math.sin(a0) * r * 0.72 * SY, Math.cos(a1) * r * 0.72, Math.sin(a1) * r * 0.72 * SY, C[5], a);
      p.px(Math.cos(a0 + 0.5) * r * 0.86, Math.sin(a0 + 0.5) * r * 0.86 * SY, C[6]);
    }
    p.glow(0, 0, r * 1.4, C[4], 0.25 * a);
  };

  return {
    update(dt) {
      t += dt;
      if (t < HIT) {
        // cold vapour drifts in along the floor towards the mark
        if (R.chance(0.35)) {
          const an = R.range(0, TAU), D = R.range(30, 55);
          ps.spawn(P.VAPOUR, Math.cos(an) * D, Math.sin(an) * D * SY, -Math.cos(an) * R.range(30, 50), -Math.sin(an) * 20 * SY, R.range(0.3, 0.5), C[6], R.range(2, 3));
        }
      }
      if (t >= HIT && !hit) {
        hit = true;
        lights.add(0, -8, 110, C[4], 0.9, 0.6);
        lights.add(0, -8, 54, WHITE, 0.8, 0.14);
        for (const L of shards)
          for (let i = 0; i < 9; i++) {
            const an = R.range(0, TAU), sp = R.range(60, 200);
            L.bits.add({ kind: B.SHARD, x: R.range(-4, 4), y: L.g - R.range(6, 14), vx: Math.cos(an) * sp, vy: -R.range(140, 300), g: 0.8, drag: 0.6, bounce: 0.3, life: R.range(1, 1.8), a: R.range(0, TAU), va: R.range(-20, 20), s: R.range(1.5, 3.5), c: R.pick([C[7], C[6], C[5]]) });
          }
        for (let i = 0; i < 46; i++) {
          const an = R.range(0, TAU), sp = R.range(90, 300);
          ps.spawn(P.SPARK, 0, -6, Math.cos(an) * sp, Math.sin(an) * sp * 0.6 - 120, R.range(0.25, 0.6));
        }
      }
      const fr = front(t);
      if (t > HIT && t < HIT + SPREAD)
        for (let i = 0; i < 3; i++) {
          // vapour boils off the front of the wave all the way round
          const an = R.range(0, TAU), x = Math.cos(an) * fr, y = Math.sin(an) * fr * SY;
          ps.spawn(P.VAPOUR, x, y, Math.cos(an) * R.range(10, 50), Math.sin(an) * 20 * SY - R.range(2, 10), R.range(0.6, 1), R.chance(0.7) ? C[6] : C[5], R.range(3, 5) * (1 - 0.4 * (fr / REACH)));
        }
      for (const s of sites)
        if (!s.up && t >= s.t0) {
          s.up = true;
          ps.spawn(P.VAPOUR, s.x, s.y, R.range(-20, 20), -R.range(2, 8), R.range(0.5, 0.9), C[6], R.range(2.5, 4));
          if (s.h > 12) ps.spawn(P.STAR, s.x + R.range(-3, 3), s.y - R.range(4, s.h * 0.8), 0, -3, R.range(0.3, 0.6), C[6], R.range(1, 2.4));
        }
      if (t > HIT + 0.2 && t < HOLD + 0.3) {
        if (R.chance(0.6)) {
          const s = R.pick(sites);
          if (s.up) ps.spawn(P.STAR, s.x + R.range(-3, 3), s.y - R.range(2, s.h * 0.9), 0, -3, R.range(0.3, 0.6), R.chance(0.6) ? C[6] : WHITE, R.range(0.6, 2.2));
        }
        if (t < HOLD - 0.2 && R.chance(0.35)) fall.spawn(P.FLAKE, R.range(-1, 1) * REACH, -R.range(70, 120), R.range(-6, 6), R.range(25, 45), R.range(1.4, 2.2), R.chance(0.5) ? WHITE : C[6], R.range(0.6, 1.5));
      }
      if (t > HOLD && t < HOLD + MELT + 0.3 && R.chance(0.35)) {
        const an = R.range(0, TAU), d = R.range(0, REACH * 0.9);
        ps.spawn(P.VAPOUR, Math.cos(an) * d, Math.sin(an) * d * SY, R.range(-8, 8), -R.range(8, 18), R.range(0.7, 1.1), C[5], R.range(3, 5));
      }
      ps.update(dt); fall.update(dt); lights.update(dt);
      for (const L of shards) L.bits.update(dt);
    },
    drawBack(p) {
      frost(p);
      sigil(p);
      if (t >= HIT) {
        const u = clamp((t - HIT) / (SPREAD + 0.15));
        if (u < 1) band(p, 0, 0, front(t) + 2, SY, Math.max(2, 9 * Math.pow(1 - u, 0.7)), u < 0.75 ? 1 : (1 - u) / 0.25, C, (g) => Math.sin(g) < 0, t - HIT < 0.1);
      }
      drawCrystals(p, true);
      for (const L of shards) if (L.g < 0) L.bits.draw(p);
      ps.draw(p, "back");
    },
    draw(p) {
      if (t >= HIT) {
        const u = clamp((t - HIT) / (SPREAD + 0.15));
        if (u < 1) {
          band(p, 0, 0, front(t) + 2, SY, Math.max(2, 9 * Math.pow(1 - u, 0.7)), u < 0.75 ? 1 : (1 - u) / 0.25, C, (g) => Math.sin(g) >= 0, t - HIT < 0.1);
          for (const s of [-1, 1]) p.glow(s * (front(t) + 2), 0, 24, C[5], 0.5 * (1 - u));
          p.glow(0, front(t) * SY, 24, C[5], 0.4 * (1 - u));
        }
      }
      drawCrystals(p, false);
      for (const L of shards) if (L.g >= 0) L.bits.draw(p);
      if (t >= HIT && t < HIT + 0.24) {
        const a = (t - HIT) / 0.24;
        flare(p, 0, -8, 44 * Math.pow(1 - a, 1.5), 1 - a, C);
        p.glow(0, -8, 56, WHITE, 0.7 * (1 - a));
      }
      if (t > HIT) {
        // the frozen floor gives off a cold light while the ice stands
        const k = (1 - smooth(HOLD, HOLD + MELT + 0.3, t)) * (0.85 + 0.15 * Math.sin(t * 2.4)), fr = front(t);
        for (let i = 0; i < 5; i++) for (let j = -1; j <= 1; j++) p.glow(((i - 2) / 2.4) * fr, j * fr * SY * 0.6, 30, C[4], 0.09 * k);
      }
      ps.draw(p, "front");
      fall.draw(p);
      lights.draw(p);
    },
  };
}
