"""The bosses (villains-and-bosses.md §4), drawn with PixelLab and kept as one strip per animation and
direction in src/pixellab/bosses/<boss>/<animation>/<direction>.png. This packs them into the game's sheets:

    sprites/enemies/<boss>.png   one block of 8 rows per animation, a row per direction (BOSS_DIRS), one
                                 column per frame
    sprites/enemies/bosses.json  per boss: name, cell, anchor (its feet), directions, animations
                                 {name: [first row, frames, ms]}; the preview page reads it from page-data.js
    previews/enemies/<boss>.gif  every animation (columns) in every direction (rows)

Stray pixels PixelLab leaves in a colour the boss doesn't have (a cyan streak on a violet wolf) are
painted over with the colour most of their neighbours have.
"""
import json
import os
from collections import Counter

from PIL import Image

from builders.common import out, gif
from builders import art_assets

SRC = os.path.join(os.path.dirname(__file__), '..', 'pixellab', 'bosses')
BOSS_DIRS = ['east', 'south-east', 'south', 'south-west', 'west', 'north-west', 'north', 'north-east']

BOSSES = {
    'gloomhound': {
        'name': 'Gloomhound Alpha', 'chapter': 1, 'cell': 96, 'anchor': [48, 77],
        # the dog template's idle, running and bark clips (its v3 bite turned the wolf round, so the game
        # makes the bite and the pounce from these)
        'anims': [('idle', 120), ('run', 90), ('howl', 110)],
        'stray': lambda r, g, b: g > r + 30 and g > 90,          # cyan or green on a violet-black wolf
    },
    'sentinel': {
        'name': 'Shade Sentinel', 'chapter': 3, 'cell': 128, 'anchor': [64, 101],
        # an armed knight, so the template clips (which drop the sword and shield) are out: the idle is its
        # 8 rotations (the game breathes it), the walk and cleave are v3 clips, centred on 128 cells; the
        # cleansed heap of empty armour (a 1-direction object) is the same in every row
        'anims': [('idle', 700), ('walk', 120), ('cleave', 90), ('cleansed', 1000)],
        'stray': lambda r, g, b: False,
    },
    'bramblebeast': {
        'name': 'Bramblebeast', 'chapter': 4, 'cell': 104, 'anchor': [52, 80],
        # a bear-template quadruped (standard mode): its rotations stand as the idle (the game breathes it),
        # the template run, and the template's angry rear-and-stamp as the gore
        'anims': [('idle', 700), ('run', 85), ('gore', 80)],
        'stray': lambda r, g, b: False,
    },
    'pip': {
        'name': 'Shadowed Pip', 'chapter': 6, 'cell': 68, 'anchor': [34, 57],
        # a small standard-mode character: rotations as the idle (the game breathes it) and the template walk
        'anims': [('idle', 700), ('walk', 110)],
        'stray': lambda r, g, b: False,
    },
    'mirror-knight': {
        'name': 'The Mirror Knight', 'chapter': 5, 'cell': 136, 'anchor': [68, 114],
        # v3 character: rotations as the idle, v3 walk, and a v3 slash cut to six clean frames a direction
        # (wind-up, the cut, recovery; the frames whose sword smeared into two dropped, south-west mirrored
        # from south-east because its body turned mid-swing)
        'anims': [('idle', 700), ('walk', 110), ('slash', 85)],
        'stray': lambda r, g, b: False,
    },
    'avalanche-troll': {
        'name': 'Avalanche Troll', 'chapter': 10, 'cell': 124, 'anchor': [62, 116],
        # standard-mode PixelLab character: rotations as the idle, template walk and throw; the throw's
        # flawed frames dropped (a stray flame, a ball popping in), west mirrored from east
        'anims': [('idle', 700), ('walk', 130), ('throw', 95)],
        'stray': lambda r, g, b: False,
    },
    'ice-warden': {
        'name': 'The Ice Warden', 'chapter': 11, 'cell': 96, 'anchor': [49, 91], 'dirs': ['south'],
        # 1-direction object: he stands at attention facing the road and never turns. v3 idle and spear thrust
        'anims': [('idle', 140), ('thrust', 85)],
        'stray': lambda r, g, b: False,
    },
    'cinder-golem': {
        'name': 'Cinder Golem', 'chapter': 14, 'cell': 128, 'anchor': [70, 118], 'dirs': ['south'],
        # 1-direction object at its anvil; the slam stops at the spark flash (later frames lost the hammer)
        'anims': [('idle', 130), ('slam', 95)],
        'stray': lambda r, g, b: False,
    },
    'magma-drake': {
        'name': 'Magma Drake', 'chapter': 15, 'cell': 128, 'anchor': [64, 118], 'dirs': ['south'],
        # 1-direction object coiled round the Ember Beacon; the breath's smeared last frame dropped
        'anims': [('idle', 130), ('breath', 95)],
        'stray': lambda r, g, b: False,
    },
    'sandshade-scorpion': {
        'name': 'Sandshade Scorpion', 'chapter': 13, 'cell': 100, 'anchor': [50, 84],
        # 8-direction PixelLab object: rotations as the idle, a v3 scuttle in all 8
        'anims': [('idle', 700), ('walk', 90)],
        'stray': lambda r, g, b: False,
    },
    'black-knight': {
        'name': 'The Black Knight', 'chapter': 12, 'cell': 152, 'anchor': [76, 127], 'dirs': ['east', 'south', 'west', 'north'],
        # the Hollow Keeper (v3 character, 4 directions): rotations as the idle, v3 walk and slash; west is east
        # mirrored (the west clips turned to the camera mid-swing), the north slash stops before a magenta smear
        'anims': [('idle', 700), ('walk', 120), ('slash', 90)],
        'stray': lambda r, g, b: False,
    },
    'lios-doubt': {
        'name': "Lio's Doubt", 'chapter': 22, 'cell': 64, 'anchor': [32, 54], 'dirs': ['east', 'south-east', 'south', 'south-west', 'west', 'north-west', 'north', 'north-east'],
        # not PixelLab: Lio himself from hero/figure.py turned to shadow by builders/doubt.py (run it first),
        # with a burnt cake in his hands
        'anims': [('idle', 110), ('walk', 90), ('attack', 70)],
        'stray': lambda r, g, b: False,
    },
    'shadow-lio': {
        'name': 'Shadow Lio', 'chapter': 26, 'cell': 64, 'anchor': [32, 54], 'dirs': ['east', 'south-east', 'south', 'south-west', 'west', 'north-west', 'north', 'north-east'],
        # Lio older in the Keeper armour, in the Book's ink: hero/figure.py's Keeper rank, recoloured by builders/doubt.py
        'anims': [('idle', 110), ('walk', 90), ('attack', 65)],
        'stray': lambda r, g, b: False,
    },
    'echo': {
        'name': 'Echo of the Last Night', 'chapter': 16, 'cell': 128, 'anchor': [64, 120], 'dirs': ['south'],
        # 1-direction PixelLab object, v3 idle: a vast shadow in the council hall; the six symbols fade out of the last two idle frames, so those are dropped
        'anims': [('idle', 130)],
        'stray': lambda r, g, b: False,
    },
    'vanguard': {
        'name': "The Long Night's Vanguard", 'chapter': 17, 'cell': 112, 'anchor': [56, 100], 'dirs': ['south'],
        # 1-direction PixelLab object, v3 idle: a flood of shadow soldiers under a black banner; it drifts, it does not turn
        'anims': [('idle', 130)],
        'stray': lambda r, g, b: False,
    },
    'despair': {
        'name': 'Shadows of Despair', 'chapter': 18, 'cell': 112, 'anchor': [56, 102], 'dirs': ['south'],
        # 1-direction PixelLab object, v3 idle: Elise, little Mae and a townsman with their backs turned; the last frame's hat changed, dropped
        'anims': [('idle', 130)],
        'stray': lambda r, g, b: False,
    },
    'thornwall': {
        'name': 'Thornwall Sentinel', 'chapter': 19, 'cell': 128, 'anchor': [66, 120], 'dirs': ['south'],
        # 1-direction PixelLab object, v3 idle: a guardian of woven thorns and wall stones, rooted
        'anims': [('idle', 130)],
        'stray': lambda r, g, b: False,
    },
    'codex': {
        'name': 'The Codex Guardian', 'chapter': 20, 'cell': 112, 'anchor': [56, 104], 'dirs': ['south'],
        # 1-direction PixelLab object, v3 idle: a floating giant of ink and pages
        'anims': [('idle', 130)],
        'stray': lambda r, g, b: False,
    },
    'colossus': {
        'name': 'Gloom Colossus', 'chapter': 23, 'cell': 128, 'anchor': [62, 120], 'dirs': ['south'],
        # 1-direction PixelLab object, v3 idle: a silent shadow giant, rooted at the top of the field
        'anims': [('idle', 130)],
        'stray': lambda r, g, b: False,
    },
    'herald': {
        'name': 'The Night Herald', 'chapter': 24, 'cell': 112, 'anchor': [56, 104], 'dirs': ['south'],
        # 1-direction PixelLab object, v3 idle: a floating robed shadow with a horn
        'anims': [('idle', 130)],
        'stray': lambda r, g, b: False,
    },
    'hollow-vanguard': {
        'name': 'The Hollow Vanguard', 'chapter': 25, 'cell': 128, 'anchor': [64, 121], 'dirs': ['south'],
        # 1-direction PixelLab object, v3 idle: six leaders who refused at the Council, in a row
        'anims': [('idle', 130)],
        'stray': lambda r, g, b: False,
    },
    'caravan': {
        'name': 'The Lost Caravan', 'chapter': 7, 'cell': 112, 'anchor': [56, 100], 'dirs': ['south'],
        # 1-direction PixelLab object (a ghost wagon rolls on, it does not turn): v3 idle and lurch
        'anims': [('idle', 120), ('attack', 80)],
        'stray': lambda r, g, b: False,
    },
    'siren': {
        'name': 'The Siren of Grey Water', 'chapter': 8, 'cell': 96, 'anchor': [50, 84], 'dirs': ['south'],
        # 1-direction object on her rock: v3 idle, the song (arms up), the arm sweep that throws the spray
        'anims': [('idle', 130), ('sing', 120), ('attack', 80)],
        'stray': lambda r, g, b: False,
    },
    'bog-wyrm': {
        'name': 'Bog Wyrm', 'chapter': 9, 'cell': 128, 'anchor': [64, 108], 'dirs': ['south'],
        # 1-direction object coiled in its mud pool: v3 sway and snap (it burrows by fading out in the game)
        'anims': [('idle', 130), ('snap', 80)],
        'stray': lambda r, g, b: False,
    },
    'thornmother': {
        'name': 'The Thornmother', 'chapter': 2, 'cell': 96, 'anchor': [48, 84],
        # rooted, so one view, facing Lio's side of the clearing (a 1-direction PixelLab object, v3 clips):
        # idle, the vine lash, both arms slammed into the ground, the weeping wail; and the cleansed
        # Old Mother Oak's idle (ping-pong), drawn after her
        'dirs': ['south'],
        'anims': [('idle', 130), ('lash', 80), ('slam', 85), ('weep', 110), ('cleansed', 140)],
        'stray': lambda r, g, b: False,
    },
}


