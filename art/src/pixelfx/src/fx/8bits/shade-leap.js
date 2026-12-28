// The Shadow Step: what goes over the ground there is his shadow, and it has the shape of a fox.
import { goes } from "./_foxes.js";
const W = goes({ name: "Shadow fox, leaping", desc: "The same fox as a shadow: plum-black, with embers for eyes.", drawings: [["run", 5], ["run", 0], ["bite", 1], ["run", 0]], seconds: 0.2, fps: 30, fast: 1.3, night: true, size: [132, 112], origin: [66, 70], beats: 6, seed: 64 });
export const meta = W.meta, draw = W.draw;
