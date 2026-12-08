import * as base from "../nature/poison-cloud.js";
import { wrap } from "./_wrap.js";
import { VENOM } from "./_pal.js";
const W = wrap(base, { palette: VENOM, name: "Venom cloud", loop: true, opts: { spread: 0.45 } });
export const meta = W.meta, create = W.create;
