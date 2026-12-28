// His own light, whatever he fights with: the three Arts that the story gives him. All of it is one sun. Flare Slash is a piece of its edge, with the flames that stand up from it;
// Dawnbreaker Cut is the sun itself as it rises; Beacon is six lights that meet in his. It is gold in every rank ("gold against black").
import { Particles, Lights, P, PF, Rng, fit, clamp, smooth, ease, TAU, LIE, DAWN, WARM, facing, rad, loop, sparkle, dust } from "./_lio.js";
export * from "./_lio.js";
export const h01 = (n) => { const x = Math.sin(n * 91.7 + 17.3) * 43758.5453; return x - Math.floor(x); };

/** A flame of the sun: from (x, y) so far the way (dx, dy), `wide` px at its root and a point at its end; bend: how far its end leans over, to its right. White at the root, gold, and orange at its edge and its end.
 * torn: it has left the sun, and burns up from behind: so much of it has gone. What flies has its bright head in front and a thin tail. */
export function flame(p, x, y, dx, dy, long, wide, C, heat = 6, bend = 0, torn = 0) {
  if (long < 1.5 || torn >= 1) return;                // (its edge is orange from the root on, or flames side by side are one white blot)
  const L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L, n = Math.ceil(long * 2);
  for (let i = Math.floor(n * torn); i <= n; i++) {
    const u = i / n, v = torn ? (u - torn) / (1 - torn) : u, w = (wide / 2) * (torn ? Math.pow(Math.sin(Math.PI * Math.pow(v, 1.9)), 0.8) : Math.pow(1 - u, 0.85) * (1 + 0.3 * Math.sin(Math.PI * u))), off = bend * u * u;
    const cx = x + ux * long * u - uy * off, cy = y + uy * long * u + ux * off;
    for (let q = -w; q <= w + 0.01; q += 0.5) p.px(cx - uy * q, cy + ux * q, C[clamp(Math.round(heat - Math.pow(Math.abs(q) / Math.max(0.8, w), 1.6) * 2.1 - (torn ? (1 - v) * 3.4 : u * 3.2)), 0, 6)]);
  }
}

