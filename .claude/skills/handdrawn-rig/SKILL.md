---
name: handdrawn-rig
description: How the hero, mobs and bosses are drawn and animated now - shapes placed by hand with the pen tool, posed by one skeleton for every direction, rigged in Pixelorama with the Skeletor extension. Covers the user's five animation rules (12 fps, plan with shapes and paths, few frames with smears, anticipation and secondary motion, overshoot), the palette rules, the rig, the .pxo files, the build and how the game plays them. Use when drawing, redrawing or animating the hero, any creature, mob or boss, or touching art/handdrawn, art/src/handdrawn, lib/pen.py, lib/rig.py or lib/pxo.py.
---

# Hand-drawn creatures, rigged in Pixelorama

Since 2026-12-19 creature art is **drawn by hand**, every shape placed by a decision, never assembled from ready-made
primitives (the rigs in `mob_drawn.py`, `boss_rig.py`, `mob_people.py` were rejected). Follow `pixel-perfect`.

## Files
- `art/handdrawn/<name>.pxo`: **the master**, a Pixelorama 1.2.4 project. Edit it in Pixelorama.
- `art/src/handdrawn/<name>.py`: the first pass and the animation timeline. It writes the `.pxo` once; after that it
  refuses unless given `--force`, which would throw away edits made in Pixelorama (check `git diff` on the `.pxo`
  first). Run it from `art/src`: `python3 -m handdrawn.gloomhound`.
- `art/src/lib/pen.py` + `art/src/handdrawn/hound/`: the pen and the skeleton the Gloomhound is drawn with (below).
- `art/src/lib/rig.py`: `Rig` and `Bone` (writes the layers, the bones, the Pose Layer), `posed_frames()`.
- `art/src/lib/pxo.py`: reads and writes `.pxo` (format notes in its docstring, from Pixelorama's source).
- `python3 build.py handdrawn`: reads every `.pxo` as posed and writes `art/previews/handdrawn/<name>.png`
  and `.gif` (each action facing down, right, left and up, the hero beside it for scale). A project named
  after a shadow kind (a key of `sprites/enemies/shadows.json`) is also exported to the game: tags
  `"<action> <view>"` (views `down`, `up`, `side` facing right) become `sprites/enemies/<kind>.png` and its
  entry. The diagonals use the side view, the left ones mirrored (unless they are drawn: "One in armour"), and the anchor sits on the side view's idle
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
- **Parts hang from the bone they belong to** (`gloomhound.HANGS`): the ear and the eyes' streak from the head, the bell and the
  loose end from the collar, all of them from the neck. Side by side under the neck they were left behind when the head was dragged.
  A bone is a group of layers, so it can only hold parts that lie next to each other in the drawing order: in the two back views the
  body lies between the neck and the head, so there they are moved one by one.
- **A part that isn't drawn in a frame still has a handle**, and it lay on the drawn one: dragging took hold of the empty collar.
  Such handles now wait in a row at the canvas's top left (`ASIDE`). Drag one to its place before drawing that part in the frame.
- **To try the handles without the user's Pixelorama** run it in the `kotl-godot` image under `xvfb-run`, with a HOME of its own:
  `godot --main-pack Pixelorama.pck --rendering-driver opengl3 -- <project>.pxo`, `Skeletor.pck` in its `extensions/`, and in its
  `config.ini` `startup=false` and, under `[extensions]`, `Skeletor=true`. A second small extension moves the mouse. The tools read the
  real pointer, so it needs `Input.warp_mouse` as well as the events. A run that was cut off leaves `.running` behind, and the next
  start switches every extension off: delete that file and set them to true again.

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
- Draw the far limbs one step darker (`FAR` map), placed so near and far legs never merge. One step, not two: two left black
  blocks with no hock and no toes. Their claws are dimmer too, or a hind paw looks as near as a forepaw.
- Check every drawing at 1×, 3× and 24× (scratch viewer); judge it next to the fox and the hero.

## Animation: the user's five rules (2026-12-22)
1. **12 fps.** A drawing on ones is 83 ms, on twos 167 ms: a breath and a build-up on twos, the action on ones. A walk is
   slow but stays on ones, because the ground moves under its planted paws.
2. **Plan with shapes and paths before drawing**: `python3 -m handdrawn.gloomhound --plan` draws every action as its
   body masses and the arcs that the head, paws and tail travel (a swinging tail from behind too). Look for a part whose
   dots lie in one heap while the rest travels: it is dead.
3. **Few frames, with smears.** The gallop and the bite are 6 drawings. A smear is one *drawing* stretched along its path
   (longer and thinner, the mane streaming, the eye an ember streak), never a software blur.
4. **Anticipation and secondary motion.** Each strike has a wind-up row of its own (`attack_windup`, `howl_windup`) that
   goes the other way first. Mane, tail, ears and bell follow the body late and swing past it.
5. **Overshoot and exaggerate.** Push the extreme past where it is going, then settle back over one or two drawings.

These hold **between** actions too: setting off, stopping, letting go of a howl (see "In the game"). The tail follows the body into a
pose; a tail that is up in the first drawing of a threat leads it, and jumps.

And from Slynyrd's Pixelblog 55/56/22 and the quadruped walk rules:
- **Directions**: draw 5 (front, back, side, two three-quarters) and mirror the other 3. Pilot the side view
  first. Draw the diagonals last, after the main views are settled. Flip a view only where the creature is
  symmetrical. To check the rotation, play every direction in a circle; that shows errors stills hide.
- **Keep each limb's thickness and length the same** in every frame and view. One pixel changes the read.
- **Idle**: the breath is fast in, held, slow out; the chest leads, the hips and the head ride it a beat late, an ear
  flicks. Even timing looks robotic, and a breath shorter than a second is panting (slow it with twos, not more drawings).
- **A planted paw must not slide**: it moves back exactly as fast as the creature moves forward. The hound stalks at 34
  px/s and gallops at 118 (`WALK_SPEED`, `RUN_SPEED` in `poses.py`, `STALK`, `GALLOP` in `boss.gd`): change both together.
  Speed × loop = stride: 8 drawings at 34 px/s gave a wolf mincing steps of 23 px, 12 give it a stalk.
- **Attack**: wind-up, launch, smear, jaws, snap (the hit), rebound, settle. The hit falls on drawing `frames / 2`.
- **Hurt** 4 frames ~70 ms: jolt back 2 px (the feet slide too, as knockback), eyes squeezed shut, ears
  pinned, then ease back.
- **Deaths**: a mob plays the baked knockdown/dissolve (`enemy-deaths`). A boss gets a drawn fall and its cleansing (below).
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
(Gone since 2027-01-02: both wolves, the boar, the hare, the stag, the fox and the treant are drawn from scratch now, in `src/handdrawn/beasts/`, and `gloom_wolf.py` with its project is deleted. What
follows is kept for what it taught.)
After two from-scratch drafts fell short, the user chose to rework a professional base instead: the CraftPix
fox. `src/handdrawn/gloom_wolf.py` maps the fox's colours onto the wolf's palette by role (coat by brightness
onto the violet ramp, white fur onto smoke, socks, outline to plum, the white fur's outline to slate; each
sheet separately, because the hurt and death sheets are tinted red). It adds marks on their own layer (ember
eyes found with `craftpix_shadows.find_eyes`, a saddle) and draws an attack the pack lacks (a crouch, a lunge
with open jaws painted by hand, a held snap, the recovery). The pack's left view is an exact mirror of its
right, and the `Run` sheet has its two side rows swapped, so the side facing right is found by its eye.
Layers in the `.pxo`: `fox base` and `wolf` (draw edits on `wolf`).

## The pen and one skeleton (gloomhound, redrawn 2026-12-22): the way to draw a new creature
The first Gloomhound (character grids, a separate set of parts per view) was judged "still not ok": a ball for a head on a
box of a body, another animal in each view, a mane of quills, stub legs, all one purple, a rigid body in motion. Now:
- **The pen** (`lib/pen.py`): curves placed point by point, inked as hard pixels at the sprite's own size, so a limb takes
  any angle and stays clean. Nothing is ever rotated or scaled as an image. Its docstring has the notation. A drawing is a
  list of `Part`s, back to front; `fill` is the shape, `tone` a cluster of light or shade on it, `soft` an area where it
  melts into what lies behind (no line where a leg joins the body). A shape that folds over itself leaves holes and thin
  slits, and lines run round each one: a dark knot that blinks for one drawing. `tidy` closes the holes (and drops a pixel
  standing alone on a flat edge), `mend` a limb's slits. A folded leg shuts in no gap at all, whatever its size.
- **One skeleton, one set of poses** (`hound/skeleton.py`, `poses.py`): a pose drives all five views, so the hound is one
  animal and an action is planned once. Each view's file holds only its shapes and which bone carries which point.
- **Stage a pose per view** (`staged(...)`): a pose right from the side can hide the face or read as nothing from the front.
  Cheat it there (bow the head less, step a hidden paw out), never in the shared pose.
- **Late motion is automatic**: `pose.before` and `pose.past(n)` give the mane, tail, ears and bell the body's earlier poses.
- **The fire** (`fire.py`): the mane is one mass of tapering licks on 3D curves with a glowing core, never separate quills.
- `build` checks that the rig gives back each drawing pixel for pixel, and prints `pen.faults`: loose bits, see-through
  specks, ink on the canvas edge. A new part needs its layer and bone in `gloomhound.py`, one layer for each place in the
  order it can have.
- **A patch of the coat moves; it is not drawn anew.** Inked in each drawing at another fraction of a pixel, or turned by another
  degree, his coat swam over his body and his lip over his face with each breath, though every still looked fine. Measure it
  (`lib/shimmer.py`, on any sheet): he had 14 to 22 % redrawn as he stood, professional wolves 3 to 7 %.
  - What turns 15 degrees or less in an action doesn't turn at all, it is drawn at one turn and goes by whole pixels
    (`poses.hold` and `HELD`, `skeleton.steady`), rounded from the middle of its way, or a part that hardly moves twitches. Legs
    do turn, and in the bite, the howl and the fall every drawing is a new one.
  - Each part goes as one piece. Points rounded one by one broke the thin shapes: the collar's line of light became dots.
  - The brightest bits are set by the pixel, as the claws are (`fang`, the nose): as shapes they were another one in each drawing.
  - Choose the turn a head is held at by looking at all of them in a row: at some its nose has a nub.

What the views taught:
- **Colour blocks again**: dark brow, pale muzzle and bib, red collar, gold bell. All one purple reads as mud.
- **Side**: a neck that carries the head above the back, high withers, a deep chest, a tucked waist, a real knee and hock.
- **One tail and one face in every view** (the user's notes): the same carriage and flame; the same skull height, heavy brow,
  eye row, muzzle depth and nose.
- **Mouths**: a lip line that rises to the cheeks is a grin. The corners go down, the chin tucked between the fangs. Shut
  eyes need a lit lid above the lash line, or the head goes blank. A mouth opens right under the lip and is painted after the shade
  (before it, the red lay lower: a second mouth in the chin), a shut chin goes with the nose as the head bows (or a fang hangs in the
  air), and lines of one pixel come after `tidy`, which eats them. Half open, no lower fangs: with the upper ones they are one blot.
- **Judge the silhouette first: fill every drawing solid black** and compare it with professional hounds. Colour and glow
  hid through several reviews that the mane fanned out from the neck, taller than the ears: a wing from the side, a hedgehog from the diagonal, a
  feather headdress from the front. What reads as a hound: the ears are the highest point at rest, the nape dips behind them,
  the fire lies along the spine and the shoulder's coat shows below it.
- **Measure it, too.** The first new mane was written down as "ears highest" by eye, and from the side and the front quarter the
  fire stood 3 to 16 px over them. Count, per drawing, how far the highest flame stands over the highest ear. Now, standing, one
  flicker reaches 6 to 7 px over them in the side, front and front quarter views, the rest stay within 3; in the two back views the
  fire is 3 to 20 px below them. In the walk the head hangs low, so the withers' fire is up to 10 px higher, as a stalking wolf's
  back is; as the forepaws land in the gallop, 19.
- **The mane** (`fire.MANE`; the user noted that the neck fur sat wrong) grows from behind the ears over the withers to the middle
  of the back. Its licks set off backwards and only turn up at their tips. The one behind the ears is thin and flat: that is the dip.
  Thinner licks with a gap between them step down the back like flames; wide ones close up are a cushion. The front and the back lay out rows of their own
  (`FACING`: a ruff round the face that leaves the ears clear; `BEHIND`: a cape that falls over the spine).
- **Tips in one line are a cushion, a leaf or a box**, never fire. Lengths that rose evenly along the spine did that. Long and short
  licks take turns now, the side ones are short, and each has its own beat (the last number of its row). A lick that a view or a
  breath cuts short gets thinner too, or a row of stumps is a wig. Count it: the separate tongues of the outline, and the fire's area
  against its convex hull. Punish one lone long spike (a quill), try many rows of numbers by that count, then look at the best.
- **A quarter view takes a flame's lean but not its height**, so it stands up beside the ears as a third one. `swept` leans the calm
  crest further, the more the higher, till it streams back. A lick turned back whole only lies down flat. The side view got a little of
  it too, and `low`: a flicker that stood straight up there was the one flame over the ears.
  As he rears to howl his neck tips them back already: swept too, they fold into one spike, so there they fan out (`fire.rears`).
- **Calm fire is small, so that a rage is big.** At rest it lies low; the wind-up and the howl make it burst. Before the howl it is
  sucked in and dims (`flare`, `dim`, `bristle` below 0), or the burst has nothing to burst from.
- **A finger of coat between two flames** curls into the fire like a snail's shell. Up to 6 px high it burns too (`closed`).
- **Few flames where the back is short.** Seen from the front quarter five licks stand within 14 px. All five shortened alike were a row of
  crumbs: two are flames, the others only their roots (`quarter_front.burn`). Over the skull the crest is a flame
  of 5 px or more or it isn't there (`crest`). To keep fire low, turn it back along the spine
  before you shorten it.
- **Its heat comes from one glowing heart** at the neck (`glow`), white-hot only on the crest (`HOT`). A bright core in every
  lick is a scatter of blots. A small lick is thin, a long one wide. The heart tapers to a point at the back, or it is a box of light.
  It is one light that runs out into the licks: theirs begins inside it (`DEEP`), or the slit of shade between the two makes it a lamp
  behind the collar.
- **Hackles stand up along the spine, the fur of the sides still hangs.** Raised as steeply as the crest, it bared the heart's lower
  edge from the back diagonal: a ruler's line across his back (`hangs` in `quarter_back.py`).
- **What makes fire read as a limb**: one lick alone at the waist (an arm: `CALM` keeps the sides close), two beside the ears with
  the crest out of sight behind the skull (horns), the crest alone between the ears as he leans down or flies at us (a party
  hat), a short blunt one that hangs (a mitten: turn it up or drop it), one that
  lags far behind the body without the wind of its speed in it (a wing: `_late` caps the lag). Look for these in every drawing.
- **Specks**: `clean` drops islands of up to 8 px of coat in the fire and of fire in the coat. They read as dirt. A gap that the
  drawing closes in on is filled with the coat's shade, right between legs but a hole in the fire: a part's `gap` tone fills it there.
- **No cluster under 6 px** (`LEAST`). A tone is a decision, so a tone of 1 to 3 px that nobody decided on is noise. Most came from
  stacking: a part covers all but two pixels of another's light, or a tuft ends just past the part in front of it. So
  `compose` judges it at the end, on the whole picture (`pen.settle`): such a cluster takes the tone that lies most round it.
  What is put down pixel by pixel stays (`line`, `stamp`, `dot`: eyes, fangs, claws, whiskers), and so do the reds and the gold.
  A check by kind of material had missed them (pale fur on dark fur is all "coat"): count by brightness, over every drawing, and
  set the count beside the packs'. A shape that must poke out from behind another does it by 4 px or more, or not at all.
- **Black blots come from lines, not from paint.** Only a bit of 1 or 2 px may take the line's own tone: a tuft of cheek fur with
  nothing but lines round it turned black, and the count of specks called that better. A patch of coat shut in by the fire is worth
  what its outline leaves free, 6 px at the hound's edge and 12 inside the fire (`INSIDE`). A leg that shows only a sliver at the
  waist is two lines and no leg: leave it out, for the whole action at once. After any cleaning rule, look at what it painted.
- **A strip of 1 or 2 px between two parts is a black bar**, because both draw their line on it: a bit of the back between the mane
  and the tail, a hind leg a pixel wider than the foreleg in front of it. A rule that removed thin strips left dents and once cut
  the tail off, so change the drawing: the fire has a root all along the back (`rooted`), the tail begins where it leaves the
  rump (`docked`), a flame ends before that root (`clear_of`: laid over it, the tail grew out of the mane and the haunch lost its
  round form), and a leg behind another shows 3 px or more, or none. Find them by counting dark pixels that lie 3 or more thick.
- **A foreleg flung out ahead passes in front of the chest fur** (`flung` in `quarter_front.py`), or it is a paw without a leg.
- **A falling body leaves its fire behind it**, above and back. It never shrinks on the way down and grows again as he lands.
- **Between a high fire and a streaming one it is still big**, only bent back: at the launch it had shrunk, and grew again in the leap.
- **At full speed fire is torn into tongues** that end at different places (`torn` in `fire.licks`), the front ones on top. All of them
  streaming to one point were a leaf stuck to his neck. The wind also holds the flicker down (`swing`), or one tip stands up like an ear.
  Every view needs this done for itself: the back quarter fans the crest out (`trim`); from behind the side licks stream out and
  down and the middle one falls the furthest (`burn`, `fall`), or it is a cap of hair with straight sides; and as he springs at us
  the skull hides fire that streams away behind it, all but a smooth rim, so there it stands up as a ragged crown (`rears`).
- **Fire that follows late runs into the head when he pulls back**, and bunches up there as a ball: forward it lags less (`_late`).
- **The flicker's phase is free, so choose it**: draw a loop with each of its phases, a row each, and take the row without a horn, a
  wing or a cushion in any view. The gallop's fire runs half a beat on from its legs, end-on a sixth more (`end_on`).
  It moves the tail's flames too: look at both. (Poses are shared objects: a test that changes one changes it for every
  drawing after it. Change a copy, `copy.copy(pose)`.)
- **Fire seen end-on** (front and back) mirrors itself: straight equal spikes read as a star, a flower or a feather headdress.
  `blown` bends each lick out and then up and leans them all one way, away from the tail; `UNEVEN` makes the pairs differ;
  the white-hot flecks sit off the middle (mirrored, they are whiskers).
- **From behind** it needs the same silhouette as from the front: the side licks stand up as a crown round the head, low in
  the middle so the collar shows, and the rear ones fall over the spine from the same glowing heart, to a ragged point. Lay
  the glow in before the tongues, or it buries them; a seam or a dark edge across the mane makes two pieces of it (a bow and
  a skirt). Unless all its tongues hang, leave the fall out, and give the standing crown a ragged root (`hem`), or its lower
  edge is a square bite. The coat at the tail's root goes under the mane, only its flame over it. Speed lays the crown flat.
- **From the side the mane's lower edge must burn too**, or it is the hem of a cape: calm, the lowest licks hang a little and come away
  along the haunch (`trim` in `side.py`). By 0.18; at 0.3 it is an arm, and so it is at any size as he sits or rears.
- **Ears stand as high over the skull in every view**, and a forward flick must not lengthen them from behind: that is a hare.
  A view that bows the head less than planned (`staged(bow=...)`) must lay the ears back that much less too: in the breath before
  the howl they stuck out sideways from the front and stood upright in the other four. From behind, the far ear of a bowed head
  turns forward as it is laid back and hangs over the brow like a visor, so the limit falls with the head there.
- **An ear turns with its tip, as a leg does with its paw** (`segment`): with only the tip moved its root stood still, and it sheared
  to a goat's horn. A howling head has ears from behind, too, laid over the fire (`howling_ears`), or it is a seal and a bottle.
  Both lie back along the neck, side by side: straight out from it, the far one was a beak.
- **From behind, the ground's depth lifts the head up the picture**, so its neck looks upright and nothing he does with it looks
  bowed. Drawn higher still, to show the face, the bowed head was a donkey's (a dark head, a pale snout, an upright neck). There the neck
  goes 20 degrees lower (`staged(duck=)`), the nose comes down to the paws, and the pale cheek belongs to every head.
- **A foreshortened tail** needs shorter side licks and a thinner end, none past its tip, or it is a hand or a claw. From the
  front the body hides it: draw it past the flank (`tail_aside`), never up through the mane (a cowlick) or off the neck (a wing).
  From behind it is nearest to us: it still needs its licks and its dark coat running into the fire, or it is a violet banana.
- **The tail's flame has one bold lick, placed by its tip**: so high over the tail, within two thirds of its reach. Set off at an angle
  from the line it sank into a curling tail and left a crumb of one pixel. Two small ones are a saw, one near the end is a fish's fin.
  None where the tail curls round or stands beside a bristling mane. The end itself thins to a point.
- **A motion planned in the poses can die in a view.** The walk's tail swung 34 degrees each way, but the front view's least angle ran
  into a limit, and seen from the front and from behind its tip moved 5 or 6 px. Measure how far each part travels, in every view.
  Now `swing` says where the tail is in its arc, and each view gives the arc it shows (`arcs`). The pack's fox showed the rest: it holds
  out at one side, crosses in one drawing (a `tanh` of the sine) and holds at the other. Its tip comes after its root (`late`), less
  so from the front, where it stood up behind his cheek.
- **One tail means one length** (`SHOWN`): truly foreshortened, it was a ball with a dark patch whenever it pointed at us. Measure it
  in every drawing of every view, not only in the walk.
- **What a view can't show one way, show another.** Lifted in threat, the tail melts into the burning mane from behind, so each degree
  that it may not lift swings it aside (`fling`). From the front it comes out no higher than the corner of the cheek (`tail_aside`):
  with his rump in the air it was a wing at his ear, and in a rage it is held out flat under the mane's fire.
- **Two turns can cancel out at the tip.** Through the whole howl the tail's root rose while its curl fell, and its tip stood still.
  Plan where the tip goes, then find the turns that take it there: now it lies on the ground as the head flies up and whips up with
  the burst (`tail`, and how high each view lets it: `staged(..., tail=)`). Sitting, 28 degrees of lift only level it.
- **What hangs below the collar is measured from the collar** (`under_collar`), not from the chest: the head comes down over
  the chest, and only crumbs of white fur are left round the bell. Short broad points; long thin ones are icicles. From the side one
  tuft is enough (three were a comb, and each step showed other teeth of it); thrown out in the howl, the chest is ruffled.
- **Fill in what a moving head uncovers**: the neck inside its collar and the skull behind a half-raised muzzle, or the mane
  shows through.
- **A pose that a view's drawing can't carry gets a drawing of its own**: a head bowed to the paws seen from a diagonal, a foreleg
  standing straight while the hound sits (`PROP`; the bent leg bulged). Never lay something over the bad part to hide it.
- **What rests on the ground lies flat on it**: in a crouch the forearm and the elbow too (`LAID`), not only the paw.
- **The collar shows as one band or not at all.** Two red patches either side of a tongue of fire are a pair of eyes, crumbs of red are
  wounds. From behind the fire starts right under the leather (`whole`), and `burning` drops crumbs and loose scraps.
- **Where the lines of several parts cross** (jaw, collar, bib) lay one calm shade as a part of its own, or the gap is a knot of
  dark pixels.
- **An edge that the wind bares ends in fur, not in a cut**: with the mane blown flat his cheeks ended like a helmet from behind. Each point is
  3 px wide or more, or it is all outline, a black crumb. A body that rears up shows its belly, or its hind legs stand there alone.
- **A bell half covered shows 5 rows or none** (`front.draw` lowers it by up to 2 px for that): its rim alone was a gold bar.
- **Fur tufts point across the edge**, or they vanish in it. No two flame tips level and close (`uneven`): they join to a slab. No
  notch so narrow that the part's own line fills it (`mend(pocket)`).
- **Look at each part alone, in every drawing** (its mask: holes, scraps, jags), at heads at 8-14x and legs at 6-7x. A square elbow, a
  tusk and the red eyes all outlived several looks at whole sheets at 3-4x. Count by script what can be counted, and ask which
  part paints a stray pixel instead of guessing.
- **A rule with a threshold flickers around it.** The collar showed 16 px when it was nearly buried but only what was free from 8 px on,
  so it shrank to half for one drawing. Say how much must show at the least (`whole`).
- **Three drawings alike at the end of an action: look for a clamp.** A floor made for the standing head kept him from ever lying down
  in the front view, through three reviews. Look at the last pose in every view.
- **Nothing blinks.** Count each feature's pixels (collar, bell, eyes, the pink in the ears) through an action: one that drops out
  for a single drawing flickers in motion though every still looks fine. The same goes for a switch between two drawings (mouth
  shut or open): set its threshold where no cycle crosses it for one drawing, and alike in every view.
- **The back diagonal**: bring the skull out from behind the collar, at the side view's size. Placed true, only a thin muzzle
  shows and it is another, smaller animal.
- **Before calling it done, put the five standing views in one row** and compare head size, silhouette and mane. **Then every
  other pose too.** The hound sat down to howl in four views, and from the front it stood on two stilts, through every review
  that took the views one at a time. Sitting, from the front, a dog is a pear: the thighs bulge out past the forelegs, with a hind paw
  beside each forepaw (`SIT` in `front.py`). Ask one thing of each row: **is it the same animal?** The donkey, the horn and a hare's ears
  had passed every look at them alone, at 5x and 8x, and stood out at once in the row, over the arena's ground at 3x.
- **Then film a fight and look at every second frame at 3x.** A ball, a hairpiece and a smooth rim had passed on the sheets, among
  their own kind; between the drawings before and after them in the film they stood out at once.
- **Compare every drawing a shared rule touched** with the committed ones, not only the one it was made for: one line in `_late`
  moved 146 of the 270.
- **Motion against real footage**: Muybridge's *Animal Locomotion* plates 707-710 are galloping dogs (public domain, e.g.
  Wellcome Collection `B20133856`). A true leap, then a true bunch with the hind paws passing the forelegs.
