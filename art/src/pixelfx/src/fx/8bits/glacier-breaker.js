// Glacier Breaker (Breaker full charge): he lands and the floor round him freezes into a ring of ice spikes.
import { chain } from "../../core/index.js";
import * as area from "./frost-area.js";
import { ICE } from "./_pal.js";
export const meta = { name: "Glacier breaker", desc: "A ring of floor round the landing freezes into ice spikes.", tags: ["ice", "8bits"],
  size: [130, 100], origin: [65, 66], duration: 1.6, loop: false, fps: 30, bg: "ground", options: { seed: 11 } };
export const create = chain([{ fx: area, t: 0, palette: ICE, reach: 34, hit: 0 }]);
