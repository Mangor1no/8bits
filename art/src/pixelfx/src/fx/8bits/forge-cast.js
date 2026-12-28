// The Firebrand Bolt leaves his crossbow.
import { shot, MOUTH } from "./_forge.js";
const W = shot({ name: "Firebrand, shot", desc: "All the heat that he has wound up goes at once.", mouth: MOUTH.brand, big: 2.5, vents: 2, rings: 3, floor: 30, seed: 21, heels: 18, duration: 0.5, size: [232, 204], origin: [116, 124] });
export const meta = W.meta, create = W.create;
