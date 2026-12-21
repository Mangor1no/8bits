---
name: handdrawn-rig
description: How mobs and bosses are drawn and animated now - by hand in Pixelorama, rigged with the Skeletor extension. Covers the chibi proportions and palette rules, drawing parts and limb poses, the rig (group layers as bones, the Pose Layer), the animation timings (idle, run, attack, hurt), the .pxo files and the build. Use when drawing, redrawing or animating any creature, mob or boss, or touching art/handdrawn, art/src/handdrawn, lib/rig.py or lib/pxo.py.
---

# Hand-drawn creatures, rigged in Pixelorama

Since 2026-12-19 creature art is **drawn by hand**, every pixel placed by a decision, never built from shapes
in code (the rigs in `mob_drawn.py`, `boss_rig.py`, `mob_people.py` were rejected). Follow `pixel-perfect`.

## Files
- `art/handdrawn/<name>.pxo`: **the master**, a Pixelorama 1.2.4 project. Edit it in Pixelorama.
- `art/src/handdrawn/<name>.py`: the first pass, drawn as character grids (one character per pixel) with the
  animation timeline. It writes the `.pxo` once; after that it refuses unless given `--force`, which would
  throw away edits made in Pixelorama. Run it from `art/src`: `python3 -m handdrawn.gloom_wolf`.
