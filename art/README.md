# Art

Pixel art for *Keeper of the Light*, drawn in code so it can be rebuilt and tweaked.
Style, sizes and rules: [`docs/characters/README.md`](../docs/characters/README.md).

| Folder | What |
|---|---|
| `src/` | The drawings. `px.py` (sprite and sheet tools), `hero3.py` (the hero: heads, scarf, every rank outfit), `rpg.py` (the hero in 4 directions: front from `hero3.py`, side and back views, every action), `aura.py` (rank aura circles), `build.py` (writes everything below) |
| `sprites/hero/` | Game-ready hero sheets, one per look and rank: `male-wick.png` … `female-keeper.png`. 64 × 56 frames. Each action is 4 rows (down, left, right, up): idle 10, walk 6, run 8, attack 8, walk attack 6, run attack 8, hurt 5, death 7, so 32 rows, frames left to right. |
| `sprites/aura/` | Game-ready aura circles, Blaze to Keeper: 3 different frames of 64 × 56 in a row, looping. |
| `concepts/` | Preview sheets and animated GIFs for review (enlarged, labelled). Not for the game. |

**Anchor.** Hero and aura frames share one anchor: the ground under the hero at **(32, 46)**. Draw the aura, then the hero, at the same position.

**Rebuild.** From `art/src`: `python3 build.py` (needs Pillow).
