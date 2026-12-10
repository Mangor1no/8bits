"""The bosses (villains-and-bosses.md §4), every one in 8 directions, packed into the game's sheets:

    sprites/enemies/<boss>.png   one block of 8 rows per animation, a row per direction (BOSS_DIRS, from east round
                                 to north-east), one column per frame
    sprites/enemies/bosses.json  per boss: name, chapter, sheet, cell, anchor (its feet), top (the empty rows above
                                 its head), shadowW (its ground shadow's half-width), dirs, anims {name: [first row,
                                 frames, ms]}; the page reads it from page-data.js
    previews/enemies/<boss>.gif  every animation (columns) in every direction (rows)

Where they come from:
  boss_models.py   the bosses that are not people, modelled in 3D (lib/sculpt.py): the Gloomhound, the Thornmother,
                   the Bramblebeast, the Lost Caravan, the Bog Wyrm, the Avalanche Troll, the Sandshade Scorpion, the
                   Cinder Golem, the Magma Drake, the Echo, the Thornwall Sentinel, the Codex Guardian, the Colossus
  boss_people.py   the people, from the LPC generator's layers: the Shade Sentinel, the Mirror Knight, Shadowed Pip,
                   the Siren, the Ice Warden, the Black Knight (the Hollow Keeper), the Vanguard, the Shadows of
                   Despair, the Night Herald, the Hollow Vanguard
  doubt.py         Lio's Doubt and Shadow Lio: Lio himself (hero/figure.py) turned to shadow, as strips in
                   pixellab/bosses/<boss>/<anim>/<dir>.png (the folder's old name; nothing in it comes from PixelLab)

The attack animations have the strike at their middle frame (the game holds the wind-up while the telegraph fills,
then plays the rest once it lands).
"""
import json
import os

from PIL import Image

from builders.common import out, gif
from builders import art_assets

SRC = os.path.join(os.path.dirname(__file__), '..', 'pixellab', 'bosses')
BOSS_DIRS = ['east', 'south-east', 'south', 'south-west', 'west', 'north-west', 'north', 'north-east']

BOSSES = {                                           # name and chapter (villains-and-bosses.md §4)
    'gloomhound': ('Gloomhound Alpha', 1),
    'sentinel': ('Shade Sentinel', 3),
    'bramblebeast': ('Bramblebeast', 4),
    'pip': ('Shadowed Pip', 6),
    'mirror-knight': ('The Mirror Knight', 5),
    'avalanche-troll': ('Avalanche Troll', 10),
    'ice-warden': ('The Ice Warden', 11),
    'cinder-golem': ('Cinder Golem', 14),
    'magma-drake': ('Magma Drake', 15),
    'sandshade-scorpion': ('Sandshade Scorpion', 13),
    'black-knight': ('The Black Knight', 12),
    'keeper-21': ('The Hollow Keeper', 21),
    'hollow-keeper': ('The Hollow Keeper', 27),
    'lios-doubt': ("Lio's Doubt", 22),
    'shadow-lio': ('Shadow Lio', 26),
    'echo': ('Echo of the Last Night', 16),
    'vanguard': ("The Long Night's Vanguard", 17),
    'despair': ('Shadows of Despair', 18),
    'thornwall': ('Thornwall Sentinel', 19),
    'codex': ('The Codex Guardian', 20),
    'colossus': ('Gloom Colossus', 23),
    'herald': ('The Night Herald', 24),
    'hollow-vanguard': ('The Hollow Vanguard', 25),
    'caravan': ('The Lost Caravan', 7),
    'siren': ('The Siren of Grey Water', 8),
    'bog-wyrm': ('Bog Wyrm', 9),
    'thornmother': ('The Thornmother', 2),
}