- **The whole body howls**: the rump sinks, the back slopes, the chest lifts. A head tipped back on a level body looks stuck on.

## One who stands rooted, with a face and hands (thornmother, 2026-12-23)
`src/handdrawn/thornmother/`, the same pen and the same kind of skeleton. From `art/src`: `python3 -m handdrawn.thornmother --force`
builds her five projects at once (20 s), `--plan` the plan of paths, `python3 -m handdrawn.thornmother.burst` the thorns of her slam.
- **What never moves is drawn once**: her gown of roots is the same in every view and drawing. She bends, turns and reaches from the
  waist up only.
- **One body, one pattern** ("the color pattern of the body is broken"): her trunk was lit from the left, her gown shaded alike on both
  sides, so at her waist the light edge turned dark along a hard line. Now strands of bark (`BARK`) run from her breast through her waist
  into the tips of her roots, drawn as the same line on both parts and lit from one side. Look at the body alone, without what hangs
  over it: every stripe must go on across every joint. The same goes for a limb that changes colour (her sleeves run out in points,
  `SLEEVE`) and for a glow (it warms the tones that are there, `GLOW`; a flat disc hides them). **Light has a direction, not a side of
  a path** (`lit`): pushed to one side of the arm's own line, it fell from the right on her upper arms and from below on one forearm.
- **Her trunk is one ribbon bent along its middle.** Hip, waist and chest as separate pieces came apart when she is bent double.
- **What she holds is where her hands are**: `rh`/`lh = None` puts a hand on the light, so they never part. Let go of, the light lies on
  her breast, or it shone through a bowed face.
- **A face 14 px wide is placed pixel by pixel in every view**, its expressions too; no general shape survives that size.
- **An arm seen from behind shows whole or not at all**: with under 36 px of it in one piece it read as a stray stick.
- **A strike lands where it is drawn.** The game's ground is seen at a slant: the whip that reaches 58 px to the side reaches 21 to 23
  up or down the picture (`GROUND`), and `WHIP` in `thornmother.gd` is that same ellipse. Whoever stands beyond it gets a strike of
  which the effect is drawn at *him* (the thorns).
- **A whip is not one of her thorns** ("I think the lash animations need fixes"). As thick and as violet as her hair, begun beside her hand and
  of another length in each drawing, it was a limp trunk at her feet, a stub from the front and a hoop over her face. It is thin and a step
  paler now (`whip`), it comes out of a fist, and its burning tip is what the eye follows. The hand leads and the tip comes last: it trails
  low behind her as the hand goes up, swings over her head, runs ahead of the hand in a loop, and only at the hit is the whip
  stretched out, with a star where it cracks. Then the tip springs back up. Lay its drawings in a row and follow the tip alone.
- **Such a path needs points of its own in each view** (`seen` in `poses.py`). One path in space, projected, was a stub end-on and a hoop from the
  diagonals; warping it by a rule for each view gave clubs and scythes.
- **One smear, one clean crescent** (`swoosh`): its outer edge is the way the tip went, and it ends on the tip. With a thin inner line it was a
  bow with its string, and several strokes side by side left dots.
- **Nothing at her mouth**: a fist before it is a horn that she blows, the light on it as she bows a glowing tongue (`sink` holds it lower), the
  upturned hand under it a beard (`PALM`, from the front only).
- **Hair that follows late does so on the way back, too**: as she straightened up it hung in the air before her, a sheet and a row of stubs.
  There it follows more closely (`late`), and she twists less.
- **How big**: at 120 px, nearly four times Lio, she was too big ("it's quite big, reduce the size of it to 2/3"). 80 px, two and a half
  times him, suits one who stands upright. She needs her row on the ground given (`GROUND_ROW`), and a sword meets her anywhere on her
  foot (`nearest`).
- **Another size is drawn, never scaled.** Her skeleton, poses and shapes are measured in units, and `K` in `drawing.py` says how many
  pixels a unit has, so every line stays a pixel wide. What was placed pixel by pixel is drawn anew: the faces, the light, tears, sparks.
  Then look at every drawing again (tips thinner than a pixel crumble: `whole`), and set what depends on her size: the cleansing's `BIG`
  (its flames must stay inside the cell), `WHIP`, `TEARS`, `STOUT` and `BURST_FEET` in the game, `at` and the lash's `reach` on the page.
- **Who she was is the same person** (`oak.py`, from the front alone: `python3 -m handdrawn.thornmother.oak`, then `scripts/art cast`).
  The old tree with a lichen beard read as a man ("the cleansed version of her is a male, not female"). Old Mother Oak is posed by the
  same skeleton and stands on the same roots, so the change is seen at once. A woman, and an old one, at this size: long hair (silver,
  parted, braided), a lash at the outer corner of a dark lid, white outside the iris, rosy cheeks, small rose lips, a waist. Check the
  name, the pronouns and the art against each other before showing it.
- **Leaves are stamped leaf by leaf** (`leaves`), one over the other like tiles; smooth nested blobs read as balls.
- `Boss.Freed` and `cbDrawFall` take the front of one who has one view only, leave it where she was rooted, and give it a broader shadow.

## One in armour (sentinel, 2026-12-23)
`src/handdrawn/sentinel/`. From `art/src`: `python3 -m handdrawn.sentinel --force` builds his eight projects at once (25 s), `--plan` the plan,
`python3 -m handdrawn.sentinel.remains --force` what is left of him. The pen for what flows, **`lib/plate.py` for what is hard**: a plate is a solid
laid out once (rings along an axis), turned in space and inked at the sprite's own size, so a rim, a crack or a sun sits right from all
sides. Rings run from left to right in front, or the plate shows its inside.
- **Eight true views for one who isn't alike on both sides** (`side-left`, `down-side-left`, `up-side-left`): mirrored, his sword would change hands
  and the light would come from the right. The same poses drive all eight.
- **Two materials on every plate**: iron, and a green rim. The rims draw the plates apart, so few inner lines are needed.
- **Plates ride late**, by whole pixels, each after the one that carries it (`lift`, `rise`, `shrug`, `hang`): that is his weight. Measured without
  the smoke, 2 to 7 % of his armour is drawn anew as he stands, 7 to 21 % as he walks (most from the side).
- **The sword stays off the helm**: carried out over the shoulder (135 degrees round, 58 up). End-on it is a stub, behind him it is gone: stage each
  strike per view (`seen`): from the front it sweeps low before his feet, from behind it goes round above him.
- **A sword shows its whole hilt** ("the hand is covering all the handle and the cross guard"): the guard sat 5 px from the middle of a fist 9 px
  wide. Now blade, hilt and guard are parts of their own (`sword`): the guard 8.5 px out, 3 px thick (at 2 it is a line), leather on both sides
  of the fist, the pommel 11.5 px the other way. Foreshortened they keep a least distance (`CLEAR`), and the guard lies over the fist where
  the sword points at us. From behind he carries it 4 px further out (`CARRIED`), or it runs into the rim of his shoulder. Fallen, it lies
  clear of the helm. Look at the hand alone, in every view and strike, before you look at the whole.
- **A crescent is the blade's path**: its inner edge hugs the way of the tip and it widens to the whole blade at its head. Joined on at an angle it is
  a scythe. It has a path of its own (`sweep`), so it counts for the reach and the cell, too.
- **Smoke is one ribbon with billows**, by turns on its sides. Discs are grapes, and a puff that touches the tip is a ball on a stick. It stays
  behind the helm in every view, and it leans in space, not in the picture, or it is a pair of antlers.
- **What lies over what is decided by how near it is, not how high**, or two parts swap places for one drawing: his shoulder blinked over the shield.
  List it per drawing for each pair that touches and look for a lone one.
- **Layers**: a part that changes its place in the order needs a layer for each place. `project.stacked` finds the fewest that will do.
- **A spin is two drawings**: the game shows the next view with each, to his left. Its ring on the ground is as wide as the blade is drawn.
- **There is nobody in him** (`remains.py`): what is left is the last drawing of his fall in rust (red-brown shadows up to a pale grey light; all in
  tan it is wood), Aldric's journal alight in its chest. Not at its feet: Lio stands there after the last blow, and hid it. It lies where he
  fell (`clear_of`), so his feet keep 18 px off the lower edge (`ROOM`).

## One with a round body and a thicket on his back (bramblebeast, 2026-12-23)
`src/handdrawn/bramblebeast/`. From `art/src`: `python3 -m handdrawn.bramblebeast --force` builds his eight projects at once (25 s), `--plan` the plan,
`python3 -m handdrawn.bramblebeast.truffle --force` who he was, `python3 -m handdrawn.bramblebeast.thorns` his quills and the brambles for the game.
- **A round beast is a lathe** (`BODY`, `HEAD`, `JAW` in `drawing.py`: how far it goes up, down and out, row by row along the spine; `lib/plate.py`
  inks it). His stripe, his belly and the pink of his snout are laid down once, on the solid, so one coat and one light hold in all eight views and
  no patch swims. A back that bends gives `look` its points (`placed`). What is thin or flows (canes, tusks, tail, ears) is the pen's, from
  places on that body.
- **He has to belong to the others** ("the boar color is not matching with the game aesthetic"): he was a natural brown boar on a brown floor, fine
  by every check I had, because I had only ever looked at him alone. A boss is a creature of shadow: cool and dark (blue-violet, most of him under
  half brightness), in blocks (black legs and back, a paler muzzle), with the violet light that burns on the hound, and nothing warm on him but the
  clue. So a palette comes first: draw one standing pose in several, on the arena's floor, with the bosses the user has approved beside it.
- **Measure the build against a professional sheet** ("its legs are quite long for a boar"): seen from the side his belly hung at 37 % of the height of
  his back, now at 28 %; the hunt-animals boar, a chubbier style, has 17 %. Measure the body alone and all of them alike: with the thicket in
  the height, he had passed as short-legged. Shorter legs need crouches that are less deep, feet lifted less high, and a snout that stops at the ground
  (`SNOUT`): scale them all by the same share, then look at the lying, sitting and rolling drawings first. And look at what the packer
  measures from the new drawings: his chin hung as low as his paws now, so his shadow came out half as long again, and with it his `reach` in the
  game (`FOUR_LEGS` says how low the paws alone are).
- **A thicket is separate canes, each with a line of its own**: arcs that leave his back and bend over (`HOOPS`, `CREST`), and a few wound right round
  him (`WOUND`). Drawn as one mass they were rags. One that points at us leans aside, or it is a blob.
- **They tell what he will do**: at rest they hang; drawn in they lie flat (`bristle` below 0), then they stand straight up and fly.
- **The clue sits where every view can show it**: his curly tail is lifted clear of the rump and the canes from the front diagonals, and left out
  from the front, where only stray pink was seen. Truffle has the same tail in the same pinks, and stands sideways when he is freed
  (`_free_it`; `side` on the page), or nobody sees it.
- **A tusk is a big curve or it is a tooth**, and its smear is one full crescent for a drawing and a half; from the side only the near tusk's.
- **A shut eye is a lit lid with a line under it.** Dark, it is a hole.
- **Lying down, his forearms lie on the ground beside him** (`lies`), his elbows drawn back; else a foreleg stands under him like a post.
- **At 13 px a face is placed by the pixel** (Truffle: `SNOUT_AHEAD`, `LOOP`): the lathe's snout was a moustache from the front, his curl a cloud.
  Two nostrils, a ring with a hole you can see through. His size is one number (`K`).
- **What lies on the ground is as flat as the ground**: the rings of thorns and the lines his quills take are squeezed to .62 up and down the
  picture, as the markers are; each thorn that flies out comes down from the height of his back.
- **What throws Lio needs a shadow that stays below** (`Hero._fly`): he rises on the sprite alone, his feet and his shadow go along the ground,
  he can't be hit until he has landed, and if it kills him he lands first.

## One in a mirror's armour, with Lio's face (mirrorknight, 2026-12-23)
`src/handdrawn/mirrorknight/`. From `art/src`: `python3 -m handdrawn.mirrorknight --force` builds his eight projects at once, `--plan` the plan.
Plates by `lib/plate.py`, his face by the pixel, crescents and cape by the pen, as for the Sentinel.
- **A mirror among creatures of the night is dark**: in bright silver he stood beside the approved bosses as a friendly hero. Night-blue steel, a
  few hard glints, ember eyes and the hound's violet along his hem. Polished metal is bands with hard edges, the lightest right beside the darkest.
- **A reflection is the other way round**: his sword is in his left hand. That is also why every view is drawn.
- **A smile needs a chin below it and a lifted face**: under a short chin, or a head bowed as planned, it is gone, and he is anybody.
- **Hair is read as something else at once**: two equal tufts are cat's ears, one in the middle an onion, a circlet all the way round a beret. Uneven
  locks that fall over the circlet.
- **A cut leans towards each view** (level, it is a line from the front and hidden from behind), and **no blade passes behind the head**, or it is an
  arrow through it. On the side where the sword is the far one, every held pose needs a staging of its own (`LOW`): the shield goes down, and he
  looks along the blade.
- **A cape lies on the back when he bows.** Streaming straight at us or away it was a bib or a crown: half the wind there.
- **He strikes where his point is drawn**: the lunge's line ends where its tip does (`Lunge.TIP` in `mirrors.gd`, the same number on the page).
- **To vanish he turns to light from his feet up**, his face last; he comes back the same way. The flash stays behind where he was.
- **Glass breaks into pieces of his own picture** (`builders/shatter.py`, `GLASS`): gold cracks, white light in them, then thirty pieces that move by whole
  pixels and are drawn smaller each time, then sparks. He has no `was`: nobody stands there, and the sparks go to Lio (`MirrorKnight._end`;
  `cleansed.shatters` on the page).
- **On the page an effect is loaded at its first use**: a film made without a pause shows none. Play the scenes twice, with a pause between, and look
  at the second time.

