"""What the preview page plays from, in one script. It needs none of the other builders: `python3 build.py page` puts the moves (effects/moves.py) and the
projectiles as they are now into their catalogues, and writes art/previews/page-data.js anew."""
import json
import os

from builders.common import out
from lib.tables import compact


def build():
    from effects import moves, projectiles
    path = out('sprites', 'fx', 'arts.json')
    with open(path) as fh:
        arts = {k: v for k, v in json.load(fh).items() if k in ('paths', 'summons', 'titan')}          # (those two are handdrawn/forge.py's and titan.py's)
    arts.update(flow=moves.FLOW, moves=moves.MOVES, untaught=moves.UNTAUGHT, hit_tiers=moves.HIT_TIERS)
    with open(path, 'w') as fh:
        fh.write(compact(arts))
    with open(out('sprites', 'fx', 'projectiles.json'), 'w') as fh:
        json.dump(projectiles.catalogue(), fh, indent=1)
    page_data()


def page_data():
    """previews/page-data.js: the catalogues the preview page (index.html) reads, as one static
    script, so the page works opened straight from disk with no server."""
    def load(*parts):
        with open(out('sprites', *parts)) as fh:
            return json.load(fh)
    data = {'arts': load('fx', 'arts.json'), 'projectiles': load('fx', 'projectiles.json'),
            'spawns': load('hero', 'projectile-spawns.json'), 'points': load('hero', 'points.json')}
    if os.path.exists(out('sprites', 'fx', 'vfx.json')):
        data['vfx'] = load('fx', 'vfx.json')
    if os.path.exists(out('sprites', 'enemies', 'shadows.json')):       # the shadows (build.py craftpix)
        data['shadows'] = load('enemies', 'shadows.json')
    if os.path.exists(out('sprites', 'extras', 'letters.json')):        # the small letters over people's heads (build.py tags)
        data['letters'] = load('extras', 'letters.json')
    if os.path.exists(out('sprites', 'enemies', 'bosses.json')):        # the bosses (build.py bosses)
        data['bosses'] = load('enemies', 'bosses.json')
    if os.path.exists(out('sprites', 'npc', 'cast.json')):              # companions, townsfolk, cleansed (build.py cast)
        data['cast'] = load('npc', 'cast.json')
    if os.path.exists(out('sprites', 'overworld', 'areas.json')):       # every area's map (build.py regions)
        areas = load('overworld', 'areas.json')
        regions = [d for f in sorted(os.listdir(out('sprites', 'overworld'))) if f.endswith('.json') and f not in ('areas.json', 'react.json', 'life.json')
                   for d in [load('overworld', f)] if 'piece' in d]                 # the huge ones (build.py maps)
        data['maps'] = {'regions': {d['id']: d for d in regions}, 'areas': areas, 'react': load('overworld', 'react.json'), 'life': load('overworld', 'life.json'),
                        'data': {a['id']: load('overworld', a['id'] + '.json') for a in areas
                                 if os.path.exists(out('sprites', 'overworld', a['id'] + '.json'))}}
    shots = []                                                          # every preview picture, for the Gallery
    root = out('previews')
    for dirpath, _, files in sorted(os.walk(root)):
        for f in sorted(files):
            if f.endswith(('.png', '.gif')):
                shots.append(os.path.relpath(os.path.join(dirpath, f), root).replace(os.sep, '/'))
    data['previews'] = shots
    with open(out('previews', 'page-data.js'), 'w') as fh:
        fh.write('// Written by art/src/build.py (page): the catalogues index.html plays from.\n')
        fh.write('window.PAGE_DATA = ' + json.dumps(data, separators=(',', ':')) + ';\n')
