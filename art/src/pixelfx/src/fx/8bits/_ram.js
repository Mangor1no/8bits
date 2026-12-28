// The Breaker goes shoulder first, and the cold goes before him: a wave of ice that he pushes along, teeth of ice that stand
// up left and right of his way, and where he stops the wave breaks. Placed where he set off; it runs the way he goes.
import { Particles, Lights, P, PF, Rng, fit, clamp, ease, facing, round, crescent, dust, teeth, tooth, FROSTED } from "./_lio.js";
const COLD = ["#ffffff", "#dcfbff", "#a6ecff", "#62c8f4"];
/** far, gone: how far he goes, and in what time (even: all of it at one speed); big: how much of it there is; breaks: the wave bursts where he stops. */
export function ram(w) {
  const { far: FAR, gone: GONE, big = 1 } = w;
  const meta = { name: w.name, desc: w.desc, tags: ["dash", "ice", "8bits"], size: w.size, origin: w.origin, duration: w.duration, loop: false, fps: 30, exportFps: 24, bg: "ground", views: true, dirs: 8, cues: {}, options: { palette: FROSTED, deg: 0, seed: w.seed } };
  function create(o) {
    const C = fit(o.palette, 7), R = new Rng(o.seed + Math.round(o.deg)), f = facing(o.deg), ps = new Particles({ rng: R, ground: () => 3, sparks: COLD }), lights = new Lights();
    const far = (t) => { const u = clamp(t / GONE); return FAR * (w.even ? u : 1 - Math.pow(1 - u, 2)); }, at = (d, s) => [f.x * d + f.rx * s, f.y * d + f.ry * s];
    const when = (d) => { const q = clamp(d / FAR); return GONE * (w.even ? q : 1 - Math.sqrt(1 - q)); };
    const side = [];
    for (let i = 0; i < w.pairs; i++) for (const s of [-1, 1]) {
      const d = 3 + (FAR + 2) * (i / Math.max(1, w.pairs - 1)) + (s > 0 ? 3 : 0), out = s * (8 + 3 * big * ((i * 2 + (s > 0)) % 3) / 2), h = (6 + 5 * (i / Math.max(1, w.pairs - 1)) + ((i * 3 + (s > 0 ? 1 : 0)) % 3) * 1.6) * big, [x, y] = at(d, out);
      side.push(tooth(x, y, h, when(d - 4) + 0.015, { lean: f.rx * s * h * 0.55 + f.x * h * 0.2, life: 0.32 + 0.03 * ((i + (s > 0)) % 3) }));
    }
    const wave = [-66, -34, 0, 30, 62].map((a, i) => ({ a: (a * Math.PI) / 180, h: [9, 12, 15, 11, 9][i] * big }));      // the crest of the wave
    const lines = Array.from({ length: 9 }, (_, i) => ({ s: ((i - 4) / 4) * 10 + R.range(-0.8, 0.8), z: 2 + ((i * 5) % 9) * 2.9, t0: ((i * 4) % 9) * 0.006, len: R.range(18, 32), fat: i % 2 === 0 }));
    dust(R, ps, 12, 0, 0, 6, -f.x * 52, -f.y * 52, 3.8);
    lights.add(f.x * FAR * 0.8, f.y * FAR * 0.8, 24 + 6 * big, C[4], 0.36, GONE + 0.05);
    let t = 0, broke = false, snow = 0;
    const passed = (back) => side.filter((s) => (s.y < f.y * far(t) + 0.5) === back);       // what he has gone by as he comes towards us is behind him
    const streaks = (p, back) => {
      for (const l of lines) {
        if (f.hidden && Math.abs(l.s) < 7) continue;          // (none on his back)
        if ((f.y > 0.3 || (!f.away && l.s * f.ry < 0)) !== back) continue;
        const u = (t - l.t0) / 0.28;
        if (u <= 0 || u >= 1) continue;
        const head = far(t) - 4, tail = Math.max(-6, head - l.len) + Math.min(l.len, head + 6) * clamp((u - 0.45) / 0.55), x = f.rx * l.s, y = f.ry * l.s - l.z, col = (v) => C[clamp(Math.round(1.6 + v * 4.4 - u * 3), 0, 6)];
        p.line(x + f.x * tail, y + f.y * tail, x + f.x * head, y + f.y * head, col);
        if (l.fat && u < 0.6) p.line(x + f.x * (tail + (head - tail) * 0.45), y + f.y * (tail + (head - tail) * 0.45) + 1, x + f.x * head, y + f.y * head + 1, (v) => col(0.45 + v * 0.3));
      }
    };
    const bow = (p, half) => {                      // what he pushes along: it is there at once, and goes to pieces as he stops
      const d = far(t) + 5, k = clamp((t - GONE) / 0.12);
      if (k >= 1) return;
      const r = 17 + 3 * big;
      for (const [R1, W1, up] of [[r + 2, 5 + 3 * big, 2], [r - 1, 4 + 2 * big, 12]]) crescent(p, { ...round(o.deg, { true: true, from: -76, to: 76, R: R1 + k * 9, W: W1 * (1 - k * 0.6), up, ahead: 0, k: 0, t0: -0.08, sweep: 0.05, hold: GONE + 0.05, trail: 0.2, ramp: C, lens: true, hot: 0.15 }), cx: f.x * d, cy: f.y * d - up }, t, half);
      const crest = wave.map((q) => { const a = q.a, x = f.x * (d + r * Math.cos(a)) + f.rx * r * Math.sin(a), y = f.y * (d + r * Math.cos(a)) + f.ry * r * Math.sin(a), h = q.h * (0.86 + 0.14 * Math.sin(t * 70 + a * 5)); return { ...tooth(x, y, h, -0.08, { lean: f.x * h * 0.5 + f.rx * Math.sin(a) * h * 0.4, life: 9 }), y0: f.y * d }; });
      if (k < 0.35) for (const s of crest) if (!half || (s.y < s.y0 ? -1 : 1) === half) teeth(p, [s], 1);
    };
    const burst = (p, half = 0) => {
      const u = (t - GONE) / 0.26;
      if (!w.breaks || u <= 0 || u >= 1) return;
      crescent(p, round(o.deg, { true: true, from: -80, to: 80, R: FAR + 12 + 22 * ease.outCubic(u), W: 12 * (1 - u * 0.6), up: 0, ahead: 0, k: 0, t0: GONE - 0.05, sweep: 0.05, hold: 0.09, trail: 0.24, ramp: C, lens: true, hot: 0.2 }), t, half);
    };
    return {
      update(dt) {
        t += dt;
        if (t < GONE && t > snow) {                 // snow flies off the wave to both sides
          snow = t + 0.012;
          for (const s of [-1, 1]) { const [x, y] = at(far(t) + 12, s * 11), v = R.range(60, 150); ps.spawn(P.SPARK, x, y - 2, f.rx * s * v + f.x * v * 0.5, f.ry * s * v + f.y * v * 0.5 - R.range(30, 110), R.range(0.16, 0.34), undefined, 1, 0, y < f.y * far(t) ? PF.BACK : 0); }
        }
        if (w.breaks && !broke && t >= GONE) {
          broke = true;
          const [x, y] = at(FAR + 16, 0);
          if (!f.hidden) lights.add(x, y - 6, f.away ? 20 : 36, C[4], f.away ? 0.2 : 0.5, 0.2);
          for (let i = 0; i < 26; i++) { const a = R.range(-1.15, 1.15), v = R.range(80, 280), c = Math.cos(a), s = Math.sin(a); ps.spawn(P.SPARK, x, y - R.range(2, 14), (f.x * c + f.rx * s) * v, (f.y * c + f.ry * s) * v - R.range(20, 110), R.range(0.16, 0.42), undefined, 1, 0, f.away ? PF.BACK : 0); }
          dust(R, ps, 10, x, y, 11, f.x * 30, f.y * 30, 4);
        }
        ps.update(dt); lights.update(dt);
      },
      drawBack(p) { if (f.hidden) p.glow = () => {}; teeth(p, passed(true), t); bow(p, -1); streaks(p, true); burst(p, f.away ? 0 : -1); ps.draw(p, "back"); delete p.glow; },
      draw(p) { streaks(p, false); teeth(p, passed(false), t); bow(p, 1); if (!f.away) burst(p, 1); ps.draw(p, "front"); lights.draw(p); },
    };
  }
  return { meta, create };
}
