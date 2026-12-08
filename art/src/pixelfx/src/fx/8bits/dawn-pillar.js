import * as base from "../holy/holy-pillar.js";
import { wrap } from "./_wrap.js";
import { GOLD } from "./_pal.js";
const W = wrap(base, { palette: GOLD, name: "Dawn pillar", duration: 2.4 });
export const meta = W.meta, create = W.create;
