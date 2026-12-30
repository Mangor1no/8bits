// And the third, with both sticks at once.
import { beat } from "./_drum.js";
const W = beat({ name: "Drum beat, both sticks", desc: "The same, wider and harder: the ground splits round him too.", R: 60, hard: 1, seed: 94 });
export const meta = W.meta, create = W.create;
