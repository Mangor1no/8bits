#!/usr/bin/env node
// Export the game's effects (src/fx/8bits) as sheets the preview page and the game play.
//
//   node tools/export.mjs                 every effect
//   node tools/export.mjs frost-comet     just these
//
// For each effect it writes, under art/sprites/fx/vfx/:
//   <name>-back.png   what goes behind characters (colour, straight alpha)
//   <name>-front.png  what goes in front of them
//   <name>-light.png  its light, to ADD on top of the finished scene (canvas 'lighter', additive blend)
// and art/sprites/fx/vfx.json: frame size, anchor, frame count, fps, directions, the grid, cues.
//
// Frames are trimmed to what the effect ever draws. Directional effects (meta.dirs = 8) are drawn facing right
// and rotated: one block of rows per direction, in DIRS8 order; one with meta.views draws each direction itself (o.deg). A file that starts with "_" or whose meta says
// export: false is a part for other effects, not exported on its own.

import { readdirSync, writeFileSync, mkdirSync, readFileSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { createFrame, clearFrame, createFx } from "../src/core/index.js";
import { encodePNG } from "./lib/png.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const SRC = join(HERE, "..", "src", "fx", "8bits");
const OUT = join(HERE, "..", "..", "..", "sprites", "fx");
const DIRS8 = ["right", "down-right", "down", "down-left", "left", "up-left", "up", "up-right"];
const DEG8 = [0, 45, 90, 135, 180, 225, 270, 315];
const MAX_W = 4096, LS = 2;

const want = process.argv.slice(2);
const names = readdirSync(SRC).filter((f) => f.endsWith(".js") && !f.startsWith("_")).map((f) => f.slice(0, -3)).filter((n) => !want.length || want.includes(n));
mkdirSync(join(OUT, "vfx"), { recursive: true });
const manifestPath = join(OUT, "vfx.json");
const manifest = existsSync(manifestPath) ? JSON.parse(readFileSync(manifestPath, "utf8")) : { effects: {} };

for (const name of names) {
  const mod = await import(pathToFileURL(join(SRC, name + ".js")).href);
  const meta = mod.meta;
  if (meta.export === false) { delete manifest.effects[name]; continue; }
  const t0 = Date.now();
  const [W, H] = meta.size, [OX, OY] = meta.origin, fps = meta.exportFps ?? 20;
  const n = Math.max(1, Math.round(meta.duration * fps) + (meta.loop ? 0 : 1));
  const dirs = meta.dirs === 8 ? 8 : 1;
  // a margin round the canvas, so rotated directions keep their corners
  const M = dirs > 1 && !meta.views ? Math.ceil(Math.max(W, H) * 0.25) : 0, FW = W + 2 * M, FH = H + 2 * M;
  const layers = { back: [], front: [], light: [] };
  let x0 = FW, y0 = FH, x1 = -1, y1 = -1;
  for (let d = 0; d < dirs; d++) {
    const inst = createFx(mod, { x: OX + M, y: OY + M, ...(meta.views ? { deg: DEG8[d] } : { angle: dirs > 1 ? (DEG8[d] * Math.PI) / 180 : 0 }) });
    const fb = createFrame(FW, FH), ff = createFrame(FW, FH);
    for (let i = 0; i < n; i++) {
      if (i > 0) inst.update(1 / fps);
      clearFrame(fb); clearFrame(ff);
      inst.draw(fb, "back");
      inst.draw(ff, "front");
      const back = rgba(fb.color), front = rgba(ff.color), light = lightOf(fb.light, ff.light);
      for (const [k, buf] of [["back", back], ["front", front], ["light", light]]) {
        layers[k].push(buf);
        for (let y = 0; y < FH; y++)
          for (let x = 0; x < FW; x++)
            if (buf[(y * FW + x) * 4 + 3] > 2) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
      }
    }
  }
  if (x1 < 0) { console.log(`${name}: draws nothing`); continue; }
  const w = x1 - x0 + 1, h = y1 - y0 + 1, cols = Math.max(1, Math.min(n, Math.floor(MAX_W / w))), rowsPerDir = Math.ceil(n / cols);
  const sheets = {};
  for (const k of ["back", "front", "light"]) {
    const frames = layers[k];
    if (!frames.some((b) => hasAny(b))) { sheets[k] = null; continue; }
    // light is soft: it is kept at half size (LS), averaged, and drawn back up smoothly
    const s = k === "light" ? LS : 1, lw = Math.ceil(w / s), lh = Math.ceil(h / s);
    const SW = cols * lw, SH = rowsPerDir * dirs * lh, out = new Uint8ClampedArray(SW * SH * 4);
    frames.forEach((b, idx) => {
      const d = Math.floor(idx / n), i = idx % n, cx = (i % cols) * lw, cy = (d * rowsPerDir + Math.floor(i / cols)) * lh;
      for (let y = 0; y < lh; y++)
        for (let x = 0; x < lw; x++) {
          const acc = [0, 0, 0, 0];
          let m = 0;
          for (let yy = 0; yy < s; yy++)
            for (let xx = 0; xx < s; xx++) {
              const sx = x * s + xx + x0, sy = y * s + yy + y0;
              if (sx > x1 || sy > y1) continue;
              const q = (sy * FW + sx) * 4, a = b[q + 3];
              for (let c = 0; c < 3; c++) acc[c] += b[q + c] * a;
              acc[3] += a; m++;
            }
          const o = ((cy + y) * SW + cx + x) * 4, A = acc[3];
          if (!A) continue;
          for (let c = 0; c < 3; c++) out[o + c] = acc[c] / A;
          out[o + 3] = A / m;
        }
    });
    const file = `vfx/${name}-${k}.png`;
    writeFileSync(join(OUT, file), encodePNG(SW, SH, out));
    sheets[k] = file;
  }
  manifest.effects[name] = {
    name: meta.name, frame: [w, h], anchor: [OX + M - x0, OY + M - y0], frames: n, fps, loop: !!meta.loop,
    duration: meta.duration, ...(meta.softEnd === false ? { soft_end: false } : {}), dirs: dirs > 1 ? DIRS8 : null, cols, rows_per_dir: rowsPerDir, sheets, light_scale: LS, cues: meta.cues ?? {},
    place: meta.place ?? "ground", desc: meta.desc,
  };
  console.log(`${name}: ${n} frames x ${dirs} dir, ${w}x${h}, ${((Date.now() - t0) / 1000).toFixed(1)} s`);
}
manifest.effects = Object.fromEntries(Object.entries(manifest.effects).filter(([k]) => existsSync(join(SRC, k + ".js"))).sort());
writeFileSync(manifestPath, JSON.stringify(manifest, null, 1) + "\n");

// colour buffer (0xAABBGGRR) to RGBA bytes, straight alpha
function rgba(C) {
  const out = new Uint8ClampedArray(C.length * 4);
  for (let i = 0; i < C.length; i++) {
    const c = C[i];
    out[i * 4] = c & 255; out[i * 4 + 1] = (c >>> 8) & 255; out[i * 4 + 2] = (c >>> 16) & 255; out[i * 4 + 3] = c >>> 24;
  }
  return out;
}
// both layers' light, summed, stored so that premultiplied it is the light itself: rgb = L / max, a = max
function lightOf(A, B) {
  const out = new Uint8ClampedArray(A.length * 4);
  for (let i = 0; i < A.length; i++) {
    const a = A[i], b = B[i];
    if (!a && !b) continue;
    const r = Math.min(255, (a & 255) + (b & 255)), g = Math.min(255, ((a >>> 8) & 255) + ((b >>> 8) & 255)), bl = Math.min(255, ((a >>> 16) & 255) + ((b >>> 16) & 255));
    const m = Math.max(r, g, bl);
    if (m < 3) continue;
    out[i * 4] = (r * 255) / m; out[i * 4 + 1] = (g * 255) / m; out[i * 4 + 2] = (bl * 255) / m; out[i * 4 + 3] = m;
  }
  return out;
}
function hasAny(b) { for (let i = 3; i < b.length; i += 4) if (b[i] > 2) return true; return false; }
