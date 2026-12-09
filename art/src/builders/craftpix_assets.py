"""Art built from CraftPix freebie packs: the temple arena and the orc foes.

The packs themselves stay out of the repo (their licence forbids handing the raw files on): they live, unzipped,
in the git-ignored art/vendor/craftpix/ (see art/README.md). This builds only finished game art from them:
  sprites/arena/temple.png, temple-dusk.png         the arena floor and back wall, 240 x 304, baked
  sprites/arena/column-{a,b}[-dusk].png             the two broken columns that stand in for the pillars
  sprites/enemies/orc.png, orc-big.png              64 x 64 cells; rows: idle, walk, attack, hurt, death,
                                                    each in the directions down, left, right, up
  sprites/enemies/<shadow>.png, shadows.json        the hunt animals wrapped in shadow: gloom-wolf (fox),
                                                    shadow-crow (black grouse), thorn-boar (boar); 32 x 32 cells,
                                                    rows animation x (down, left, right, up), ember eyes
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



# ---- the shadows: CraftPix's hunt animals wrapped in shadow (villains-and-bosses.md §1): the same drawing, each
# colour moved by its brightness onto the violet-black smoke ramp, the eyes turned to embers. Arc 1's gloom-wolves
# (the fox, a stray dog's size) and shadow crows (the black grouse, flying), and Arc 2's thorn boars.
SHADE = [(0x0E, 0x0A, 0x16), (0x1A, 0x14, 0x28), (0x2A, 0x1F, 0x3D), (0x3A, 0x2D, 0x54), (0x4A, 0x38, 0x66),
         (0x62, 0x50, 0x8A), (0x80, 0x6E, 0xAE)]
EMBER, EMBER_HOT = (0xFF, 0x8A, 0x3D), (0xFF, 0xD2, 0x7A)
EMBER_RAMP = [(0x5A, 0x22, 0x16), (0x8A, 0x3A, 0x1E), (0xC8, 0x5A, 0x28), EMBER, (0xFF, 0xB0, 0x50), EMBER_HOT,
              (0xFF, 0xF0, 0xC0)]
_hunt = lambda folder: lambda pa: os.path.join(VENDOR, 'hunt-animals', 'PNG', 'Without_shadow', folder, f'{folder}_{pa}.png')
_slime = lambda k: lambda pa: os.path.join(VENDOR, 'slime-mobs', 'PNG', f'Slime{k}', 'Without_shadow',
                                           f'Slime{k}_{pa}_without_shadow.png')
_cp = lambda pack, folder, pre: lambda pa: os.path.join(VENDOR, pack, 'PNG', folder, 'Without_shadow', f'{pre}_{pa}_without_shadow.png')
_sword = lambda n: _cp('swordsman', f'Swordsman_lvl{n}', f'Swordsman_lvl{n}')
_vamp = lambda n: _cp('vampire', f'Vampires{n}', f'Vampires{n}')
_orcs = lambda n: _cp('orc', f'Orc{n}', f'orc{n}')
# the later regions' shadows keep the violet-black of the Long Night but lean toward where they are
FROST = [(0x10, 0x12, 0x22), (0x1A, 0x20, 0x36), (0x28, 0x32, 0x50), (0x3A, 0x4A, 0x70), (0x52, 0x6A, 0x96), (0x7E, 0x9C, 0xC4),
         (0xC8, 0xE4, 0xF4)]
INK = [(0x08, 0x06, 0x0C), (0x14, 0x10, 0x1C), (0x22, 0x1C, 0x2E), (0x34, 0x2C, 0x44), (0x4C, 0x42, 0x60), (0x6E, 0x62, 0x88),
       (0xA8, 0x98, 0xC8)]
WATER = [(0x08, 0x10, 0x1A), (0x10, 0x1C, 0x2A), (0x1A, 0x2C, 0x40), (0x26, 0x40, 0x5A), (0x38, 0x5C, 0x7A), (0x58, 0x88, 0xA4),
         (0x9A, 0xD0, 0xE8)]
PALE = [(0x1A, 0x16, 0x24), (0x2E, 0x2A, 0x3E), (0x4A, 0x46, 0x60), (0x6E, 0x6A, 0x88), (0x96, 0x92, 0xB0), (0xBE, 0xBC, 0xD4),
        (0xE8, 0xE6, 0xF4)]
DUSK = [(0x14, 0x0C, 0x18), (0x26, 0x16, 0x2C), (0x3C, 0x22, 0x40), (0x58, 0x30, 0x50), (0x7C, 0x42, 0x5C), (0xA8, 0x5C, 0x62),
        (0xE0, 0x9A, 0x7A)]                         # the hills at dusk: violet into a rose-orange glow
SLAG = [(0x16, 0x0A, 0x0A), (0x2A, 0x12, 0x10), (0x44, 0x1C, 0x16), (0x62, 0x28, 0x1A), (0x8A, 0x3A, 0x1E), (0xC8, 0x5A, 0x28),
        (0xFF, 0xB0, 0x50)]                         # slag: black crust, glowing at the seams
INKBLACK = [(0x03, 0x02, 0x05), (0x06, 0x05, 0x0A), (0x0A, 0x08, 0x10), (0x0E, 0x0B, 0x16), (0x14, 0x10, 0x20), (0x22, 0x1A, 0x34),
            (0x7A, 0x5C, 0xB8)]                     # the Book's own ink: near black, a violet sheen at the edges
_hum = lambda idle, walk, attack, hurt, death: [('idle', idle, 150), ('walk', walk, 110), ('attack', attack, 80), ('hurt', hurt, 70),
                                                ('death', death, 100)]
# kind: (where the pack's sheet for an animation is, its cell, [(our animation, the pack's, ms)], how its eyes are found)
SHADOWS = {
    'gloom-wolf': (_hunt('Fox'), 32, [('idle', 'Idle', 150), ('run', 'Run', 80), ('hurt', 'Hurt', 70), ('death', 'Death', 100)],
                   'fox'),
    'shadow-crow': (_hunt('Black_grouse'), 32, [('fly', 'Flight', 70), ('hurt', 'Hurt', 70), ('death', 'Death', 100)],
                    'grouse'),
    'thorn-boar': (_hunt('Boar'), 32, [('idle', 'Idle', 160), ('walk', 'Walk', 110), ('attack', 'Attack', 90),
                                       ('hurt', 'Hurt', 70), ('death', 'Death', 110)], 'boar'),
    # the Shooter: a slime of murk that spits shadow bolts (Slime1, the green one, with ember eyes)
    'murk-slime': (_slime(1), 64, [('idle', 'Idle', 140), ('walk', 'Walk', 110), ('attack', 'Attack', 70), ('hurt', 'Hurt', 70),
                                   ('death', 'Death', 90)], 'slime'),
    # the Caster: a slime still smouldering from the old burning of the Woods; it sinks and erupts under Lio (Slime3)
    'cinder-slime': (_slime(3), 64, [('idle', 'Idle', 140), ('walk', 'Walk', 110), ('attack', 'Attack', 80), ('hurt', 'Hurt', 70),
                                     ('death', 'Death', 90)], 'magma'),
    # ---- the later regions (an optional fifth entry: the ramp, when it is not the plain violet-black)
    'dusk-hare': (_hunt('Hare'), 32, [('idle', 'Idle', 150), ('run', 'Run', 70), ('hurt', 'Hurt', 70), ('death', 'Death', 100)], 'none'),
    'rot-stag': (_hunt('Deer'), 32, [('idle', 'Idle', 160), ('run', 'Run', 80), ('hurt', 'Hurt', 70), ('death', 'Death', 100)], 'none'),
    'frost-wolf': (_hunt('Fox'), 32, [('idle', 'Idle', 150), ('run', 'Run', 75), ('hurt', 'Hurt', 70), ('death', 'Death', 100)], 'fox', FROST),
    'ink-slime': (_slime(2), 64, [('idle', 'Idle', 140), ('walk', 'Walk', 110), ('attack', 'Attack', 75), ('hurt', 'Hurt', 70),
                                  ('death', 'Death', 90)], 'slime', INK),
    'snow-shade': (_orcs(1), 64, _hum('idle', 'walk', 'attack', 'hurt', 'death'), 'none', FROST),
    'mine-shade': (_orcs(3), 64, _hum('idle', 'walk', 'attack', 'hurt', 'death'), 'none'),
    'long-night-shade': (_sword(1), 64, _hum('Idle', 'Walk', 'attack', 'Hurt', 'Death'), 'none'),
    'hollow-knight': (_sword(3), 64, _hum('Idle', 'Walk', 'attack', 'Hurt', 'Death'), 'none', INK),
    'net-wraith': (_vamp(1), 64, _hum('Idle', 'Walk', 'Attack', 'Hurt', 'Death'), 'none', WATER),
    'silent-ghost': (_vamp(2), 64, _hum('Idle', 'Walk', 'Attack', 'Hurt', 'Death'), 'none', PALE),
    'dusk-fox': (_hunt('Fox'), 32, [('idle', 'Idle', 150), ('run', 'Run', 70), ('hurt', 'Hurt', 70), ('death', 'Death', 100)], 'fox', DUSK),
    'slag-imp': (_orcs(2), 64, _hum('idle', 'walk', 'attack', 'hurt', 'death'), 'none', SLAG),
    'ink-shade': (_sword(2), 64, _hum('Idle', 'Walk', 'attack', 'Hurt', 'Death'), 'none', INKBLACK),
    'page-wraith': (_vamp(3), 64, _hum('Idle', 'Walk', 'Attack', 'Hurt', 'Death'), 'none', INK),
}


def _lum(c):
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]


def _eyes(im, how):
    """The pixels that are its eyes: {(x, y): 'pupil' | 'shine'}."""
    px, w, h = im.load(), im.width, im.height
    rgb = lambda x, y: px[x, y][:3] if 0 <= x < w and 0 <= y < h and px[x, y][3] else None
    n4 = lambda x, y: [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    eyes = {}
    for y in range(h):
        for x in range(w):
            c = rgb(x, y)
            if how == 'fox' and c == (60, 61, 91):                   # the eye's blue-grey shine, only ever in an eye
                eyes[(x, y)] = 'shine'
                for q in n4(x, y):
                    if rgb(*q) == (45, 44, 63):
                        eyes[q] = 'pupil'
            elif how == 'boar' and c == (50, 52, 60):                # the pupil, and its white catchlight beside it
                eyes[(x, y)] = 'pupil'
                for q in n4(x, y):
                    if rgb(*q) in ((239, 247, 253), (191, 208, 222)):
                        eyes[q] = 'shine'
            elif how == 'slime' and c == (23, 23, 48) and all(rgb(*q) for q in n4(x, y)) \
                    and any(rgb(*q) in ((210, 221, 232), (206, 255, 192), (101, 227, 249)) for q in n4(x, y) + [(x + 1, y + 1), (x - 1, y - 1)]):
                eyes[(x, y)] = 'pupil'                               # a dark eye with a catchlight beside it
            elif how == 'grouse' and c == (35, 33, 45) and all(rgb(*q) for q in n4(x, y)):
                comb = any((rgb(x + i, y + j) or (0, 0, 0))[0] > 80 and (rgb(x + i, y + j) or (0, 0, 0))[1] < 40
                           for i in range(-3, 4) for j in range(-4, 1))
                if comb:                                              # a dark dot just under the red comb
                    eyes[(x, y)] = 'pupil'
    return eyes


def _shadowed(im, how, ramp_of):
    eyes = _eyes(im, how)
    res = im.copy()
    px = res.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if not a:
                continue
            e = eyes.get((x, y))
            px[x, y] = (*(EMBER if e == 'pupil' else EMBER_HOT if e == 'shine' else ramp_of[(r, g, b)]), a)
    return res


_warm = lambda c: c[0] > 120 and c[0] - c[2] > 60                     # a cinder slime's fire

def _ramp(cols, ramp):
    cols = sorted(cols, key=_lum)
    return {c: ramp[min(len(ramp) - 1, int(i * len(ramp) / len(cols)))] for i, c in enumerate(cols)}


def _shadows():
    catalogue = {}
    from builders import lpc_assets
    for kind, (src, cell, anims, how, *tint) in SHADOWS.items():
        if kind in lpc_assets.KINDS:                     # rebuilt from LPC layers, in 8 directions
            continue
        shade = tint[0] if tint else SHADE
        ims = {a: Image.open(src(pa)).convert('RGBA') for a, pa, _ in anims}
        # every colour the animal has, ranked by brightness, spread over the ramp (its darkest is the outline); a cinder
        # slime's fire goes on the ember ramp instead
        cols = {c[:3] for im in ims.values() for c in im.getdata() if c[3]}
        fire = {c for c in cols if how == 'magma' and _warm(c)}
        ramp_of = {**_ramp(cols - fire, shade), **(_ramp(fire, EMBER_RAMP) if fire else {})}
        width = max(im.width for im in ims.values())
        sheet = Image.new('RGBA', (width, cell * 4 * len(anims)))
        table, eyes = {}, {}
        for k, (a, pa, ms) in enumerate(anims):
            im, n = ims[a], ims[a].width // cell
            table[a] = [k * 4, n, ms]
            eyes[a] = []
            for d, dname in enumerate(DIRS):
                row = im.crop((0, SRC_ROW[dname] * cell, n * cell, (SRC_ROW[dname] + 1) * cell))
                sheet.alpha_composite(_shadowed(row, how, ramp_of), (0, (k * 4 + d) * cell))
                eyes[a].append([sorted([x, y] for (x, y), w in _eyes(row.crop((i * cell, 0, (i + 1) * cell, cell)), how).items()
                                       if w == 'pupil') for i in range(n)])
        sheet.save(out('sprites', 'enemies', f'{kind}.png'))
        feet = max(im.getbbox()[3] for im in [ims[anims[0][0]].crop((0, 0, cell, cell))])
        catalogue[kind] = {'sheet': f'enemies/{kind}.png', 'cell': cell, 'anchor': [cell // 2, feet - 1],
                           'dirs': DIRS, 'anims': table, 'eyes': eyes}     # eyes: [anim][dir][frame] = pupils
    with open(out('sprites', 'enemies', 'shadows.json'), 'w') as fh:
        json.dump(catalogue, fh, indent=1)
    from builders import mob_assets                      # the PixelLab and LPC shadows go in the same catalogue
    mob_assets.build()
    lpc_assets.build()

def build():
    if not os.path.isdir(os.path.join(VENDOR, 'ruined-temple')):
        print(f'craftpix: skipped, the packs are not in {VENDOR} (see art/README.md)')
        return
    _temple()
    _orc(1, 'orc')
    _orc(3, 'orc-big')
    if os.path.isdir(os.path.join(VENDOR, 'hunt-animals')):
        _shadows()
    if os.path.isdir(os.path.join(VENDOR, 'explosions')):
        _effects()
        from builders import art_assets
        art_assets.page_data()                      # the page reads the effects from page-data.js
