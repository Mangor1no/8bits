// The Red Fox at the throat of whoever he hits: it gathers itself, springs with its mouth open, bites, lands. (Where it is, the page says: this is only the fox.)
import { goes } from "./_foxes.js";
const b = (i) => ["bite", i];
const W = goes({ name: "Fox, biting", desc: "A fox of fire springs, bites and lands.", drawings: [b(0), b(1), b(1), b(1), b(2), b(2), b(2), b(3), b(3), b(3)], seconds: 1 / 3, fps: 30, fast: 0.8, embers: 9, size: [132, 112], origin: [66, 70], beats: 10, seed: 65, once: true });
export const meta = W.meta, draw = W.draw;
