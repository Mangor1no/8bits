// The Shadow Step's way over the ground: a streak of shadow with embers in it. (48 px; it stays where he set off)
import { trail, SHADE } from "./_fox.js";
const W = trail({ name: "Shadow Step, its way", desc: "A streak of shadow over the ground, and embers in it.", size: [172, 156], origin: [86, 92], far: 46, gone: 0.17, big: 0.8, duration: 0.55, palette: SHADE, seed: 72 });
export const meta = W.meta, create = W.create;
