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

## Two-bone legs (gloomhound, 2026-12-22): the way to draw a new creature
`src/handdrawn/gloomhound.py` is the template for a creature drawn from scratch:
- **Draw one standing keyframe first** and get it right beside the hero and a CraftPix animal before any motion.
- **Each leg is two bones** (thigh > shank, arm > foreleg). Each segment is drawn at 3-4 angles (stand, fwd, back,
  tuck) and records its joints, so segments combine freely, limbs keep their length, the child follows its parent.
- **A leg's third value plants it**: 0 locks the paw to the ground row, None lets it hang from its joints. `pose()`
  refuses a planted leg whose two bones come apart by even 1 px: pick another drawing or move the body.
- **The torso has three drawings**: stand, stretched, gathered, each with its own hips, shoulders and neck.
- Smoke (mane, tail) is a mass with tongues in 5 tones, drawn separately at rest and streaming, never stripes.
- No outline where a limb joins the body; use the soft crease `O`. Fill the throat, or it gapes as the head lifts.
- `Rig.frame` takes an optional angle per part, so Skeletor's handles point along each frame's drawing.
- **The other views** are in `src/handdrawn/gloomhound_views.py`: down, up, down-side, up-side (the left ones mirrored),
  a project each (`gloomhound-<view>.pxo`), because the layer order changes per view. Seen end-on a leg is one bone
  (stand, lift, reach). Mane and tail flicker by mirroring the drawing. `pose()` refuses a leg that leaves the body.
- **A tail is one tail in every view** (the user's note, 2026-12-22): the same carriage, length and flame, laid on the
  ground plane (side: back; from behind: down the picture; diagonals: down or up and out), and the side view's drawing
  name per frame drives them all (`TAIL_BEAT`). Never a limp tail in one view and a raised one in another.
- **Hind legs from the front** sit in shade behind the forelegs, mirrored left and right, growing out of the body with
  no outline across the top. Lit or outlined on their own they read as lumps.
- **The face is one face in every view**: draw the profile against the front view (`faces` side by side): the same skull
  height, eye row, heavy brow, muzzle depth and nose size. A long thin muzzle without a brow reads as another animal,
  and a far folded ear must lie on the skull, not stand off the brow (it reads as a horn or a quiff).
- **The side view is where a quadruped goes wrong** (the first one was judged "really bad", 2026-12-22; redrawn the same
  day). Build it like the three-quarter view, not like a tube: a short body, high at the withers and falling to the rump,
  a deep chest and a tucked belly; the head carried above the back on a neck; the mane a ring round the head and neck
  (never a crest along the spine: it reads as a wing); a clear step from brow to muzzle; chunky paws, the same
  thickness at every angle. A folded ear grows out of the skull with no outline at its base.
- **A mane is a ring rooted on the neck in every view, and a diagonal needs its own drawing of it.** The back diagonal first
  reused the back view's symmetrical fan, which sat on the shoulders like a shell and hid half the head (the user's note,
  2026-12-22). There: rooted behind the skull, streaming back and down over the shoulders, the head in front of it with
  a few tufts of the near fur over the back of the skull, so it is not a ball on a cushion. Its flicker is a second
  drawing, not a mirror. Keep the top of the head at the same row as in the side and back views.
- **From straight behind** the mane is two drawings: the crest (the front view's, over the crown, behind the head) and
  locks parting at the nape and sweeping out and down over the back. Straight spikes from one point read as a star, and
  chevrons as feathers. Leave the dark back showing between the mane and the tail.
- **The diagonals need their own stride**: a hind leg pushed out behind, a foreleg reaching ahead (`JOINT_X` says where
  such a leg hangs from). A leg that only gets shorter reads as a stub.
- **Check motion against real footage** (2026-12-22): Muybridge's *Animal Locomotion* plates 707-710 are galloping dogs
  (public domain, e.g. Wellcome Collection `B20133856`). The gallop needs a true leap (hind legs trailing almost flat,
  forelegs reaching, belly tucked: torso `leap`, legs `trail` and `reach`) and a true bunch (back arched, hind paws passing
  the forelegs: torso `bunch`). On the diagonals the body stretches and bunches too (`spread` in `pose()`), not just the legs.
- **The whole body howls** (compared with the LPC wolf): the rump sinks, the back slopes, the chest lifts (torso `howl`, `sit` in
  the other views). A head tipped back on a level body looks stuck on.
- **A gallop seen end-on** lives in the size and place of the paws: forelegs folded under the chest while the hind ones
  swing forward outside them, then big paws reaching at us; from behind, the pads of the legs kicked out, then short legs
  under the body. The head and mane roll 1 px from side to side. Mirror a big turned-out paw for the other side.
- **Before shipping, check every frame** for: loose pixels; see-through specks of 1-3 px between parts (`Rig.seal` closes
  them); the head's top row, within 4 px across the views; and a ring of all 8 directions per action, side by side.
- **The mane and collar follow the head half the way** (`pose()` splits `nod`), and the gallop and lunge carry the head
  low and forward. Check every view side by side at the same zoom before animating, then every posed frame for gaps.
- **A boss's projects feed the game through `boss_assets.py`** (`handdrawn_assets.boss_frames`); the hit must fall on
  the attack's middle frame. Re-bake its dissolve afterwards (`reprocess._deaths`).
- Status 2026-12-22: all 8 directions in the game (idle 4, run 6, attack 8, howl 7), tests pass, Pixelorama exports
  every frame alike. Skeletor's handles are unchecked on screen (the extension was not enabled).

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
