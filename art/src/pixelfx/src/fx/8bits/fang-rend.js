// Bloodlet: all the claw marks that he has left on it tear open together, two paws across each other.
import { mauled } from "./_fox.js";
const paw = (s, t0) => [-1, 0, 1].map((k) => [[s * (-24 + 13 * k), -27 + 4 * Math.abs(k)], [s * (17 + 13 * k), 24 - 5 * Math.abs(k)], k ? 6 : 8, t0 + 0.012 * (k + 1)]);
const W = mauled({ name: "Bloodlet", desc: "Six claw marks across each other tear open in fire.", marks: [...paw(1, 0), ...paw(-1, 0.06)], rays: 30, ring: 40, star: 18, fires: 11, close: 0.12, hold: 0.1, thins: 0.8, size: [152, 136], origin: [76, 86], duration: 0.66, seed: 93 });
export const meta = W.meta, create = W.create;