## Moves that only this one could have (the Mirror Knight's, 2026-12-23)
His first moves were any swordsman's: two cuts, a blink, a dash, a guard. "He looks good, but his abilities are not. They are quite boring and does not
make the 'Mirror' part pops." The ones below: "Damn that's sick. Let's keep that quality of work." So plan a boss's moves this way from the start.
They needed no new drawing of him, only glass (`glass.py`), two shaders and his own sheet seen from the other side.
- **Ask of every move: could another boss do it?** Then it isn't his. Take the one thing he is (a mirror) and give each move another thing that it
  does: it doubles him, hides him, bends light, throws a blow back, turns Lio's own reflection against Lio.
- **The theme stands in the arena before the first blow**: the pool runs out over the floor as the fight begins, and everybody is in it all the time.
- **What a mirror shows is the opposite view, turned left to right** (`Mirrors.flipped`, `same`), so his sword changes hands as it should. In the pool it
  is upside down. Eight true views make that free.
- **One rule for all of it, learnt in one blow**: what is glass breaks at one hit, and he feels it. The golden frame is he himself.
- **Only one reflection at a time.** Twin, mirrors and Lio's echo at once were a crowd nobody could read. Two swordsmen stand 32 px or more off Lio, or he
  can't be seen between them, and glass that covers him carries his outline.
- **What comes back at you is held for a moment where it turns** (260 ms in the shield): thrown back at once, it hit before it was seen.
- **Film the pool from its first frame**: reflections lay on the dry floor before the water had come. The shader shows them only as far as it has run out.
- **Test on a clock that counts frames** (`Game.now()` from `Engine.get_physics_frames()`, `--headless --fixed-fps 60`): his checks take 3 s instead of 75,
  and a check that failed now and then failed every time, which showed why. Three whole fights against a scripted Lio run in 6 s that way.
- **On the page a state may not start the next act itself**: `gbStep` clears it. Name it in the row's `then` (one for each half of the fight).

## A strike is an area, and what he holds strikes (all bosses, 2026-12-26)
"I noticed that some boss abilities are dealing damage on a single row. I think they should be changed from row to area, or at least increase the width of the row. Some bosses have a melee weapon like a sword but never use it,
need to give them at least 1 attack move like slashing or something else. Same with the hand/javelin too."
- **No strip under 32 px**, 16 to either side of its middle, measured over the ground (a strip that runs across the picture looks lower than it is). Most are 17 or 18 to a side. One constant for the red, the hit and the picture.
  `Boss.Marker.slimmest` keeps the narrowest that was shown, and every group of the game's tests ends by asking for it. It found one that I had not seen: a whole row of soldiers, one stone deep.
- **Broader means leaving it takes longer**: Lio needs about 0.3 s for 17 px. So 0.55 s of warning at the least, or what comes twice comes half as often (the rows march two paces at a time now, and are told twice as long).
  What counts is how long the strip lies **still**: one that follows him till shortly before the blow is told late, however long it was red. Measure it over a fight of every boss (ms from the last time it moved to the time it lands, and add the way
  that the beast still has to run or fly): that showed four at 0.27 to 0.42 s which nobody had felt while they were thin (the Warden's thrusts, the waves out of the Keeper's pools, the scarf, the hook).
- **What flies must fill the way it hurts.** A thin thing in a broad strip looks like a mistake. Three arrows or sheets abreast; a blade that whirls flat; a medal with a bow wave; ice that comes up beside a lance as it flies, every 11 px,
  by turns near and far; flagstones that fly out of their beds to either side of a gate. Then look at it at 2x with the red still there.
