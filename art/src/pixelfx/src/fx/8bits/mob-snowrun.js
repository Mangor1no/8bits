// Where the frost wolf runs, it snows upwards.
import { track, SNOW, COLD } from "./_beast.js";
const W = track({ name: "Snow behind it", desc: "Powder jumps up behind the wolf and lies down again, with splinters of ice in it.", run: 0.42, v: 320, big: 6.8, up: 15, fly: 32, palette: COLD, S: SNOW, bits: [[["#5f80bc", "#c6e0f4", "#ffffff"], 3]], seed: 114, size: [248, 220], origin: [124, 118] });
export const meta = W.meta, create = W.create;
