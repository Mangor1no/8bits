// The fox of fox-fire at a gallop: it runs beside him as the Red Fox, and three of them go for his foes when Ashfang howls.
import { goes } from "./_foxes.js";
const W = goes({ name: "Fox, running", desc: "A fox of fire at full gallop, its tail and its back streaming.", action: "run", drawings: [0, 1, 2, 3, 4, 5], seconds: 0.42, fps: 28.5714, fast: 0.7, seed: 61 });
export const meta = W.meta, draw = W.draw;
