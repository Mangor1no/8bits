"""Art built from CraftPix freebie packs: the temple arena and the orc foes.

The packs themselves stay out of the repo (their licence forbids handing the raw files on): they live, unzipped,
in the git-ignored art/vendor/craftpix/ (see art/README.md). This builds only finished game art from them:
  sprites/arena/temple.png, temple-dusk.png         the arena floor and back wall, 240 x 304, baked
  sprites/arena/column-{a,b}[-dusk].png             the two broken columns that stand in for the pillars
  sprites/enemies/orc.png, orc-big.png              64 x 64 cells; rows: idle, walk, attack, hurt, death,
                                                    each in the directions down, left, right, up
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
    if os.path.isdir(os.path.join(VENDOR, 'magic-effects')):
        effects.update(_mage_fx())
    with open(out('sprites', 'fx', 'craftpix.json'), 'w') as fh:
        json.dump({'effects': effects}, fh, indent=1)


# The Mage's Arcane effects (class-paths.md: Mage): the explosion pack's blue orb, dome burst and lightning, pulled to
# violet, and the magic pack's flat rune ring, puff and pop, given our outline and a lit side.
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


def _squash(im, k):
    """Laid on the floor: the rows thinned to k of their height (every row kept that a whole step lands on)."""
    h = max(1, round(im.height * k))
    res = Image.new('RGBA', (im.width, h))
    for y in range(h):
        res.alpha_composite(im.crop((0, int(y / k), im.width, int(y / k) + 1)), (0, y))
    return res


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
    # Thunderfall: the bolt comes down (beginning), holds (cycle), thins away (end); the floor splash under it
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
                             'Thunderfall and Tempest: a bolt slams down onto the floor (strikes on frame 3), holds, '
                             'thins away; anchor on the floor where it lands', cues={'hit': 2 / 18})
    ring = [_violet(_squash(f, 0.55), 2) for f in _cells(os.path.join(mg, '2.png'), 72)]
    fx['cp-rune-ring'] = _pack('cp-rune-ring', ring, 10, (36, round(36 * 0.55)),
                               'Thunderfall\'s mark: a spiked rune ring turning on the floor where the bolt will '
                               'fall; loops', loop=True)
    fx['cp-rune-ring-small'] = _pack('cp-rune-ring-small', [_half(f) for f in ring], 10, (18, round(18 * 0.55)),
                                     'Blink\'s rune: the ring at half size, left where he stood; loops', loop=True)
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
    _orc(1, 'orc')
    _orc(3, 'orc-big')
    if os.path.isdir(os.path.join(VENDOR, 'explosions')):
        _effects()
        from builders import art_assets
        art_assets.page_data()                      # the page reads the effects from page-data.js
