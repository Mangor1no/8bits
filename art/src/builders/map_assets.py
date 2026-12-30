"""The regions themselves (src/maps): every plan in turn, or only the ones named in MAPS=wickhaven,... (scripts/art maps)."""
import importlib
import os

PLANS = ['wickhaven']


def build():
    from maps import kit
    kit.sky_tiles()
    for name in os.environ.get('MAPS', ','.join(PLANS)).split(','):
        print(name, flush=True)
        importlib.import_module('maps.' + name).build()
