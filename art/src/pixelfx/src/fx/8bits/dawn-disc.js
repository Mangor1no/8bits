import * as base from "../projectiles/energy-disc.js";
import { wrap } from "./_wrap.js";
import { GOLD } from "./_pal.js";
const W = wrap(base, { palette: GOLD, name: "Dawn disc", loop: true, dirs: 8, opts: { size: 11, teeth: 10 } });
export const meta = W.meta, create = W.create;
