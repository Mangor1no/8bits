import { storm } from "./_storm.js";
const S = storm({ name: "Blizzard 1", size: 28, seed: 13 });
export const meta = S.meta, draw = S.draw, drawBack = S.drawBack;
