// The dusk fox goes so fast that the fire at the tips of its two tails is left behind.
import { track } from "./_beast.js";
const BLAZE = ["#4a1830", "#6e2238", "#a83236", "#dc5a2c", "#ff9638", "#ffd792", "#fffaec"];
const GLOW = ["#6e2238", "#a83236", "#dc5a2c", "#ff9638", "#ffc860"];                                     // it burns down, and is gone: no lumps are left
const W = track({ name: "Fire off its tails", desc: "Two licks of fire stretch out behind the fox, burn down to nothing, and sparks jump out.", run: 0.3, life: 0.26, v: 430, wide: 9, twin: true, dies: true, big: 5.4, every: 0.011, palette: BLAZE, S: GLOW, heat: 7, up: 7, bits: [[["#ff9650", "#ffd792", "#fffaec"], 4]], seed: 115, size: [264, 232], origin: [132, 124] });
export const meta = W.meta, create = W.create;