- `art/src/lib/rig.py`: `Rig` and `Bone` (writes the layers, the bones, the Pose Layer), `posed_frames()`.
- `art/src/lib/pxo.py`: reads and writes `.pxo` (format notes in its docstring, from Pixelorama's source).
- `python3 build.py handdrawn`: reads every `.pxo` as posed and writes `art/previews/handdrawn/<name>.png`
  and `.gif` (each action facing down, right, left and up, the hero beside it for scale). A project named
  after a shadow kind (a key of `sprites/enemies/shadows.json`) is also exported to the game: tags
  `"<action> <view>"` (views `down`, `up`, `side` facing right) become `sprites/enemies/<kind>.png` and its
  entry. The diagonals use the side view, the left ones mirrored, and the anchor sits on the side view's idle
  feet. The baked deaths are kept, so re-bake them after (`scripts/art reprocess`, or `_deaths` for one kind).
- Pixelorama's own CLI exports the same frames (checked pixel for pixel):
  `/Volumes/Pixelorama/Pixelorama.app/Contents/MacOS/Pixelorama --headless -- <abs path>.pxo --export
  --spritesheet --output <abs path>.png`. It stays running afterwards, so kill it once the file is written.

## Skeletor (github.com/Variable-Interactive/Skeletor, v0.19, MIT)
Installed as `~/Library/Application Support/Pixelorama/extensions/Skeletor.pck`; enable it once in
Edit > Preferences > Extensions. In a project:
- every **group layer is a bone**; a group inside a group is a child bone and follows its parent;
- a pixel layer is moved by its own group's bone, so every art layer sits in a group (`<bone> art`);
- **select the Pose Layer** to pose: the art groups hide, the posed frame shows, the Skeleton tool is picked.
  Big circle: drag to move the part, Ctrl+drag to move the pivot. Small circle: drag to rotate. Select any art
  layer to go back to drawing.
- Each frame's bones are saved on its Pose Layer cel (metadata `SkeletorSkeleton`); `start_point` is the
  part's displacement in whole pixels, its parent's included. Our projects open in pose mode.
- Tweening (in-betweens from a start frame to the current one) exists, but it rotates and slides pixels,
  so treat its frames as a sketch to redraw, never ship them.

**Our rule: bones only move parts by whole pixels.** Rotating pixel art in software (cleanEdge, OmniScale)
smears it. Each limb pose is drawn by hand and swapped per frame; the bones carry the bob, lunge, lag
and recoil. A rotated limb is a sketch to redraw.

## Style (the bar: CraftPix hunt-animals fox, `art/vendor/craftpix/hunt-animals`; Stardew's care per view)
- **Read as the animal first**: a natural silhouette (the gloom wolf: a sloping neck carrying the head high, a
  deep chest, a tucked belly, a low bushy tail), short legs with dark socks. Fox is 29 × 21 in 32 px; the
  gloom wolf is ~44 × 28 in a 56 px cell (room for the lunge).
- **Colour blocks, not one ramp**: like the fox's orange coat, white chest and dark socks, give each creature
  a pattern (the wolf: a dark saddle, a pale smoke mask on the muzzle and cheeks, a pale ruff and belly).
  Purple on purple read as mud next to the fox.
- **Break every area into clusters** of 3-4 tones with fur marks (haunch and shoulder lit as round forms),
  never horizontal bands of one tone.
- **Coloured outline** (dark plum/maroon, never black), all round the silhouette *and* between the parts
  (between legs, under the jaw).
- **A 6-tone hue-shifted ramp** for the main material (shade towards blue, light towards pink/yellow),
  3–4 tones for each second material (ruff, socks), lit from the top left.
- **Big readable eyes**: at least 2 × 2 with a glint. Expressions per head drawing (rest, bite, hurt).
- Small details: fur tufts on edges, creases at the thigh and shoulder, claws, fangs.
- Draw the far limbs one step darker (`FAR` map), placed so near and far legs never merge.
- Check every drawing at 1×, 3× and 24× (scratch viewer); judge it next to the fox and the hero.

## Animation (Slynyrd's Pixelblog 55/56/22, quadruped walk rules)
- **Directions**: draw 5 (front, back, side, two three-quarters) and mirror the other 3. Pilot the side view
  first. Draw the diagonals last, after the main views are settled. Flip a view only where the creature is
  symmetrical. To check the rotation, play every direction in a circle; that shows errors stills hide.
- **Keep each limb's thickness and length the same** in every frame and view. One pixel changes the read.
- **Idle** 4 frames ~180 ms: the chest sinks 1 px, the head lags a frame, the tail sways. Hold the
  extremes longer. Even timing looks robotic.
- **Run** 6 frames ~80–100 ms: one stride drops 1 px, holds, then rises on the pass. The head follows a
  frame late. A quadruped trots in **diagonal pairs** (near fore + far hind), half a cycle apart. At
  contact the front leg reaches while the back pair pushes. The cycle must be symmetrical or it limps.
- **Attack** (Slynyrd's sword timing 100/50/50/50/100/50 ms): anticipation (crouch back, head low, held
  two frames), a fast lunge (no smear on the anticipation or recover frames), follow-through that goes
  about 1 px further and holds, then recover. The game plays one time per frame, so hold a frame by
  repeating it.
- **Hurt** 4 frames ~70 ms: jolt back 2 px (the feet slide too, as knockback), eyes squeezed shut, ears
  pinned, then ease back.
- Deaths: the game plays the baked knockdown/dissolve (`enemy-deaths`). A drawn death is optional.
- **Keep everything inside the cell**, the lunge included. Check the bbox of every posed frame.

## Every frame drawn whole
Sliding the same drawings about by whole pixels looked mechanical (the first pilot). Each frame needs its own
drawings: the legs bend at the wrist or hock (plant, reach, reach high, push, tuck; stand, extend, extend
high, under, tuck), the body stretches (the rump back) or arches (the rump in, the back up), the tail has a
pose per moment (hanging, sway, streaming, whipped up, swung down), the head an expression (rest, ear
flick, ears back, bite, hurt). Planted paws stay on the ground row whatever the body does; each leg has a
hidden top row so it stays in the body as the body lifts. The run is a gallop: extended, front lands, front
pushes, collected, hind pushes, reach.

## Reworking a hand-drawn base (gloom-wolf v3, 2026-12-21)
After two from-scratch drafts fell short, the user chose to rework a professional base instead: the CraftPix
fox. `src/handdrawn/gloom_wolf.py` maps the fox's colours onto the wolf's palette by role (coat by brightness
onto the violet ramp, white fur onto smoke, socks, outline to plum, the white fur's outline to slate; each
sheet separately, because the hurt and death sheets are tinted red). It adds marks on their own layer (ember
eyes found with `craftpix_shadows.find_eyes`, a saddle) and draws an attack the pack lacks (a crouch, a lunge
with open jaws painted by hand, a held snap, the recovery). The pack's left view is an exact mirror of its
right, and the `Run` sheet has its two side rows swapped, so the side facing right is found by its eye.
Layers in the `.pxo`: `fox base` and `wolf` (draw edits on `wolf`).

## Pipeline per creature
1. Design the side view as parts (head, torso, tail, near and far legs). Leave the edges of a joint open
   where another part covers it.
2. Draw each limb's poses (plant, reach, push, lift), each head expression and each tail pose.
3. Write the timeline (`pose(...)` per frame), then build the `.pxo`, the previews and the GIF.
4. **Show the user and get their verdict before drawing more** (pilot rule).
5. From then on, edit in Pixelorama. Rebuild the previews (and later the sheets) from the `.pxo`.

## Status
- 2026-12-19: pilot `gloom-wolf` v1 (chibi, flat bands, parts sliding) judged "not that good". v2 redrawn:
  the keyframe was approved, then idle 4, a run of 6 (a gallop), attack 8 and hurt 4, every frame drawn whole.
  Judged "got improvement but still bad".
- 2026-12-21: v3 reworked from the CraftPix fox (above), with idle, run, attack, hurt and death in the down,
  up and side views, now in the game (cell 44, anchor 22,34, deaths re-baked). Waiting for the user's verdict.
