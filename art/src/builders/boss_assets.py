"""The bosses (villains-and-bosses.md §4), every one in 8 directions, packed into the game's sheets:

    sprites/enemies/<boss>.png   one block of 8 rows per animation, a row per direction (BOSS_DIRS, from east round
                                 to north-east), one column per frame
    sprites/enemies/bosses.json  per boss: name, chapter, sheet, cell, anchor (its feet), top (the empty rows above
                                 its head), shadowW (its ground shadow's half-width; a four-legged boss has shadowL
                                 too, the half-length along its body), dirs, anims {name: [first row,
                                 frames, ms, and its sheet if not the first: a big boss's later pages,
                                 <boss>-2.png, ...]}; the page reads it from page-data.js
    previews/enemies/<boss>.gif  every animation (columns) in every direction (rows)

Where they come from:
  art/handdrawn/   drawn by hand in Pixelorama (handdrawn_assets.py), ahead of any below: the Gloomhound, the Thornmother,
                   the Shade Sentinel, the Bramblebeast, the Mirror Knight, Shadowed Pip, the Lost Caravan, the Siren, the Bog Wyrm, the Avalanche Troll, the Ice Warden, the Black Knight, the Sandshade Scorpion, the Cinder Golem, the Magma Drake,
                      the Echo of the Last Night, the Long Night's Vanguard, the Shadows of Despair,
                      the Thornwall Sentinel, the Codex Guardian, the Hollow Keeper of Chapter 21, Lio's Doubt, the Gloom Colossus, the Night Herald, the Hollow Vanguard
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
from builders import art_assets, windows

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
    from builders.creatures import FACING, FINISH
    from lib.sculpt import render
    from builders import boss_handdrawn as BH, handdrawn_assets
    drawn = handdrawn_assets.boss_frames(boss)           # drawn by hand in Pixelorama (art/handdrawn/<boss>*.pxo)
    if drawn:
        return drawn
    if boss in BH.HAND:                                  # built on hand-drawn sprites (boss_handdrawn.py)
        if not BH.available(boss):
            return None                                  # the packs are git-ignored: keep the sheet already built
        return BH.frames(boss)
    if boss in BM.MODELS:
        model, sc, anims = BM.MODELS[boss]
        W, H, ox, oy = 320, 320, 160, 250
        fr = {a: {d: [render(model(a, i / n, FACING[d]), FACING[d], (W, H), (ox, oy), sc, finish=dict(FINISH, mats=BM.MATS)) for i in range(n)] for d in DIR8}
              for a, n, _ in anims}
        return fr, (W, H, ox, oy), anims
    if boss in BP.PEOPLE:
        fn, anims = BP.PEOPLE[boss]
        fr, canvas = fn()
        return fr, canvas, anims
    fr = _strips(boss)                                   # doubt.py's (64 cells, the feet at (32, 54))
    ms = {'idle': 110, 'walk': 90, 'attack': 70 if boss == 'lios-doubt' else 65}
    return fr, (64, 64, 32, 54), [(a, len(fr[a]['down']), ms[a]) for a in ('idle', 'walk', 'attack')]


PAGE = 2896 * 2896                                   # the most pixels in one sheet
SIDE = 4096                                          # and the longest side that every phone's graphics can hold
FOUR_LEGS = {'gloomhound': 4, 'bramblebeast': 6}     # its shadow lies along its body; its paws are the lowest so-many-th of it
SHOWN = {'hollow-vanguard': ('dwarf_idle', 'orc_idle', 'queen_idle', 'chief_idle', 'idle', 'elf_idle', 'walk', 'no', 'staff', 'dazed', 'rise')}     # of one that has too many for its preview, these
BED = {'caravan': (29, 17)}                          # a wagon's lies under its bed: half as long, half as wide as this


def pack(boss, fr, canvas, anims):
    W, H, ox, oy = canvas
    boxes = [f.getbbox() for by in fr.values() for fs in by.values() for f in fs if f.getbbox()]
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    half = max(ox - x0, x1 - ox)
    cell = (max(2 * half, y1 - y0) + 3) // 4 * 4
    top, left = y1 - cell, ox - cell // 2
    names = [a for a, _, _ in anims]
    pages, page = [], []                             # a big boss is split over several sheets (<boss>.png, <boss>-2.png,
    for a, n, ms in anims:                           # ...), each small enough for a phone to hold
        tall = (len(page) + 1) * 8 * cell
        if page and (tall > SIDE or tall * max(n, *(m for _, m, _ in page)) * cell > PAGE):
            pages.append(page)
            page = []
        page.append((a, n, ms))
    pages.append(page)
    table, sheets = {}, {}
    for p_i, page in enumerate(pages):
        cols = max(n for _, n, _ in page)
        sheet = Image.new('RGBA', (cols * cell, cell * 8 * len(page)))
        name = f'{boss}.png' if p_i == 0 else f'{boss}-{p_i + 1}.png'
        for a_i, (a, n, ms) in enumerate(page):
            table[a] = [a_i * 8, n, ms] + ([f'enemies/{name}'] if p_i else [])
            sheets[a] = sheet
            for d_i, d in enumerate(DIR8):
                fs = fr[a][d]
                for f_i in range(n):
                    sheet.alpha_composite(fs[f_i % len(fs)].crop((left, top, left + cell, top + cell)), (f_i * cell, (a_i * 8 + d_i) * cell))
        sheet.save(out('sprites', 'enemies', name))
    import glob
    for old in glob.glob(out('sprites', 'enemies', f'{boss}-[0-9]*.png')):        # pages a smaller build no longer has
        if int(old.rsplit('-', 1)[1][:-4]) > len(pages):
            os.remove(old)
    idle_top = min(f.getbbox()[1] for fs in fr[names[0]].values() for f in fs if f.getbbox()) - top

    def footing(d, part=4):                          # how wide it stands on the ground (its lowest `part`th), facing d
        foot = fr[names[0]][d][0].crop((left, top, left + cell, top + cell))
        bb = foot.getbbox()
        low = foot.crop((0, bb[3] - max(3, (bb[3] - bb[1]) // part), cell, bb[3])).getbbox() or bb
        return low[2] - low[0]
    shadow = {'shadowW': max(6, round(footing('down') * 0.45))}
    if boss in FOUR_LEGS:                            # (its paws alone: a loose end of its collar hangs low in front)
        shadow = {'shadowW': round(footing('down', 6) * 0.45), 'shadowL': round(footing('right', FOUR_LEGS[boss]) * 0.55)}
    if boss in BED:
        shadow = {'shadowW': BED[boss][1], 'shadowL': BED[boss][0]}
    name, chapter = BOSSES[boss]
    grid = [[(lambda i, a=a, d_i=d_i, n=n: windows.shown(boss, sheets[a].crop(((i % n) * cell, (table[a][0] + d_i) * cell, (i % n + 1) * cell,
                                                        (table[a][0] + d_i + 1) * cell)))) for a, n, _ in anims if a in SHOWN.get(boss, [a])] for d_i in range(8)]
    gif(out('previews', 'enemies', f'{boss}.gif'), grid, 24, scale=1, ms=110, size=(cell, cell))
    return {'name': name, 'chapter': chapter, 'sheet': f'enemies/{boss}.png', 'cell': cell, 'anchor': [cell // 2, oy - 1 - top],
            'top': idle_top, **shadow, 'dirs': BOSS_DIRS, 'anims': table}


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
        got = frames_of(boss)
        if got is None:                              # its source pack is not here: keep what was built
            continue
        fr, canvas, anims = got
        if boss in SHOWN:                            # six in one: those that are as long go on one page
            anims = sorted(anims, key=lambda a: (a[0] != 'idle', -a[1]))
        catalogue[boss] = pack(boss, fr, canvas, anims)
        if boss == 'colossus':                       # the game has to know where its feet, its hands and the black sun are
            from handdrawn.colossus.poses import rig
            catalogue[boss].update(rig())
        if boss == 'herald':                         # and where the beak of his horn is, for what comes out of it
            from handdrawn.herald.poses import rig
            catalogue[boss].update(rig())
        if boss == 'hollow-vanguard':                # and where each of the six has his light and his mouth
            from handdrawn.hollow.poses import rig
            catalogue[boss].update(rig())
        print('boss', boss, catalogue[boss]['cell'], {a: v[1] for a, v in catalogue[boss]['anims'].items()})
    with open(path, 'w') as fh:
        json.dump(catalogue, fh, indent=1)
    from builders import lpc_assets
    if os.path.isdir(lpc_assets.SHEETS):
        lpc_assets.write_credits()                   # the LPC items the bosses use are credited with the rest
    art_assets.page_data()
