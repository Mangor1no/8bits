// The Knight's third blow, and what a shield does when it meets something: it rings like a bell. Rings of dawn light burst
// off its face and fly on ahead, rays between them, and a front of light runs out over the ground as far as the blow reaches.
import { Particles, Lights, P, PF, Rng, fit, sparkle, clamp, ease, facing, rad, round, crescent, loop, dust, DAWN, WARM } from "./_lio.js";

export const meta = { name: "Shield burst", desc: "Rings of light burst off the shield's face and fly ahead, as if it were a bell that was struck; light runs out over the ground before it.", tags: ["melee", "shield", "8bits"], size: [156, 136], origin: [78, 84], duration: 0.55, loop: false, fps: 30,
  exportFps: 24, bg: "ground", views: true, dirs: 8, cues: {}, options: { palette: DAWN, deg: 0, seed: 4 } };

export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed + Math.round(o.deg)), f = facing(o.deg), ps = new Particles({ rng: R, ground: () => 4, sparks: WARM }), lights = new Lights();
  const at = (d) => [f.x * d, f.y * d - 10], [x0, y0] = at(17);
  // end-on the rings would be lines: from the side they are turned a little towards us
  const turn = f.side ? rad(34) : 0, w = [f.rx * Math.cos(turn) + f.x * Math.sin(turn) * f.side * f.side, f.ry * Math.cos(turn) + f.y * Math.sin(turn)];
  if (!f.hidden) { lights.add(x0, y0, f.away ? 14 : 27, C[3], f.away ? 0.16 : 0.5, 0.26); if (!f.away) lights.add(x0, y0, 12, C[5], 0.7, 0.1); }      // (seen from behind he stands before it)
  const rays = Array.from({ length: 11 }, (_, i) => ({ a: ((i - 5) / 5) * 0.95 + R.range(-0.06, 0.06), len: R.range(16, 28) * (i % 2 ? 0.7 : 1), t0: R.range(0, 0.025), fat: i % 2 === 0 }));
  for (let i = 0; i < 18; i++) {
    const a = R.range(-0.9, 0.9), v = R.range(120, 320), c = Math.cos(a), s = Math.sin(a);
    ps.spawn(P.SPARK, x0, y0, (f.x * c + f.rx * s) * v, (f.y * c + f.ry * s) * v - R.range(0, 60), R.range(0.14, 0.4), undefined, 1, 0, f.away ? PF.BACK : 0);
  }
  dust(R, ps, 9, f.x * 5, f.y * 5, 7, -f.x * 34, -f.y * 34);
  let t = 0;
  const rings = (p, keep) => {
    for (const [t0, r0, r1, d1, th, life] of [[0.07, 3, 11, 50, 2, 0.26], [0.035, 5, 17, 42, 2.6, 0.28], [0, 8, 24, 32, 3.8, 0.3]]) {
      const u = (t - t0) / life;
      if (u <= 0 || u >= 1) continue;
      const e = ease.outCubic ? ease.outCubic(u) : 1 - Math.pow(1 - u, 3), r = r0 + (r1 - r0) * e, [cx, cy] = at(17 + (d1 - 17) * e);
      loop(p, (a, q) => [cx + w[0] * q * Math.cos(a), cy + w[1] * q * Math.cos(a) - Math.sin(a) * q * 0.9], r, Math.max(1, th * (1 - u * 0.8)), C, 6.4 - u * 4.2,
        (a) => (Math.cos(a) * w[1] - Math.sin(a) * 0.3 > 0) === keep && (u < 0.62 || Math.sin(a * 5 + t0 * 40) > (u - 0.62) * 4 - 1));
      p.glow(cx, cy, r * 1.1, C[3], 0.12 * (1 - u));
    }
  };
  const front = (p, half) => { const e = ease.outExpo(clamp(t / 0.2)); if (t < 0.34) crescent(p, round(o.deg, { true: true, from: -62, to: 62, R: 18 + 24 * e, W: 6.5, up: 0, ahead: 2, k: 0, t0: -0.06, sweep: 0.05, hold: 0.06, trail: 0.34, ramp: C, lens: true }), t, half); };
  const burst = (p) => {
    for (const r of rays) {
      const u = (t - r.t0) / 0.2;
      if (u <= 0 || u >= 1) continue;
      const c = Math.cos(r.a), s = Math.sin(r.a), h = r.len * ease.outExpo(u), q = r.len * clamp((u - 0.3) / 0.7), dx = f.x * c + f.rx * s, dy = f.y * c + f.ry * s, col = C[u < 0.35 ? 6 : u < 0.7 ? 4 : 3];
      p.line(x0 + dx * (5 + q), y0 + dy * (5 + q), x0 + dx * (5 + h), y0 + dy * (5 + h), col);
      if (r.fat && u < 0.5) p.line(x0 + dx * (5 + q), y0 + dy * (5 + q) + 1, x0 + dx * (5 + h * 0.7), y0 + dy * (5 + h * 0.7) + 1, C[4]);
    }
    if (t < 0.12) { const k = 1 - t / 0.12; sparkle(p, x0, y0 + (f.y > 0.5 ? 2 : 0), (f.y > 0.5 ? 8 : 11) * k + 2, C[6], C[4], f.away ? 0.12 : 0.5); }          // (towards us: its ray stays off his mouth)
  };
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) { if (f.hidden) p.glow = () => {}; front(p, -1); rings(p, false); if (f.away) { rings(p, true); burst(p); } ps.draw(p, "back"); delete p.glow; },
    draw(p) { front(p, 1); if (!f.away) { rings(p, true); burst(p); } ps.draw(p, "front"); lights.draw(p); },
  };
}
