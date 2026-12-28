"""What the preview page plays from, in one script. It needs none of the other builders, nor their sources: `python3 build.py page` puts the moves (effects/moves.py) and the
projectiles as they are now into their catalogues, and writes art/previews/page-data.js anew."""
import json
import os

from builders.common import out


def build():
    from effects import moves, projectiles
    path = out('sprites', 'fx', 'arts.json')
    with open(path) as fh:
        arts = json.load(fh)
    arts.update(flow=moves.FLOW, moves=moves.MOVES, hit_tiers=moves.HIT_TIERS)
    with open(path, 'w') as fh:
        json.dump(arts, fh, indent=1)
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
    if os.path.exists(out('sprites', 'fx', 'craftpix.json')):          # CraftPix effects (build.py craftpix)
        data.setdefault('vfx', {'effects': {}})['effects'].update(load('fx', 'craftpix.json')['effects'])
    if os.path.exists(out('sprites', 'fx', 'runes.json')):             # the Mage's rune circles (build.py fx)
        data.setdefault('vfx', {'effects': {}})['effects'].update(load('fx', 'runes.json')['effects'])
    if os.path.exists(out('sprites', 'enemies', 'shadows.json')):       # the shadows (build.py craftpix)
        data['shadows'] = load('enemies', 'shadows.json')
    if os.path.exists(out('sprites', 'enemies', 'bosses.json')):        # the bosses (build.py bosses)
        data['bosses'] = load('enemies', 'bosses.json')
    if os.path.exists(out('sprites', 'npc', 'cast.json')):              # companions, townsfolk, cleansed (build.py cast)
        data['cast'] = load('npc', 'cast.json')
    if os.path.exists(out('sprites', 'overworld', 'areas.json')):       # every area's map (build.py regions)
        areas = load('overworld', 'areas.json')
        data['maps'] = {'areas': areas, 'react': load('overworld', 'react.json'),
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
        fh.write('// Written by art/src/build.py (arts): the catalogues index.html plays from.\n')
        fh.write('window.PAGE_DATA = ' + json.dumps(data, separators=(',', ':')) + ';\n')
