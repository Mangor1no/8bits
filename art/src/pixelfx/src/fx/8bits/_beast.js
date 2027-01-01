// What the beasts that the Night has taken leave behind: teeth that snap shut in the air, the track of one who runs, and roots. Their light is the shadows' (the last of the day); what they tear up is the ground's.
import { Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, LIE, clods, throwsUp, mass, floorRing, broken, flash, wake, straws, flies, rad, SOIL, BLADES, DUSTY, LINT } from "./_meadow.js";
import { DUSK, SMOKE, SPARKS, fumes, ringOf, crack, facing } from "./_mob.js";
import { COLD, SNOW, FLAKES, blows, powder } from "./_snow.js";

export const EARTHY = ["#86694e", "#a6865f", "#c4a67c", "#dcc59c", "#efe0bd"];                     // dust off a meadow, as heavy ones throw it up

/** Two rows of teeth that snap shut, wide px across, and what was between them flies apart. ice: they are of ice, and powder falls. */
export function jaws(w) {
  const UP = 10, SHUT = 0.05, N = w.wide / 24, TEETH = [[-11, 5, 2.1], [-6, 9.5, 2.7], [0, 5, 2.1], [6, 9.5, 2.7], [11, 5, 2.1]].map(([x, l, h]) => [x * N, l * N, h * N]);
  const meta = { name: w.name, desc: w.desc, tags: ["impact", "8bits"], size: [92, 84], origin: [46, 54], duration: 0.46, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: { hit: SHUT }, options: { palette: w.palette, seed: w.seed } };
  const create = (o) => {
    const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 18, sparks: w.sparks }), lights = new Lights(), puffs = w.ice ? powder(R, 11, 5, 17, { big: 0.7 }) : ringOf(R, 11, 5, 14, { big: 0.7, long: 0.8 });
    let t = 0, bit = false;
    const jaw = (p, s, gap, u) => {                   // s: -1 the upper one, 1 the lower one; u: how far it is gone
      const gum = (x) => s * (gap + 7.5 * N - 0.026 * x * x / N), half = 15 * N;
      for (let x = -half; x <= half; x++) { const hw = 2.3 * Math.pow(Math.max(0, 1 - Math.abs(x) / (half + 0.5)), 0.5) * (1 - u); for (let b = -hw; b <= hw; b++) p.px(x, gum(x) - UP + s * (b + 1.5), C[clamp(Math.round(4.2 - (Math.abs(b) / Math.max(1, hw)) * 1.8 - u * 3), 1, 6)]); }
      for (const [x0, long, wide] of TEETH) for (const rim of [1, 0]) {
        const L = long * (1 - u * 0.9) + rim * 1.4, y0 = gum(x0);
        for (let q = 0; q <= L; q += 0.5) { const h = wide * Math.pow(Math.max(0, 1 - q / L), 0.8) + rim * 0.9; if (h < 0.3) continue; for (let b = -h; b <= h; b += 0.5) p.px(x0 + b, y0 - UP - s * q, C[rim ? 1 : clamp(Math.round(6.2 - (Math.abs(b) / Math.max(1, h)) * 1.2 - u * 3.4), 2, 6)]); }
      }
    };
    return {
      update(dt) {
        t += dt;
        if (!bit && t > SHUT) { bit = true; lights.add(0, -UP, 30, C[4], 0.6, 0.2); for (let i = 0; i < 20; i++) { const a = R.range(0, TAU), v = R.range(70, 190); ps.spawn(P.SPARK, 0, -UP, Math.cos(a) * v, Math.sin(a) * v * 0.6 - R.range(0, 40), R.range(0.12, 0.3)); } }
        ps.update(dt); lights.update(dt);
      },
      drawBack(p) { if (t < SHUT) return; const u = (t - SHUT) / 0.26; if (w.ice) blows(p, puffs, t - SHUT, C, 4); else fumes(p, puffs, t - SHUT, C, { seed: 9, hot: 0.04 }); if (u < 1) floorRing(p, 0, 0, 6 + 12 * ease.outExpo(u), Math.max(1, 2.6 * (1 - u)), C, 5.4 - u * 3.4, broken(u, 5)); ps.draw(p, "back"); },
      draw(p) {
        const k = clamp(t / SHUT), gap = t < SHUT ? 15 * N * (1 - k ** 2) + 1 : 1 - 1.6 * Math.sin(clamp((t - SHUT) / 0.08) * Math.PI), u = clamp((t - SHUT - 0.1) / 0.17);
        if (u < 1) { jaw(p, 1, gap, u ** 1.4); jaw(p, -1, gap, u ** 1.4); }
        const f = (t - SHUT) / 0.07; if (f > 0 && f < 1) flash(p, 0, -UP, 13 * (1 - f * 0.5), 6, C, 3, 6.4 - f * 2, 0.7);
        ps.draw(p, "front"); lights.draw(p);
      },
    };
  };
  return { meta, create };
}

