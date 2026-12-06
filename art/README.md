# Art

Pixel art for *Keeper of the Light*, drawn in code so it can be rebuilt and tweaked.
Style, sizes and rules: [`docs/characters/README.md`](../docs/characters/README.md).

| Folder | What |
|---|---|
| `src/` | The drawings. `px.py` (sprite and sheet tools), `hero3.py` (the hero: heads, scarf, every rank outfit), `anim.py` (battle actions), `aura.py` (rank aura circles), `build.py` (writes everything below) |
| `sprites/hero/` | Game-ready hero sheets, one per look and rank: `male-wick.png` … `female-keeper.png`. 48 × 48 frames, rows = idle 4, walk 6, attack 6, hurt 2, skill 6, victory 4, KO 4. |
| `sprites/aura/` | Game-ready aura circles, Blaze to Keeper: 3 frames of 48 × 48 in a row, looping. |
| `concepts/` | Preview sheets and animated GIFs for review (enlarged, labelled). Not for the game. |

**Anchor.** Hero and aura frames share one anchor: the point between the soles at **(24, 38)**. Draw the aura, then the hero, at the same position.

**Rebuild.** From `art/src`: `python3 build.py` (needs Pillow).
