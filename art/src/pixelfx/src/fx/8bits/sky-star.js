// Starshot, the end of the Archer's combo: starlight comes to the point of his arrow as he draws, and he lets a star go.
import { loose, MOUTH } from "./_stars.js";
const TIPS = { 0: [[17, -7], [13, -9], [11, -10], [11, -10]], 45: [[10, -1], [6, -4], [5, -5], [5, -5]], 90: [[-3, 3], [-5, -2], [-5, -3], [-5, -3]], 135: [[-12, 0], [-11, -4], [-10, -5], [-10, -5]], 180: [[-18, -8], [-14, -11], [-13, -12], [-13, -12]], 225: [[-13, -17], [-11, -20], [-9, -19], [-9, -19]], 270: [[8, -23], [10, -24], [9, -24], [9, -24]], 315: [[13, -16], [12, -19], [10, -19], [10, -19]] };
const W = loose({ name: "Starshot, loosed", desc: "Small stars stream in to the point of his arrow until it shines. Then he lets go: a great star, two rings that it flies through, and the string throws light back behind him.",
  mouth: MOUTH.shot, tips: TIPS, big: 1.6, rings: 2, lets: 0.28, blast: 18, floor: 26, duration: 0.76, size: [156, 136], origin: [78, 82], seed: 7 });
export const meta = W.meta, create = W.create;
