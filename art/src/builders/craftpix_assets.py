"""Art built from CraftPix freebie packs: the temple arena and some effects.

The packs themselves stay out of the repo (their licence forbids handing the raw files on): they live, unzipped,
in the git-ignored art/vendor/craftpix/ (see art/README.md). This builds only finished game art from them:
  sprites/arena/temple.png, temple-dusk.png         the arena: floor, back wall and what stands round it (lib/wide.py)
  sprites/arena/column-{a,b}[-dusk].png             the two broken columns that stand in for the pillars
  sprites/fx/craftpix/*.png, sprites/fx/craftpix.json   effects from the explosion pack, halved to our scale,
                                                    in vfx.json's format (the page plays them like pixelfx's):
                                                    the bomb and venom bursts, and the Mage's Arcane set (the
                                                    explosion and magic-effects packs, recoloured violet)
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
    """The ruined temple: whole paving in the middle that wears to sand, the back wall with its gate, and at both sides a row of
    broken columns where the forest has come in. The picture is wide.WIDE x HIGH; (x, y) here are the fights' own measures."""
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
            cx, cy = (tx + 8 - 120) / 200, (ty + 8 - 170) / 150
            wear = math.hypot(cx, cy) + rnd.uniform(-0.22, 0.22) + 0.16 * math.sin(tx * 0.06 + ty * 0.05)
            pool = whole if wear < 0.55 else broken if wear < 0.8 else sandy if wear < 1.0 else sand
            put(rnd.choice(pool), tx, ty)
    for b, x, y in [((10, 88, 22, 99), 40, 70), ((166, 107, 185, 123), 190, 120), ((35, 90, 51, 100), 100, 210), ((10, 88, 22, 99), -40, 226),
                    ((193, 110, 212, 125), -10, 262), ((162, 83, 174, 96), 262, 84), ((166, 107, 185, 123), -58, 120), ((35, 90, 51, 100), 236, 250)]:
        put(sp.crop(b), x, y)                                      # stains
    # the forest has come in at both sides: grass, laid leaf edge over leaf edge
    patch = te.crop((262, 151, 299, 189))
    for side in (-1, 1):
        for out_ in (166, 144, 122, 100, 78, 56, 34, 12):
            for y in range(30, HIGH + Y0 + 20, 20):
                x = (LEFT - out_ if side < 0 else RIGHT + out_) + rnd.randint(-6, 6)
                put(patch, x - 18, y - 19 + rnd.randint(-5, 5), GRASS)
    for x, y in [(-52, 158), (300, 176), (-60, 262), (288, 296)]:
        put(patch, x - 18, y - 19, GRASS)                          # and in four places it is on the paving
    # the back wall, its foot at y = 32 (CB.TOP + 10), a gate in the middle; at both ends it has fallen
    wall, door = ci.crop((0, 0, 144, 48)), wf.crop((80, 96, 128, 144))
    ends = [ci.crop((64, 0, 104, 48)), ci.crop((0, 0, 40, 48))]
    for x in range(-312, RIGHT + 224, 144):
        put(wall, x, -16)
    clear = Image.new('RGBA', (1, 1), NIGHT + (255,))
    for x0, x1, way in ((X0, -132, 1), (372, X0 + WIDE, -1)):       # it steps down, course by course, to nothing: beyond what the preview page shows
        for x in range(x0, x1):
            k = (x1 - x if way > 0 else x - x0) // 9
            for y in range(-16, 33):
                if y < -16 + 8 * k + (3 if k % 2 else 0):
                    put(clear, x, y)
    put(door, 96, -16)
    for b, x in [((6, 108, 27, 151), 44), ((108, 108, 129, 151), 176), ((38, 108, 59, 151), -52), ((63, 108, 84, 151), 272)]:
        put(oi.crop(b), x, -12)                                    # banners
    trees = [eo.crop(b) for b in ((195, 439, 253, 509), (258, 433, 319, 509), (194, 513, 254, 590), (262, 513, 315, 575), (262, 577, 312, 640), (56, 580, 107, 635),
                                  (121, 583, 159, 632))]
    bushes = [eo.crop(b) for b in ((214, 599, 249, 632), (320, 561, 350, 588), (321, 594, 349, 616), (321, 624, 350, 653), (96, 625, 128, 656))]
    statue = [eo.crop(b) for b in ((10, 472, 56, 566), (141, 480, 184, 566))]
    stubs = [eo.crop(b) for b in ((230, 336, 249, 369), (263, 343, 283, 369), (295, 350, 313, 369), (326, 349, 346, 369), (233, 390, 252, 423), (258, 397, 279, 423), (325, 402, 344, 423))]
    stands = []                                                    # (foot, drawn from the back to the front)
    for i in range(24):                                            # tree tops behind the wall
        stands.append((-8 + rnd.randint(-6, 6), trees[i % 7], X0 + 8 + i * 34 + rnd.randint(-8, 8)))
    for b, x, y in [((262, 1, 287, 30), 10, 26), ((293, 6, 310, 28), 32, 30), ((327, 36, 346, 61), 226, 24), ((260, 33, 270, 46), 213, 38),
                    ((78, 169, 116, 199), -34, 28), ((294, 38, 312, 60), -66, 28), ((331, 1, 348, 22), 300, 26), ((295, 71, 312, 92), 278, 33)]:
        stands.append((y + b[3] - b[1], oi.crop(b), x + (b[2] - b[0]) // 2))                        # pots and rubble along the wall
    stands.append((58, oi.crop((78, 169, 116, 199)).transpose(Image.FLIP_LEFT_RIGHT), 170))        # (the pack's other heap leans on a wall at its right: here it looked sawn off)
    stands.append((295, oi.crop((177, 198, 208, 219)), 200))                                       # bones
    stands.append((60, oi.crop((133, 198, 168, 219)), 112 + 146))
    for side in (-1, 1):
        edge = LEFT - 10 if side < 0 else RIGHT + 10
        for n, y in enumerate(range(66, 330, 44)):                 # where he can go no further: the side rows of columns
            stands.append((y, stubs[(n * 3 + (side > 0) * 2) % 7], edge + side * rnd.randint(0, 5)))
            if n % 2:
                stands.append((y + 20, bushes[(n + (side > 0)) % 5], edge + side * rnd.randint(16, 22)))
        for y, far in ((112, 44), (250, 40)):
            stands.append((y, statue[(side > 0) ^ (y > 200)], edge + side * far))
        for y, far, k in ((92, 88, 1), (150, 74, 3), (184, 34, 5), (196, 108, 2), (224, 78, 4), (290, 92, 0), (306, 50, 3), (340, 24, 1), (344, 80, 2), (120, 128, 0), (252, 130, 5), (330, 124, 4), (166, 158, 1), (290, 160, 2)):
            stands.append((y, trees[k], edge + side * far))
    for x in range(-74, 330, 27):                                  # and in front of it all, at the foot, bushes: none so high that he would walk on it
        im = bushes[rnd.randrange(5)]
        stands.append((FOOT + im.height - 5 + rnd.randint(0, 7), im, x + rnd.randint(-7, 7)))
    for x in (-40, 34, 180, 262):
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
    if os.path.isdir(os.path.join(VENDOR, 'magic-effects')):
        effects.update(_mage_fx())
    with open(out('sprites', 'fx', 'craftpix.json'), 'w') as fh:
        json.dump({'effects': effects}, fh, indent=1)


# The Mage's Arcane effects (class-paths.md: Mage): the explosion pack's blue orb, dome burst and lightning, pulled to
# violet, and the magic pack's flat puff and pop, given our outline and a lit side.
ARCANE = [(0x14, 0x0a, 0x26), (0x2b, 0x12, 0x52), (0x48, 0x1c, 0x88), (0x6b, 0x2c, 0xc0), (0x9a, 0x48, 0xec),
          (0xc6, 0x84, 0xff), (0xec, 0xc8, 0xff), (0xff, 0xff, 0xff)]


def _violet(im, lift=0):
    """Blue to the Arcane ramp: each pixel's brightness picks its step (`lift` steps up), so the shading survives."""
    im = im.copy()
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a:
                v = (0.2 * r + 0.45 * g + 0.35 * b) / 255
                px[x, y] = ARCANE[min(7, max(1, round(v * 7.4) + lift))] + (a,)
    return im


def _shade_flat(im, ramp=(ARCANE[2], ARCANE[4], ARCANE[6], ARCANE[7])):
    """A flat shape (the magic pack's) in our style: a dark outline round it, its rim in the mid tone, the side
    facing up and left lit, a bright inside."""
    w, h = im.size
    src = im.load()
    solid = {(x, y) for y in range(h) for x in range(w) if src[x, y][3] > 60}
    res = Image.new('RGBA', (w + 2, h + 2))
    px = res.load()
    for (x, y) in solid:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q not in solid:
                px[q[0] + 1, q[1] + 1] = ramp[0] + (255,)
    for (x, y) in solid:
        rim = any(q not in solid for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
        lit = (x - 1, y) not in solid or (x, y - 1) not in solid
        px[x + 1, y + 1] = ((ramp[2] if lit else ramp[1]) if rim else ramp[3]) + (255,)
    return res


def _frames(folder, names):
    return [Image.open(os.path.join(VENDOR, folder, n)).convert('RGBA') for n in names]


def _cells(path, cell):
    im = Image.open(os.path.join(VENDOR, path)).convert('RGBA')
    return [im.crop((k * cell, 0, k * cell + cell, cell)) for k in range(im.width // cell)]


def _pack(name, frames, fps, anchor, desc, loop=False, cues=None):
    """Frames (all one size) into a sheet in vfx.json's format, trimmed to what they ever draw; anchor in the frame."""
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
    return {'name': name, 'frame': [fw, fh], 'anchor': [anchor[0] - box[0], anchor[1] - box[1]], 'frames': len(frames),
            'fps': fps, 'loop': loop, 'duration': len(frames) / fps, 'dirs': None, 'cols': len(frames),
            'rows_per_dir': 1, 'sheets': {'front': f'craftpix/{name}-front.png'}, 'light_scale': 1,
            'cues': cues or {}, 'place': 'ground', 'desc': desc}


def _mage_fx():
    ex, mg = os.path.join('explosions', 'PNG'), os.path.join('magic-effects', '1 Magic')
    fx = {}
    circle = [_violet(_half(f)) for f in _frames(os.path.join(ex, 'Explosion_blue_circle'),
                                                 [f'Explosion_blue_circle{i}.png' for i in range(1, 11)])]
    c = (circle[0].width // 2, circle[0].height // 2)
    fx['cp-arcane-orb'] = _pack('cp-arcane-orb', [circle[2], circle[3]], 6, (c[0], c[1] + 22),
                                'Ball Lightning: a violet orb with rings round it, held over the floor (anchor on '
                                'the floor under it); loops', loop=True)
    fx['cp-arcane-burst'] = _pack('cp-arcane-burst', circle[3:], 16, (c[0], c[1] + 6),
                                  'Overload, and Ball Lightning collapsing: the orb swells and bursts into shards')
    oval = [_violet(_half(f)) for f in _frames(os.path.join(ex, 'Explosion_blue_oval'),
                                               [f'Explosion_blue_oval{i}.png' for i in range(1, 11)])]
    o = (oval[0].width // 2, oval[0].height // 2)
    fx['cp-rune-burst'] = _pack('cp-rune-burst', oval, 18, (o[0], o[1] + 8),
                                'Rune Burst (the combo finisher): a dome of arcane light bursts out of the floor '
                                'under the target', cues={'hit': 0.17})
    # Storm Rune and Tempest: the bolt comes down (beginning), holds (cycle), thins away (end); the floor splash under it
    L = os.path.join(ex, 'Lightning')
    bolt = _frames(L, [f'Lightning_beginning{i}.png' for i in range(1, 6)] +
                   [f'Lightning_cycle{i}.png' for i in (1, 2, 3, 4)] + [f'Lightning_end{i}.png' for i in range(1, 4)])
    spot = _frames(L, [f'Lightning_spot{i}.png' for i in range(1, 5)])
    bw, bh = bolt[0].size
    frames = []
    for k, b in enumerate(bolt):
        f = Image.new('RGBA', (bw, bh + 16))
        if 2 <= k < 10:                                   # the splash on the floor from when it strikes
            s = spot[(k - 2) % 4]
            f.alpha_composite(s, ((bw - s.width) // 2, bh - 38))   # the splash's middle (y 34) on the bolt's foot
        f.alpha_composite(b, (0, 0))
        frames.append(_violet(_half(f)))
    fx['cp-thunder'] = _pack('cp-thunder', frames, 18, (frames[0].width // 2, (bh - 4) // 2),
                             'Storm Rune and Tempest: a bolt slams down onto the floor (strikes on frame 3), holds, '
                             'thins away; anchor on the floor where it lands', cues={'hit': 2 / 18})
    puff = [_shade_flat(_half(f)) for f in _cells(os.path.join(mg, '9.png'), 72)]
    fx['cp-blink'] = _pack('cp-blink', puff, 18, (19, 31),
                           'Blink (the Mage\'s Step), where he leaves and where he lands: a puff of arcane light')
    pop = [_shade_flat(f) for f in _cells(os.path.join(mg, '4_2.png'), 72)]
    fx['cp-arcane-pop'] = _pack('cp-arcane-pop', pop, 16, (37, 37),
                                'An Arcane shot landing: a small orb of light pops into a ring and sparks')
    return fx



def build():
    if not os.path.isdir(os.path.join(VENDOR, 'ruined-temple')):
        print(f'craftpix: skipped, the packs are not in {VENDOR} (see art/README.md)')
        return
    _temple()
    if os.path.isdir(os.path.join(VENDOR, 'explosions')):
        _effects()
        from builders import art_assets
        art_assets.page_data()                      # the page reads the effects from page-data.js
