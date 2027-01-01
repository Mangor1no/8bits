// Somebody heavy comes, head down: the whole meadow flies up behind it.
import { track, EARTHY, DUSTY, SOIL, BLADES } from "./_beast.js";
const W = track({ name: "Charge", desc: "Dust rolls up high behind it, with clods and torn grass in it.", run: 0.62, life: 0.36, v: 310, wide: 8, big: 9, up: 20, fly: 40, palette: DUSTY, S: EARTHY, bits: [[SOIL.slice(0, 4), 3], [BLADES, 3]], seed: 116, size: [284, 250], origin: [142, 134] });
export const meta = W.meta, create = W.create;
