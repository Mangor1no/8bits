"""Build the game's art from the drawings in this folder.

    python3 build.py                 # everything (a few minutes)
    python3 build.py hero weapons    # only some parts

Parts (each writes game-ready sheets to art/sprites/ and review sheets to art/previews/):
  hero      the hero: full sheets, the layers (base, hair, weapon back and front), aura rings
  weapons   shot spawn points, rank power over the attacks, weapon and rank-power previews
  fx        projectiles and impacts, projectiles.json
  props     the training dummy, and the hero attacking it
  cast      companions, and every region's people and creatures
  arts      the Light Arts: effect sheets, the summons, arts.json, every Art used on the dummy
  vfx       the effects drawn with pixelfx (pixelfx/src/fx/8bits): sprites/fx/vfx/, vfx.json (needs Node)
  craftpix  the temple arena and the orc foes, from the CraftPix packs in art/vendor/craftpix/ (skipped without them)
  mobs      every shadow (shadows.json): the people from LPC (lpc_assets), the creatures modelled in 3D (creatures)
  bosses    every boss in 8 directions: modelled (boss_models), from LPC (boss_people), Lio drawn (doubt) (bosses.json)

What each sheet holds and how the game puts them together: art/sprites/README.md.
"""
import sys
import time

from builders import hero_assets, weapon_assets, fx_assets, prop_assets, cast_assets, art_assets, vfx_assets, craftpix_assets, boss_assets, lpc_assets, creatures

PARTS = {'hero': hero_assets.build, 'weapons': weapon_assets.build, 'fx': fx_assets.build,
         'props': prop_assets.build, 'cast': cast_assets.build, 'arts': art_assets.build,
         'vfx': vfx_assets.build, 'craftpix': craftpix_assets.build, 'mobs': creatures.build_all,
         'bosses': boss_assets.build, 'lpc': lpc_assets.build, 'creatures': creatures.build}

if __name__ == '__main__':
    wanted = sys.argv[1:] or list(PARTS)
    unknown = [p for p in wanted if p not in PARTS]
    if unknown:
        sys.exit(f'unknown part(s): {", ".join(unknown)}; pick from {", ".join(PARTS)}')
    for part in wanted:
        t = time.time()
        PARTS[part]()
        print(f'{part}: {time.time() - t:.0f} s', flush=True)
    print('done')
