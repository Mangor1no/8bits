"""Art built from CraftPix freebie packs: the temple arena and the orc foes.

The packs themselves stay out of the repo (their licence forbids handing the raw files on): they live, unzipped,
in the git-ignored art/vendor/craftpix/ (see art/README.md). This builds only finished game art from them:
  sprites/arena/temple.png, temple-dusk.png         the arena floor and back wall, 240 x 304, baked
  sprites/arena/column-{a,b}[-dusk].png             the two broken columns that stand in for the pillars
  sprites/enemies/orc.png, orc-big.png              64 x 64 cells; rows: idle, walk, attack, hurt, death,
                                                    each in the directions down, left, right, up
  sprites/fx/craftpix/*.png, sprites/fx/craftpix.json   effects from the explosion pack, halved to our scale,
                                                    in vfx.json's format (the page plays them like pixelfx's)
"""
import colorsys
import glob
import json
import math
import os
import random
import re

from PIL import Image

from builders.common import ROOT, out

VENDOR = os.path.join(ROOT, 'vendor', 'craftpix')
W, H = 240, 304                                    # the arena (CB in index.html)
CELL = 64
ANIMS = [('idle', 4), ('walk', 6), ('attack', 8), ('hurt', 6), ('death', 8)]
SRC_ROW = {'down': 0, 'up': 1, 'left': 2, 'right': 3}    # the packs' row order
DIRS = ['down', 'left', 'right', 'up']                   # ours


def _dusk(im):
    """The same pixels pulled toward violet and darkened: a night version."""
    im = im.copy()
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if not a:
                continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            d = ((0.74 - h + 0.5) % 1) - 0.5
            h, s, v = (h + d * 0.6) % 1, min(1, s * 0.8 + 0.12), v * 0.62 + 0.04
            r, g, b = colorsys.hsv_to_rgb(h, s, v)
            px[x, y] = (round(r * 255), round(g * 255), round(b * 255), a)
    return im


def _temple():
    src = os.path.join(VENDOR, 'ruined-temple', 'PNG')
    L = lambda f: Image.open(os.path.join(src, f)).convert('RGBA')
    wf, ci, te, eo, oi, sp = (L('Walls_floor.png'), L('Decorative_cracks_interior.png'), L('Tiles_exterior.png'),
                              L('Exterior_objects.png'), L('Objects_interior.png'), L('Spots.png'))
    rnd = random.Random(7)
    bg = Image.new('RGBA', (W, H))

    def put(im, x, y):
        bg.paste(im, (x, y), im) if x < 0 or y < 0 else bg.alpha_composite(im, (x, y))

    # the floor: whole paving in the middle, wearing to broken stone, then sand at the edges
    tiles = lambda im, cols, y: [im.crop((c * 16, y, c * 16 + 16, y + 16)) for c in cols]
    whole = tiles(ci, range(9), 272) + tiles(ci, range(9), 288)
    broken = tiles(ci, range(9), 304) + tiles(ci, range(6), 320)
    sandy = tiles(ci, range(5, 9), 320) + tiles(ci, range(5, 9), 336) + tiles(ci, range(6, 9), 352)
    sand = tiles(wf, range(1, 10), 224) + tiles(wf, range(7, 10), 208)
    for ty in range(0, H, 16):
        for tx in range(0, W, 16):
            cx, cy = (tx + 8 - W / 2) / (W / 2), (ty + 8 - 170) / 150
            wear = math.hypot(cx, cy) + rnd.uniform(-0.25, 0.25) + 0.18 * math.sin(tx * 0.09 + ty * 0.05)
            pool = whole if wear < 0.55 else broken if wear < 0.8 else sandy if wear < 1.0 else sand
            bg.alpha_composite(rnd.choice(pool), (tx, ty))
    for b, x, y in [((10, 88, 22, 99), 60, 70), ((166, 107, 185, 123), 150, 120), ((35, 90, 51, 100), 100, 210),
                    ((193, 110, 212, 125), 30, 260), ((162, 83, 174, 96), 200, 80)]:
        put(sp.crop(b), x, y)                                      # stains
    put(te.crop((262, 151, 299, 189)), 214, 150)                   # a bush on the right edge
    # the back wall, its foot at y = 32 (CB.TOP + 10), a doorway in the middle
    wall, door = ci.crop((0, 0, 144, 48)), wf.crop((80, 96, 128, 144))
    for x in range(-24, W, 144):
        put(wall, x, -16)
    put(door, 96, -16)
    for b, x in [((6, 108, 27, 151), 44), ((108, 108, 129, 151), 176)]:
        put(oi.crop(b), x, -12)                                    # banners
    for b, x, y in [((262, 1, 287, 30), 10, 26), ((293, 6, 310, 28), 32, 30), ((327, 36, 346, 61), 206, 24),
                    ((26, 167, 61, 202), 150, 26)]:
        put(oi.crop(b), x, y)                                      # pots and rubble along the wall
    put(oi.crop((177, 198, 208, 219)), 196, 276)                   # bones
    put(eo.crop((195, 439, 253, 509)), 196, 250)                   # a tree, bottom right
    bg.save(out('sprites', 'arena', 'temple.png'))
    _dusk(bg).save(out('sprites', 'arena', 'temple-dusk.png'))
    for n, b in [('a', (230, 336, 249, 369)), ('b', (233, 390, 252, 423))]:
        col = eo.crop(b)
        col.save(out('sprites', 'arena', f'column-{n}.png'))
        _dusk(col).save(out('sprites', 'arena', f'column-{n}-dusk.png'))


