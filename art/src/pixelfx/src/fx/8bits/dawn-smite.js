import * as base from "../holy/smite.js";
import { wrap } from "./_wrap.js";
import { GOLD } from "./_pal.js";
const W = wrap(base, { palette: GOLD, name: "Dawn smite", duration: 1.6, cues: { hit: 0.5 }, opts: { stone: "#9a8a68" } });
export const meta = W.meta, create = W.create;