/** The edge of a sun that he strikes out of the air, and its flames. half: how far it goes round to each side of the way he faces (180: all the way round); many: how many flames. */
export function flares({ name, desc, half, many, seed = 5, R0 = 15, R1 = 25, long = 19 }) {
  const all = half >= 180, UP = 10, SWEEP = all ? 0.09 : 0.06, LIFE = 0.58;
  const meta = { name, desc, tags: ["melee", "light", "8bits"], size: [150, 128], origin: [75, 78], duration: LIFE + 0.04, loop: false, fps: 30, exportFps: 24, bg: "ground", ...(all ? {} : { views: true, dirs: 8 }), cues: {}, options: { palette: DAWN, sparks: WARM, deg: all ? 90 : 0, seed } };
  const create = (o) => {
    const C = fit(o.palette, 7), R = new Rng(o.seed + Math.round(o.deg)), ps = new Particles({ rng: R, ground: () => 40, sparks: o.sparks }), lights = new Lights(), f = facing(o.deg);
    // straight up or down the picture there is no width that says how far it goes: there it lies less flat, and before him beyond his head
    const SY = all ? LIE + 0.06 : LIE + 0.06 + 0.22 * Math.abs(f.y / LIE) ** 3, FAR = f.hidden ? 9 : 0;
    const mirror = o.deg === 0 ? -1 : 1;             // (as his blade goes: from his right side round, seen from there the other way)
    const at = (a, r) => [f.x * 3 + Math.cos(rad(o.deg + a)) * r, f.y * 3 - UP + Math.sin(rad(o.deg + a)) * r * SY];
    const back = (a) => Math.sin(rad(o.deg + a)) < -0.02;
    const tongues = Array.from({ length: many }, (_, i) => {
      const q = (i + 0.5) / many, a = (half * 2 * q - half) * (all ? 1 : 0.94) + (h01(i + seed) - 0.5) * (half * 1.1) / many;
      const mid = all ? 1 : Math.pow(Math.cos((a / half) * 1.25), 0.5);                  // (the ones in the middle are the longest)
      return { a, long: long * (0.62 + 0.38 * (i % 3 === 1 ? 1 : i % 3 === 2 ? 0.55 : 0.12)) * (0.55 + 0.45 * mid), wide: 6.2 + 2.6 * h01(i + 9), bend: (h01(i + 23) - 0.4) * 11, late: 0.018 * h01(i + 31), on: mirror * (all ? 1 : 1) };
    });
    let t = 0, flown = false;
    const seen = (a) => { const [x] = at(a, R1); return !(back(a) && !f.hidden && Math.abs(x) < 13); };                 // what stands up right behind him would be hair on end
    const run = () => clamp(t / SWEEP), lit = (a) => (all ? 1 : mirror * a) >= (all ? 0 : half - 2 * half * run()) - 2;
    const rim = () => FAR + R0 + (R1 - R0) * ease.outExpo(clamp((t + 0.02) / 0.2));
    const paint = (p, behind) => {
      const r = rim(), cool = smooth(0.1, 0.44, t), gone = smooth(0.26, LIFE, t), part = (a) => { let d = (a * 180) / Math.PI - o.deg; d = ((d + 540) % 360) - 180; return Math.abs(d) <= half && back(d) === behind && lit(d) ? d : null; };
      const ring = (k, th, heat, from) => loop(p, (a, q) => [f.x * 3 + Math.cos(a) * q, f.y * 3 - UP + Math.sin(a) * q * SY], r - k, th, C, heat, (a) => { const d = part(a); return d !== null && Math.abs(d) < half * (1 - 0.1 * from) && (gone < 0.05 || Math.sin(a * 5 + k) > gone * 2.6 - 1.4); });
      // two lines after it, thinner each: the arc that stays in the air
      if (t > 0.05) { ring(11, 1, 3.6 - cool * 2, 3); ring(6.5, 1.6, 4.6 - cool * 2.2, 1.6); }
      const th = 5 * (1 - smooth(0.1, 0.4, t)) + 1;
      for (const g of tongues) {
        if (back(g.a) !== behind || !lit(g.a) || !seen(g.a)) continue;
        const u = clamp((t - g.late) / 0.075), v = Math.max(0, t - 0.13 - g.late), torn = clamp(v / 0.34), out = 30 * ease.outCubic(clamp(v / 0.42)), [x0, y0] = at(g.a, r - 1 + out * 0.8), [x1, y1] = at(g.a, r + 10 + out);
        const len = g.long * ease.outBack(u, 2) * (1 + 0.8 * Math.min(1, v / 0.1)) * (1 - torn * 0.35) * (0.62 + 0.38 * Math.min(1, Math.hypot(x1 - x0, y1 - y0) / (11 + out * 0.2)));
        flame(p, x0, y0, x1 - x0, y1 - y0, len, g.wide * (v > 0 ? 0.6 - torn * 0.28 : 1), C, 6.1 - torn * 2.4, g.bend * (0.5 + 1.6 * torn), torn * 0.72);
        if (!f.hidden && torn < 0.8) p.glow((x0 + x1) / 2, (y0 + y1) / 2, 12, C[2], (behind ? 0.07 : 0.11) * (1 - torn));
      }
      ring(0, th, 6.6 - cool * 3.4, 0);
    };
    return {
      update(dt) {
        t += dt; ps.update(dt); lights.update(dt);
        if (!flown && t > 0.06) {
          flown = true; const [x, y] = at(0, R1); if (!f.away) lights.add(all ? 0 : x, all ? -UP : y, all ? 52 : 38, C[2], 0.3, 0.2);
          for (let i = 0; i < many * 3; i++) { const a = R.range(-half, half), [px, py] = at(a, R1), [qx, qy] = at(a, R1 + 10), l = Math.hypot(qx - px, qy - py) || 1, v = R.range(70, 230); if (!seen(a)) continue; ps.spawn(P.SPARK, px, py, ((qx - px) / l) * v, ((qy - py) / l) * v * 0.8 - 12, R.range(0.14, 0.34), undefined, undefined, 0, back(a) ? PF.BACK : 0); }
        }
      },
      drawBack(p) { paint(p, true); if (f.hidden) p.glow = () => {}; ps.draw(p, "back"); delete p.glow; },
      draw(p) { paint(p, false); ps.draw(p, "front"); lights.draw(p); },
    };
  };
  return { meta, create };
}
/** A sun comes up out of the ground, r px from its middle to its edge: it shoots up a little too far and settles, stands with all its flames, and burns out from its middle; the flames fly off. It is drawn behind everybody: who stands in it is dark before it. */
export function rises({ name, desc, r, many = 9, seed = 4 }) {
  const LIFE = 0.74, UP = 0.13, BURNS = 0.27, HW = r + 34;
  const meta = { name, desc, tags: ["light", "impact", "8bits"], size: [HW * 2, r * 2 + 66], origin: [HW, r * 2 + 50], duration: LIFE, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: { hit: 0.08 }, options: { palette: DAWN, sparks: WARM, seed } };
  const create = (o) => {
    const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 30, sparks: o.sparks }), lights = new Lights();
    const rays = Array.from({ length: many }, (_, i) => ({ a: rad(180 + (180 * (i + 0.5)) / many + (h01(i + seed) - 0.5) * 7), long: r * (i % 2 ? 0.62 : 1.02) * (0.88 + 0.24 * h01(i + 11)), wide: r * (i % 2 ? 0.3 : 0.4), bend: (h01(i + 5) - 0.5) * r * 0.5, late: 0.03 * h01(i + 17) }));
    let t = 0, up = false;
    const high = () => r * (-1 + 1.16 * ease.outBack(clamp((t + 0.02) / UP), 1.7));      // how far its middle has come up: from under the ground to a little over it
    return {
      update(dt) {
        t += dt; ps.update(dt); lights.update(dt);
        if (!up && t > 0.05) {
          up = true; lights.add(0, -r * 0.5, r * 2.3, C[2], 0.75, 0.42);
          for (let i = 0; i < r * 1.5; i++) { const x = R.range(-r, r), v = R.range(60, 210); ps.spawn(P.SPARK, x, -2, x * R.range(1, 4), -v, R.range(0.2, 0.55), undefined, undefined, R.range(0, 0.06), PF.BACK); }
          for (let i = 0; i < 12; i++) ps.spawn(P.MOTE, R.range(-r, r), -R.range(4, r), R.range(-20, 20), -R.range(20, 70), R.range(0.35, 0.7), C[R.int(3, 5)], R.range(0.7, 1.4), R.range(0.1, 0.3), PF.BACK);
        }
      },
      drawBack(p) {
        const y0 = -high(), v = Math.max(0, t - BURNS), hole = r * 1.04 * ease.inCubic(clamp(v / 0.24)), cold = clamp(v / 0.3), torn = clamp((v - 0.03) / 0.34), low = (x, y, c) => { if (y <= 0) p.px(x, y, c); };
        const q = { ...p, px: low };                 // (what is under the ground is not seen)
        // its light on the ground, and the line of the ground
        const wide = (r + 24) * ease.outExpo(clamp(t / 0.14)) * (1 - smooth(0.3, LIFE, t) * 0.6), fades = smooth(0.34, LIFE - 0.05, t);
        p.glow(0, -r * 0.4, r * 1.9, C[2], 0.34 * (1 - cold)); if (fades < 1) p.glowLine(-wide * 0.8, 0, wide * 0.8, 0, 9, C[2], 0.3 * (1 - fades));
        // the flames
        for (const g of rays) {
          const u = clamp((t - 0.05 - g.late) / 0.11); if (u <= 0) continue;
          const out = 30 * ease.outCubic(clamp((v - 0.03) / 0.4)), dx = Math.cos(g.a), dy = Math.sin(g.a), sway = Math.sin(t * 15 + g.a * 3) * r * 0.08;
          flame(q, dx * (r - 2 + out), y0 + dy * (r - 2 + out), dx, dy, g.long * ease.outBack(u, 2.2) * (1 - torn * 0.3), g.wide * (torn ? 0.75 - torn * 0.35 : 1), C, 5.6 - torn * 2.2, g.bend + sway, torn * 0.8);
        }
        // the sun
        const n = Math.ceil(r);
        if (cold < 1) for (let y = -n; y <= n; y++) for (let x = -n; x <= n; x++) {
          const d = Math.hypot(x + 0.5, y + 0.5); if (d > r || d < hole) continue;
          const k = d / r, ring = Math.abs(k - 0.62) < 0.55 / r + 0.012;
          low(x, Math.round(y0) + y, C[clamp(Math.round((k < 0.56 ? 6 : k < 0.8 ? 5 : k < 0.94 ? 4 : 2.6) - (ring ? 1.6 : 0) - cold * 2.6), 1, 6)]);
        }
        for (let s = -1; s <= 1; s += 2) for (let x = 0; x < wide; x++) { const k = x / wide, th = (1 - k) * (1 - fades) * 2.4; if (th < 0.35 || (fades > 0.2 && h01(x * 3 + s + Math.floor(t * 24)) < fades)) continue; for (let y = 0; y < Math.max(1, Math.round(th)); y++) p.px(s * x, y, C[clamp(Math.round(6 - k * 3.4 - fades * 2), 1, 6)]); }
        ps.draw(p, "back");
      },
      draw(p) { ps.draw(p, "front"); lights.draw(p); },
    };
  };
  return { meta, create };
}
export { Particles, Lights, P, PF, Rng, fit, clamp, smooth, ease, TAU, LIE, DAWN, WARM, facing, rad, loop, sparkle, dust };
