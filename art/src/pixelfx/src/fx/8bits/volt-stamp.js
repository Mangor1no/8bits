// The third, at his own feet: the foot of his staff comes down, and it goes out from there over the ground.
import { risen } from "./_volt.js";
const W = risen({ name: "Staff stamped", desc: "A ring runs out from the foot of his staff, lightning with it.", r: 13, high: 9, mid: 0.1, bolts: 7, big: 0.7, floor: 34, rune: 0, splash: 31, sparks: 12, star: 0, chinks: 6, seed: 17, duration: 0.46, size: [116, 84], origin: [58, 46] });
export const meta = W.meta;
export function create(o) { const fx = W.create(o); return { update: fx.update, drawBack(p) { const glow = p.glow; p.glow = (x, y, r, c, a) => glow.call(p, x, y, r, c, a * 0.45); fx.drawBack(p); fx.draw(p); p.glow = glow; }, draw() {} }; }          // (all of it lies under him)