def _strips(boss):
    """Lio's Doubt and Shadow Lio: doubt.py's strips, one per animation and direction."""
    frames = {}
    for a in sorted(os.listdir(os.path.join(SRC, boss))):
        if not os.path.isdir(os.path.join(SRC, boss, a)):
            continue
        frames[a] = {}
        for d, bd in zip(DIR8, BOSS_DIRS):
            im = Image.open(os.path.join(SRC, boss, a, f'{bd}.png')).convert('RGBA')
            h = im.height
            frames[a][d] = [im.crop((i * h, 0, (i + 1) * h, h)) for i in range(im.width // h)]
    return frames


def frames_of(boss):
    """({anim: {dir: [images]}}, (W, H, ox, oy) the feet, [(anim, frames, ms)])."""
    from builders import boss_models as BM, boss_people as BP
    from builders.creatures import FACING
    from lib.sculpt import render
    if boss in BM.MODELS:
        model, sc, anims = BM.MODELS[boss]
        W, H, ox, oy = 320, 320, 160, 250
        fr = {a: {d: [render(model(a, i / n, FACING[d]), FACING[d], (W, H), (ox, oy), sc) for i in range(n)] for d in DIR8}
              for a, n, _ in anims}
        return fr, (W, H, ox, oy), anims
    if boss in BP.PEOPLE:
        fn, anims = BP.PEOPLE[boss]
        fr, canvas = fn()
        return fr, canvas, anims
    fr = _strips(boss)                                   # doubt.py's (64 cells, the feet at (32, 54))
    ms = {'idle': 110, 'walk': 90, 'attack': 70 if boss == 'lios-doubt' else 65}
    return fr, (64, 64, 32, 54), [(a, len(fr[a]['down']), ms[a]) for a in ('idle', 'walk', 'attack')]


def pack(boss, fr, canvas, anims):
    W, H, ox, oy = canvas
    boxes = [f.getbbox() for by in fr.values() for fs in by.values() for f in fs if f.getbbox()]
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    half = max(ox - x0, x1 - ox)
    cell = (max(2 * half, y1 - y0) + 3) // 4 * 4
    top, left = y1 - cell, ox - cell // 2
    cols = max(len(fs) for by in fr.values() for fs in by.values())
    names = [a for a, _, _ in anims]
    sheet = Image.new('RGBA', (cols * cell, cell * 8 * len(names)))
    table = {}
    for a_i, (a, n, ms) in enumerate(anims):
        table[a] = [a_i * 8, n, ms]
        for d_i, d in enumerate(DIR8):
            fs = fr[a][d]
            for f_i in range(n):
                sheet.alpha_composite(fs[f_i % len(fs)].crop((left, top, left + cell, top + cell)), (f_i * cell, (a_i * 8 + d_i) * cell))
    sheet.save(out('sprites', 'enemies', f'{boss}.png'))
    idle_top = min(f.getbbox()[1] for fs in fr[names[0]].values() for f in fs if f.getbbox()) - top
    foot = fr[names[0]]['down'][0].crop((left, top, left + cell, top + cell))   # the ground shadow: as wide as its footing
    bb = foot.getbbox()
    low = foot.crop((0, bb[3] - max(3, (bb[3] - bb[1]) // 4), cell, bb[3])).getbbox() or bb
    shadow_w = max(6, round((low[2] - low[0]) * 0.45))
    name, chapter = BOSSES[boss]
    grid = [[(lambda i, a=a, d_i=d_i, n=n: sheet.crop(((i % n) * cell, (table[a][0] + d_i) * cell, (i % n + 1) * cell,
                                                        (table[a][0] + d_i + 1) * cell))) for a, n, _ in anims] for d_i in range(8)]
    gif(out('previews', 'enemies', f'{boss}.gif'), grid, 24, scale=1, ms=110, size=(cell, cell))
    return {'name': name, 'chapter': chapter, 'sheet': f'enemies/{boss}.png', 'cell': cell, 'anchor': [cell // 2, oy - 1 - top],
            'top': idle_top, 'shadowW': shadow_w, 'dirs': BOSS_DIRS, 'anims': table}


DIR8 = ['right', 'down-right', 'down', 'down-left', 'left', 'up-left', 'up', 'up-right']


def build(only=None):
    from builders import doubt                       # Lio's Doubt's strips are drawn, not generated
    if not only or set(only) & {'lios-doubt', 'shadow-lio'}:
        doubt.build()
    path = out('sprites', 'enemies', 'bosses.json')
    catalogue = {}
    if only and os.path.exists(path):
        with open(path) as fh:
            catalogue = json.load(fh)
    for boss in BOSSES:
        if only and boss not in only:
            continue
        fr, canvas, anims = frames_of(boss)
        catalogue[boss] = pack(boss, fr, canvas, anims)
        print('boss', boss, catalogue[boss]['cell'], {a: v[1] for a, v in catalogue[boss]['anims'].items()})
    with open(path, 'w') as fh:
        json.dump(catalogue, fh, indent=1)
    from builders import lpc_assets
    if os.path.isdir(lpc_assets.SHEETS):
        lpc_assets.write_credits()                   # the LPC items the bosses use are credited with the rest
    art_assets.page_data()
