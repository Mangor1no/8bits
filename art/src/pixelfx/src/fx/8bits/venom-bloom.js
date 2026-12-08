import * as base from "../nature/healing-bloom.js";
import { wrap } from "./_wrap.js";
import { VENOM } from "./_pal.js";
const W = wrap(base, { palette: VENOM, name: "Venom bloom", duration: 2.2, opts: { petal: ["#3a1450", "#6a2a8a", "#9a4ac0", "#c88aea"], heart: ["#5a6a10", "#9ac020", "#d8f04a", "#f8ffb0"] } });
export const meta = W.meta, create = W.create;
