"""Art built from CraftPix freebie packs: the temple arena and some effects.

The packs themselves stay out of the repo (their licence forbids handing the raw files on): they live, unzipped,
in the git-ignored art/vendor/craftpix/ (see art/README.md). This builds only finished game art from them:
  sprites/arena/temple.png, temple-dusk.png         the arena: floor, back wall and what stands round it (lib/wide.py)
  sprites/arena/column-{a,b}[-dusk].png             the two broken columns that stand in for the pillars
  sprites/fx/craftpix/*.png, sprites/fx/craftpix.json   effects from the explosion pack, halved to our scale,
                                                    in vfx.json's format (the page plays them like pixelfx's):
                                                    the bomb and venom bursts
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
from lib.wide import FOOT, GRASS, HIGH, LEFT, NIGHT, RIGHT, STANDS, TEMPLE_OVER, WALL, WIDE, X0, Y0, into_night, lay

VENDOR = os.path.join(ROOT, 'vendor', 'craftpix')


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
    """The ruined temple: whole paving in the middle that wears to sand further out, and the back wall with its gate and its four guards. It goes
    on past the screen to both sides. The picture is wide.WIDE x HIGH; (x, y) here are the fights' own measures."""
    src = os.path.join(VENDOR, 'ruined-temple', 'PNG')
    L = lambda f: Image.open(os.path.join(src, f)).convert('RGBA')
    wf, ci, te, eo, oi, sp = (L('Walls_floor.png'), L('Decorative_cracks_interior.png'), L('Tiles_exterior.png'),
                              L('Exterior_objects.png'), L('Objects_interior.png'), L('Spots.png'))
    rnd = random.Random(7)
    bg = Image.new('RGBA', (WIDE, HIGH), NIGHT + (255,))
    what = Image.new('RGBA', (WIDE, HIGH), (0, 0, 0, 255))        # what is seen there: the floor (0), GRASS, or something that STANDS

    def put(im, x, y, kind=0):
        lay(bg, im, x, y)
        if kind:
            flat = Image.new('RGBA', im.size, (kind, kind, kind, 255))
            flat.putalpha(im.getchannel('A').point(lambda a: 255 * (a > 127)))
            lay(what, flat, x, y)

    # the floor: whole paving in the middle, wearing to broken stone, then sand at the edges
    tiles = lambda im, cols, y: [im.crop((c * 16, y, c * 16 + 16, y + 16)) for c in cols]
    whole = tiles(ci, range(9), 272) + tiles(ci, range(9), 288)
    broken = tiles(ci, range(9), 304) + tiles(ci, range(6), 320)
    sandy = tiles(ci, range(5, 9), 320) + tiles(ci, range(5, 9), 336) + tiles(ci, range(6, 9), 352)
    sand = tiles(wf, range(1, 10), 224) + tiles(wf, range(7, 10), 208)
    for ty in range(0, HIGH + Y0, 16):
        for tx in range(X0 - 8, X0 + WIDE, 16):                   # (it goes on past the foot: only the light ends there)
            cx, cy = (tx + 8 - 120) / 350, (ty + 8 - 170) / 165
            wear = math.hypot(cx, cy) + rnd.uniform(-0.22, 0.22) + 0.16 * math.sin(tx * 0.06 + ty * 0.05)
            pool = whole if wear < 0.55 else broken if wear < 0.8 else sandy if wear < 1.0 else sand
            put(rnd.choice(pool), tx, ty)
    for b, x, y in [((10, 88, 22, 99), 40, 70), ((166, 107, 185, 123), 190, 120), ((35, 90, 51, 100), 100, 210), ((10, 88, 22, 99), -40, 226),
                    ((193, 110, 212, 125), -10, 262), ((162, 83, 174, 96), 262, 84), ((166, 107, 185, 123), -58, 120), ((35, 90, 51, 100), 236, 250),
                    ((10, 88, 22, 99), -150, 104), ((193, 110, 212, 125), -186, 232), ((166, 107, 185, 123), 372, 210), ((35, 90, 51, 100), 410, 96), ((162, 83, 174, 96), 330, 282)]:
        put(sp.crop(b), x, y)                                      # stains
    # grass that has come up between the stones, a tuft or three together: flat, so that he walks over it
    patch = te.crop((262, 151, 299, 189))
    for x, y in [(-52, 158), (300, 176), (-60, 262), (288, 292), (-176, 120), (-160, 132), (-184, 254), (404, 112), (418, 236), (400, 246), (-246, 184), (492, 170), (350, 300), (-112, 298), (66, 288)]:
        put(patch, x - 18, y - 19, GRASS)
    # the back wall, its foot at y = 32 (CB.TOP + 10), a gate in the middle
    wall, door = ci.crop((0, 0, 144, 48)), wf.crop((80, 96, 128, 144))
    for x in range(-312, X0 + WIDE, 144):
        put(wall, x, -16)
    put(door, 96, -16)
    for b, x in [((6, 108, 27, 151), 44), ((108, 108, 129, 151), 176), ((38, 108, 59, 151), -52), ((63, 108, 84, 151), 272), ((63, 108, 84, 151), -166), ((38, 108, 59, 151), 386), ((6, 108, 27, 151), -262), ((108, 108, 129, 151), 482)]:
        put(oi.crop(b), x, -12)                                    # banners
    trees = [eo.crop(b) for b in ((195, 439, 253, 509), (258, 433, 319, 509), (194, 513, 254, 590), (262, 513, 315, 575), (262, 577, 312, 640), (56, 580, 107, 635),
                                  (121, 583, 159, 632))]
    bushes = [eo.crop(b) for b in ((214, 599, 249, 632), (320, 561, 350, 588), (321, 594, 349, 616), (321, 624, 350, 653), (96, 625, 128, 656))]
    statue = [eo.crop(b) for b in ((10, 472, 56, 566), (141, 480, 184, 566))]
    stands = []                                                    # (foot, drawn from the back to the front)
    for i in range(24):                                            # tree tops behind the wall
        stands.append((-8 + rnd.randint(-6, 6), trees[i % 7], X0 + 8 + i * 34 + rnd.randint(-8, 8)))
    for b, x, y in [((262, 1, 287, 30), 10, 26), ((293, 6, 310, 28), 32, 30), ((327, 36, 346, 61), 226, 24), ((260, 33, 270, 46), 213, 38),
                    ((78, 169, 116, 199), -34, 28), ((294, 38, 312, 60), -66, 28), ((331, 1, 348, 22), 300, 26), ((295, 71, 312, 92), 278, 33),
                    ((262, 1, 287, 30), -198, 27), ((294, 38, 312, 60), -176, 29), ((327, 36, 346, 61), 412, 25), ((293, 6, 310, 28), 432, 30), ((78, 169, 116, 199), 372, 28), ((331, 1, 348, 22), -232, 28), ((295, 71, 312, 92), 470, 30)]:
        stands.append((y + b[3] - b[1], oi.crop(b), x + (b[2] - b[0]) // 2))                        # pots and rubble along the wall
    stands.append((58, oi.crop((78, 169, 116, 199)).transpose(Image.FLIP_LEFT_RIGHT), 170))        # (the pack's other heap leans on a wall at its right: here it looked sawn off)
    stands.append((295, oi.crop((177, 198, 208, 219)), 200))                                       # bones
    stands.append((60, oi.crop((133, 198, 168, 219)), 112 + 146))
    for x, k in ((-108, 0), (348, 1), (-214, 1), (454, 0)):        # the guards of the gate stand with their backs to the wall
        stands.append((44, statue[k], x))
    for x in range(X0 + 6, X0 + WIDE, 27):                         # and in front of it all, at the foot, bushes: none so high that he would walk on it
        im = bushes[rnd.randrange(5)]
        stands.append((FOOT + im.height - 5 + rnd.randint(0, 7), im, x + rnd.randint(-7, 7)))
    for x in (-232, -142, -40, 34, 180, 262, 356, 470):
        im = trees[rnd.randrange(3, 7)]
        stands.append((FOOT + im.height - 3, im, x + rnd.randint(-10, 10)))
    whole_wall = bg.crop((0, -16 - Y0, WIDE, 33 - Y0))             # (the tree tops stand behind it)
    for foot, im, x in sorted(stands, key=lambda q: q[0]):
        if foot < 20:
            put(im, x - im.width // 2, foot - im.height + 14)
    sky = into_night(bg.crop((0, 0, WIDE, 33 - Y0)), first=.5, over=26)
    bg.paste(sky, (0, 0))
    lit = bg.load()
    lay(what, Image.new('RGBA', (WIDE, 33 - Y0), (WALL, WALL, WALL, 255)), X0, Y0)
    was = whole_wall.load()
    for y in range(49):
        for x in range(WIDE):
            if was[x, y][:3] != NIGHT:
                lit[x, y - 16 - Y0] = was[x, y]
    for foot, im, x in sorted(stands, key=lambda q: q[0]):
        if foot >= 20:
            put(im, x - im.width // 2, foot - im.height, STANDS)
    into_night(bg, first=.04, over=TEMPLE_OVER, keep=lambda x, y: y < -16)
    bg = bg.convert('RGB')
    bg.save(out('sprites', 'arena', 'temple.png'))
    what.getchannel('R').save(out('sprites', 'arena', 'temple-what.png'))          # for what floods it or snows it in (lib/wide.py: Temple)
    _dusk(bg.convert('RGBA')).convert('RGB').save(out('sprites', 'arena', 'temple-dusk.png'))
    for n, b in [('a', (230, 336, 249, 369)), ('b', (233, 390, 252, 423))]:
        col = eo.crop(b)
        col.save(out('sprites', 'arena', f'column-{n}.png'))
        _dusk(col).save(out('sprites', 'arena', f'column-{n}-dusk.png'))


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
    if os.path.isdir(os.path.join(VENDOR, 'explosions')):
        _effects()
        from builders import page_data
        page_data.page_data()                       # the page reads the effects from page-data.js
