# What is being worked on

Note of 2026-12-29, written with page 60.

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
| **60** | **Shadow scarecrow, net wraith, snow shade, and a new kind: the snuffer** (this commit) | open |

## What page 60 brings

- **Shadow scarecrow**, 25 px: a straw hat, a sack for a face, one leg that is its pole. It leaps high, comes down on Lio in a
  burst of straw and whirls round with its sickle at once.
- **Snuffer** (new), 26 px: a lamplighter who puts lamps out now, cold candle stubs on his hat. He whirls his brass bell round
  twice, the second time wider, or brings it down on Lio like on a candle.
- **Net wraith**, 24 px: a fisherman in a yellow sou'wester. He throws his net: whoever is caught can hardly walk, is hauled
  in on the rope, and the gaff follows. A Step frees Lio.
- **Snow shade**, 26 px and broad: a mountain guide under a crust of snow. He throws a snowball bigger than his head, which
  bounces on over Lio and bursts once more, or strikes the ground with both fists.
- After a blow all of the folk step back to arm's length now and keep more room between them, so that no heap stands on Lio.

To see them: preview page, **Foes** tab, by their names; in the Combat tab the scarecrows are in "Mossback Hills", the net
wraiths in "Saltmere", the snow shades in "Frostpeak", the snuffer in "Whispering Woods". In the playable game the arena's
shadows are now one of each of the four, and a gloomling.

## Next: the others, about four to a page

| Kind | Region | Its trick |
|---|---|---|
| Slag imp | Cinder Desert | throws slag that burns on |
| Mine shade | Ember Mines | brings the ground up in a row towards him |
| Powder imp (new) | Ember Mines | runs at him with a lit keg |
| Dune shade (new) | Cinder Desert | a whirl of two knives |
| Silent ghost | Concord | glides through him; two rings of silence |
| Drummer (new) | Concord | drives the others on: strike him first |
| Page wraith | Sylvanreach | a fan of pages; two crossing lines of writing |
| Thorn archer (new) | Sylvanreach | three arrows; a rain of them |

How: one file a kind in `art/src/handdrawn/shades/` (drawing, poses and `FIGHT`), registered in `KINDS` of `sheets.py`; its
effects in `art/src/pixelfx/src/fx/8bits/mob-*.js`; what a move `does` is played by `page/js/combat-mobs.js` and
`game/scripts/actors/folk.gd`, from the same numbers. The old code-drawn version of a kind is taken out of
`art/src/builders/` with it.

The beasts, slimes and flyers stay as they are until you ask for them.

## Waiting for you

- Verdicts on the fights of chapters 15 to 26, with your 23 notes worked in and Shadow Lio reworked.