/** The track of one who runs v px a second for so long (run, s): what its feet throw up stays where it was. S: the tones of the cloud; heat: there is fire in it; bits: [tones, how many of ten] that jump out of it; twin: two tracks side by side. */
export function track(w) {
  const bits = (w.bits ?? []).map(([tones, n]) => [fit(tones, tones.length), n]);
  return wake({ name: w.name, desc: w.desc, run: w.run, life: w.life ?? 0.32, v: w.v, wide: w.wide ?? 6, every: w.every ?? 0.018, palette: w.palette, seed: w.seed, size: w.size, origin: w.origin,
    shed: (R, i) => ({ ...(w.twin ? { side: (i % 2 ? 1 : -1) * R.range(0.75, 1) } : {}), r: R.range(0.8, 1.2) * w.big, up: R.range(2, w.up ?? 9), fly: R.range(8, w.fly ?? 26), x: R.range(-9, 9), bit: R.range(0, 10), long: R.int(1, 2), turn: R.range(0, TAU) }),
    draw(p, live, t, C) {
      mass(p, live.map(([q, x, y, u]) => ({ x, y: y - 1 - q.up * u, R: q.r * (w.dies ? 1.05 - 0.75 * u : 0.7 + 0.5 * u), w: 1.15 - u * 1.05, heat: (w.heat ?? 0) * (1 - u * 2.2) })), t * 0.4, C, { seed: 6, S: fit(w.S, 5), up: 0.84, thin: 0.1, flow: 22, wild: 2.6, relief: 2.1 });
      for (const [q, x, y, u] of live) { let from = 0; for (const [tones, n] of bits) { if (q.bit >= from && q.bit < from + n) { const z = q.fly * 4 * u * (1 - u), X = x + q.x * (0.4 + u), c = tones[Math.min(tones.length - 1, 1 + Math.floor(q.turn) % (tones.length - 1))]; p.px(X, y - z, c); p.px(X + 1, y - z, c); if (q.long > 1) { p.px(X, y - z - 1, tones[tones.length - 1]); p.px(X + 1, y - z + 1, tones[0]); } } from += n; } }
    } });
}

/** A root that shoots up out of the ground, curls over and is pulled back in: { x, y, tall, wide, curl (px its tip goes aside), t0, life }. B: bark, dark to light. */
export function root(p, l, t, B, hot) {
  const u = t - l.t0; if (u <= 0 || u >= l.life) return;
  const up = ease.outBack(clamp(u / 0.09), 1.5) * (1 - smooth(l.life - 0.2, l.life, u)), n = Math.ceil(l.tall * 1.5), shut = smooth(0.06, 0.24, u); if (up < 0.08) return;
  const at = (q) => { const a = q * (1.5 + 1.5 * shut); return [l.x + l.curl * (1 - Math.cos(a)) * 0.62 + Math.sin(u * 26 + l.x) * 0.5 * q * (u < 0.2 ? 1 : 0), l.y - l.tall * up * Math.sin(Math.min(a, 2.5)) * (q < 0.5 ? 1 : 1 - (q - 0.5) * 0.22) ]; };
  const lay = (thick, dx, dy, tone) => {             // the whole of it, so thick, a little to one side: outline, bark, and the light on it, one over the other
    for (let i = 0; i <= n; i++) { const q = i / n, [x, y] = at(q), full = l.wide * Math.pow(1 - q * 0.86, 0.9), r = thick(full); if (r <= 0) continue; for (let b = -Math.ceil(r); b <= Math.ceil(r); b++) for (let a = -Math.ceil(r); a <= Math.ceil(r); a++) if (Math.hypot(a, b) <= r + 0.1 && y + b + dy * full <= l.y + 1) p.px(x + a + dx * full, y + b + dy * full, tone(q)); }
  };
  lay((r) => r + 1, 0, 0, () => B[0]); lay((r) => r, 0, 0, (q) => (u < 0.045 ? hot : q > 0.78 ? B[3] : B[2])); if (u >= 0.045) lay((r) => r * 0.5, -0.4, -0.4, (q) => (q > 0.7 ? B[4] : B[3]));
}
export { Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, LIE, clods, throwsUp, mass, floorRing, broken, flash, wake, straws, flies, rad, facing, crack, fumes, ringOf, blows, powder, SOIL, BLADES, DUSTY, LINT, DUSK, SMOKE, SPARKS, COLD, SNOW, FLAKES };
