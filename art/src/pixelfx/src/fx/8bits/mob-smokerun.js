// The gloom wolf runs, and comes apart at the back: smoke stays behind it.
import { track, DUSK } from "./_beast.js";
const HAZE = ["#33244f", "#54407e", "#8069b0", "#ae9bd6", "#dacff0"];                                   // as its tail is: smoke with light on it, or what lies there is coal
const W = track({ name: "Smoke behind it", desc: "Violet smoke stays where the wolf ran, and a few embers in it.", run: 0.42, v: 320, big: 7, up: 14, palette: DUSK, S: HAZE, bits: [[["#dc5a78", "#ff9650", "#ffd792"], 2]], seed: 113, size: [248, 220], origin: [124, 118] });
export const meta = W.meta, create = W.create;
