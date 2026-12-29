# What is being worked on

Note of 2026-12-29, written with page 61.

## The task

Your words of 2026-12-29: "Very cool. Let's work on the shadow mobs next. Focus on the humanoid mobs, and the mobs must be
smaller in size comparing to the hero. Maybe add a few more mobs type". So the shadow folk are drawn by hand anew, from all
eight sides, each of them smaller than Lio (he is 33 to 35 px high), each with moves of its own, and new kinds join them.

And: "When the weekly limit reach 90%, temporary pause your work and update @docs/working-on.md". A session can't read that
percentage, so this note is brought up to date with every page: tell me when it is reached, and I stop right there.

| Page | What | Your verdict |
|---|---|---|
| **58** | The Long Night shade, the first of them | open |
| **59** | Hollow knight, ink shade, and a new kind: gloomlings | open |
| **60** | Shadow scarecrow, net wraith, snow shade, and a new kind: the snuffer | open |
| **61** | **Slag imp, mine shade, and two new kinds: powder imps and dune shades** (this commit) | open |

## What page 61 brings

- **Slag imp**, 22 px: what the forges tipped out at night, a black crust with fire in the cracks. It throws two globs of
  slag, one onto Lio and one to where he is running, and the ground burns on under both. Up close it swings the hot ladle.
- **Mine shade**, 23 px and broad: a miner with his lamp still lit. He drives his pick into the floor, and the ground breaks
  open in a row towards Lio and past him. Then the pick is stuck for a second: go.
- **Powder imp** (new), 18 px, a keg as big as itself. It runs at Lio with the fuse burning and blows itself up, and every
  shadow in the circle with it. Struck down before, its keg lies there and goes up a moment later: best among the others.
- **Dune shade** (new), 24 px: a caravan guard in an ochre scarf. It whirls through Lio three times in a pillar of sand, both
  knives out; then it is dizzy for a second. Up close both knives cross.

To see them: preview page, **Foes** tab, by their names; in the Combat tab "Ember Mines" (mine shades, powder imps, slag imps)
and "Cinder Desert" (dune shades, slag imps). In the playable game the arena's shadows are now these four, with two powder imps.

## Next: the last four of the folk, page 62

| Kind | Region | Its trick |
|---|---|---|
| Silent ghost | Concord | glides through him; two rings of silence |
| Drummer (new) | Concord | drives the others on: strike him first |
| Page wraith | Sylvanreach | a fan of pages; two crossing lines of writing |
| Thorn archer (new) | Sylvanreach | three arrows; a rain of them |

How: one file a kind in `art/src/handdrawn/shades/` (drawing, poses and `FIGHT`), registered in `KINDS` of `sheets.py`; its
effects in `art/src/pixelfx/src/fx/8bits/mob-*.js`; what a move `does` is played by `page/js/combat-mobs.js` and
`game/scripts/actors/folk.gd`, from the same numbers. The old code-drawn version of a kind is taken out of
`art/src/builders/` with it.

With them: the regions' lists of foes (`foes` in `art/src/builders/regions.py`), and a section on the folk in the
`handdrawn-rig` skill. The beasts, slimes and flyers stay as they are until you ask for them.

## Waiting for you

- Verdicts on the fights of chapters 15 to 26, with your 23 notes worked in and Shadow Lio reworked.
