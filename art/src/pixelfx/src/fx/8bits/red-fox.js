import * as base from "../shadow/shadow-flames.js";
import { wrap } from "./_wrap.js";
import { BLOOD } from "./_pal.js";
const W = wrap(base, { palette: BLOOD, name: "Red fox", loop: true });
export const meta = W.meta, create = W.create;