MIRROR = {'east': 'west', 'south-east': 'south-west', 'north-east': 'north-west'}
MIRROR.update({v: k for k, v in MIRROR.items()})


def _strip(boss, a, d, spec, dirs):
    """One animation facing d. PixelLab gave the bosses expanded to 8 directions their first facing's animations and
    new ones for one side; the other side is that side mirrored. A direction with no animation of its own idles on its
    rotation (rot/<dir>.png), breathing; failing that it plays the first facing's."""
    path = lambda a, d: os.path.join(SRC, boss, a, f'{d}.png')
    if os.path.exists(path(a, d)):
        return _clean(Image.open(path(a, d)).convert('RGBA'), spec['stray'])
    if d in MIRROR and os.path.exists(path(a, MIRROR[d])):
        return _clean(Image.open(path(a, MIRROR[d])).convert('RGBA'), spec['stray']).transpose(Image.FLIP_LEFT_RIGHT)
    for dd in (d, MIRROR.get(d)):
        if a in ('idle', 'walk') and dd and os.path.exists(path('rot', dd)):
            im = _clean(Image.open(path('rot', dd)).convert('RGBA'), spec['stray'])
            if dd != d:
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
            h = im.height
            res = Image.new('RGBA', (h * 4, h))           # breathing: settled, then a pixel lower and back
            for i, dy in enumerate((0, 0, 1, 1)):
                res.alpha_composite(im, (i * h, dy))
            return res
    face = spec.get('face', dirs[0])
    print(f'  bosses: {boss} has no {a} facing {d}, playing its {face} one')
    return _clean(Image.open(path(a, face)).convert('RGBA'), spec['stray'])


