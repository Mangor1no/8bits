// The Forge Titan is in the air: fire out of the soles of its feet. (It goes along with it: 62 ms on the ground, then up, over and down: AIR is how high its soles are.)
import { jet, fit, facing, rad, FORGE } from "./_forge.js";
const AIR = [0, 9, 14, 17, 17, 12, 8], A = Math.PI / 2;
export const meta = { name: "Under its feet", desc: "Two jets, straight down.", tags: ["fire", "8bits"], size: [84, 76], origin: [42, 40], duration: 0.25, loop: false, softEnd: false, fps: 30, exportFps: 24, bg: "ground", views: true, dirs: 8, cues: {}, options: { palette: FORGE, deg: 0, seed: 5 } };
export function create(o) {
  const C = fit(o.palette, 7), a = rad(o.deg), c = Math.cos(a), s = Math.sin(a), f = facing(o.deg); let t = 0;
  const feet = [-1, 1].map((k) => { const F = -4, R = 8 * k; return [F * c - R * s, (F * s + R * c) * 0.35]; }).sort((p, q) => p[1] - q[1]);
  const both = (p) => { const i = Math.min(6, Math.floor(t * 24 + 0.01)), n = [0.7, 1.15, 1.2, 1.1, 0.95, 0.8, 0.5][i]; for (const [k, [x, y]] of feet.entries()) jet(p, x - c * 1.5, y - AIR[i] + 1, A + c * 0.3, 21 * n, 5.6 * (0.8 + 0.2 * n), C, { heat: 7.4 - i * 0.28, seed: o.seed + i + k * 5, belly: 0.4, worn: i > 4 ? 0.35 : 0, light: 0.24 }); };
  return { update(dt) { t += dt; }, drawBack(p) { if (!f.away) both(p); }, draw(p) { if (f.away) both(p); } };
}
