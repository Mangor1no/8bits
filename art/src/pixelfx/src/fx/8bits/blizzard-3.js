import { storm } from "./_storm.js";
const S = storm({ name: "Blizzard 3", size: 48, seed: 39 });
export const meta = S.meta, draw = S.draw, drawBack = S.drawBack;
