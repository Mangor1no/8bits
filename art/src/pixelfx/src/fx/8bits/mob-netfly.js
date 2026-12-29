// The net wraith has let go of his net: it opens as it flies.
import { net, fit, ease, SEA } from "./_sea.js";
export const meta = { name: "Net in the air", desc: "A bundle of net that opens to a dome with corks round its rim, turning.", tags: ["8bits"], size: [84, 64], origin: [42, 36], duration: 0.5, softEnd: false, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: SEA, seed: 70 } };
export function create(o) { let t = 0; return { update(dt) { t += dt; }, draw(p) { const u = Math.min(1, t / 0.46); net(p, 0, 0, 7 + 24 * ease.outCubic(u), -0.7 - 3.2 * u, 13 - 5 * u, { step: 4.4 + 2.6 * u, floats: 11, seed: o.seed }); } }; }
