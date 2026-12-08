import * as base from "../impacts/blunt-hit.js";
import { wrap } from "./_wrap.js";
import { ICE } from "./_pal.js";
const W = wrap(base, { palette: ICE, name: "Smash hit", duration: 0.8, opts: { dust: "#c8d8e8", clod: "#6a8ab0", warm: "#dcfbff" } });
export const meta = W.meta, create = W.create;
