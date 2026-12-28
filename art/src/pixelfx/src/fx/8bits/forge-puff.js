// The Forge Titan at work: a puff of smoke out of a chimney, with its fire on it from below. (One chimney at a time: two at once are a pair of feelers on his head.)
import { mass, fit, smooth, FORGE } from "./_forge.js";
export const meta = { name: "A puff", desc: "It comes out hot, swells as it rises, leans with the wind and tears.", tags: ["smoke", "8bits"], size: [64, 76], origin: [22, 66], duration: 0.84, loop: false, softEnd: false, fps: 30, exportFps: 12, bg: "ground", cues: {}, options: { palette: FORGE, seed: 3 } };
const SMOKE = fit(["#36263f", "#4c3650", "#694b5f", "#8b6670", "#d8935f"], 5), LOBES = [[0, 0, 6.4, 10, 26], [2, 0.03, 7.4, 16, 21], [-2, 0.05, 6.6, 5, 32], [1, 0.09, 7, 20, 15], [-1, 0.12, 5.6, 11, 36]];
export function draw(p, t, o) {
  const live = []; for (const [x, t0, r, lean, up] of LOBES) { const u = (t + 0.05 - t0) / 0.72; if (u < 0 || u >= 1) continue; live.push({ x: x + lean * u * u, y: 1 - up * (1 - (1 - u) ** 1.7) - r * 0.4, R: r * (0.5 + 0.8 * u), w: 1 - smooth(0.36, 1, u) * 0.95, heat: 4.4 - u * 17 }); }
  mass(p, live, t, fit(o.palette, 7), { seed: o.seed, S: SMOKE, up: 1, thin: 0.1, flow: 26, wild: 1.6 });
}
