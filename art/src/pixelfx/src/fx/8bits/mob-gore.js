// The boar throws its head up: both tusks go through, from the ground to the height of a man's belt.
import { Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, LIE, clods, throwsUp, floorRing, broken, flash, straws, flies, facing, fumes, ringOf, DUSK, SPARKS, SOIL, BLADES } from "./_beast.js";
import { ribbon } from "./_fox.js";
export const meta = { name: "Gore", desc: "Two hooks of light come up out of the ground before it, one inside the other, and earth and grass with them.", tags: ["melee", "8bits"], size: [140, 132], origin: [70, 86], duration: 0.46, loop: false, fps: 30, exportFps: 24, bg: "ground", views: true, dirs: 8, cues: {}, options: { palette: DUSK, deg: 0, seed: 117 } };
export function create(o) {
  const C = fit(o.palette, 7), S = fit(SOIL, 5), R = new Rng(o.seed + Math.round(o.deg)), f = facing(o.deg), ps = new Particles({ rng: R, ground: () => 30, sparks: SPARKS }), lights = new Lights(), X = f.x * 20, Y = f.y * 20;
  const bits = clods(R, 11, X, Y, f.x * 50, f.y / LIE * 50, { wide: 46, up: 190, big: 2.8 }), green = straws(R, 9, X, Y - 3, { near: 20, far: 80, lo: 70, hi: 170 }), puffs = ringOf(R, 10, 6, 15, { big: 0.8 }).map((q) => ({ ...q, x: q.x + X, y: q.y + Y }));
  lights.add(X, Y - 12, 30, C[4], 0.5, 0.2);
  for (let i = 0; i < 16; i++) ps.spawn(P.SPARK, X + R.range(-8, 8), Y - R.range(2, 16), f.x * R.range(20, 120) + R.range(-60, 60), f.y * R.range(20, 90) - R.range(70, 210), R.range(0.12, 0.3));
  let t = 0; const aside = Math.abs(f.y) / LIE * (f.x * f.rx < 0 ? -1 : 1);          // (the nearer one looks along its blow, the more it goes across: straight up it was a pair of ears)
  const tusk = (p, s) => {
    const late = s > 0 ? 0 : 0.025, run = ease.outExpo(clamp((t - late + 0.02) / 0.09)), gone = smooth(0.12, 0.33, t - late), cool = smooth(0.06, 0.34, t - late); if (run <= 0.02 || gone >= 1) return;
    const big = s > 0 ? 1 : 0.7, at = (q) => { const k = gone + (run - gone) * q, a = k * 2.55 - 0.55, ahead = 11 + 20 * Math.cos(a) * big, up = 9 + 25 * Math.sin(a) * big, side = aside * (25 * Math.cos(a) - 6) * big - s * 2; return [f.x * ahead + f.rx * side, f.y * ahead + f.ry * side - up + 2]; };
    for (const rim of [1, 0]) ribbon(p, at, 84, (q) => 6.2 * Math.pow(Math.sin(Math.PI * Math.pow(q, 2)), 0.8) * (1 - gone * 0.6) + rim * 1.6, (q) => (rim ? 2.2 - cool : 4 + 2.6 * q - cool * 3.2), C);
  };
  const both = (p) => { const first = f.ry > 0 || (f.ry === 0) ? -1 : 1; tusk(p, first); tusk(p, -first); };
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) { const u = t / 0.24; if (u < 1) floorRing(p, X, Y, 6 + 14 * ease.outExpo(u), Math.max(1, 3 * (1 - u)), C, 5.6 - u * 3.6, broken(u, 6)); fumes(p, puffs, t, C, { seed: 4, hot: 0.03 }); throwsUp(p, bits, t, S, 0, false); if (f.away) { both(p); ps.draw(p, "front"); } ps.draw(p, "back"); },
    draw(p) { if (!f.away) both(p); throwsUp(p, bits, t, S, 0, true); flies(p, green, t, fit(BLADES, 4)); if (!f.away) ps.draw(p, "front"); if (!f.hidden) lights.draw(p); },
  };
}
