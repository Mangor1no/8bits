// The snuffer swings his pole once round himself, and every light there goes out.
import { snuffs } from "./_brass.js";
const W = snuffs({ name: "Lights out", desc: "A ring of brass light with night right behind it; smoke rolls out under it.", R: 37, W: 16, seed: 67, size: [140, 120], origin: [70, 70] });
export const meta = W.meta, create = W.create;
