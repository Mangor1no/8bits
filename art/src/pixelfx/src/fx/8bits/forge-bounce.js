// The Bouncing Bomb, each time it comes down.
import { blast } from "./_forge.js";
const W = blast({ name: "Bomb, bounced", desc: "Fire shoots out flat over the ground.", r: 14, high: 0.8, up: 7, n: 8, reach: 30, floor: 32, iron: 3, rays: 6, sparks: 14, life: 0.5, seed: 26, size: [120, 104], origin: [60, 66] });
export const meta = W.meta, create = W.create;
