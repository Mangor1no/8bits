"""The regions themselves (src/maps): every plan in turn, or only the ones named in MAPS=wickhaven,... (scripts/art maps)."""
import importlib
import os

PLANS = ['wickhaven', 'mossback', 'saltmere']


def build():
    from maps import grass, kit, life
    kit.sky_tiles()
    kit.drops_sheet()
    life.build()
    grass.sheet().save(kit.out('sprites', grass.FACTS['sheet']))
    for name in os.environ.get('MAPS', ','.join(PLANS)).split(','):
        print(name, flush=True)
        importlib.import_module('maps.' + name).build()
