// The Tempest's cloud, the near bank of it: one piece, 270 px wide, that goes on where it ends. The page lays it side by side along the top of the field and lets it drift.
import { bank } from "./_cloud.js";
const W = bank({ name: "Storm cloud, near", lobes: [[34, 12, 33, 17], [88, 15, 26, 18], [122, 9, 23, 16], [164, 14, 36, 20], [214, 11, 25, 17], [252, 15, 27, 19], [58, 24, 17, 13], [104, 25, 13, 10], [186, 27, 19, 13], [142, 27, 14, 11], [233, 27, 15, 11], [8, 23, 15, 11], [74, 33, 9, 7], [201, 37, 10, 7], [24, 31, 9, 6], [158, 35, 8, 6]], tones: ["#0b0520", "#12082e", "#1c0e44", "#2c1866", "#4a2a9e", "#8a5af0"], base: 9, seed: 8 });
export const meta = W.meta, draw = W.draw, drawBack = W.drawBack;
