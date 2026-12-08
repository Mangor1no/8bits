// Frost Comet (Mage Art II): a frost sigil marks the ground, an ice comet streaks down onto it and the landing
// freezes a whole area of floor (top-down): crystals, rings, shards, snow, a slow melt.
import { chain } from "../../core/index.js";
import * as meteor from "../fire/meteor.js";
import * as area from "./frost-area.js";

export const ICE = ["#151a3d", "#212f6b", "#2c58aa", "#3a8bd8", "#62c8f4", "#a6ecff", "#dcfbff", "#f4feff", "#ffffff"];
export const meta = {
  name: "Frost comet",
  desc: "A frost sigil marks the ground, an ice comet streaks down onto it and the landing freezes a whole area.",
  tags: ["ice", "meteor", "impact", "aoe", "spell", "one-shot"],
  size: [240, 220], origin: [120, 170], duration: 4.2, loop: false, fps: 30, bg: "ground",
  cues: { hit: 0.62 },
  options: { seed: 3 },
};
export const create = chain([
  { fx: area, t: 0, reach: 58 },   // 3.5 tiles: the Art's area_tiles
  { fx: meteor, t: 0, until: 0.66, palette: ICE, stone: "#6a8ab0", rock: ["#0e1a2e", "#22406a", "#4a7ab0", "#a6dcff"] },
]);