- **A dotted line may say where from; what hurts is shown as wide as it hurts**, also when it comes later (the wave that leaves the Keeper's sword).
- **What he holds strikes**: the Herald's horn by its tube, like a club; the Siren's flag, low round her with both hands; the Golem's hammer in a turn of its own; the Codex's hands, clapped shut over the moths. Each from the theme, each with a
  wind-up of its own in the opposite way, in all eight views.
- **It has to come in every fight.** The flag came only after a lost refrain, and the demo's Lio never loses one: nobody who plays well would have seen it. Now it comes as she wakes from the daze, too. Count each action of the sheet over whole
  fights with all six classes, bow and staff first: what waits for Lio to stand close never comes for them.
- **A swing is one crescent**, not three pieces laid side by side (dark seams between them, a striped caterpillar). It thins out where it began, and its broad end is at the weapon's head. Two hands leave two crescents: straight ones were tusks.
  The dust of a blow is one ragged cloud, not a string of pearls.
- **Halfway round, a weapon changes sides**: at the back it is behind him, at the front before him, and so are his arms. Ask of each drawing where the head of the weapon is (`halfway` in `herald/drawing.py`), or it comes out behind his neck.

## Two on one sheet, and a night (Shadowed Pip, 2026-12-24)
`src/handdrawn/pip/`: a boy, and his blanket that has grown a face, ears and arms and holds him. `things.py` draws what his games are played with.
- **His moves are the games of a child who can't sleep**, and the dark plays them: pat-a-cake, shadow puppets, the hand under the bed, hide-and-seek,
  BOO!, blowing out the candle, his toy. The rule that ties them together is a child's, too: in the light nothing can get you.
- **The one who is held keeps the colours of the day**, alone in the picture. So he is found at once, and nobody takes him for the monster.
- **What he holds is seen whole in every view** ("front view where the hand hold the doll is bad", "side view has double hands", "cannot see the doll
  clear enough"). From the front his hands lie at its sides, not over it; from the side one arm and one hand, the other is behind; from a quarter view it
  is held out before the chest, so that its face, its hair and its sword arm show.
- **Eyes and mouth are placed by the pixel in every view, and for every expression again** ("the mouth and eyes on side views/diag views are bugging"). From
  the side there is one eye, on the edge of the face, and a mouth of two pixels at its front; in a quarter view the far eye is a pixel narrower and nearer the
  nose, and both stand in one row. Look at every face at 8 times its size, standing in a row.
- **The night is a multiply on the floor alone** (`night.gdshader`; `bdMap` on the page), in hard steps with a checker between them. He, his hands and the
  candles keep their colours, or nothing could be read; Lio and the columns get the night's tint while they stand in the dark.
- **A shadow that strikes lies over its red marker**, or it pales just as it strikes. Only what would hide all of its marker (the boot's sole) lies under.
- **What comes up before Lio shows no more than its fingers** until it strikes, or stands behind him. Whoever leaps at him lands behind him, so that one sees
  both their faces.
- **A thing that a blow can touch must not draw his aim** from the boss (`Actor.thing`): Lio aims at a dark candle only with no foe in reach.
- **On the page** a canvas path has soft edges: fill outlines row by row (`bdFill`). A perfect Step wants the boss himself, not the place of his hand. Let the
  demo fight a whole fight with each of the six classes: that found a class that could not strike at all.

## A thing that is alive, and fog (the Lost Caravan, 2026-12-24)
`src/handdrawn/caravan/`: a covered wagon that hauls itself along by its arms. Its hard parts are solids laid out once and seen from eight sides
(`lib/plate.py`), its arms, eyes and rags are the pen's. `things.py` draws what its fight is played with, `freed.py` the crew.
- **What is missing tells the story**: no horse, only its shafts, collar and bells. The two lanterns in the dark under the hood are its eyes, and they are
  the lights that come through the fog before it does.
- **A wheel turns as fast as the ground goes by**, and the hands that haul it hold the ground: `TREAD` and `RUN` in the game are what the poses are drawn for.
- **What was done to it must be seen.** It lost its right front wheel on the far side as often as not. Now it slides round to a side that shows the gap
  (`SLEWS`), and the wheel rolls out before it, where a hand comes for it.
- **An arm that reaches over the floor isn't in the sheet**: the game strings it along its lane (line, cloth, shade, light, a seam every 17 px, a patch at every
  elbow) with a drawn hand at its end, one of sixteen ways. It bends about its shadow, never its lane, and starts where a sleeve comes out of the wagon.
- **An arm has a place of its own in every view** ("diag view hands position from the caravan are awkward", "the arms position too, not just hands"): from
  one pose alone the diagonals got a far arm that ran out flat and dropped at a right angle like a pipe, roots cut off flat on the hood's rim, two hands on
  top of each other in the walk, and from behind a hand with no arm. `STAGED` and `ARMS` (`skeleton.py`) say for each arm in such a view how far ahead and
  out its hand holds the ground (always by the same amount, or it slides), where it comes out of the dark, which way its elbow goes and how long it is. Look
  for: an elbow on either side of what lies between them, the two hands apart, the forearm in one line with its hand, a root that fades out of the dark, and
  never a hand over the face.
- **What stands outside a body is before it on the side we see and behind it on the other** ("diag back & front view: the back wheel position is incorrect").
  Ordered by how near its middle is, the near back wheel lay under the bed in the front diagonals and the far one over the tail in the back ones, though each
  stood where it should. Ask of every pair that overlaps which plane parts them, and which side of it we look from. A wheel then covers what was drawn where
  it stands (a hand on the rail, a name board, a lamp's light): move that to where it is seen whole, or leave it out. Count what shows of each small part in
  every drawing, to find the ones cut to a scrap.
- **Take the proportions from a real one.** Its rear axle stood at the very end of the bed. The Henry Ford museum's Conestoga has wheels of 47 and 63 inches on
  a wheelbase of 86: at our wheels' size that is 3 px further in, with the tail hanging over behind them.
- **A hand of 14 px is placed pixel by pixel**, one drawing for each way it is seen (`PLANTED`), with the wrist at the forearm's end. In the air (`loose`) it
  points as its forearm does, with its back to us, so that five fingers are always spread. Computed fingers were a claw beside the arm.
- **A sleeve is lit pixel by pixel as a round tube** (`round_`). Bands of light and shade laid along its middle looked knitted at every slant.
- **What is thrown breaks where it lands** ("lost cargo thrown objects must be crashed when they hit the ground"; `crash.py`). Three drawings tell it: squashed on
  the floor, sprung open with all of it in the air (the furthest it goes), then it rains down. Every kind breaks as what it is (boards and straw; staves, a hoop
  and a splash; a cloud of flour), and a wreck that can be told from the whole one stays, because the fight needs it. Two layers: what lies on the floor goes
  under everyone and is gone after 2.6 s, what flies goes over them.
- **Fog is hard steps too** (`fog.gdshader`; `lcFogs` on the page): a veil that lies on the floor and takes the day out of it, and a bank that hangs in over
  everyone from the edges, in four tones with a checker between them, its own banks behind it. Its first version was grey smears, and beyond the arena's
  edge the plain dark showed: let it billow outside too. Whoever is in it shines through (eyes, lanterns), and Lio always has his opening.
- **What leaves the picture must be gone, or shown.** Hands stuck out of the fog where it was meant to be away; it now waits 92 px outside.
- **A word that is shouted is drawn letter by letter** (MINE!), in the colours of the last one (BOO!). Never two of them at once.
- **Three people are three shadows** and need room (`clear_of`, `lcClear`): on the floor, beside the columns, off Lio's toes.
- **On the page** fog by the pixel is dear: compute what drifts twelve times a second and only Lio's opening, the lamps and the burning in between. Measure it in
  Chrome slowed down six times (`Emulation.setCPUThrottlingRate`): a picture took 4 to 8 ms then. The act of a move must not use the engine's own names
  (`again` made it do every move twice).
- **Let the page's fight end and begin anew.** Pip's night never came back in the second round, for as long as only first rounds were looked at.

## One who sings, in water (the Siren of Grey Water, 2026-12-24)
`src/handdrawn/siren/`: a merfolk woman on a black rock, a white flag in her hand. `things.py` draws the water and all that her song does to it, `freed.py`
Teacher Maris.
- **Her fight is one sentence: what she sings, the water does.** Each move is another thing that a song can do: it comes back a bar later (the Refrain), it
  draws you (Siren Song), it is held so long that the water takes its shape (Hold the Note), others join in after it (the Choir, a canon). One rule lets
  Lio answer: a blow sends home what the song carries (a note, a boat, a voice, she herself by her flag).
- **There is no sound, so the song is drawn.** The flag is a baton: each stroke is a beat, and a note flies out with it. The rings fill to the same beat, and
  the water answers in the same order. The song that pulls is five lines that leave her throat as a thread, open into a stave and fray out before Lio, notes
  running along them; it gets thinner with every lantern that is lit, and it ends at the column that he stands behind.
- **A held note is a Chladni plate**: `cos(distance) x cos(ways round)`, outlined and filled in a checker from the loudest place outwards (`figure.gdshader`;
  `sgFigure` on the page). Half a wave further on, loud and still change places, so the same spot can't be right twice. Put the loud part where he stands, or
  one time in five nothing asks him to move.
- **What she leaves is not drawn on her.** She dives off her rock, so the rock, its surf and its rising are a sheet of their own, and she is drawn without it;
  `behind_rock` leaves out of her what it hides. Both take their place from the same point, and `rock.up` says how much of it stands in each drawing.
- **The flag flies away from the hair, in every view.** Both were on one side in half the views, a white rag in a teal mass. The hair streams one way on
  the picture and the cloth the other (`FLY`), her staff stands 11 px or more off her head's middle (`ROOM`), and only then does each have an outline.
- **Hair under water is two streams**, that part into locks near their ends. At rest it hangs low; it is drawn in as she takes breath, and it stands out all round
  her as she sings: her size is how loud she is.
- **Who wades is cut off at the water line** (`Actor.sink`: 4 px, 6 when the tide is high), has a ring round his legs instead of a shadow, leaves one at each
  step, and what he kicks up is spray (the dust, tinted).
- **The floor under the warnings must be calm.** The first water had drifting blots and a bright net of light, and no ring could be read on it. Now it
  is one slow net, eight drawings in four tones that go round, bent so that no straight line repeats, and dark where the red will lie. The shrubs and the
  columns stay dry: they are cut out of the sheet.
- **Water comes in waves**: its edge runs forward, draws back a little, runs on, with foam on it. When its colour changes it does so from a point outward
  (dark from her as she calls, clear from where she fell), never all over at once.
- **What swims is told from three things**: a dark shape under the water (sixteen ways, smooth), the flag that cuts the water over it (eight ways), and the rings
  behind it. Where she will come up is a ring before she turns for it.
- **What hangs in the air doesn't push** (`Sung.NOBODY`): a note over his head eased him 6 px off his place, and only a test that asked where he stood said so.
- **On the page** no two bosses may use the same name for the shape of a move (`GB_DUPES`): the Mirror Knight had `under` already. An effect's light lies as far
  above its place as its own picture has it: measure it once (`sgFlare`).
- **Test a fight by parts** (`scripts/godot test siren`, a quarter of a minute): each boss is a function of `slice_test.gd`, and the whole test runs them side by side. Put him
  where the check needs him in every frame, or chance decides (a boat that comes round the other side, a note that hangs over her).

## One that wears the mud (the Bog Wyrm, 2026-12-24)
`src/handdrawn/bogwyrm/`: a salamander's head and neck out of a hole, all of it mud but for two small blue hands. `whole.py` draws it at full length, `things.py`
the marsh and all that mud does, `freed.py` the Marshmother.
- **Her fight is one sentence: the marsh is dry, so she wears the last of its mud, and the mud fights.** One rule comes out of it, and every move keeps to it: dark
  is wet, keep off; pale is dry, one blow and it breaks. It came from the animal: real sirens dig in and wear a dry skin till the water comes back.
- **Then its colour is a word, and nothing else may say it.** On the page the knight's blows dazzle, and that tints a foe gold: wet mud looked dry. No tint of
  any status lies on it now (`gbDraw`).
- **"The open mouth is so weird"** (the user, on the first one): two jaws like a duck's bill, rows of teeth, a throat that began at the lips. A mouth is **one gape**:
  skin at its corners from the upper lip to the lower, the inside darker the deeper it goes, the tongue low on the floor of it, a lip one or two pixels thin, no
  teeth but two fangs. From the front the head is thrown back less than planned, or one looks up its palate.
- **Eight sides of a tube are inked, not drawn eight times**: neck, skull and jaw are solids laid out once (`lib/plate.py`), and the folds run round them unbroken.
  What grows on it (gills, reeds, the lily) has fixed roots and a lag with a limit: stretched, a gill was a rope.
- **A long body is strung along a line** (`whole.py`): half an ellipse from hole to hole and straight down from both, in sixteen ways, so a leap or a stitch can
  lie at any angle and nothing is ever turned as an image. A seam is one stitch, many times over. Its tail thins to a point: cut off, it was a hose.
- **It never stands on the floor, it comes out of it**: the hole's far lip lies behind the body, the near one before it, its hands on the rim, and no shadow.
  In the air it has one, an ellipse along its way that grows and shrinks with what is over the ground.
- **Dry is another palette and cracks in fixed places**, so it can dry while it moves: from the head down, over the last drawings of the shake.
- **Where it swims the floor says so**: slabs that tilt up over it every 13 px and settle behind it. That is its anticipation; the ring comes only then.
- **A warning for what already lies over the floor goes on top of it.** The mark of the tightening thread was hidden under the loops: each loop carries its own now, drawn
  over it, and trembles by one pixel.
- **Eight views, a narrow strike, a player anywhere**: at 19 degrees off its line he stood untouched. It comes up only where he lies on one of its eight lines.
- **What is drawn round a player has to be seen inside, too**: swallowed, his lantern shines through the neck, and sinks with each chew.
- **Film what the demo's Lio is too good for.** He never gets swallowed, never leaves the dry coat standing. A film of one who stands still showed that the page let him
  out before the spit, unthrown; the tests and six whole fights had passed.
- **The tests run on a counted clock** (`Game.counted`, `--counted` with `--fixed-fps 60`): the game's time is its ticks, not the wall's. All of it takes 25 s
  instead of a minute and a half, and nothing depends on how busy the machine is.

## One that is a mountain, and all that rolls off it (the Avalanche Troll, 2026-12-24)
`src/handdrawn/troll/`: a mountain that walks on its knuckles, in a nightcap. `things.py` draws him rolled up, on his belly and asleep, and all of his snow; `freed.py` Old Grumbles.
- **His fight is one sentence: an avalanche starts small and grows as it rolls.** One rule comes out of it, and every move keeps to it: near him it is still small,
  far off it is big. It turns round what one does with a giant, which is to keep away from him.
- **The floor keeps the score.** What rolls takes the snow along and leaves bare stone, a ball grows only by the snow in its way, what walks treads it down, and it
  snows into the tracks again. The game holds that in a small picture that a shader reads (`snowfloor.gdshader`), the page in a plain array and two
  masks, laid together anew only when something has changed. Snow has a lip: two pixels of shade along its lower edges, or the bare tracks lie on top of it.
- **What grows is drawn at every size** (seven snowballs, three of him), never scaled, and its shadow, its reach and what a blow does to it go by the size.
- **An avalanche is cloud upon cloud, not a shape**: one smooth tongue of it was an icicle. Rows of powder, the biggest at its front, the last of them crumbs.
  The same powder set round an ellipse is the ring of his thump: 60 of them, and a size bigger every 30 px that it has run.
- **A quiet place cut out of a red one leaves slivers beside it.** A strip of red under 7 px wide between it and the edge turns quiet, too: nobody sees it, and it would hit.
- **What lies flat lies under everyone** (him on his belly, his shadow, his print): over Lio, one arm of his hid him. Rolled up he is sorted by where he touches the ground.
- **Where the rule sends Lio, he must be seen.** Close to him it is safe, so behind him, too, and there the broad back hid Lio whole: his edge in gold
  (see-through-cover). Film the hero at every place that the fight calls safe.
- **A daze is shown to us, whatever way he fell**: he sits down with his face to the front, or nobody sees the eyes go round. No heap may land in front of it.
- **Whatever moves on its own meets him, too.** A ball that came back off the wall rolled right through him. All tests had passed; a film of the page showed it.
- **What wears a thing down does so once.** A wave of 60 puffs broke one heap several times over, a puff at a time.
- **On the page everything in a fight lies in one list**: mark a new kind with one field of its own (`drift: 'ball'`), not with a flag. `ring` was already the knight's bell.
- **Another drawing size needs its entry in three places**: `cast.json`, `page-data.js` and the sheet. With the old one left in the page's, Old Grumbles lay there in pieces.

## One who waits, and all that he leaves hanging in the air (the Ice Warden, 2026-12-24)
`src/handdrawn/warden/`: an orc guard in black ice, at attention for seventy years. `things.py` draws all of his ice; `freed.py` the old runner.
- **His fight is one sentence: ice waits.** Whatever he strikes hangs in the air and does nothing; when he stamps his spear it all goes on at once. It came
  out of the story ("someone will come") and not out of "ice": frost rings, hail and a gale, his first moves, any ice boss could have had.
- **What waits can be cleared away**, a blow for each, and if nothing is left nobody comes, and that is his weak moment. A threat that one can only watch
  is a timer; one that can be undone is a choice, all through the fight (hit him, or clear the air?).
- **Every way is shown before anything moves**: red dashes march along it from the thing to the wall. With 17 of them in the air it is still readable,
  because the floor is calm (the frost is one shade lighter than the stones) and nothing else on it is red.
- **Ice is dark where it is thick.** Blue-black planes, a hard light on each edge that faces the upper left, one white crack, never a soft glow. What he
  leaves behind is the pale ice, so that he and it are never one blot. His own warm things are two: the eyes and the brass tube.
- **A stride kept in ice is a drawing of its own** (as Marey's runner has all his strides in one picture), not a tinted copy of the run. Closer than 56 px
  a row of them is a wall: he comes home by another way, and none stands within 40 px of him. Lances from the same spot stand one behind the other.
- **Lio behind a statue or in the block must be seen**: his outline in lantern gold, and no bar of light in the ice across his face.
- **A letter is read at once or not at all.** The three dots of "..." had drips of ice on them, and were mushrooms: plain round lumps now.
- **At his end he needs room.** Struck down at the edge of the field, the old man knelt half outside the picture: he reels to where he fits as he falls.
- **A colour that a class lays over a boss** (the archer's poison) turned him green for a whole fight: at most a fifth of it for one who is made of a colour.
- Tests fill `game/`'s art folder anew: whatever copies that folder (films, long fights) runs before or after them, never beside them.

## One who teaches (the Black Knight, 2026-12-24)
`src/handdrawn/blackknight/`: Aldric's old armour gone black. `things.py` draws the circle, the footprints, the pages and all the rest of his duel.
- **His fight is one sentence: a duel with him is a lesson.** It came out of what the documents say of him ("corrects Lio's stance, never cruel"), and out of one line of the
  script ("Left foot forward"). His first moves were a list of sword moves, and any knight could have had them.
- **Two footprints say all of it**: where to stand and how, the left one ahead. A safe place inside the red is an invitation, so the way to win leads into the danger.
  It is found at once because it is the only warm thing on the snow, it has a ring that closes when it is time, and the next pair lies there already.
- **Who misses is taught, not punished**: once more, slower to come, and then a tap that does no harm. A player who understands nothing learns it from the boss.
- **Black plate has hardly any black on it.** One sees what it mirrors: a cold line along each edge that looks up to the left, the violet of his lantern on the side
  where he holds it. The rest of the light belongs to four small things: eyes, cracks, flame, frost.
- **What he holds is seen whole in every view**, the hand behind him, too (`RESTS`: the body turns a little until it is). Sword and lantern never cross.
- **His dark lies over everybody**, and over it only what the player needs: his eyes and his flame, the red line and the footprints. Test for each of them on which side of the
  dark it lies (`z_index`, and the page's order of drawing).
- **An ending that is played out needs its own stage.** Put where the last blow fell, Lio knelt behind a column. `_clear` (the page: `bkClear`) moves the whole scene until none of
  the six is hidden, and the test tries every place in the field. All that still burns or spins goes out first, and nobody has a number over his head.
- **Rather in the middle, but near enough**: he took his stance pulled to the middle of the snow, and Lio at the lower edge was too far off for all that he taught, and got nothing but lunges, for ever. Let the hero
  stand still in every corner once and see whether the fight still comes to him.
- **A page of a journal at 48 x 60** shows one thing: a line of the star, a sun, a lantern.
- **A light that a class lays over a boss** (burning, holy) made the black armour brown: at most a twelfth of it on one who lives by being black.
- When a source file of an older boss is touched (his `Eye` came from the Warden's), draw all of that boss with the old and the new source and compare the pictures byte by byte: 624
  drawings, 8 processes, a few seconds.

## One who makes the player's ground (the Sandshade Scorpion, 2026-12-25)
`src/handdrawn/scorpion/`: eight legs, two pincers and a tail on one skeleton, all of it solids laid out once and seen from eight sides. `things.py` draws the sand, the
glass and all the rest of its fight, `freed.py` the small one.
- **Its fight is one sentence: sand is its element, glass is Lio's.** It came out of "black glass and sand" in the documents, and out of a true thing: sand that gets hot enough
  is glass. Each of its moves either makes glass, or is undone by glass that is already there.
- **The player places it**, since it stings where he stands. So the trick has to be his: as soon as the run-up led over glass by chance, it slipped nearly every time, all by
  itself, and that was no trick any more. Now it picks a way without glass, and only he can bring glass into it, by where he stands.
- **What is used up is seen on the body.** Five glasses full of noon: they go out one by one as it burns, and fill again. No bar needed.
- **Something made of a boss's own stuff must not have its tones.** The first panes were black glass, as it is: over them its claws were gone, and below them its shape was. Cold panes are a
  smoky blue-grey now (`PANE`). Look at everything that lies on the floor both over and under the boss.
- **Pieces that lie over one another are one** if all their rims are drawn first, then all their insides, then what shines on them; and what is seen through them is cut out by the
  insides. On a ribbon only every fifth bead glints, or it is a string of beads.
- **Red on red sand is no warning**: the marks here are a darker crimson (`A8143C`; `M.red` on the page).
- **Distances are measured over the ground** (`Dunes.far`, `ssFar`), which is flat by half: ring, hit, pull and wave are then the same ellipse, with one number each.
- **Its reach is what one sees of it.** It ran Lio down with its body only: in a corner its pincers lay right on him, and nothing happened. Now they count.
- **Let the hero stand still in every corner for the signature, too.** The sand pulled only within 150 px and the wave died 25 px before the lower edge, and whoever had gone down there never
  noticed the best of the fight. Every other move had been tested in the corners, and a film of a Lio who does nothing showed it.
- **On its back it is another animal**: the belly has no glass on it, only sand. The colour says that it is soft now, before a number does.
- Eight views of a long tail are big pictures: 211 MB as it stood, 154 MB with the tail curled closer over the back, and it looks more like a scorpion.

## One whose work the player finishes (the Cinder Golem, 2026-12-25)
`src/handdrawn/golem/`: a stove on two short legs, all of it solids laid out once and seen from eight sides (the scorpion's `Eye`). `things.py` draws the hall and all that is made in it,
`freed.py` the Forge Warden.
- **Its fight is one sentence of the script: "it just… makes, and never finishes". So Lio finishes.** One rule for six moves: what is hot takes one blow of his and flies home, what is black
  is scrap. A sword in the floor, a bar on the anvil, its open grate, three flaws in the great sword: each move has its own moment for that blow, and none needs a word of explanation after
  the first.
- **The heat is the clock.** White, yellow, orange, red, black: how long there still is stands on the thing itself. No bar, no number. Whatever takes a blow glints; nothing else does.
- **Show the signature from the first second on.** The mould of a sword as long as the hall lies in the floor through the whole first half. Nobody asks what it is for once the iron runs.
- **Two at one anvil** is a real thing: a smith strikes, and in the gaps the striker does. A rhythm for two is a fight in itself: its blow, his blow, its blow.
- **Iron is dull where glass is glossy.** A few flat tones, a lighter edge where a plate begins, bands and rivets, and rust-red on each side that looks to its own fire. The scorpion before
  it was black, too: they must not be the same black.
- **Red on a floor lit by fire** is a colder red (`E4304C`), and what is red shrinks as it comes true: where the iron has run the mould isn't marked any more, for there it is iron.
- **What is red is what hits.** Its anvil was tested with one radius for both of them: too wide for him, who stood clear of the ring, and too narrow for the golem, whose shoulders it hit in
  the picture. Two bodies, two numbers (`UNDER`, `BROAD`).
- **A thing that stays where it fell needs room for whoever works at it.** The anvil hops to where the golem can stand behind it (`_place`), or it forges from inside a wall. And its pen has
  to hold in the gap between a column and the wall as well: now and then a fight ended up in there, until `_shut` knew of it.
- **Two copies of a column cover, and one is 3 px off**: the page draws its columns 3 px lower than the game. Lay the covers over them in a close picture, on both.
- **The page's Lio who only steps** looked for the old kind of strike, so against all bosses with a script of their own he just stood there. Now he steps as the blow falls, in the one
  function that every blow goes through (`cbStrikeHero`). Try each choice of that list with a new boss.

## One that takes its coat off (the Magma Drake, 2026-12-25)
`src/handdrawn/drake/`: a dragon under a mountain, and the same dragon without it, on one skeleton. `things.py` draws the crater and all that moves on it, `freed.py` Ember.
- **Its fight is one sentence: it is too heavy to fly.** So its weight is what Lio works with in the first half (he goes up on the other end, it loses its balance, its club sticks), and its
  lightness in the second (his single step flings it, its own breath blows it away). Turning the rule round at half time gives a second fight that needs no new explanation.
- **Two animals, and one of them inside the other.** The head and the wings are the same in both, to the pixel; only what they sit on changes. That is why the wings look absurd on the first
  and right on the second, and why everybody knows it again.
- **What goes round needs more than eight sides.** A stream of lava that swings after Lio cannot leave a mouth that turns in steps of 45 degrees. With one skeleton for all views, 24 sides for one
  action are cheap: a sheet of their own (`magma-drake-spew.png`), and only the row is chosen by the angle.
- **A floor that moves is drawn only where it moves.** The rock is one picture, and every basalt column is a small one that can stand from 6 px lower to 16 px higher (`key`). Whatever is at rest
  is not drawn at all. So a blow can run out through the whole floor like a wave through the keys of a piano, and a seesaw is only a list of columns with a place between its two ends.
- **It must not lie where it can't be seen.** A small boss behind a column of 50 px is gone, and once it even died there. Whatever stops it (a BONK, a skid, its last fall) sends it on to
  the nearest place with nothing standing before it (`_seen`), and far enough in for all of it to be in the picture. A bounce is a good reason to move.
- **A second time must be another thing.** PFFFFT twice alike had no room and no point; so the second time it has understood, turns its back on him and rams him.
- **One band all round, not four strips.** The warning along the rim was four rectangles, and their corners looked like a mistake.
- **Who is up in the air pushes nobody.** While it hung over him, its body shoved Lio out of its way: it leaves the group `foe` as long as it is more than 30 px up.
- **No turn without a drawing that has had its time.** As it turned for its club its feet went so fast that none of its drawings was up for 75 ms (`_stood`), so it never turned. Slower feet.
- **A thing that hops is met as wide as it is drawn.** Bolts only met the middle of its old tail, and it hopped on under seven of them.

## One whose room is the rule (the Echo of the Last Night, 2026-12-25)
`src/handdrawn/echo/`: a giant of night that leans on a round table. `things.py` draws the hall and all that comes back in it, `freed.py` the Council Stone.
- **Its fight is one sentence: here everything comes back, and it all comes together in one place.** The rule is the room's, not the boss's, and it is true: in an oval all ways from the one
  focus by the wall to the other are equally long. So it isn't drawn, it is reckoned (240 rays), and the ring gathers by itself, with gaps where a column stood in its way. A fact that one can
  look up needs no explanation in the game.
- **One who never walks gives his walking away to the room.** It stays at its table, so his path is the hall's length: over to the Stone, answer, and back to the table while it holds its ears.
  Whoever wouldn't move at all is swept off.
- **An echo is its smear.** What it was one and two drawings ago stands behind it, flat and paler. That is cheap (the same drawing's outline), and it says what it is.
- **What has to be struck in time comes first** (`first`, in `hero.gd` and `cbMark`): he turned to its fist, because that lay nearer, and the star burst beside him. And every kind of blow has
  to reach it: the Titan's punch looked only for enemies.
- **What he must hit must not stand behind him.** The star hung on the Stone, and there Lio stands: now it hangs 20 px higher.
- **Measure where people strike from, over the ground.** Its arm went round 80 px, and the Knight struck from 80 to 100, so nobody was ever swept. The ground is seen at a slant: 45 px down the
  picture are 90 over the ground.
- **Let every class fight it, and count what the damage comes from.** On the page every bolt and arrow passed 3 px short of so small a body (`r: 10`) and died on the table. No film showed it, because
  the answers alone still won the fight: it only took twice as long. Time and damage by state (`leans 39 s / 0 %`) showed it at once.
- **Dark is not a black veil.** The night multiplies the hall's own colours and leaves Lio's light and the lamps out; and the lamps' pools warm the floor, then add a little shine. A coloured
  multiply alone turned green stone greener.
- **Those who sat here are the villagers whom one meets in the game**, cut at the waist, in the colours of the sea, and golden
  once they have been heard: so each people is known at once by its outline.

## One who is many (the Long Night's Vanguard, 2026-12-25)
`src/handdrawn/vanguard/`: a small captain on a shield, and the crowd that carries him. `things.py` draws one soldier and the street, `freed.py` the banner.
- **The rule can be seen before it is told.** Whoever has nobody beside him has a gold outline, is `first` for the hero's aim, and falls at one blow; all others ring. After one CLANG and one row
  of dominoes nobody needs the guide.
- **One soldier, drawn once from eight sides, is a crowd.** He stands, marches, levels, thrusts and falls three ways; the line, the ring, the file, the lane and the waves differ only in where
  he stands. Two kinds of helmet keep them from being wallpaper.
- **Dominoes run at one speed**, however hard the first was struck (62 ms a man). So the wave can be followed with the eye up to the captain, and he falls last, one drawing after the shield under
  him is gone.
- **The one who falls must be the one who was tall.** He is a giant only as he is carried: four men and a shield, then a helmet too large for him. When he sits there he comes up to Lio's chin. No
  other drawing says so well what the fight is about.
- **Where there is no street there is nobody.** Soldiers who would stand in the wall go under and come up when there is room. Then the *last* one is somebody else, so ask who has nobody beside
  him each time, never once at the start.
- **A chain has two ends.** The tripped one starts it, the captain ends it; but a row that comes down the street has no captain, and a ring closes on itself. Whoever joins late must still fall (`_ends`).
- **A path is a list of places.** Each in the file runs where the one before him ran (`Train`), so it goes round corners by itself, and he can meet it.
- **A warning that nobody can stand in has a hole.** The line's red began 24 px from him; at his very feet it did no harm, and the bow's demo player had found that place. Test every spot.
- **On the page shots have to learn what stops them** (`halts`): a bolt that ended at a covered man's shield had also ended at the golden one's, without counting for him. And the bot shoots at what
  it can reach (`aims`: from Lio to him nobody else is within 10 px of the line).
- **The room tells the story without a word**: six windows, six shutters, in the order of the chapter. They stay shut in the morning, too.

## One who turns her back (the Shadows of Despair, 2026-12-25)
`src/handdrawn/despair/`: Elise and little Mae, hand in hand, as shadows. `things.py` draws the square in six lights and the townsfolk, `freed.py` the Book.
- **The rule is a fact, not a rule.** A shadow falls away from the light. So nobody has to learn where she stands, where she looks or what moves her: whoever strikes the lantern once has seen it
  all, and every move is that one fact again (a wheel of shadows, a light carried off, a light shut in).
- **Her light goes with her.** All others are lit from the upper left. Behind her there is always the lantern, so in every view a warm low light lies on her back, and only a faint cold one comes
  from the upper left. That is what makes eight views of a back worth drawing: braid, bow, scarf, Mae's two bunches.
- **Darkness is drawn, not laid over.** One sheet holds the floor six times, in the tones of the night, the rim, the light, right beside the lantern, the grey light and the morning; each pixel
  is taken from the one whose light falls there. The edges are broken up in an even grain. A black film over a lit floor is mud, and it brings colours that nobody chose.
- **One sum for the picture and for the harm.** Whether a place is in a shadow is asked in one place, by the floor and by the blow alike, so the red line is exactly where it begins to hurt.
- **Three signs, each with one meaning**: a dark band is only a shadow; a red line round it, and it fills up: it wakes; black, with hands in it: it hurts. Lio's own shadow is the first kind, always.
- **What has the only colour gives the warning.** In the dark there is nothing of her but the scarf, and it lies where she will come.
- **What can be pushed can be pushed against a wall.** Those who form a ring round the lantern need room: hands push it out into the square first. And in the grey light the townsfolk must stand
  where the hero doesn't hide them: in a bow, not in a row.
- **A move that the player starts himself needs a pause.** Come Here came twelve times a fight at first, because standing before her is what one wants. Now there are nine seconds between two.
- **A fight that cannot be won is still a fight.** Up to ten percent all of it counts, and then nothing that the player does is taken from him: it is a scene of 22 s, and he may watch. It uses what
  he has: his fall for the knees, his cast for the page, his stroke for the one swing.

## One that was plaited, and a wall that walks (the Thornwall Sentinel, 2026-12-25)
`src/handdrawn/thornwall/`: a gate that tore itself out of its wall. `things.py` draws the wall, the road and the canes, `freed.py` the gate as it stands open.
- **Ask what it was, not what it looks like.** "A guardian of woven thorns" can be any golem. It came out of a wall that has been shut for seventy years: so it is the gate. Then its parts are a
  gate's (posts, wings, an arch, a clasp), its moves are a gate's (nobody in, nobody out), and its end is that it opens.
- **The weave belongs to the solid**, not to the picture: ropes of cane round the limbs, a slant plait on the body, rods in and out between the posts of its wings. It turns with the body, so it
  can't swim.
- **Wattle isn't masonry.** Short grey blocks in rows were a stone wall. What makes it wattle is the posts, in the colour of the living cane, and rods that go in front of one and behind the next.
- **A rope along any curve, from links.** Nothing is turned: a link is drawn twelve ways, 15 degrees apart, and laid every 5 px. First the dark line of all of them, then the thorns, then the canes
  themselves, so no link has a line round it. Thick near the hand, thin at the end. All of the net's go onto a sheet of their own, laid anew fifteen times a second.
- **Blossom, but still a gate.** The first one was a white cloud with a hole in it. Post and arch must be seen between the flowers.
- **Dust at even distances is a tidy row.** Before the walking wall it comes at uneven places and times.
- **It follows him by its stride.** To the side or backwards, the drawing goes with the px that it has gone (2.84 a drawing), never with the clock, so its feet stay where they stand.
- **What is fastened to something moves right after it, in the same step.** The gate lagged a frame behind the wall that carries it, and stopped half a px short of its place.
- **A step towards it sets one free**: a rule that goes against the hand has to be seen. While he pulls away the cane is red and tight; as he goes back it hangs through, and at 22 px he is free.
- **Two sentences, both in the first half minute.** "None enter" belongs to its first move, "None leave" to its net. As the net came fifth, the Knight never had it before the wall began to walk.
- **On the page, play each fight on into its next round.** `e.scripted` stayed on after an end that is played out, so after the Black Knight and after the Shadows of Despair nobody ever came back.

## One made of ink, and a floor that is written on (the Codex Guardian, 2026-12-25)
`src/handdrawn/codex/`: what a book leaves behind. `things.py` draws the vault and all that writes or is written, `freed.py` the pedestal.
- **Ink is black, so its form is its lights.** Small, hard, and where the form turns; and what it runs down in must be seen against pages. All dark, it was a hole in the picture. The pages carry
  the silhouette, the ink carries the movement.
- **The rule of the fight is a weakness, not a shield**: it must read, so whoever writes leads it where he wants. The player's own walking is the weapon, and what hits him is what he writes with.
- **A line is read beside it, not on it.** It stands on the far side of the line and looks down at it, so one sees the finger, the steps and Lio. Its finger's place is known for all eight ways
  (`FINGER`), so the nib goes from step to step, and the body goes after it.
- **What is written is seen in the order it was written**: wet, dry, read. One that is read fades, so one sees how much it still has to pay for.
- **It read too often at first**, and its own moves never got their turn: nine steps make a line now, not five, and after each reading it does two things of its own.
- **A small helper that crawls after the hero is useless; one that is a wheel is a move.** The snail was a quarter of his size and touched him if he waited. Now it is as big as he is, says where it will
  roll, right across the floor, and *his* blow says where it goes then: into the next one, or into its master. A helper needs a lane, a number, and a use for the hero.
- **Hatching is a good way to many strokes**: three beside each other, three across. One sees the pattern, so one knows where the next gap is, though nine come in two seconds. Its strokes go on under the
  shelves where it must, or somebody at the wall is never crossed out.
- **It must not stand in front of him while it only stands there**: it glides on till he can be seen (`_shows_him`).
- **A brush stroke is hairs**: each has its own end and runs dry by itself. Its noise changes slowly along the line, or it is made of blocks.
- **A page that turns is shown column by column**, the further from where it is bound, the higher up. No rotated picture: every column is a whole pixel wide. It stands up, trembles, and falls in
  seven drawings, and what is not under it is shown long before by its holes.
- **A warning that covers the whole floor must cover all of it.** Lio, thrown into a corner, stood 2 px below the last line, and above the first one, and nothing hit him there. Put him into
  every corner, as far as he can walk, and ask each move (`no corner is safe` in the tests). A line through him that is held inside the room is moved along itself, or it goes past him.
- **Something that lies over the hero needs a point ahead of him** for his blow. With no way from him to it, it counted as behind him when he looked left. Test such things looking left as well.
- **What goes by faster than one can strike needs its wake to count.** A blow lands 0.13 s after the press, and by then the quill is 66 px further on: in twelve fights nobody ever broke a sentence
  off, though the text says one can. Now the fresh ink behind the nib counts as the quill (`FRESH`; it writes twice as fast since, so more of it counts). Count in the soaks how often each way out is really taken; a zero is a rule that isn't there.
- **Letters are read by the pixel.** The old round d was a 3. Write a whole sentence in the hand, and have it read.

## One who carries, and what one can look through (the Hollow Keeper, 2026-12-25)
`src/handdrawn/hollowkeeper/`: the Black Knight nine chapters later. `things.py` draws the field, the gate, the stars and all that breaks off.
- **The same man is the same solids.** He is built from the Black Knight's own (`handdrawn/blackknight/`), and only what has become of him is new. Whoever has met him knows him at once, by his plates
  and his gait, and sees what has changed.
- **Weight is a posture.** His back is bent, his head pushed forward by what lies on his neck, his feet wide apart, one hand up at the edge. Atlas and the porters of Nepal stand like that. Drawn upright
  with the same crag over him, he only wore a hat.
- **A sword that drags on the ground lies on it.** Its point went below his feet, and the ground's line cut it flat; planted, it ended in a straight edge; in a wind-up it vanished behind his back or was seen edge-on. Count
  in every drawing how much of the blade one sees (its own mask, against its full length), and give each view its own angle where that falls: the point lies on the ground, broken earth stands round what is stuck in it.
- **More of it, not a bigger one.** A sword three times as long as his came out of the pools at first. Ten of the true size, one after the other along the same strip, are stronger, and it is still his.
- **A window is a rule, not a colour.** A pixel with an alpha of one half is a hole, and in every hole one sees the same stars, by where it is on the *screen*, so they stand still while he walks by.
  That alone says that the pieces, the pools, the gate and he are one. Everything drawn has an alpha of 0 or 255, and a test counts it. On the page `getImageData` throws when the page is opened from
  the disk: a cell drawn onto itself four times with `destination-in` keeps what is solid, with `source-over` it fills up, and the difference is the holes.
- **What the player carries has to be seen from all sides.** What lies behind his back lies higher in the picture as he faces us, and lower as he turns his back: so a height for each view (`UP`), or
  from the front only two corners of it stick out from behind his head.
- **Count in the picture what the story counts.** Six pairs of footprints lay round him, and one saw five: the sixth was behind his back, and so was Lio, in the one picture that all of this is about.
  Whatever has to be counted or read stands beside a big boss, never behind him, and a hero who stands there at the end is thrown out into the open.
- **Whoever only stands there must not be rewarded.** The first piece fell right onto Lio, so standing still was the best one could do. Let a Lio who does nothing play every move: each must
  hit him, or ask for one step.
- **A fight that can't be won says so by what it does**, not by a bar that stops: his HP never go below the last mark, whatever hits him, and then the fight itself becomes the scene.

## One in three sizes (Lio's Doubt, 2026-12-25)
`src/handdrawn/doubt/`: Lio at sixteen, as his own fear. `square.py` draws Wickhaven twice, `things.py` all the rest of the fight, `freed.py` the boy, `poses.py` has `sized` and the drawings between the sizes.
- **A size is a number in the skeleton, and a face of its own.** All solids are measured in units, `k` says how many pixels a unit has, so each size is drawn anew and every line is one pixel wide.
  What has to be placed by the pixel (brows, eyes, nose, mouth, freckles) is placed anew for each size and view. From one size to the next he has six drawings, with a gulp before them and
  a bounce after them, and never a scaled one.
- **Size says who is winning.** Nobody has to read a bar: he grows when his friends go, and shrinks when they stay. The notch in the bar is where they go next.
- **He is Lio, so his silhouette is Lio's**: the same hair, only on end, the same scarf, only too long. What makes a shadow of it is that there is one warm thing on him and that his eyes are too wide.
- **Every move is a thing that a frightened person does** (says okay three times, changes his mind, hides his face, runs after somebody), and its answer is a kind one: stay, wait, eat the cake.
  Look for the answer in what somebody would do for him, not in what a fighter would do against him.
- **An answer must not come by accident.** Any blow during "...OR..." made him give it up, so nobody ever saw the second half. Now it only counts from the half that he thought of first.
- **What one has to step into must not begin under one's feet.** The first cake fell right onto Lio, so standing still ate it. It lands a step beside him now.
- **Those who look at Lio take turns.** Four spots of light on one place were one blot. The nearest has him, the others wait round it.
- **What lies in the way is read from above**, so it is written as large as a stone of the pavement, and stays clear of the tablecloth, or white is written on white.
- **A place in two lights is drawn twice, at the same spots** (the houses crooked, the houses straight), and a ring of light shows the second one. It must get to the farthest corner from *wherever* they
  stand: measured from the middle it was right, from a corner it stopped 60 px short. A test asks all four corners now.
- **Whoever is to be hugged shows his face first.** He held out his cake with his back to us, whenever Lio stood above him. He turns to the front for it (`_shows`).
- **For the hug everything that glows is put out**: the ring under Lio's feet, his doubles, sparks, numbers. Two small figures are the whole picture then.
- **Try the fight with a bot that goes the wrong way.** The bow's dash is a flip backwards: it threw him away from the friend he was running to, each time, and
  two whole rounds were lost before anybody noticed why.
- **Dust, soot and fire of any size are many small clouds that are one** (`small_cloud`): each cloud is drawn twice, its edge and its inside. First all the edges are laid, then all the insides,
  so they share one outline, and a fan, a half disc or a whole ring is filled by saying where they go. Nothing is ever scaled.
- **What falls on somebody who has to run comes down at his heels.** Ahead of him it stopped him, and every friend got away. At his heels it drives him on, and whoever runs is safe.
- **Great things that follow him are kept apart by their own shape** (the lids of six eyes), pushed harder than they pull; by a circle round each they lay on one another.

## One made of many (Gloom Colossus, 2026-12-25)
`src/handdrawn/colossus/`: a thousand small ones on one another's shoulders, with the black sun for a head. `drawing.py` puts them on its limbs, `small.py` draws one of them from eight sides,
`fields.py` the wheat by night and in the light, `things.py` all the rest, `poses.rig` tells the game where its joints are.
- **Many are placed by a rule, on a body that is planned as ever.** Limbs and trunk are rows of heads, each row turned by half a head against the one under it, each head lit by where it is, and the
  nearest covers the others (`Eye`). Then it is one silhouette first and a crowd second. Loose heads at the edge, and two eyes here and there, do more for that than more heads.
- **What it does is what a crowd does.** They climb, lose their hold, run home, close a ring, carry the sun. None of it is a giant's move with small ones on top.
- **All of it stands on somebody**, so that is where one strikes it, and what is up there comes down by itself. A boss of this size needs one place that Lio can reach, and that place has to matter.
- **The joints of every drawing are numbers in `bosses.json`** (`rig`: feet, wrists, head; `go`: how far each drawing of a stride takes it). The game plants its feet and lays the arms by them. The depth in
  the picture has to be the same number there as in the drawing (.35): with .5 in the game a planted foot slid 6 px up and down the picture.
- **One formula draws the hand, its warning, and who is under it**, finger by finger. So the gaps in the warning are true, and one can stand in them. The same for its evening shadow, in game and page.
- **It must not stand before Lio.** Its room ends well above the lower edge, steps that would bring it between us and him cost it more, it falls away from him, and it is built again behind him.
- **What lies there has to lie inside the picture**: where its head comes down, where the sun rolls to, where it is carried, each has a box of its own.
- **Only those flash who are struck**, as whole round heads with a ragged edge. The entire giant in white is a hole in the picture, and a straight-edged block of white is a ruler. The number stands at the foot that was struck.
- **No tint on a black figure**: eight per cent of gold over all of it made the black sun brown.
- **The field is the score.** Each light turns the wheat under it gold, and nobody has to explain who is winning. It is a rule, too: whoever stands in it lets go. Then the boss has to know it, and keep out of it.
- **Many lights at one blow are one number.** Twelve small numbers on one spot are a smear.
- **More HP doesn't lengthen a fight in which most of it goes by fixed shares.** 30 % more added five seconds. Measure first, state by state, what takes how much.
- **The page's engine asks its objects for `lights`, `near`, `struck`, `aims`, `drawList`, `fire`, `hold`, `over`, `ground`.** A method of one's own with such a name is called by it, and breaks the page.
- **Count the specks by script** (`pinholes`, in every drawing of every view): one missing pixel in its corona had blinked in 149 of 976 drawings.
- **What a blow does to the ground shows how big it is.** Dust said little; now the wheat lies down all round, its blades bent outward with light tips, 24, 46 or 74 px far (`thud`, `plop`), and stays so in circles (`print`).
- **A hand twice as big is twice as many of them**, never the same ones bigger (`hand`, `mark`, `reaches`).
- **Two hands whose thumbs meet on somebody leave him in the gap between them.** Now one palm comes down on him and the other where he is going. Let a test stand still under every strike.
- **What is thrown out at random is chosen inside the field**, not pushed back into it: pushed back, it all came down in a row along the edge.

## One who gives orders (the Night Herald, 2026-12-25)
`src/handdrawn/herald/`: a robe that hangs in the air, a stiff tabard over it, a mask, and a horn taller than he is, with a cock's head. `wall.py` is Wickhaven's wall, `things.py` the army, ladders, arrows,
letters, the portcullis, the night, fires, flags and the sound, `poses.rig` tells the game where the beak and his own head are.
- **The rule can be in the words.** Every order begins with FALL, so an order broken off is an order of its own. The player reads it, and nobody has to explain it. Two or three words, one after another: each word is a beat of the
  wind-up, and the length of the order is how long one has to stop him.
- **What stands behind something is a picture of its own.** Sky, army, wall: three layers, and the wall has nothing in its gaps. Then he, a ladder, a giant can rise behind it by moving, and the parapet covers them.
- **What rises behind the wall sticks out of the arena's picture at its edges.** The page's canvas cuts it off, the game's window doesn't: `Rampart.Frame` clips it. Only a film of the *whole window* showed it.
- **How high is it at its highest?** A horn held up is 146 px over his feet. Measure that for every drawing (`getbbox`), and choose the place for it: beyond the wall he hangs lower while he blows, and comes up when he looks on.
- **Letters need a calm ground.** Over the crowd nobody could read them: those of his own moves stand beside his chest, on bare stone, and those for the army above it, in the sky.
- **Each word comes out of the beak, and a ring runs over the floor from under him.** It runs over the floor, so it stops at the foot of the wall.
- **What a skilled bot breaks off every time, no player ever sees.** It broke off nearly every order, so he blows some of them from where no blow reaches him. Count for each move how often it comes to its end.
- **Whoever is on the player's side has to do something that one would miss.** Two whom Lio has helped held a stretch of the wall, with a fire and a flag, and stood there: "the companions are quite useless here" (the user). Now one of
  them holds it and throws brands down among the army, and the other fights beside Lio: he fells men, pushes ladders, strikes the Herald while he is open, and sound breaks at him. He may not fight alone in the player's stead
  (a blow of his is worth a third of a percent), he gets out of what is red by himself, and what meets him only throws him back. The wall is still the score.
- **A crowd acts at once.** His men stand in rank and do nothing without an order. Then they leapt one after another, and that was "very slow" (the user). Now eight land in the same moment, one on Lio and seven round him, with room for
  one between them, and the next eight set off before those have got up; and all who stand in rank swing their spears together. What makes it fair is not that they come one by one but that there is always one free place near: look
  for it as the marks are laid down, and leave a man out if there is none.
- **Many rings that touch are one red area with one rim** (`Rampart.Reds`, `NhReds`): forty rings drawn over each other were a net in which nobody saw a way.
- **A warning that covers the floor is a chessboard**: squares as big as a step, first the ones and then the others, so that there is always a way, and it is always the next square.
- **Lio under a sheet is still seen**: a bump goes where he goes, with a light in it.
- **An empty robe is not a body.** The mask fell with the dark of the hood behind it, and it was a severed head. Now the robe sinks, the mask falls alone, face up, and the cap after it (never gore).
- **Look at what two rules do together.** The gold answer of all six was wiped out by the rule that breaks him off, words that stood there when the last blow landed stood there for ever. Strike the last blow in every state once.

## Six who share one fight (the Hollow Vanguard, 2026-12-26)
`src/handdrawn/hollow/`: six leaders on one skeleton. `drawing.py` has tables of what each of them wears, `road.py` is the road (at night, under water, at noon), `things.py` the chairs, the letters and all the rest.
- **One set of poses, six bodies.** A pose is given in lengths of the arm, and `BUILDS` says how long that is, how broad he is and how he stoops. What is only his (he digs, he charges, he howls) comes on top. So six figures cost
  60 actions and not 250, and all of them have one bearing: heads of state, who do things slowly and once.
- **Six silhouettes first.** Fill them black and put them side by side: a barrel with battlements, horns, coral, two ears and a tail, a tall crown, long hair and nothing on it. Colours come after that, twice: the night's and his own.
- **One has the floor, the others sit.** Six who fight at once are a crowd in which nobody is anybody. Those in their chairs are a sheet of their own (sits, hurls), and they do one thing only.
- **The rule can be in how a word reads.** NO, NO: in the middle it says ON. NO ONE has a letter too many for NOON. The player reads the answer off the very thing that is thrown at him.
- **A rule that asks for the opposite of what one is used to has to be seen before it hurts.** Here one stands still: whoever moves has two red rings, one after another; whoever doesn't has a single one, and it is gold.
- **Every word of a leader is his move, and its answer is what he should have said.** Tunnels, and one goes to meet him. Marsh, and one leaves the reeds standing. Look for the move in what he said in the story, and for its end in what is wrong with it.
- **What has been turned round stays so.** The lit chair hurls an ON, the light before it is a place to lure the next one to. Each of them is easier than the one before, and that is the score.
- **A light in a warning's colour is a warning.** The glow beside the dwarf's chair was his people's red, and everybody walked round it. It is amber now.
- **Nothing drawn at no place at all is an error to nobody.** His wolves were invisible on the page (a position that was not a number), and no test and no log said so, only their shadows ran. Wrap `blit` in the check scripts and count
  what is drawn at no number, outside its sheet, or before its picture is there (`stats_page.py` did it over whole fights).
- **A way across the arena needs time for the longest way.** From the far corner she gave up in the middle. The test for it puts *her* into the corner, not Lio: with Lio there it passed, and its counter-test showed that.
- **Sixty actions in a list are sorted by whose they are**, or nobody finds anything in the preview.
- **Old and slow, and one walks beside him**: the last of them is no fight but a way up the road, at his pace. What comes down on the two is as wide as the road, and the place to stand is in the letter.
- **A chorus hurls all at once** ("not intense enough for a boss battle", 2026-12-27). One stone from the left and one from the right was two men throwing. A dozen that land in the same moment, two of them on Lio, is a parliament, and the
  one place where one may stand still is worth more for it. While the one who has the floor does something slow, the others go on: a move of six seconds in which only one thing happens is a rest.
- **When one of them falls, those who are left answer together.** A change of phase is dead seconds, five times in this fight. The rows of NO that began it come down again there, with another gap in them.
- **Shelter is a place, not a strip.** A clump of reeds that stilled the wave behind it for the rest of its way left thin ribbons in the middle of the land, and one stood before the queen dry-shod. The water closes again a few steps
  behind it. The wave's rounded ends may not hide the calm between them either: 7 px of them are enough.
- **Stand beside him while he does his great move**, and see what he does about it. The king only pointed, and whoever was behind his walls with him struck him for eight seconds. Now he gets the flat of his hand.
- **Paving is polygons.** Courses of blocks, foreshortened under an arch, were a wall. The black road is laid like the Via Appia, blocks of lava with many corners fitted into one another (`slabs` in `road.py`).
- **A way of no length strikes everywhere.** At the edge of the land his charge had nowhere to go, its direction was 0, 0, and the band along it held for every place. Look for the shortest way a move can have.

## The hero himself, if he had said yes (Shadow Lio, 2026-12-26; his fight reworked 2026-12-28)
`src/handdrawn/shadowlio/`: `drawing.py` the figure, `place.py` the round place and its dome, `things.py` the Book, the ink, the black fire, his six shadows.
- **A fight asks nothing.** His signature was a button as wide as the floor, ACCEPT THE BOOK, with a small NO somewhere on it, a talk at half his strength, numbers over his head, and three blows on a last button instead of an end. "I don't
  like the accept the book or similar skills of shadow lio. The fight should be pure hitting and running, not answering some cliche questions." So no move of a boss is a question, a choice, a joke with numbers or a pause for talk: each
  is something that comes at Lio, that he runs from, steps through or strikes. What a scene has to say it says before the fight and after it. The last blow is the end.
- **The same person, not a recolour.** Lio's face and hair by the pixel, on a grown body with a bearing of its own: he stands still where Lio bobs. What is missing says who he is (no scarf), so nothing red comes near his neck.
- **Ask what he is made of, and make everything of that.** A book: ink for the coat, written pages for its lining, the silver corners of the cover on the coat's corners, a pen's nib for a sword. One idea in five places
  holds a figure together better than five ornaments. His attacks are made of it, too: ink that he runs through, flings, sinks into, and that rains down.
- **What a theme is said with, let it attack.** "He throws six shadows, because six lamps stand round him" was a drawing on the floor that one had to read. Now the six tear loose and run through Lio, and nobody has to have it explained.
- **Say what the others are for.** The friends round the ring don't cheer. They strike when he strikes, whoever stands behind him first, and rest for longer than the others; a crack in the colour of their light stays in him, so one sees who
  has been. What each does for the player is small (0.5 % of his HP), so that it is still Lio's fight.
- **What chases along the player's own steps is always fair**: a shadow of Lio 0.75 s behind him, on the trail that he has run. Whoever keeps going is never touched, whoever turns back is. Record the trail with a clock that stands
  still when the fight does, show red before it and wet ink behind it, and let one blow fell it for a while.
- **Fire over the whole place needs a way out for everybody.** The free strips are the shadows that he throws himself, and they lie the further apart the further off one is: whoever stands at the edge couldn't have reached the next one. So
  the game measures how far Lio has to go, and beyond 92 px the shadow in which he stands stays his. Test it with random places over the whole field, not from the middle.
- **Black fire is single whole tongues**, broad and few, each with one violet edge. Many small ones are nothing but edge. Right in front of Lio they stay low.
- **A creature turned to ink** is made from the drawings one has: each colour by its brightness into four tones of ink with one lit edge (`twin` in `things.py`, `inky.gdshader` for Lio's own shadow). It lies on the floor as a small pool of
  about 50 px first; a pool as broad as his coat was a lake.
- **What follows Lio stops before it strikes.** The mark turns with him, and then lies still for the last half of its time.
- **An effect never shows another size of what he holds.** While he gathered strength, a sword of ink grew over his own, up to four times as long: "the sword when bigger is mismatched with the sword on his hand". Who gets stronger keeps his
  sword, and the strength is shown by what gives it to him: the Book comes to his side and writes, its pages turn from white to black in four steps, and its sentence winds round him, one turn more with each stroke. When he strikes, the
  ink is flung (a broad flood, not a blade), two words stand in it, and the pages are white again. Rings of writing: three at the most, 23 px apart, without an outline, or they hide him.
- **Words need a calm ground**, once more. A white page behind them, or a sword through them, and they are gone. The names of his moves stand at the top edge, over the Book.
- **Where a thing sits in each drawing is written down by the rig** (`marks` in `bosses.json`: eight numbers a drawing). The cracks, the flame and the sword's point are laid over him in the game, so they needn't be drawn 101 times six.
- **Shapes that turn are computed, not turned.** The strokes of ink, the fan of his sword, the lanes and the long shadows are worked out per pixel from two directions (`ink`, `swipe`, `lanes`, `sea.gdshader`), lit from one side like all the
  rest, with hard edges.
- **A test that breaks off has not failed.** One counter-test let a fault through because the check read from a thing that was already gone: the group stopped there, and no line said FAIL. Ask whether it is there first, and count the
  checks of a group. Another looked at the middle of the floor only, and the fault was at its edge.

## Six who run behind Lio, and an old man under his armour (the last Hollow Keeper, 2026-12-28)
`src/handdrawn/aldric/`: `drawing.py` the figure (the plate of Chapter 12, the face of Chapter 21), `place.py` the hall in four lights, `things.py` the throne, the suns, the sword as it spins, the lantern on its chain, the crescents, the end.
- **Two figures on one skeleton.** In the last third his armour is gone, so the same poses are drawn once more without it (`b_<action>`), and what he does only then is drawn only so. The coat was under the plate from the first drawing on: one sees its red
  through the gaps, and nobody has to wonder where it comes from.
- **A corona is long thin streams of unequal length**, each of them out of a rim of white light. Broad short rays, all alike, were petals. On a dark ground a black thing is its bright rim and nothing else, so his suns, his crescents and the black
  sun behind his head all have the same: black, white-hot, violet.
- **Frost is ferns**: branches out of branches, of very different length. As even as a star it was a doily.
- **Followers are beads on a string.** Each keeps so far behind the one ahead of him; then he is pushed off Lio, off the boss and off his neighbours, and moves only when he is more than 3 px off his place, or all of them tremble. Nobody stands right before
  Lio. They do one thing one sees and would miss: with Lio's blow a light of theirs flies along, one at a time.
- **Two things that both aim at Lio take turns.** His sword flies through the hall, and he comes with his fists. Left to chance they came together, and near an edge the sword was back in 0.8 s. Now the sword waits at the edge for as long as his fist needs
  (`Sword.GAP`), and he lifts his fist only if there is time for it (`back_in`).
- **Ask of every hit how long it had been red there.** A simple simulated player fights six whole fights, and each hit is logged with that number. A hundred and twenty checks had passed, and the log still showed three faults: the sword on its way home struck whoever
  stood behind its master, where nothing was red; the first throw left less than half a second; the first black suns burst out of his lantern with no warning at all. Let that player stop striking and run when it is red under him, or he says nothing about the warning.
- **What is big hides Lio.** The black sun is as wide as three of him. Behind it his outline is drawn on it, as on a boss (`Mirrors.outline`, `cbShows`).
- **What leaves the field leaves the picture.** The crescents stopped at the hall's lower edge, and the game shows 28 px more below it. Let things fly on until nobody sees them.
- **Dark is a light that goes along with Lio**, and a small one for each thing that he has to find. What is red is never darkened.
- **Words stand beside him, on the calm floor**, and at the end over the two of them. The six stand round them in half a circle, open towards us, so that nobody is before the two faces.
- **Read the story again before you write a number down.** "For three hundred years he has carried all of it" stood in three files. The story says that he died fifty years ago.

## Lio himself (all six classes and the plain sword, 2026-12-28)
`src/handdrawn/lio/`: his body from solids as the last bosses' (`loft`, `rod`, `ball`), his head by the pixel, one set of poses for eight true views, 107 drawings a view. From `art/src`: `python3 -m handdrawn.lio.sheets sword|knight|heavy|daggers|bow|staff|crossbow` (a minute after
a change of the drawing code, seconds after one of a pose), `python3 -m handdrawn.lio.order sword|knight|heavy|daggers|bow|staff|crossbow`, `python3 -m handdrawn.lio.points` (where the point of what he holds is, and where his arrows and bolts leave). His size, his cell and his look are the old hero's: the user wants him better, not other.
- **Measure him against the others before you draw eight hundred pictures.** "Our hero is bigger in size than the companions and other NPC. I want to keep the size of the hero similar to the old size": he had been written down here as
  "at his old size", and nobody had measured. He stood 41 to 45 px tall, the old Lio 33, Wren 32, Kara 30, Thorga 35, the townsfolk 30 to 36. Put him on one ground line with six of them, at 4x, from the first standing pose on.
  - `K` in `skeleton.py` is his size (.82 pixels to a unit: 33 to 35 px). Poses and holds are in units and follow by themselves. His head doesn't: it is painted, and was painted anew at 16 x 15. So are the thresholds that count pixels (`MANY` in
    `order.py`), and whatever has to keep its own size says so (`Eye.k` in `titan.py`, `forge.py`).
  - What is thin suffers first. His bows lost more than he did and got longer, thicker limbs; boots and trousers went a tone lighter, because legs three pixels wide are nearly all outline.
  - Every number that is an amount of pixels has to be found. The limit for a crumb of a blade (`CRUMB` in `views.py`) was one of the former size: it threw the Assassin's daggers out of thirty drawings, and in the run from the front he had none at all.
  - His head is bigger against his body now, so what had passed behind it lies on it: the end of the scarf was a red patch in his hair (`past_his_head` in `drawing.py` lets it go round; and where only a crumb of it looks out from behind his hair, all line and no colour, it is a black lump, so it is left out there: `tucked.json`), the star at the end of a cut and the light of its sparks
    fell on his hair (`deep` and `close` in `_lio.js`: behind him, and without light).
  - His swings are fitted at one place: `fitted` in `_lio.js` brings each of them in to his arm (.86) and leaves it a little broader than that (.93), or there is less light. What says how far a blow reaches over the ground keeps its size (`area`).
- **A head this small is painted, never worked out** (`heads.py`). The first one was made of solids: his hair was another heap of strands in each drawing, his eyes were pressed under a low fringe, and the verdict was "I hate that face" and
  "It's worse than the old face". Now skull, hair and face are maps of letters, five turns of each, three of them mirrored, moved by whole pixels only. Bowed, hair and face come down over the skull and the chin stays; long hair swings row by row.
- **A head is a ball** ("it's still flat like a rectangle from my perspective"). It had a level crown, straight sides, a third wider than high over the scarf, one brown nearly everywhere: a box, though every feature on it was right by then.
  - **The outline**: 8, 10, 12, 14, 16 wide on its way down from the crown, and it closes again towards the chin. Fill it with black and look at that alone, in every view; count the rows that are equally wide (ten in the box, three or four in a ball).
    From the side the chin goes back and the back of the head curves into the nape. Tufts stick out of the ball, they don't replace it.
  - **The chin lies on the scarf.** The scarf over the chin cut the face off level.
  - **The light is laid over the drawing** (`heads.tone`): from the top left in all eight views, though half the drawings are the other way round. In the hair a letter says light strand, dark strand or neither, and the light on the ball says which tone
    that is there: a lit patch at the top left, a third in shade on the right and below. On the skin only the far side of the jaw takes shade: a terminator across a face so small runs through an eye.
- **Begin a new face with the old one beside it, and compare view by view.** What the old one did better stays: from the side the user wanted its eye back ("the eyes on the old face side views is significantly better").
  - From the front: 2 wide, 3 high, a navy lid, one white glint on the left in both, light blue at the foot; a clear row of brow over them. Eight variants beside the old eye at 12x settled it: all blue, they were two pale patches.
  - From the side an eye is another drawing: a lash of 3 right across, the white behind, the iris at the front. The front's eye on a profile looks pasted on.
  - Determined is a lid that comes down towards the nose, not a brow. A flat dark bar right under the fringe scowls. A mouth is level and two pixels wide; raised corners smirk. Open, it must not touch the eye.
  - Skin is one tone with one shade. No line between hair and brow (`soft`), or the fringe is a checkerboard.
- **Hair from the side** ("the side views hair looks weird"): five spikes stacked behind his head made a hedgehog. A round back, a nape that tapers, one tuft at the crown, locks that fall forward, the ear. The front quarter needs the same back,
  or his hair changes shape as he turns. The front must be full: sloped from the tuft to the brow, the head is a wedge.
- **Turned halfway, the face is free** ("the hair covers the ear & eyes"). His hair had hung down like a curtain right up to the near eye, with a strand beside the far one: a face seen through a gap. From the picture's edge inwards now: the hair,
  which ends behind the ear, the ear (a lit rim, dark inside), a broad cheek, the near eye just past the middle, and the far eye a pixel from the edge without any white. Only long hair and the bob lie over the ear.
  - His ears and the tip of his nose go down with his face as he bows (`EARS`). Left on the skull, they went under his hair in every run. So look at a run and a wind-up as well as at him standing.
  - Go through the turned heads with every expression, not only the calm one: squeezed shut, the far eye was a pixel too wide and ran into the outline.
- **Cropped and bald** ("the bold head looks weird"). Cropped, his hair was a shiny cap pulled down over his brow. It is matt (no `r`), a pixel thick, with a jagged edge high up, a thin fade at ears and nape, and his brows show under it.
  Bald, he had been simply the skull that lies under the hair, cut away at the back where nobody sees it: a light bulb. That is a style like the others now, a round skull with the light on it, and brows (`o`: one tone whichever way he looks).
- **The order of drawing is checked by script** ("the sword went through the head, etc."): 181 of 856 drawings were wrong although each had been looked at. `order.py` compares where hand, hilt, blade, head and body really are with what covers what: a
  blade in pieces, a blade out of his head without a hand, a hilt behind his hair, a hand through the shield. His effects have an order as well: what flies off beyond him lies behind him, seen from behind no light of a strike lies on his back, and a ring on the ground is wholly under him. It proposes holds (`--mend`); look at what it found and set the odd one by hand (`holds.json`). After any change of hair or pose: 0.
- **A hold is found per view.** What is right from the front can put the blade behind his head from the side: `seen` in the poses and `holds.json` give a view its own.
- **What is long and held in both hands is staged in the picture, view by view** (`breaker.py`). Planned in space, an axe held beside his head from the side is in his face from the front and behind his back from another. `shown(view, x, y, d, deg)` puts
  the fist and the haft where they should be seen, and works out the arms from there; `aside(...)` says one picture for all eight views, always on the side where his right hand is, `across_him(...)` on the other, `only(...)` one view alone.
  - A fist is at most 8.5 px from its shoulder. The second hand takes the haft if it is within 9.8 px of the other shoulder; if not, it lets go: a hand beside a haft is a mistake.
  - `edge` says on which side of the haft the blade is. Going down it must lead, or he strikes with the poll.
  - `order.py` counts a blade in pieces where his own hand or chin lies between: look at those, they are mostly right (131 of 5,136). The haft through his head must be 0.
- **He comes in layers** (body, hair, what he holds behind him, what before him), so nothing of one may take its tone from another: a layer that goes over any rank has a line of its own (`own` in `sheets.py`).
- **His effects are drawn to his drawings**: the crescent begins where the blade is in the smear and ends where it stops, in all eight directions, its full shape for one or two drawings, then only scraps. The light of his rank is the only thing that
  changes with it, never the size of what he holds.
- **What the Breaker's ice taught** (`pixelfx/src/fx/8bits/_lio.js`, the `frost-*` effects):
  - Ice is blue at every rank. The rank's tone laid over it made it grey; now only its shine grows (`ICE_TONE`).
  - Ice behind him may not peek over his head: two spikes there are horns. `clear` keeps them low or to the side.
  - No grey smoke at a hit: it hangs in front of his face. Splinters fly off to both sides of the blow's way, not back along it.
  - Cracks alone on the floor are whiskers. Frozen ground under them (`frozen`), and they read as ice that breaks.
  - Twelve effects at once, each with a light of its own, add up to a white square. One big effect with one light, and the strike goes along the rays that it draws (`cues.rays`).
  - A storm that turns with him is drawn as so many turns of his: a drawing of the storm is an eighth of a turn, and it runs a little ahead of the axe.
  - An Art begins with a blow of his weapon. With his arms up and a ball of light he was a mage with an axe.
  - Film an effect with him in it and with foes in reach, from all sides. Alone on its sheet none of this showed.
- **Two weapons** (`assassin.py`): stage both hands in one go (`both`, `see`), apart. Two blades out of one spot are a fork. What of a blade shows only as a crumb behind him is left out.
- **What the Assassin's fire and claws taught** (`_fox.js`, `_shade.js`, `_lines.js`, the `fang-*` effects):
  - Two streaks behind one who flies at us are horns or earmuffs, a white round head on a streak is a ball. Two crescents that open to both sides are wings, and the ground may burn behind him.
  - A glint at the end of a crescent that ends beyond him lies behind him (`deep`). An arc never ends on his cheek or in his hair: `END` and `SHORT` give each view its own.
  - Claw marks taper to nothing at both ends, and as they cool they thin out to hairs. Kept thick while they darken, they are a heap of red sticks.
  - A flame that dies goes out before it is a crumb (at five sixths of its life). Fires that float round him keep 27 px away, or they stand on his feet.
  - A shadow stays a shadow at every rank. Laid over with a Keeper's tone, his shadow fox was brown, and the darkest tones of his fire were mud: gold has to be lifted, not only tinted (`FIRE_LIFT`). Look at Wick, Flickering and Keeper before a class is done.
  - In stopped time (the grey field) he and all he leaves of himself keep their colours, each before or behind the foe where it stands.
- **A bow** (`archer.py`, `gear.curve`): he stands sideways to what he aims at. In every view the arrow lies the way it will fly in the picture (`EL`), and the bow turns its whole curve to us, or from most sides it is a stick. The right hand never rests:
  string, ear, quiver, string. The arrow that flies starts where the one on the string was (`points.spawns`), as long and in the same colours, and the one on the string is gone in that drawing.
- **What the Archer's starlight taught** (`_stars.js`, `_nightshade.js`, `page/js/combat-stars.js`):
  - A star is four thin points round a white heart, uneven in size, few. Joined by thin lines they are a picture in the sky; many lines through one middle are a tangle. An arrow of light among such lines needs a dark edge.
  - Stars that stream in go round his face, and the star that says "full" is small on a bow: its point is right under his chin.
  - What marks a way (the stars behind an arrow) needs a fast arrow: at 12 tiles a second they were a heap at its tail, at 18 to 26 a line.
  - Seen end-on a leap's trail is a straight line behind his back: let it swing out to one side.
  - An eye in the sky has a round black pupil and one glint. A cross of light in it is a headlamp.
  - Venom's ground: moss with holes in it, vines, one flower no wider than he is. Nearly black, it was a pit. Puffs all alike in a ring are beads: uneven ones, that crumble.
  - What holds an enemy must be where he is: his knockback went on after the pin, and the arrow stood beside him (`e.kb = null`). A tint over a whole figure looks like glass; the effect at his feet says it (0.12, venom 0.24).
- **A staff** (`mage.py`): one hand has it, by a third of its length, and the other one points. Its head goes first and in a bow, for what is in it has to be flung; its foot stays on the ground where he leans on it, however he breathes. In each view it leans
  another way (`see`), or it is a bar across his face or a stump.
- **What the Mage's lightning taught** (`_volt.js`, `_cloud.js`, `page/js/combat-volt.js`):
  - A bolt is a way of long straight pieces with sharp turns, a few forks, thick at its root. It never takes the same way twice: while it is hot (0.17 s) it is struck anew every 50 ms, then it cools and breaks up from its middle. Out of the sky a thin one runs ahead of it (42 ms).
    Its last pieces have no dark edge, or they are beads on a string.
  - What it leaves has to be seen as a whole: the chain stands until the last leap has landed, each piece thicker than the one before.
  - A rune circle writes itself: a point of light goes round, then the signs one after another, then the star. The signs stay upright as it turns, or nobody can read them.
  - Many small hits a second (the ball's) take a small star at the end of the bolt, no effect with a light of its own: with those the ball was gone in a white square.
  - One-shots that a loop takes over from need `softEnd: false` in their `meta`. They fade in their last four drawings otherwise, and the circle turned grey before it began to turn.
  - The field: one darkness takes over from the other where that one is (`cbDim`), or it lights up between them; and it flashes with a crushing blow once in 0.65 s at the most, however many there are.
  - What is seen to touch somebody hurts them. The chain's bolt reached farther than its rule, and an orc stood in it unharmed.
  - A storm cloud of round balls is a wall of boulders. Scalloped edges, small pale puffs low down that catch the light from below, thin lit rims, and it hangs over the field's upper edge.
- **A crossbow** (`artificer.py`): the kick is the pose. He leans in, it goes off, it takes his arm (from the hip) or all of him (the charge: off his feet, back on his heels), and before he stands his left hand is at the string. Three shots alike were
  a boy tapping a table: one with both hands at the stock, one at arm's length out of a lunge, one crouched behind it. Its bow turns its front to us from most sides (`see`'s last number), or it is a stick; pointing at us it stays under his chin.
- **What the Artificer's fire taught** (`_forge.js`, `page/js/combat-forge.js`, `handdrawn/forge.py`):
  - Smoke is the game's dark plum with a rim that the fire lights, and every lobe is eaten away by a circle from its shaded side, so curls are left. Brown and round, it is a heap of dirt.
  - A blast that goes up ends in pointed tongues. Balls on a ball are a pawn; puffs all alike in a row at a muzzle, or in a ring, are beads.
  - Iron flies off from the ball's edge and a little later than the flash. Set off in the middle, it is dirt on the white. Cracks in the ground cool as the fire does.
  - Fire at a muzzle goes only forward (`flash(…, keep)`): a star has points that go back over his face.
  - **Red is heat, never paint.** A bomb in the red of his scarf was a pink balloon, a mine with a red lid and brass teeth a flower. Cold iron, red-hot, white-hot (`HOT`): so a bomb also says which bounce it is at.
  - Fires in a row up the picture are a ladder: there they stand half as far apart and by turns left and right. One line of fire burns as one thing (its fires share `next`), or whoever stands between two burns twice.
- **A machine that he drives** (the Forge Titan, `handdrawn/titan.py`, `page/js/combat-titan.js`). It has no head, for he is its head: he stands in it with his own sheets, in any rank and hair, so each of its drawings comes in two halves, behind him and before
  him, and says where he stands and which of his drawings at the levers goes with it (`drives`). A pose is planned once, for the machine; his hands follow the levers.
  - It is heavier than he is in every move: it comes down on one fist, a punch goes out on a piston past its end and is pulled home, a foot stays where it stands (5.5 px a drawing). But it obeys at once: a Step cancels anything, a hold is a breath from the first drawing.
  - **Fire, breath and dust are one mass that melts together** (`mass` in `_forge.js`), lit once. Lobes laid over one another are popcorn; dust of them is a heap of potatoes.
  - **Smoke tears, it doesn't shrink.** What shrinks to bits looks like stones. As thin as over a chimney it goes up as a string of beads: leave it out, let the flame end in embers.
  - The dust of a tread is one low, flat roll to each side of the sole, under the figure. The old step dust, two outlined puffs, looked like pebbles hanging at its grate.
  - Two puffs at once out of two chimneys are a pair of feelers: one chimney at a time. A flame right before or behind his head sets his hair on fire: then the other chimney has it, or none (`clear`).
  - Going up the picture nobody gets away from his own smoke: it goes along with him, and lies behind him from all sides.
  - **What goes off behind him is drawn before he is, its light as well**, so he stands dark against the fire and isn't washed out by it.
  - What a class strikes with is fetched as soon as the class is picked (`cbFetches`): the first blows of a fight had been without their light.
  - An effect that is recoloured for a rank goes through a pad, and a pad smaller than its picture cuts it off straight (`toneSide` in `core.js`). It showed in two ranks of eight: look at Flickering and Keeper, too.
  - One who is thrown up into the air has his shadow on the ground, not another one under his feet (`aloft`).
- **What goes off behind him is drawn before he is** (`past` in `combat-draw.js`, the same in `hero.js`). An effect of his whose foot on the ground is further up the picture than his own lies behind him, whatever class he is; `foot` says so when the effect's anchor is not on the ground
  (a turret's muzzle, the smoke of a hop). Before that a blast behind him lay on his hair, and the star of a full charge over his face.
- **The Story Arts** (`_sun.js`, `_beacon.js`: `flare-*`, `dawnbreak-*`, `beacon-*`) go with any weapon and are gold in every rank: `gold` (in `cbVfx` and in `projectiles.py`) draws an effect behind him like his own, but never in his rank's light.
  - What flies away from him drags its arcs and sparks along **behind the figures** (`drawBack`). In front, they lay across his face as soon as he shot downwards.
  - Three shots that meet one foe at once are one flash (one in 120 ms for each foe), or they white out the field.
  - **The hit must be smaller than the blow.** Three foes hit at once by a big star each were one white ball, and the edge of the sun behind it was never seen. Film a blow with several foes close by, not only with one.
  - A ring that stays belongs to one cast (`cb.sixLights`): cast again, the new one takes its place, or there are twelve lights.
  - What rises out of the ground before him is a row, each bigger than the last and 70 ms later, and each strikes the round it covers: a line of blows that reads as one rush.
- **A blade's arc hangs in the air, a ring lies on the ground.** Both had their far half drawn under everybody. So when he struck up the picture at one close to him, only the arc's two ends looked out from under the foe, with every weapon, on the page and in the game.
  An arc and the light at his weapon are `air` now (`cbVfx`; `around(sprite)` in `fx.gd`): their far half lies right behind him, over whoever stands further back. Rings, craters, ice and pillars stay on the ground.
- **A shot leaves the point of his weapon, so whoever stands nearer than that point was missed.** Measured from 24 sides at 8 to 50 px: Mage 43 of 840 tries, Artificer 63, Archer 17, mostly at foes right above him. `cbBeside` meets them as it goes off (`near: true` in `cbLoose`); since then none.
- **Names in `cb.objs`**: the arenas ask things there for `goes`, `stands`, `burst`, `ring`, `born`, `lights`, `over` … and call them. Before a thing of the hero's gets a new function or mark, `grep` the page for that name: `o.goes` broke the Bog Wyrm's end.
- **What lies on the ground after the fall is the longest thing in the cell.** Nobody saw that the bow's lower limb was cut off. Ask the sheets which drawings touch the edge of their cell, for every weapon and every kind of hair.
- **The plain sword** (`novice.py`, `_plain.js`, the `plain-*` effects): he has no class yet, and nobody has taught him. So each blow goes a little wrong on purpose, and all three differ: the wrong foot ahead, a swing that takes him along with it, one
  that takes him right round, a jump to come down harder. No light but the steel's, whatever his rank; what he does to the ground is earth: clods, a heel that grinds, cracks. The charge spills his light, because he can't hold it yet.
  - Earth in balls is potatoes: one mass with little relief (`relief` in `mass`), torn at its edge, and few hard clods that fly out of it.
  - At the top of a jump long hair reaches out of the cell. Look for that in every kind of hair, not only in the short one.
  - After an export run `build.py page`: the page's data file holds the size and the anchor of each effect, and with an old one it hangs beside him.
- **A companion is a figure of the fight, not a picture laid over it** (`foxNew` in `page/js/combat-fox.js`): it stands in the order of depth, comes out of something (a ring of flames that stand up first, a tenth of a second before it), runs, bites, comes back, goes.
- **A slim animal on four legs, seen end-on, is a totem pole** (`handdrawn/fox.py`). From the front and from behind draw it one and a half times as broad, its tail beside it and swinging once a stride, its cheeks' ruff out, eyes and nose by the pixel. Ears laid flat from behind make a box of its
  head: limit them there. Its legs, planted, go back as fast as it runs forward.
- **A pure silhouette is drawn as its outline, point by point** (Ashfang before the moon, `red-moon.js`). Put together from solids and filled black he was a mouse in a bell. Ruff and tufts are teeth of that outline; a rim of light on the side of the moon does the rest.
- **Slow Python** (the user: "Python is quite slow"): the loop over the pixels is in C (`lib/plate.c`, compiled at first use; without a compiler the Python one does the same, `python3 -m lib.plate` compares them), and only what changed is drawn.
  The page's data file has a part of its own (`build.py page`, a second).

## The fall and the cleansing (gloomhound)
- **`death`, 8 drawings on ones**: the blow (head snapped up), thrown highest, a hang, one smear down, the crash (chest flat, rump
  and tail still up), the hips slam while the chest bounces, a settle, at rest. The front goes down first, and the forepaws stay
  where they land. `dim` puts its fire out drawing by drawing.
- **Lying down is a drawing of its own**, not the standing one lowered: a folded haunch, the belly flat on the ground, the far hind
  leg left out, the chin on the paws so that the collar shows, a shut mouth without fangs. From behind the head lies low between
  the shoulders with its ears up; without the ears it is an anteater. Extra side licks and tail licks read as a second tail.
- **`builders/cleanse.py` burns the last drawing away** (9 drawings, the pen again): its fire lights up gold, the gold eats the coat
  from the outside in, the light fills it, the flames close over it, stand tall, and part. A face eaten away in pieces is a horror,
  and scraps of body look like mud: turn it to light first, and let the flames cover what is left.
- **The clue must be on both.** Each shadow keeps one thing of who it was (`docs/characters/villains-and-bosses.md`): the hound's
  frayed collar and bell were on the hound alone, so nothing said that the dog in the ashes was the wolf. Biscuit wears them now,
  in the same colours. Before a creature is called finished, read all that the docs say of it, its end included.
- **Red under a mouth is blood** (never gore): the collar's torn end, drawn thin and hanging, was a drip. It is a strap because it
  is as wide and as shaded as the collar and sticks out sideways, over the shoulder (`strap_part`). Its two pale ends are painted
  last and begin inside it: begun at its edge, one of them hung loose in four drawings of five.
- `bosses.json` then says who it `was` (a name in `npc/cast.json`; it needs a `shake` animation, and a `wag` or its idle follows)
  and in which drawing to `reveal` it.
  The game plays this in `Boss._end` and `Boss.Freed`, the page in `cbDrawFall`. Keep their times alike.
- **It must be seen.** The last blow mostly comes from right in front, where Lio's back hid the little dog: it stands up to 18 px
  further back then, or beside him with a wall behind it (`Boss.clear_of`; `e.at` on the page).
- A kill freezes the picture for 150 ms: start the fall's clock after that, or its first drawing is never seen.

## In the game
- `boss_assets.py` packs a boss's projects into its sheet (`handdrawn_assets.boss_frames`). Re-bake its dissolve afterwards
  (`reprocess._deaths`).
- **No side of a sheet over 4096 px** (`SIDE`): many phones can't load a longer one. The packer starts a new page
  (`<boss>-2.png`), and an action's fourth value names its page.
- A sheet with both `walk` and `run` stalks up close and gallops from afar. `<strike>_windup` plays over the telegraph.
- **The preview page has its own fight** (`page/js/boss-data.js`, `combat-bosses.js`): change a move in both. Give the creature the drawn speeds there too
  (`speed`, `gallop`), the drawings of its run that make one leap (`bound`), and film it (`foeShowFrame` in headless Chrome, one
  picture every 83 ms, from each side). It had slid, run sideways and bitten past Lio long after the game was right.
- A boss on four legs (`FOUR_LEGS`) gets `shadowL`, half its body's length. From it come its long shadow, how far ahead it
  strikes seen from the side (its jaws land there, so the marker must too), and where a blow meets it (`Boss.nearest`).
  **A bigger drawing needs all of these checked**, or the hero slashes at its nose and hits nothing.
- **Lay the game's shadow under every drawing and look at both together**, in every view. On the sheets nothing seems to float.
  Seen end-on, the legs that bear the hound are hidden behind the ones in the air: from behind, at a gallop and in its bite, its hind
  paws swung up to 20 px over the shadow's near edge (standing: 6), from the front its forepaws in the bite 18. Those views draw them
  only a third as high (`staged(low=...)`), and as wide apart as planned, or a leap from the front stands in mid-air on straight legs.
  Where the body goes ahead of its anchor (the bite: 12 px) its shadow goes with it (`AHEAD` in `hound.gd`, `ahead` in
  `boss-data.js`), and sitting or lying it is shorter and broader (`LOW`, `BROAD`; `low`).
- **A body turns through the views between**, one every 83 ms the short way (`Boss._turn`): `aim` is where it means to face and
  where its strikes go, at once; `dir` is what is drawn. It comes round to the hero before its rest ends.
- **The second strike of a combo cut the first one off**: on the page it began its wind-up on the very tick of the first hit, so that crack was never
  drawn, and every drawing on the sheet was fine. The last one lands first now, where it was aimed (`a.was`, `thru` in `gbDraw`). Film the
  whole ability and count its hits: each needs its own drawing on the tick when the damage falls.
- Watch it in the game, not only on a sheet: that is where it slid, stopped on top of the hero, hid him, and flipped round
  in one frame.
- **Moves of its own** go in a script on top of `Boss` (`hound.gd`, `_next` and `_own`) and need few new drawings: a table gives
  each state its ms and which drawings it shows. The hound leaps in its bite's first three drawings (`0 1 1 2`) and lands in the
  last three, springs into its lunge in the bite's first, flies on in its gallop's leap (`["attack", 0] 4 4 5`: an entry may borrow
  a drawing of another action) and brakes in the bite's last three. The rest is the path: an arc 16 px high, a lunge that covers its
  last 14% braking, and dust under the hind paws as it goes and the forepaws as it lands.
- **An action takes over where the last one leaves off.** Looking inside each action hid the cuts between them: the walk began with its
  hind legs the other way round, so as he set off or stopped a planted paw jumped 14 px in one drawing, all through a fight. Measure
  how far every paw is from the pose before it, for each cut that the game can make. A loop has no beginning of its own: drawing 0
  is the one nearest to the stand (the walk's paws are 7 px off now, the gallop begins with its forepaws down).
- **Log the cuts of a real fight** (every change of drawing that is not the next one, counted over a few minutes against a hero who comes,
  circles and runs) before polishing any: the common ones were not the ones I had spotted. He went from standing to 118 px/s
  with no anticipation 20 times in 4 minutes, and out of it into a walk or a threat 25 times.
- **Nothing sets off or stops without a drawing for it**, and both can be borrowed. The hound gathers himself for one drawing, on the
  spot, in the threat's first (not its second: with the mane up it would be a false warning), and springs into the fourth of his gallop
  (`_set_off`). He brakes in the bite's last two (forepaws planted, nose down, tail thrown up): 9 px in that one stride, 6 more in
  a skid with dust, and what follows goes on from its next drawing (`BRAKES`, `_brake`, `_frame`; `gbSetOff`, `gbBrake` on the
  page). Drawn back by its lead, the paws are where the crouch has them. He *is* at the end of it at once, so his line and his reach
  don't move under the hero.
- **No drawing is up for less than a twelfth of a second** (`Boss._stood`; `gbStood`): a new action, gait or view begins only once
  the one that is up has had its time. Cut in anywhere, a walk or gallop left one there for 1 to 4 ticks, a flicker.
- **A running beast is steered from where it is**: keep its heading round the hero and turn it only as far as a wall or column
  makes it (`Hound._circle`, `_clear`). Tied to a spot on a circle round him it was dragged back whenever he dashed, and beside a
  column it trembled. With no way on, it goes for him from there: it had turned back and run to and fro in 1 hunt of 40. It turns into
  its run before it picks up speed, and is quicker in the second half by circling closer, never by running faster than its paws are
  drawn for.
- **A long body needs a room smaller than the arena.** With his feet free to go up to the walls, he hung out over the dark beyond for
  half of a fight, up to 46 px (the page's canvas cut him off), and nobody saw it as long as only *he* was looked at: watch a film of a
  whole fight for its frame, too. `ROOM` keeps his feet so far off each edge, by a pen only he collides with (`Actor.PEN`; `room` on the
  page). All that he does has to keep to it: his way round the hero, the goal of a leap, where he brakes. Three things to check then:
  he still reaches the hero wherever that one stands (what a lunge can't reach he leaps at: `_meets`); a column beside the new limit
  has lost its way through, so he goes by its corners (`Boss._way`, `gbWay`); and what comes out of him (Biscuit, his wolves) isn't
  held by it. 6 px more off the back wall would have kept his ears in the picture there, too, but made its corners safe: a boss may
  stick out a little, the hero may never be out of his reach. Let the hero stand at every place in turn and time the first hit.
- **What a big beast calls must be seen as it comes**: put to his left and right, one of the two wolves came out hidden behind his body
  whenever the hero stood beside him (`_flank`, `gbCall`). On the page their pictures have to be loaded before, too (`cbBoss`).
- **Play every page fight at 120 pictures a second, too** (`scripts/fights [boss …]`: all six classes, at 30, 60, 120, 144 and uneven rates, to the end and into the next
  round, in under two minutes for all of them). Many screens draw that fast, and there the first step of anything is less than a pixel: what "has moved, so it has a direction"
  has none yet. One such error froze the whole page. Run it before each release.
- **Rebuild `play/` too** (`scripts/godot web`): it is the game people open, and it kept showing the old hound for three days.
  With unfinished art in the tree, build from `git archive HEAD` (plus the font) in another folder and copy `play/` back.
- Keep a boss's second sheet loaded (`pages`): with the processor slowed four times, its first use in a fight halts the picture
  for 33 to 50 ms. So does a shader's first use (`combat-hit-feel`).
- **On the page every picture has to be there before he needs it.** Who hides at the start (the Troll under his heap, the Siren, the Bog Wyrm) had
  his first sheet asked for only as he came out, and was gone for half a second (`cbBoss` asks for all of them now). A picture that failed once was
  never asked for again, so on one visit the Troll rolled through the whole fight as a shadow without a ball (`img` tries four more times). And over a
  slow line his whole entrance went by unseen, since each release loads every picture anew: a boss begins once his pictures are here (`cbWaits`). From
  the disk none of it can be seen: open the live page once in a fresh browser, with the game loading beside it, and look at each move.
- **All of the page's scripts share one scope and one kind of object**, so a name that a new boss gives a meaning (`aims`, `r`, `struck`) can already have
  another in an older fight. After the Siren every strike near an arm of the Caravan stopped the page, and nobody ran his fight again. After a new boss, run
  every boss with every class once (27 x 6 fights take two or three minutes when only each eighth frame is drawn).

## Pipeline per creature
1. Draw one standing pose in all five views, beside the hero and a CraftPix animal, until it is one animal.
2. Plan every action as shapes and paths (`--plan`), then write its poses.
3. Look at **every** drawing of every view at 5×, all heads at 7–10× and all legs at 6×, then build the `.pxo`, previews and GIF.
   Key poses at 2–3× hid a second mouth, a helmet, a howl without ears and a bell cut to a bar for three rounds.
   Then lay each pose out in all five views, one column a pose, and go through it with set questions: ears, eyes, jaws, tail, paws,
   standing or sitting? Looking "at the whole" missed for days that he stood in one view and sat in the other four.
   Stills say nothing of how steady it is: measure that too (`lib/shimmer.py`).
4. **Show the user and get their verdict before drawing more** (pilot rule).
5. From then on, edit in Pixelorama. Rebuild the previews (and later the sheets) from the `.pxo`.

## Status
- 2026-12-19: pilot `gloom-wolf` v1 (chibi, flat bands, parts sliding) judged "not that good". v2 redrawn:
  the keyframe was approved, then idle 4, a run of 6 (a gallop), attack 8 and hurt 4, every frame drawn whole.
  Judged "got improvement but still bad".
- 2026-12-21: v3 reworked from the CraftPix fox (above), with idle, run, attack, hurt and death in the down,
  up and side views, now in the game (cell 44, anchor 22,34, deaths re-baked). Waiting for the user's verdict.
- 2026-12-22: the Gloomhound redrawn with the pen: 54 drawings a view, 270 in all (idle 6, walk 12, run 6, attack_windup 4,
  attack 6, howl_windup 4, howl 8, death 8), in the game (cell 128), with its cleansing. Pixelorama exports every frame alike.
- 2026-12-23: every drawing reviewed again, then its mane designed anew in all five views after the test in solid black, and once
  more, lower and thinner, when measuring showed that the ears did not lead yet. Skeletor's handles tried in Pixelorama itself (head,
  tail, neck, a howl), which led to `HANGS` and `ASIDE`. Then his tail, which only swung in the poses, swings in every view (walk and
  idle), whips up with the howl's burst and keeps one length in all 270 drawings. Then the specks (`settle`), the cuts between the
  actions, the slide out of its gallop, the flung foreleg, the sitting howl from the front, the black scraps along his back and the
  far legs' own shading. Then the joins between his actions, and the room that keeps all of him on the temple's floor. Then every
  drawing at 5x, every head at 7x and every pose in a row of five: the howl's ears, the bowed head from the back diagonal, the snout, the
  bite and the bell from the front, the ruff in the wind. Then his coat, which swam as he breathed and walked, and with it the fangs,
  the nose, the lip and the mane's light. Then the tail's flame and the strap's torn ends, and from the side the mane's lower edge and
  the chest. "The gloomhound is pretty good": approved.
- 2026-12-23: the Thornmother drawn anew: 48 drawings a view, 240 in all (idle 8, lash_windup 4, lash 6, slam_windup 4, slam 6,
  weep_windup 4, weep 8, death 8), in the game, with her cleansing. Too big for the user (cell 188): redrawn at two thirds (cell 128).
  Then her bark in one pattern from head to foot, and Old Mother Oak drawn as the same woman (idle 8, talk 6): "very nice". Then her lash
  drawn anew in all five views.
- 2026-12-23: the Shade Sentinel drawn anew: 68 drawings a view, 544 in all (idle 8, walk 12, cleave_windup 4, cleave 6, whirl_windup 4,
  whirl 2, rush_windup 4, rush 6, bash_windup 4, bash 6, daze 4, death 8), in the game and on the page (cell 128, three pages), with the empty
  armour he leaves (idle 8). Then his sword's hilt, which his hand had covered. "Next boss".
- 2026-12-23: the Bramblebeast drawn anew: 74 drawings a view, 592 in all (idle 8, walk 12, stampede_windup 4, stampede 6, gore_windup 4, gore 6,
  quills_windup 4, quills 6, wallow_windup 4, wallow 8, daze 4, death 8), in the game and on the page (cell 128, three pages), with Truffle (idle 8,
  walk 8, talk 6, shake 8, in four views). First verdict: "the boar color is not matching with the game aesthetic", "its legs are quite long for a
  boar": his coat turned from russet to night violet and his body hung a third lower on shorter legs, the same day. "Cool, next boss".
- 2026-12-23: the Mirror Knight drawn anew: 86 drawings a view, 688 in all (idle 8, walk 12, run 6, slash_windup 4, slash 6, back 6, blink_windup 4,
  blink 6, guard 6, reflect_windup 4, reflect 6, lunge_windup 4, lunge 6, death 8), in the game and on the page (cell 128, four pages), with his end in
  shards (9). "He looks good, but his abilities are not. They are quite boring and does not make the 'Mirror' part pops": his drawings stay, and the
  same day he got a fight made of mirrors (the mirror pool, Twin Slash, Wrong Reflection, Hall of Mirrors, Mirror Ray, Mirror Shield, Which One Is You?).
  "Damn that's sick. Let's keep that quality of work": approved, drawings and moves. This is the bar for every boss after him.
- 2026-12-24: Shadowed Pip drawn anew: 96 drawings a view, 768 in all (idle 8, walk 12, pat_windup 4, pat 6, puppet_windup 4, puppet 6, reach_windup 4,
  reach 4, hide 8, boo 6, toy_windup 4, toy 6, blow_windup 4, blow 6, daze 6, death 8), in the game and on the page (cell 100, four pages), with the boy he
  was. The toy, the hands and the faces were redrawn after the user's notes. A fight of his own from the first day: the night, Pat-a-cake, Shadow Puppets, Under
  the Bed, Hide-and-Seek, Boo!, Fwooo, the Guard's Shadow. "Good. Next boss".
- 2026-12-24: the Lost Caravan drawn anew: 80 drawings a view, 640 in all (idle 8, walk 12, dig 4, run 6, skid 4, reach_windup 4, reach 6,
  throw_windup 4, throw 6, call_windup 4, call 6, daze 8, death 8), in the game and on the page (cell 164, five pages), with its crew (idle 8, talk 6,
  shake 8). A fight of its own: the fog, Mine!, Lost Cargo, All of It!, Through the Fog, Circle the Wagons. The user's notes the same day: the arms and hands in
  the diagonals (staged and drawn anew, and the side views' with them), cargo that must smash as it lands, and the back wheels in the diagonals (which lies over
  what, and the rear axle further in). All done: "Good. Next boss".
- 2026-12-24: the Siren of Grey Water drawn anew: 66 drawings a view, 528 in all (idle 8, sing_windup 4, sing 8, beat 6, slap_windup 4, slap 6, dive 6, leap 8,
  daze 8, death 8), in the game and on the page (cell 160, four pages), with Teacher Maris (idle 8, talk 6, shake 8). A fight of her own: the tide, the Refrain, Tail
  Slap, Siren Song, Undertow, Hold the Note, the Choir. "Very nice. Next boss".
- 2026-12-24: the Bog Wyrm drawn anew: 95 drawings a view, 760 in all (idle 8, dry 8, snap_windup 4, snap 8, shake_windup 3, shake 8, dive 5, rise 6, gulp 6, chew 8,
  spit 6, burst 4, daze 8, husk 5, death 8), and 24 more at full length in sixteen ways, in the game and on the page (cell 160, five pages), with the Marshmother
  (idle 8, talk 6, shake 8, wag 8). "The open mouth is so weird", while it was being drawn: one gape now. A fight of its own: Breach, Stitch, Gulp, Head First,
  Shake, the Old Skin. "Nice. Next boss".
- 2026-12-24: the Avalanche Troll drawn anew: 87 drawings a view, 696 in all (idle 8, walk 12, shovel_windup 4, shovel 6, backhand 6, pound_windup 4, pound 6,
  curl 3, roar 6, leap 4, nap 8, daze 8, wake 4, death 8), in the game and on the page (cell 156, five pages), with Old Grumbles (idle 8, talk 6, shake 8, wag 8).
  A fight of his own: Snow Shovel, Thump, Tumble, Snow Angel, The Slide, Forty Winks. "Good, next boss".
- 2026-12-24: the Ice Warden drawn anew: 78 drawings a view, 624 in all (idle 6, wake 4, thrust_windup 4, thrust 6, sweep_windup 4, sweep 6, stamp_windup 4,
  stamp 6, halt 4, daze 8, free 6, run 8, skid 4, death 8), in the game and on the page (cell 188, seven pages), with the old runner (idle 8, talk 6, shake 8).
  A fight of his own: Hold the Gate, The Road Is Closed, Seventy Winters, HALT!, Someone Will Come, The Whole Way. Twice. "Ok good, next boss please".
- 2026-12-24: the Black Knight drawn anew: 95 drawings a view, 760 in all (idle 8, walk 8, salute 5, trace 2, cut_windup 3, cut 5, back_windup 2, back 5, fall_windup 3,
  fall 5, lunge_windup 3, lunge 5, dark_windup 4, dark 4, dawn_windup 4, dawn 7, reel 4, open 4, tap 5, fell 5, looks 4), in the game and on the page (cell 172, eleven pages).
  A duel of his own that nobody wins: the fencing master's circle, Chain of Dawn, Flare Slash, The Black Lantern, Dawnbreaker Cut, and Thorga's shield. "Good, next boss".
- 2026-12-25: the Sandshade Scorpion drawn anew: 134 drawings a view, 1,072 in all (idle 8, walk 8, sting_windup 4, sting 7, snip_windup 3, snip 8, clap_windup 2, clap 4, dive 8,
  rise 7, run 4, skid 3, slip 4, tumble 3, daze 8, right 4, stuck 4, lens_windup 4, lens 10, spent 10, funnel 12, death 9), in the game and on the page (cell 172, eleven pages), with
  the small scorpion it was (idle 8, shake 26, wag 12). A fight of its own: Sting, Snip, Snap, Scuttle, Sand Dive, The Burning Glass, The Hourglass. "Good, next one".
- 2026-12-25: the Cinder Golem drawn anew: 119 drawings a view, 952 in all (idle 8, walk 8, klang_windup 4, klang 6, forge 8, draw 3, throw 5, lift 5, hurl 4, breathe 4, blow 4,
  choke 6, daze 8, rise 4, bonk 3, stub 6, pop 4, reel 4, haul 4, shake 6, beat 6, death 9), in the game and on the page (cell 156, eight pages), with the Forge Warden (idle 8, talk 6,
  shake 26, wag 12). A fight of its own: Half-made Swords, KLANG, The Anvil, Two at One Anvil, Bellows, The Great Sword. "Very nice. Next boss".
- 2026-12-25: the Magma Drake drawn anew, twice over: 123 drawings a view, 984 in all. In its coat 72 (idle 8, walk 8, flap_windup 3, hop 1, hang 4, plunge 1, whump 3, flat 6, rise 3,
  breath_windup 3, breath 4, topple 3, back 4, roll 3, tail_windup 3, tail 3, stuck 4, free 2, shed 6), out of it 51 (idle2 6, walk2 8, takeoff 3, hover 4, swoop 2, skid 3, puff 3, jet 4,
  bonk 3, dazed 4, flip 2, death 9), and 96 more for its breath from 24 sides; in the game and on the page (cell 164, eleven pages), with Ember (idle 8, walk 8, talk 6, shake 26, wag 12,
  from four sides). A fight of its own: Flap, Flap, WHUMP, Lava Breath, The Tail, Out of Its Skin, Swoop, PFFFFT. Waiting for the verdict.
- 2026-12-25: the Echo of the Last Night drawn anew: 104 drawings a view, 832 in all (idle 8, shout_windup 4, shout 6, sweep_windup 3, sweep 5, reach_windup 3, reach 4, call_windup 3,
  call 6, heard 4, deaf 6, recover 3, struck 3, dizzy 6, both_windup 4, both 6, volley 4, rise 10, death 16), in the game and on the page (cell 148, seven pages), with the Council Stone
  (idle 12, shake 18). A fight of its own: Fist on the Table, Off the Table, Boom, Boom, Boom, Everybody Shouting, Point by Point, The Last Word. Waiting for the verdict.
- 2026-12-25: the Long Night's Vanguard drawn anew: 100 drawings a view, 800 in all (idle 8, walk 8, point_windup 3, point 4, points 6, charge_windup 3, charge 6, sweep_windup 3, sweep 5,
  raise_windup 3, raise 6, topple 8, dazed 6, again 5, rise 10, death 16), in the game and on the page (cell 156, six pages), with the Banner of Concord (idle 12, shake 18). A fight of its own:
  Shoulder to Shoulder, Close Ranks, Follow the Banner, The Gauntlet, Make Room!, How Many Waves? Waiting for the verdict.
- 2026-12-25: the Shadows of Despair drawn anew: 80 drawings a view, 640 in all (idle 10, walk 8, call_windup 3, call 6, embrace_windup 4, embrace 4, empty 6, fade 5, rise 5, dash 4, burnt 4,
  dazed 6, death 15), in the game and on the page (cell 100, three pages), with the Book (idle 16, shake 18). A fight of its own: The Long Shadow, Come Here, Round and Round, Everyone Leaves,
  The Red Scarf, You Were Always Alone, and an end that is lost, as the story has it. Waiting for the verdict.
- 2026-12-25: the Thornwall Sentinel drawn anew: 107 drawings a view, 856 in all (idle 8, walk 8, side 8, cast_windup 4, cast 5, slam_windup 3, slam 4, knock_windup 3, knock 4, heave 6, shut_windup 4, shut 6, plant_windup 3, plant 4, dig 4,
  jolt 3, fall 5, bare 6, mend 5, death 14), in the game and on the page (cell 148, seven pages), with the Gate of Sylvanreach (idle 16, shake 20). A fight of its own: Knock, Knock, None Enter,
  Wait a Bit, Over and Under, None Leave, The Wall Walks. "He has big hands but no slam attack moves?" (2026-12-27): now it knocks with both wings of the gate.
- 2026-12-25: the Codex Guardian drawn anew: 104 drawings a view, 832 in all (idle 8, glide 8, bid_windup 4, bid 5, write 6, read_windup 3, read 6, melt 5, pool 6, rise 6, turn_windup 4, turn 6,
  clap_windup 4, clap 6, jab_windup 2, jab 3, slap_windup 3, slap 5, death 14), in the game and on the page (cell 144, seven pages), with the Empty Pedestal (idle 16, shake 20). A fight of its own: Dot Dot Dot, Crossed Out,
  Between the Lines, In the Margin, Paper Cut, Turn the Page. "Has big hands but no melee attacks?", "the snail is quite useless" (2026-12-27): now it jabs, slaps and claps, and the snails roll.
- 2026-12-25: the Hollow Keeper of Chapter 21 drawn anew: 165 drawings a view, 1320 in all (idle 8, walk 10, run 6, brake 2, kneel 6, shrug_windup 3, shrug 5, cut_windup 3, cut 5, back 4, stab_windup 3, stab 4,
  reel 4, all of these also with his head bare, chop_windup 2, chop 4, split 8, lift_windup 4, lift 4, fell 5, burst 4, lamp_windup 4, lamp 4), in the game and on the page (cell 168, twelve pages). A fight of his
  own: Pieces of the Night, Flare Slash, The Hollow Gate, A Heavy Step, Carry This, and it takes six. "In some frames his blade is being cut off", "his moves are too slow" (2026-12-27): now he runs, cuts
  back and splits the ground, and his blade is whole in every drawing.
- 2026-12-25: Lio's Doubt drawn anew, in three sizes: 256 drawings a view, 2048 in all (big, and smaller as `mid_`: idle 8, walk 8, okay 7, beat 8, second 11, other 11, toss 8, go 16, trip 11, hide 7, leave 7,
  reel 6; swell 4, grow 6, mid_shrink 6, small_shrink 6; small_idle 8, small_walk 6, small_offer 4), in the game and on the page (cell 140, eleven pages), with Lio at Sixteen (idle 16, shake 26).
  A fight of his own: They'll Leave, Okay Okay Okay, Second Thoughts, Burnt Cake, Don't Go, Don't Look, and it ends with a hug. "Too small in radius. Need to be doubled at least" (2026-12-27): all of it is twice as big
  now, in chains, on a square that lies on its side; and he beats the ground.
- 2026-12-25: the Gloom Colossus drawn anew: 122 drawings a view, 976 in all (idle 8, start 8, cross_l 10, cross_r 10, stop 4, sow_windup 3, sow 5, sow_back 5, reach_windup 4, reach 4, back 3, tower_windup 5,
  tower 3, totter 6, topple 5, clap_windup 3, clap 4, full 6, build 10, death 16), in the game and on the page (cell 180, ten pages). A fight of its own: In Its Stride, The Hand, A Handful, Like a Tower,
  Room for One More, Not a Sound, and nobody strikes it down. "Very interesting concept. Need to increase his abilities radius and the number of A Handful" (2026-12-27): fifteen at a throw, there and back, both
  hands at once, a fall half across the field, and the field lies on its side.
- 2026-12-25: the Night Herald drawn anew: 98 drawings a view, 784 in all (idle 8, glide 8, reel 8, death 14, breath 6, broken 6, word 5, night_down 5, last 5, shatter 5, level 4, blast 4, spent 4, hand_up 4, hand_down 4, night_up 4, ask 4), in the game and on the page (cell 168, six pages). A fight of its own: Fall In, Fall Like Rain, Fall On Him, The Keeper Falls,
  The Gate Falls, Night Falls, and whoever strikes him while he blows has them all fall. "Need to increase his number of minions", "Fall On Him are very slow", "the companions are quite useless here" (2026-12-27): up to
  forty-eight men on a wall that goes on to both edges of the screen, all at once, two orders more (Fall To, Fall Back in three strokes), and the six fight.
- 2026-12-26: every strike a broad strip or an area, and the last weapons that were only carried strike: 10 more drawings a view for the Night Herald (back_windup 4, back 6), the Codex Guardian (clap_windup 4, clap 6) and the
  Siren (sweep_windup 4, sweep 6), in the game and on the page. Waiting for the verdict.
- 2026-12-26: the Hollow Vanguard drawn anew, six figures on one skeleton: 268 drawings a view, 2144 in all (each of them: walk 8, idle 6, staff_windup 3, staff 5, no_windup 3, no 4, dazed 4, kneel 4, rise 3, the elf without
  staff and no; the dwarf's dig 5 and out 5, the orc's horns 3 and charge 6, the queen's tide 6, the chief's howl 3 and leap 5, the king's decree 4, the elf's still 6 and stamp 4), in the game and on the page (cell 140,
  twenty pages). A fight of its own: We Said No, Tunnels, Dwarves, Marsh, Treaty, We Need No One, and a way up the road with old Ithiel. "The Hollow Vanguard abilities radius needs to be increased. The abilities are also not
  intense enough for a boss battle" (2026-12-27): a dozen NOs at once over a land that goes on to both edges of the screen, seven times as much ground struck in a second as before. Waiting for the verdict.
- 2026-12-26: Shadow Lio drawn anew, in the game and on the page (cell 168, seven pages). A fight of its own round one rule (whoever has done it all alone has nobody behind him). The user on I Can End This Now: "the sword when bigger is
  mismatched with the sword on his hand": the Book writes him strong now. 2026-12-28: "The fight should be pure hitting and running, not answering some cliche questions": the offer and everything like it is out, with its eleven drawings a
  view, and nine new ones are in (split 4, drop 5). 99 a view, 792 in all: idle 8, walk 8, dash 3, cut_windup 3, cut 5, back_windup 1, back 5, swing 6, pour_windup 3, pour 4, raise 4, hold 4, fell 6, split 4, drop 5, reel 4, dazed 4,
  kneel 4, form 8, crumble 10. No More Waiting, Your Friends Will Fall, Just Like You, I Can End This Now, I Am Enough.
- 2026-12-28: the Hollow Keeper of Chapter 27 drawn anew, the last of the 27: 186 drawings a view, 1488 in all (idle 8, walk 8, run 6, cut_windup 2, cut 4, back_windup 1, back 4, fall_windup 2, fall 4, dawn_windup 3, dawn 6, reel 4, all of these also
  without his armour as `b_`; throw_windup 3, throw 4, e_walk 8, punch_windup 2, punch 4, catch 2, whirl_windup 3, whirl 8, slam 4, lights_windup 3, lights 4, home 3, tear 3, heave 3, hurl 4, break 4; only without it net_windup 3, net 2, sheath 4,
  call_windup 3, call 4, bring 4), in the game and on the page (cell 168, sixteen pages), and from the front alone as he sits on his throne and as he kneels. A fight of his own: Go Home, Stay Behind Me, Enough Light, It's Late, No More Mornings, I'll Carry
  It, and six friends who run behind Lio. "Very nice. I like the hollow keeper concept".
- 2026-12-28: Lio himself, the Knight first: "Let's work on the main character, I think we need to upgrade its style & vfx like we did with the bosses". 107 drawings a view, 856 in all, in eight ranks, two faces, six kinds of hair and with three swords
  (idle 10, step 5, run 8, attack 8, back 8, third 8, run_attack 8, run_back 8, run_third 8, hold 8, cast 8, run_cast 8, hurt 5, death 7), nine new effects. The face was turned down twice and painted anew by hand, then the side view's eye and hair, then
  the whole head, "flat like a rectangle", as a ball with one light on it, in all six kinds of hair. Then the Breaker (page 49): the same 107 drawings with six weapons in two hands, thirteen effects of ice. Then the Assassin (page 50): three pairs of blades, thirty effects of fire, claws and shadow, and
  a fox of 112 drawings that runs beside him. Then the Archer (page 51): three bows, twenty-four effects of starlight and nightshade, and arrows that leave stars behind them. Then the Mage (page 52): three staves, twenty-eight effects of lightning and cloud, and bolts drawn as they fall. Then the Artificer (page 53):
  three crossbows, twenty-three effects of fire, and a turret, mines and a bomb drawn by hand. Then the Forge Titan (page 54), the Artificer's last Art: 67 drawings a view with Lio at its levers, fourteen effects. Then the plain sword (page 55), 107 drawings, seven effects, and with it
  the last of the old hero went. "Our hero is bigger in size than the companions and other NPC. I want to keep the size of the hero similar to the old size": all of them drawn once more at 33 to 35 px, with heads painted anew for that size. Last the three Story Arts (page 56, 2026-12-29), eleven effects of gold, and with them the last of his old effects went. Waiting for the verdict.

## The shadow folk (2026-12-29/30): sixteen small people from one package
`src/handdrawn/shades/`: one file a kind (who it was, its measures, its poses, `FIGHT`, `draw`), registered in `KINDS` of `sheets.py`. From `art/src`:
`python3 -m handdrawn.shades.sheets KIND` writes the sheets and `shadows.json`, which the page (`combat-mobs.js`) and the game (`folk.gd`) both read. All
eight views are drawn, none is mirrored. They are 18 to 28 px high, Lio 33 to 35: measure each beside him.
- **Only the clue keeps its real colours**, the rest is smoke. It falls to the ground at the end and lies there (`THINGS`). One clue, big enough to be read at 1x.
- **Hats hide eyes.** What is in front shows about half its radius lower in the picture: hats sit high and 1 px back, tipped back; a front hairline starts
  high up on the skull. The eyes come last, in every view of every drawing.
- **Ears that point up are horns**, big violet ears under a green hood a goblin. A pale face with black eyes is a skull without a glint in them.
- **What is held is searched for, not placed**: `hold.py` tries the turns of each view and takes the one in which nothing crosses the face. A bow needs
  its turn per view by hand; its string is one pixel without an outline (`string`).
- **What falls ends flat**, as high over the ground at first as it is long, and lies beside the other things, not in them.
- **A move is data**: beats of `tell`, `shape`, `does`. A new word goes into both engines and into `folk_move` in `slice_test.gd`, and what isn't red isn't hit.
- **Lanes from one place are one mark** with one edge round them all, and between them there must be room for Lio's feet at the distance he keeps, up the
  picture too: at 17 degrees there was none, at 22 there is.
- An effect's single colours go through `hex` (a string is drawn as nothing, silently): look at each effect before it goes into a fight.
