"""Everyone who is not the hero: the companions (on the hero's skeleton and actions) and the people
and creatures of every region (idle, walk, talk), with their preview GIFs and region lineups, and
sprites/npc/cast.json: per sheet its name, region, frame size, feet anchor, directions and animations, and for one
who stands on spread roots how far below the feet they reach (the game's character showcase reads it)."""
import json

from PIL import Image

from hero.figure import ACTIONS, DIRS, W, H, image
from cast import companions, npc, beasts, cleansed, hillfolk, seafolk, wickfolk
from cast.regions import mossback, saltmere, frostpeak, embermines, sylvanreach, aldric
from builders.common import COLS, REF_BG, out, gif

REGIONS = {
    'wickhaven': (npc.PEOPLE + wickfolk.PEOPLE, [beasts.PIP, beasts.FLICK_B, beasts.BISCUIT, beasts.SAL_B, beasts.OAK]),
    'mossback': (mossback.PEOPLE + hillfolk.PEOPLE, [beasts.TRUFFLE]),
    'saltmere': (saltmere.PEOPLE + seafolk.PEOPLE, saltmere.RIDERS),
    'frostpeak': (frostpeak.PEOPLE, frostpeak.RIDERS),
    'embermines': (embermines.PEOPLE, embermines.RIDERS),
    'sylvanreach': (sylvanreach.PEOPLE, []),
    'aldric': (aldric.PEOPLE, []),
    'cleansed': ([], cleansed.CREATURES),
}


MS = {'idle': 140, 'run': 90, 'attack': 80, 'run_attack': 80, 'hurt': 100, 'death': 140, 'walk': 120, 'talk': 130, 'shake': 83, 'wag': 83}
CAST = {'companions': [], 'people': []}


def companion_assets():
    """sprites/companions/<name>.png, laid out like the hero's sheets, and
    previews/companions/<name>.gif (rows down, left, right, up; one column per action)."""
    for ch in companions.COMPANIONS:
        name = ch.name.lower()
        img = Image.new('RGBA', (W * COLS, H * 4 * len(ACTIONS)), (0, 0, 0, 0))
        cache = {}
        r = 0
        for act, n, _ in ACTIONS:
            for d in DIRS:
                cache[(act, d)] = companions.frames(ch, act, d)
                for c, cells in enumerate(cache[(act, d)]):
                    img.alpha_composite(image(cells), (c * W, r * H))
                r += 1
        img.save(out('sprites', 'companions', f'{name}.png'))
        CAST['companions'].append(_entry(ch.name, '', f'companions/{name}.png', (W, H), (32, 46), DIRS,
                                         [(act, n) for act, n, _ in ACTIONS]))
        grid = [[(lambda i, a=act, d=d, n=n: image(cache[(a, d)][i % n])) for act, n, _ in ACTIONS]
                for d in DIRS]
        gif(out('previews', 'companions', f'{name}.gif'), grid, 40, ms=110)


def _people(people):
    return [(ch.name, npc.NPC_ACTIONS, list(DIRS), (W, H), lambda a, d, ch=ch: npc.frames(ch, a, d), image)
            for ch in people]


def _creatures(creatures):
    return [(b.name, b.actions, b.dirs, b.size, lambda a, d, b=b: beasts.frames(b, a, d),
             lambda cells, b=b: beasts.image(cells, b.size)) for b in creatures]


def _entry(name, region, sheet, size, anchor, dirs, acts, ms={}, below=0):
    anims, row = {}, 0
    for act, n in acts:
        anims[act] = [row, n, {**MS, **ms}.get(act, 120)]
        row += len(dirs)
    return {'name': name, 'region': region, 'sheet': sheet, 'frame': list(size), 'anchor': list(anchor),
            'dirs': list(dirs), 'anims': anims, **({'below': below} if below > 6 else {})}


def npc_assets():
    """Per region: sprites/npc/<region>/<name>.png, one block of 4 rows (down, left, right, up) per
    action (idle, walk, talk), and previews/npc/<region>/<name>.gif (rows: directions, columns:
    actions). Old Mother Oak is one direction (idle, talk) on 96 x 100 frames."""
    for region, (people, creatures) in REGIONS.items():
        more = [((32, 46), {})] * len(people) + [(tuple(b.anchor), b.ms) for b in creatures]
        for (name, actions, dirs, (w, h), fr, img_of), (anchor, ms) in zip(_people(people) + _creatures(creatures), more):
            acts = [(a[0], a[1]) for a in actions]
            cols = max(n for _, n in acts)
            img = Image.new('RGBA', (w * cols, h * len(dirs) * len(acts)), (0, 0, 0, 0))
            cache, r = {}, 0
            for act, n in acts:
                for d in dirs:
                    cache[(act, d)] = [img_of(c) for c in fr(act, d)]
                    for c, im in enumerate(cache[(act, d)]):
                        img.alpha_composite(im, (c * w, r * h))
                    r += 1
            slug = name.lower().replace(' ', '-')
            img.save(out('sprites', 'npc', region, f'{slug}.png'))
            CAST['people'].append(_entry(name, region, f'npc/{region}/{slug}.png', (w, h), anchor, dirs, acts, ms,
                                         max(im.getbbox()[3] for im in cache[('idle', dirs[0])]) - anchor[1] - 1))
            grid = [[(lambda i, a=act, d=d, n=n: cache[(a, d)][i % n]) for act, n in acts] for d in dirs]
            gif(out('previews', 'npc', region, f'{slug}.gif'), grid, 40, ms=120, size=(w, h))


def npc_lineups():
    """previews/npc/<region>.png: everyone in a region facing down, idle frame 1."""
    for region, (people, creatures) in REGIONS.items():
        ims = [image(npc.frames(ch, 'idle', 'down')[0]) for ch in people]
        ims += [beasts.image(beasts.frames(b, 'idle', 'down')[0], b.size) for b in creatures]
        ims = [im.crop((im.getbbox()[0] - 2, 0, im.getbbox()[2] + 2, im.getbbox()[3] + 1)) for im in ims]
        scale, pad = 4, 8
        wd = sum(i.size[0] for i in ims) * scale + pad * (len(ims) + 1)
        ht = max(i.size[1] for i in ims) * scale + 2 * pad
        sheet_im = Image.new('RGBA', (wd, ht), REF_BG)
        x = pad
        for im in ims:
            big = im.resize((im.size[0] * scale, im.size[1] * scale), Image.NEAREST)
            sheet_im.alpha_composite(big, (x, ht - pad - big.size[1]))
            x += big.size[0] + pad
        sheet_im.convert('RGB').save(out('previews', 'npc', f'{region}.png'))


def build():
    CAST['companions'].clear()
    CAST['people'].clear()
    companion_assets()
    npc_assets()
    npc_lineups()
    with open(out('sprites', 'npc', 'cast.json'), 'w') as f:
        json.dump(CAST, f, indent=1)
