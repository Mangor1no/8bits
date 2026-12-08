import * as base from "../ice/blizzard-vortex.js";
import { wrap } from "./_wrap.js";
import { ICE } from "./_pal.js";
const W = wrap(base, { palette: ICE, name: "Blizzard", loop: true });
export const meta = W.meta, create = W.create;
