// Fox Step: for as long as he is under way, he is the fox.
import { goes } from "./_foxes.js";
const W = goes({ name: "Fox, leaping", desc: "A fox of fire at full stretch in the air; all of its fire streams behind it.", drawings: [["run", 5], ["run", 0], ["bite", 1], ["run", 0]], seconds: 0.2, fps: 30, fast: 1.5, embers: 10, size: [132, 112], origin: [66, 70], beats: 6, seed: 63 });
export const meta = W.meta, draw = W.draw;
