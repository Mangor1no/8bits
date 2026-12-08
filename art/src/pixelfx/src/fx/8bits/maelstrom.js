import * as base from "../water/whirlpool.js";
import { wrap } from "./_wrap.js";
import { TIDE } from "./_pal.js";
const W = wrap(base, { palette: TIDE, name: "Maelstrom", loop: true });
export const meta = W.meta, create = W.create;
