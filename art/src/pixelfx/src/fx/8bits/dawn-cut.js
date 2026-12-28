// The Knight's first blow: from his right shoulder across to his left hip.
import { cut, round, DAWN } from "./_lio.js";
const W = cut({
  name: "Dawn cut", desc: "The light in his blade hangs in the air behind it: a broad crescent, white at the edge, gold behind, that breaks up into lines and sparks.", palette: DAWN, deep: true,
  arcs: (deg, C) => [round(deg, { from: 104, to: -84, R: 34, W: 13, t0: -0.007, hot: 0.3, ramp: C, tilt: 0.16, lines: [[5, 0.3, 0.92, 0.05], [9.5, 0.45, 0.98], [14, 0.4, 0.86, 0.03]] })],
});
export const meta = W.meta, create = W.create;