def _clean(im, stray):
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if not a or not stray(r, g, b):
                continue
            near = [px[x + dx, y + dy] for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                    if (dx or dy) and 0 <= x + dx < w and 0 <= y + dy < h]
            near = [c for c in near if c[3] and not stray(*c[:3])]
            px[x, y] = Counter(near).most_common(1)[0][0] if near else (0, 0, 0, 0)
    return im


def build():
    from builders import doubt                       # Lio's Doubt's strips are drawn, not generated
    doubt.build()
    catalogue = {}
    for boss, spec in BOSSES.items():
        c = spec['cell']
        dirs = spec.get('dirs', BOSS_DIRS)
        strips = {(a, d): _strip(boss, a, d, spec, dirs) for a, _ in spec['anims'] for d in dirs}
        big = max(im.height for im in strips.values())   # a canvas PixelLab grew for the new directions: every view centred in it
        if big > c:                                   # where the first drawing sits in the grown canvas (fetched, not assumed)
            ix, iy = spec.get('inset', ((big - c) // 2, (big - c) // 2))
            for k, im in strips.items():
                if im.height < big:
                    n = im.width // im.height
                    res = Image.new('RGBA', (n * big, big))
                    for i in range(n):
                        res.alpha_composite(im.crop((i * c, 0, (i + 1) * c, c)), (i * big + ix, iy))
                    strips[k] = res
            spec = dict(spec, anchor=[spec['anchor'][0] + ix, spec['anchor'][1] + iy])
            c = big
        for a, _ in spec['anims']:                       # every direction plays as many frames as its first facing
            n = strips[(a, spec.get('face', dirs[0]))].width // c
            for d in dirs:
                im = strips[(a, d)]
                if im.width // c != n:
                    res = Image.new('RGBA', (n * c, c))
                    for i in range(n):
                        j = i % (im.width // c)
                        res.alpha_composite(im.crop((j * c, 0, (j + 1) * c, c)), (i * c, 0))
                    strips[(a, d)] = res
        cols = max(s.width // c for s in strips.values())
        sheet = Image.new('RGBA', (cols * c, c * len(dirs) * len(spec['anims'])), (0, 0, 0, 0))
        anims, row = {}, 0
        for a, ms in spec['anims']:
            n = strips[(a, dirs[0])].width // c
            anims[a] = [row, n, ms]
            for d in dirs:
                sheet.paste(strips[(a, d)], (0, row * c))
                row += 1
        sheet.save(out('sprites', 'enemies', f'{boss}.png'))
        catalogue[boss] = {'name': spec['name'], 'chapter': spec['chapter'], 'sheet': f'enemies/{boss}.png',
                           'cell': c, 'anchor': spec['anchor'], 'dirs': dirs, 'anims': anims}
        frame = lambda a, d, i: strips[(a, d)].crop(((i % (strips[(a, d)].width // c)) * c, 0, (i % (strips[(a, d)].width // c)) * c + c, c))
        grid = [[(lambda i, a=a, d=d: frame(a, d, i)) for a, _ in spec['anims']] for d in dirs]
        gif(out('previews', 'enemies', f'{boss}.gif'), grid, 24, scale=1, ms=110, size=(c, c))
    with open(out('sprites', 'enemies', 'bosses.json'), 'w') as fh:
        json.dump(catalogue, fh, indent=1)
    art_assets.page_data()
