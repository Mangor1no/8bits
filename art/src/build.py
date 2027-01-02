"""Build the game's art from the drawings in this folder.

    python3 build.py                 # everything (a few minutes)
    python3 build.py hero weapons    # only some parts
    python3 build.py index=enemies   # a part, and only some of what it does

Parts (each writes game-ready sheets to art/sprites/ and review sheets to art/previews/):
  hero      the hero: the layers of every stance (base, hair, weapon back and front), the game's sheet, the points of his weapons, aura rings, previews
  props     the training dummy
  cast      companions, and every region's people and creatures
  page      the moves and what flies in their catalogues (arts.json, projectiles.json), and the preview page's data file (a second; run it after editing effects/)
  vfx       the effects drawn with pixelfx (pixelfx/src/fx/8bits): sprites/fx/vfx/, vfx.json (needs Node)
  craftpix  the temple arena and the orc foes, from the CraftPix packs in art/vendor/craftpix/ (skipped without them)
  mobs      every shadow (shadows.json): the creatures modelled in 3D (creatures), and the shades
  shades    the shadow folk, drawn by hand in all eight views (src/handdrawn/shades), with the way each kind fights (a few seconds a kind)
  bosses    every boss in 8 directions, drawn by hand (src/handdrawn, handdrawn_assets) (bosses.json)
  regions   a first area for every region from the CraftPix packs (needs numpy, scipy: scripts/art regions)
  maps      the regions themselves, huge, one plan a region (src/maps): ground in pieces, things, shadows of the sun, snow, lamps, hunting grounds (needs numpy,
            scipy: scripts/art maps)
  extras    art for the remaining technique skills: rune circle, title parallax, UI frame and icons, potion
            bottle, stacked boat, laundry, spider, birds and fish (needs numpy: scripts/art extras)
  hud       Lio's HUD, every piece of it in one palette (hud.png, hud.json; a second)
  reprocess the skills' passes over the built character sheets: palette-only smoke, no baked shadows, dissolve
            and knockdown deaths (after mobs and bosses; needs numpy: scripts/art reprocess)
  tags      what is written over people's and creatures' heads: small letters, and for every kind a short name, its level and how tall it is (after everything that writes shadows.json)
  overworld overworld areas baked from CraftPix Tiled maps: ground, y-sorted props, blocks (skipped without the packs)
  index     every picture in an indexed palette of its own: a character 16 colours, an item 12, a boss or a floor 32; the last part of all, for it works on what the others
            have written (needs numpy: scripts/art index)
  handdrawn the Pixelorama projects in art/handdrawn/ (hand-drawn, rigged with Skeletor): previews, and the game sheet of any named after a shadow

What each sheet holds and how the game puts them together: art/sprites/README.md.
"""
import sys
import time

import importlib

PARTS = {'hero': 'hero_assets', 'hud': 'hud_art', 'props': 'prop_assets',
         'cast': 'cast_assets', 'page': 'page_data', 'vfx': 'vfx_assets', 'craftpix': 'craftpix_assets',
         'mobs': 'creatures:build_all', 'shades': 'shade_assets', 'bosses': 'boss_assets', 'lpc': 'lpc_assets', 'creatures': 'creatures',
         'overworld': 'overworld_assets', 'regions': 'regions', 'maps': 'map_assets', 'extras': 'extras', 'reprocess': 'reprocess',
         'handdrawn': 'handdrawn_assets', 'tags': 'tags', 'index': 'index_assets'}    # each builder is imported only when its part runs (some need numpy)


def part(name):
    mod, _, fn = PARTS[name].partition(':')
    return getattr(importlib.import_module('builders.' + mod), fn or 'build')


if __name__ == '__main__':
    wanted = sys.argv[1:] or list(PARTS)
    unknown = [p for p in wanted if p.partition('=')[0] not in PARTS]
    if unknown:
        sys.exit(f'unknown part(s): {", ".join(unknown)}; pick from {", ".join(PARTS)}')
    for name in wanted:
        t = time.time()
        name, _, what = name.partition('=')
        part(name)(*([what.split(',')] if what else []))
        print(f'{name}: {time.time() - t:.0f} s', flush=True)
    print('done')
