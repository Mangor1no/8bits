// The shout that nobody hears: a wall of breath rolls out from the ghost over the ground, white at its edge, and behind it everything is still.
import { rung, mass, broken, fit, clamp, smooth, Particles, Lights, P, Rng, TAU, HUSH, BREATH, MOTES, GROUND } from "./_hush.js";
const ROLL = 0.64, FROM = 34, TO = 100, N = 46;
export const meta = { name: "Hush", desc: "A ring of pale breath rolls out over the ground, a white edge ahead and two thin echoes after it.", tags: ["ground", "aura", "8bits"], size: [252, 184], origin: [126, 98], duration: 0.84, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: HUSH, seed: 91 } };
export function create(o) {
  const C = fit(o.palette, 7), S = fit(BREATH, 5), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 60, sparks: MOTES }), lights = new Lights();
  const lobes = Array.from({ length: N }, (_, i) => ({ a: ((i + R.range(-0.3, 0.3)) / N) * TAU, d: R.range(-2.5, 2.5), R: R.range(6.2, 9.4), up: R.range(0.7, 1.25) }));
  let t = 0;
  const at = (late = 0) => { const k = (t - late) / ROLL; return k < 0 ? null : FROM + (TO - FROM) * Math.min(1, k) + Math.max(0, k - 1) * 14; };
  const crest = (p, half) => {
    const r = at(); if (r === null) return; const in_ = smooth(0, 0.07, t), off = smooth(ROLL - 0.02, 0.84, t), live = [];
    for (const l of lobes) { const s = Math.sin(l.a); if ((s < 0 ? -1 : 1) !== half) continue; const d = r - 4 + l.d; live.push({ x: Math.cos(l.a) * d, y: s * d * GROUND - 4 * l.up * in_, R: l.R * (0.6 + 0.4 * in_) * (1 + r / 260), w: 1 - off * 0.97, heat: 1.2 }); }
    mass(p, live, t, C, { S, seed: 3, up: 1.25, thin: 0.1, flow: 26, wild: 3, relief: 2.5 });
    const u = clamp((t - ROLL + 0.1) / 0.3), keep = (a) => (Math.sin(a) < 0 ? -1 : 1) === half && broken(u, 9)(a); if (u < 1) { rung(p, r + 6, 4.4 * (1 - u * 0.7) * (0.5 + 0.5 * in_), C, 6.4 - u * 3, keep); rung(p, r + 1, 1, C, 5.4 - u * 2, (a) => keep(a) && Math.sin(a * 11 + 1) > -0.2, 9 * in_); }
  };
  return {
    update(dt) { t += dt; ps.update(dt); const r = at(); if (t < ROLL) for (let i = 0; i < 3; i++) { const a = R.range(0, TAU); ps.spawn(P.SPARK, Math.cos(a) * r, Math.sin(a) * r * GROUND - R.range(2, 9), Math.cos(a) * R.range(50, 110), Math.sin(a) * R.range(30, 66) - R.range(10, 40), R.range(0.12, 0.28)); } },
    drawBack(p) {
      for (const [late, th, heat] of [[0.085, 2, 3.6], [0.17, 1.2, 2.6]]) { const r = at(late), u = clamp((t - ROLL) / 0.2); if (r !== null && r < TO + 4 && u < 1) rung(p, r, th, C, heat, broken(0.3 + u * 0.7, 11)); }
      crest(p, -1); ps.draw(p, "back");
    },
    draw(p) { crest(p, 1); const r = at(), k = 0.3 * (1 - smooth(ROLL - 0.1, 0.8, t)); if (k > 0.02) for (let i = 0; i < 18; i++) { const a = (i / 18) * TAU; p.glow(Math.cos(a) * r, Math.sin(a) * r * GROUND - 4, 17, C[3], k); } ps.draw(p, "front"); lights.draw(p); },
  };
}
