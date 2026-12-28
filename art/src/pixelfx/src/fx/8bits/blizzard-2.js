import { storm } from "./_storm.js";
const S = storm({ name: "Blizzard 2", size: 38, seed: 26 });
export const meta = S.meta, draw = S.draw, drawBack = S.drawBack;
