// The Tempest's cloud, the far bank of it: one piece, 270 px wide, that goes on where it ends. The page lays it side by side along the top of the field and lets it drift.
import { bank } from "./_cloud.js";
const W = bank({ name: "Storm cloud, far", lobes: [[14, 20, 26, 19], [52, 26, 31, 23], [96, 18, 23, 18], [128, 27, 28, 24], [171, 21, 27, 20], [206, 29, 23, 22], [243, 22, 28, 21], [74, 37, 15, 11], [150, 41, 14, 10], [226, 43, 16, 11], [30, 38, 13, 9], [110, 44, 9, 7], [190, 45, 9, 7]], tones: ["#1a0f40", "#24154f", "#301c66", "#432a8c", "#5f3fc0"], base: 16, seed: 3 });
export const meta = W.meta, draw = W.draw, drawBack = W.drawBack;
