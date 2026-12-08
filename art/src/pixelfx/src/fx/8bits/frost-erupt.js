// Frost Quake's eruptions (Breaker): a small patch of floor bursting into ice spikes along a crack.
import { chain } from "../../core/index.js";
import * as area from "./frost-area.js";
import { ICE } from "./_pal.js";
export const meta = { name: "Frost erupt", desc: "A small patch of floor bursting into ice spikes.", tags: ["ice", "8bits"],
  size: [90, 90], origin: [45, 62], duration: 2.0, cues: { hit: 0.5 }, loop: false, fps: 30, bg: "ground", options: { seed: 7 } };
export const create = chain([{ fx: area, t: 0, palette: ICE, reach: 20, hit: 0.5 }]);
