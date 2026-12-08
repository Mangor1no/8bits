import * as base from "../fire/fire-breath.js";
import { wrap } from "./_wrap.js";
import { EMBER } from "./_pal.js";
const W = wrap(base, { palette: EMBER, name: "Titan breath", loop: true, dirs: 8 });
export const meta = W.meta, create = W.create;