def _orc(n, name):
    """Repack one orc: our row order and directions, every animation in one sheet."""
    src = os.path.join(VENDOR, 'orc', 'PNG', f'Orc{n}', 'With_shadow')
    files = os.listdir(src)
    sheet = Image.new('RGBA', (CELL * max(k for _, k in ANIMS), CELL * len(ANIMS) * len(DIRS)))
    for a, (anim, count) in enumerate(ANIMS):
        f = next(f for f in files if f.startswith(f'orc{n}_{anim}_'))
        im = Image.open(os.path.join(src, f)).convert('RGBA')
        for d, dname in enumerate(DIRS):
            for k in range(count):
                cell = im.crop((k * CELL, SRC_ROW[dname] * CELL, (k + 1) * CELL, (SRC_ROW[dname] + 1) * CELL))
                sheet.alpha_composite(cell, (k * CELL, (a * len(DIRS) + d) * CELL))
    sheet.save(out('sprites', 'enemies', f'{name}.png'))


# effects: (our name, the pack's folder, fps, hue to pull toward or None, what it is)
FX = [
    ('cp-bomb', 'Circle_explosion', 16, None,
     'The Artificer\'s big bomb: a star flash, a fireball that cools to a ring of smoke (CraftPix explosion pack).'),
    ('cp-venom-burst', 'Explosion_gas_circle', 14, 0.21,
     'Venom Bloom contagion: a ring of venom gas bursting out of the fallen enemy (CraftPix explosion pack).'),
]


def _half(im):
    """Half size, keeping it pixel art: each 2 x 2 block becomes its commonest opaque colour, else its
    darkest (so outlines survive); a block that is mostly clear stays clear."""
    w, h = im.width // 2, im.height // 2
    src, res = im.load(), Image.new('RGBA', (w, h))
    px = res.load()
    for y in range(h):
        for x in range(w):
            op = [c for c in (src[2 * x + i, 2 * y + j] for i in (0, 1) for j in (0, 1)) if c[3] > 40]
            if len(op) < 2:
                continue
            px[x, y] = max(set(op), key=op.count) if len(set(op)) < len(op) else min(op, key=lambda c: sum(c[:3]))
    return res


def _hue(im, target, amt=0.85):
    im = im.copy()
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a:
                h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
                h = (h + (((target - h + 0.5) % 1) - 0.5) * amt) % 1
                r, g, b = colorsys.hsv_to_rgb(h, s, v)
                px[x, y] = (round(r * 255), round(g * 255), round(b * 255), a)
    return im


def _effects():
    src = os.path.join(VENDOR, 'explosions', 'PNG')
    effects = {}
    for name, folder, fps, hue, desc in FX:
        files = sorted(glob.glob(os.path.join(src, folder, folder + '[0-9]*.png')),
                       key=lambda f: int(re.findall(r'(\d+)\.png$', f)[0]))
        frames = [_half(Image.open(f).convert('RGBA')) for f in files]
        if hue is not None:
            frames = [_hue(f, hue) for f in frames]
        box = None
        for f in frames:
            b = f.getbbox()
            if b:
                box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
        fw, fh = box[2] - box[0], box[3] - box[1]
        sheet = Image.new('RGBA', (fw * len(frames), fh))
        for k, f in enumerate(frames):
            sheet.alpha_composite(f.crop(box), (k * fw, 0))
        sheet.save(out('sprites', 'fx', 'craftpix', f'{name}-front.png'))
        cx, cy = frames[0].width // 2, frames[0].height // 2       # the blast's middle: on the ground point
        effects[name] = {'name': name, 'frame': [fw, fh], 'anchor': [cx - box[0], cy - box[1]],
                         'frames': len(frames), 'fps': fps, 'loop': False, 'duration': len(frames) / fps,
                         'dirs': None, 'cols': len(frames), 'rows_per_dir': 1,
                         'sheets': {'front': f'craftpix/{name}-front.png'}, 'light_scale': 1, 'cues': {},
                         'place': 'ground', 'desc': desc}
    with open(out('sprites', 'fx', 'craftpix.json'), 'w') as fh:
        json.dump({'effects': effects}, fh, indent=1)


def build():
    if not os.path.isdir(os.path.join(VENDOR, 'ruined-temple')):
        print(f'craftpix: skipped, the packs are not in {VENDOR} (see art/README.md)')
        return
    _temple()
    _orc(1, 'orc')
    _orc(3, 'orc-big')
    if os.path.isdir(os.path.join(VENDOR, 'explosions')):
        _effects()
        from builders import art_assets
        art_assets.page_data()                      # the page reads the effects from page-data.js
