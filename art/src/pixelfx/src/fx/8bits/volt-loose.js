// The first: a bolt leaves the head of his staff.
import { fling, MOUTH } from "./_volt.js";
const W = fling({ name: "Bolt, flung", desc: "A star of lightning flashes at the head of his staff, arcs reach out ahead of it.", mouth: MOUTH.shot, big: 0.9, arcs: 3, reach: 19, seed: 3 });
export const meta = W.meta, create = W.create;
