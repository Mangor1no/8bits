// The first: a bolt leaves his crossbow.
import { shot, MOUTH } from "./_forge.js";
const W = shot({ name: "Bolt, shot", desc: "Fire jumps out of the front of his crossbow, sparks fly, his heels dig in.", mouth: MOUTH.shot, big: 1, seed: 3 });
export const meta = W.meta, create = W.create;
