// He holds the attack: a red-hot cog is laid under him, tooth by tooth, and a small one beside it.
import { cog, fit, clamp, ease, FORGE } from "./_forge.js";
import { BIG, SMALL } from "./forge-gather.js";
export const meta = { name: "Cogs, forged", desc: "Their teeth spring out.", tags: ["charge", "fire", "8bits"], size: [100, 76], origin: [46, 38], duration: 0.3, loop: false, softEnd: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: FORGE } };
export function drawBack(p, t, o) { const u = clamp((t + 0.03) / 0.3), C = fit(o.palette, 7), k = ease.outBack(u, 2); cog(p, ...BIG(k), -(1 - u) * 6, C, { out: k, heat: 6 - u * 2.2, arms: 4 }); if (u > 0.3) { const v = ease.outBack(clamp((u - 0.3) / 0.7), 2); cog(p, ...SMALL(v), (1 - u) * 6, C, { out: v, heat: 6 - u * 2, arms: 3 }); } }
export function draw() {}
