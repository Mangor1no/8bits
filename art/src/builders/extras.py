"""Art for the remaining technique skills, written to sprites/extras/ with extras.json (scripts/art extras).

  rune-index.png, rune-ramp.png   color-cycling: the Heart of Night's rune circle, a light running round it
  title-*.png                     camera-and-screen: the title screen's parallax layers (sky, peaks, ranges,
                                  hills, trees, ground), each hazed toward the sky behind its rows and stepped
                                  into bands, tiling every 960 px; 456 high, as high as the widest view (Game.MOST):
                                  a lower one shows its lower end
  frame.png, plate.png, button.png  hud-ui: a 96 x 96 nine-slice frame (16 px border), the title plate, a button
  icons.png                       hud-ui: 32 x 32 item icons (potions drawn here, shards and caps from the packs)
  bottle.png, bottle-mask.png     procedural-animation: the potion bottle, empty, and its interior (eroded 1 px)
  boat.png                        procedural-animation: a boat built from 18 slices, stacked at 16 headings
                                  (baked: RotSprite per slice, squash 0.75, one outline round the whole)
  quilt.png, sheet.png            procedural-animation: laundry for the Verlet line (24 x 24, 9 x 9 grid of 3 px)
  spider.png, bird.png, fish.png  procedural-animation: a legless body for IK legs; flock and school sprites
Needs numpy and scipy.
"""
import glob
import json
import math
import os

import numpy as np
from PIL import Image
from scipy import ndimage

from builders.common import ROOT, out
from builders.reprocess import rotsprite

OUTLINE = (0x2B, 0x22, 0x30)
VENDOR = os.path.join(ROOT, 'vendor', 'craftpix')


def _hex(c):
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _save(im, name):
    im.save(out('sprites', 'extras', name))
    return f'extras/{name}'


def _outline(arr):
    """One plum outline round everything opaque (4-neighbours)."""
    a = arr[..., 3] > 0
    ring = ndimage.binary_dilation(a) & ~a
    o = arr.copy()
    o[ring] = (*OUTLINE, 255)
    return o


# ---------------------------------------------------------------------------- color-cycling: the rune circle
def rune():
    w, h = 72, 44
    arr = np.zeros((h, w, 4), np.uint8)
    yy, xx = np.mgrid[0:h, 0:w]
    dx, dy = (xx + 0.5 - w / 2) / (w / 2), (yy + 0.5 - h / 2) / (h / 2)
    r = np.hypot(dx, dy)
    ang = (np.arctan2(dy, dx) + math.pi) / (2 * math.pi)
    ring = ((r > 0.86) & (r <= 1.0)) | ((r > 0.56) & (r <= 0.64))
    glyph = (r > 0.68) & (r < 0.82) & ((ang * 24) % 1 < 0.42)
    spoke = (r < 0.5) & ((np.abs(dx * 0.6) < 0.05) | (np.abs(dy) < 0.07)) & (r > 0.12)
    mask = ring | glyph | spoke
    start = (ang * 24).astype(int) % 24
    arr[..., 0] = np.where(spoke, (r * 24).astype(int) % 24, start)
    arr[..., 1] = 0
    arr[..., 2] = 24
    arr[..., 3] = np.where(mask, 255, 0)
    ramp = ['#2a1f3d'] * 6 + ['#3a2d54'] * 6 + ['#4a3866'] * 6 + ['#7a5cb8', '#a98ae8', '#e0d0ff', '#a98ae8', '#7a5cb8', '#4a3866']
    rim = Image.new('RGBA', (24, 1))
    for i, c in enumerate(ramp):
        rim.putpixel((i, 0), (*_hex(c), 255))
    return {'index': _save(Image.fromarray(arr, 'RGBA'), 'rune-index.png'), 'ramp': _save(rim, 'rune-ramp.png'),
            'steps_per_s': 12}


# ---------------------------------------------------------------------------- camera-and-screen: the title backdrop
SKY = ['#1a1428', '#26193a', '#3a2248', '#58305a', '#7c425c', '#a85c62', '#d0806a', '#e9a878']


WIDE, HIGH = 960, 456                                # the title's layers: a landscape screen
GRASS = HIGH - 46                                    # where the trees stand


def _sky_row(y, h):
    return _hex(SKY[min(len(SKY) - 1, int(y / h * len(SKY)))])


def _ridge(w, h, base, amp, freqs, seed, colour, amount, mist):
    """A ridge that tiles every w px; each row hazed toward the sky behind it by amount + mist * depth,
    stepped every 6 rows so it stays a handful of colours (atmospheric perspective)."""
    rng = np.random.RandomState(seed)
    xs = np.arange(w)
    top = base + sum(amp / (i + 1) * np.sin(2 * math.pi * f * xs / w + rng.rand() * 6.28) for i, f in enumerate(freqs))
    arr = np.zeros((h, w, 4), np.uint8)
    col = np.array(_hex(colour), float)
    art_top = int(top.min())
    for y in range(art_top, h):
        band = (y // 6) * 6 + 3
        k = min(1.0, amount + mist * (band - art_top) / max(1, h - art_top))
        c = col * (1 - k) + np.array(_sky_row(band, h), float) * k
        hit = y >= top
        arr[y, hit, :3] = np.round(c).astype(np.uint8)
        arr[y, hit, 3] = 255
    return Image.fromarray(arr, 'RGBA')


def title():
    w, h = WIDE, HIGH
    sky = Image.new('RGBA', (w, h))
    px = sky.load()
    for y in range(h):
        c = _sky_row(y, h)
        for x in range(w):
            px[x, y] = (*c, 255)
    layers = [('sky', sky, 0.03)]
    layers.append(('peaks', _ridge(w, h, 268, 52, [3, 7, 12], 1, '#3a2d54', 0.80, 0.20), 0.08))
    layers.append(('range', _ridge(w, h, 312, 36, [4, 9, 17], 2, '#2a2440', 0.52, 0.22), 0.19))
    layers.append(('hills', _ridge(w, h, 352, 22, [3, 5, 14], 3, '#1e2a2a', 0.28, 0.0), 0.38))
    trees = Image.new('RGBA', (w, h))
    pool = []
    for pat in ('Tree[123]', 'Moss_tree*', 'Autumn_tree[23]'):
        for f in sorted(glob.glob(os.path.join(VENDOR, 'trees', 'PNG', 'Assets_separately', 'Trees', pat + '.png'))):
            im = Image.open(f).convert('RGBA')
            pool.append(im.crop(im.getbbox()))
    rng = np.random.RandomState(4)
    x = 0
    while x < w:
        t = pool[rng.randint(len(pool))]
        y = GRASS - t.height + rng.randint(-6, 6)
        for dx in (0, -w):
            trees.alpha_composite(t, (x + dx, y)) if 0 <= x + dx + t.width and x + dx < w else None
        x += t.width - 18 + rng.randint(0, 10)
    a = np.array(trees)
    sky_c = np.array(_sky_row(GRASS - 14, h), float)
    a[..., :3] = np.round(a[..., :3] * 0.96 + sky_c * 0.04).astype(np.uint8)   # trees behind the player: haze 0.04
    layers.append(('trees', Image.fromarray(a, 'RGBA'), 0.6))
    ground = Image.new('RGBA', (w, h))
    g = ground.load()
    for y in range(GRASS, h):
        c = _hex(['#2c3a24', '#34452a', '#3c502e'][min(2, (y - GRASS) // 8)])
        for x in range(w):
            g[x, y] = (*c, 255)
    layers.append(('ground', ground, 1.0))
    return [{'sheet': _save(im, f'title-{name}.png'), 'speed': sp} for name, im, sp in layers]


# ---------------------------------------------------------------------------- hud-ui: the window pieces and icons
def _frame(w, h, border, fill, light, dark):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    px = im.load()
    for y in range(h):
        for x in range(w):
            edge = min(x, y, w - 1 - x, h - 1 - y)
            if edge == 0:
                px[x, y] = (*OUTLINE, 255)
            elif edge < border:
                c = light if (x < border and y >= border // 2) or (y < border and x >= border // 2) and edge < border // 2 else dark
                if edge == border - 1:
                    c = OUTLINE
                px[x, y] = (*c, 255)
            else:
                px[x, y] = (*fill, 255)
    for cx, cy in ((4, 4), (w - 5, 4), (4, h - 5), (w - 5, h - 5)):      # rivets in the corners
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            px[cx - 1 + dx, cy - 1 + dy] = (*_hex('#d8b070'), 255)
    return im


def _bottle(liquid=None):
    """A 20 x 28 bottle: cork, neck, round body, plum outline, a glass highlight."""
    w, h = 20, 28
    a = np.zeros((h, w, 4), np.uint8)
    yy, xx = np.mgrid[0:h, 0:w]
    body = ((xx + 0.5 - 10) / 8.5) ** 2 + ((yy + 0.5 - 18) / 9) ** 2 <= 1
    neck = (np.abs(xx + 0.5 - 10) <= 3) & (yy >= 4) & (yy <= 10)
    cork = (np.abs(xx + 0.5 - 10) <= 3) & (yy >= 1) & (yy <= 4)
    glass = body | neck
    a[glass] = (*_hex('#c8d8e8'), 255)
    a[cork] = (*_hex('#a0703c'), 255)
    a = _outline(a)
    inside = ndimage.binary_erosion(glass & ~cork, iterations=1)
    a[inside] = (*_hex('#3c4a5c'), 255)                      # the empty glass, dark
    if liquid is not None:
        lvl = inside & (yy >= 15)
        a[lvl] = (*_hex(liquid), 255)
    hl = inside & (xx == 6) & (yy >= 14) & (yy <= 19)
    a[hl] = (*_hex('#eef4fa'), 255)
    return a, inside & ~hl


def ui():
    frame = _frame(96, 96, 16, _hex('#1e1926'), _hex('#7a5a3a'), _hex('#5a4030'))
    plate = _frame(64, 18, 4, _hex('#3a2d54'), _hex('#7a5cb8'), _hex('#4a3866'))
    button = _frame(80, 20, 4, _hex('#5a4030'), _hex('#a0703c'), _hex('#7a5a3a'))
    empty, mask = _bottle()
    m = np.zeros(mask.shape + (4,), np.uint8)
    m[mask] = (255, 255, 255, 255)
    icons, names = [], []
    def icon_from(path):
        im = Image.open(path).convert('RGBA')
        im = im.crop(im.getbbox())
        if im.width > 30 or im.height > 30:
            return None
        c = Image.new('RGBA', (32, 32))
        c.alpha_composite(im, ((32 - im.width) // 2, (32 - im.height) // 2))
        return c
    items = [('Healing Draught', 'common', ('potion', '#d84040')), ('Lantern Oil', 'uncommon', ('potion', '#e0a040')),
             ('Moonwater', 'rare', ('potion', '#4a90d8')), ('Ember Shard', 'rare', ('png', 'crystals/PNG/Assets/Red_crystal4.png')),
             ('Frost Shard', 'epic', ('png', 'crystals/PNG/Assets/Blue_crystal4.png')), ('Amber Cap', 'uncommon', ('png', 'forest-objects/PNG/Assets_no_shadow/Chanterelles3.png')),
             ('Star Crystal', 'legendary', ('png', 'crystals/PNG/Assets/Yellow_crystal4.png')), ('Night Pearl', 'epic', ('png', 'crystals/PNG/Assets/Violet_crystal4.png'))]
    for name, rarity, (kind, v) in items:
        if kind == 'potion':
            a, _ = _bottle(v)
            c = Image.new('RGBA', (32, 32))
            c.alpha_composite(Image.fromarray(a, 'RGBA'), (6, 2))
        else:
            c = icon_from(os.path.join(VENDOR, v))
        if c is not None:
            icons.append(c)
            names.append({'name': name, 'rarity': rarity, 'potion': v if kind == 'potion' else None})
    sheet = Image.new('RGBA', (32 * len(icons), 32))
    for i, c in enumerate(icons):
        sheet.alpha_composite(c, (32 * i, 0))
    return {'frame': _save(frame, 'frame.png'), 'border': 16, 'plate': _save(plate, 'plate.png'),
            'button': _save(button, 'button.png'), 'icons': _save(sheet, 'icons.png'), 'items': names,
            'bottle': _save(Image.fromarray(empty, 'RGBA'), 'bottle.png'), 'bottle_mask': _save(Image.fromarray(m, 'RGBA'), 'bottle-mask.png'),
            'rarity': {'common': ['#5e6878', '#8b96a6', '#26212e'], 'uncommon': ['#3a7d3a', '#6cbf4a', '#1c2a22'],
                       'rare': ['#2f6fc4', '#64b3f0', '#1b2440'], 'epic': ['#6d3aa8', '#a974e0', '#261c3a'],
                       'legendary': ['#d9a440', '#f2d16b', '#33261a']}}


# ---------------------------------------------------------------------------- procedural-animation pieces
def boat():
    """18 slices (ground first) of a little sailing boat, top view, its nose down (+y); stacked at 16
    headings, lifted 1 px a slice, squashed to 0.75, outlined once round the whole."""
    L, Wd = 26, 12
    wood = [_hex(c) for c in ('#5a3a24', '#7a5030', '#9a6a40', '#b48250')]
    slices = []
    for z in range(18):
        s = np.zeros((L, Wd, 4), np.uint8)
        yy, xx = np.mgrid[0:L, 0:Wd]
        if z < 8:
            half = (2.5 + z * 0.45) * np.clip(np.sin(np.pi * (yy + 0.5) / L) * 1.25, 0, 1)
            hull = np.abs(xx + 0.5 - Wd / 2) <= half
            s[hull] = (*wood[min(3, z // 2)], 255)
            if z == 7:
                inner = np.abs(xx + 0.5 - Wd / 2) <= half - 1.2
                s[inner] = (*wood[1], 255)
        elif z < 18:
            mast = (np.abs(xx + 0.5 - Wd / 2) <= 1) & (np.abs(yy + 0.5 - L * 0.45) <= 1)
            s[mast] = (*wood[0], 255)
            if 10 <= z <= 16:
                sail = (np.abs(yy + 0.5 - L * 0.45 - 1) <= 1) & (np.abs(xx + 0.5 - Wd / 2) <= 5 - abs(z - 13) * 0.6)
                s[sail] = (*_hex('#eee4cc'), 255)
        slices.append(s)
    cell = 44
    frames = []
    for k in range(16):
        deg = -k * 22.5
        canvas = np.zeros((cell + 12, cell, 4), np.uint8)
        for z, s in enumerate(slices):
            pad = np.zeros((cell, cell, 4), np.uint8)
            pad[(cell - L) // 2:(cell - L) // 2 + L, (cell - Wd) // 2:(cell - Wd) // 2 + Wd] = s
            r = rotsprite(pad, deg, (cell / 2, cell / 2))
            sq = np.array(Image.fromarray(r, 'RGBA').resize((cell, round(cell * 0.75)), Image.NEAREST))
            y0 = cell + 12 - sq.shape[0] - 4 - z
            region = canvas[y0:y0 + sq.shape[0]]
            m = sq[..., 3] > 0
            region[m] = sq[m]
        frames.append(_outline(canvas))
    strip = np.concatenate(frames, axis=1)
    return {'sheet': _save(Image.fromarray(strip, 'RGBA'), 'boat.png'), 'cell': cell, 'height': cell + 12, 'headings': 16}


def cloth():
    q = np.zeros((24, 24, 4), np.uint8)
    for y in range(24):
        for x in range(24):
            c = ('#c85a4a', '#e8d8b0', '#5a7ab0', '#e8d8b0')[((x // 6) + (y // 6)) % 4]
            q[y, x] = (*_hex(c), 255)
    q[[0, -1], :] = (*OUTLINE, 255)
    q[:, [0, -1]] = (*OUTLINE, 255)
    s = np.zeros((24, 24, 4), np.uint8)
    s[...] = (*_hex('#eae6dc'), 255)
    s[::5, :] = (*_hex('#d0ccc4'), 255)
    s[[0, -1], :] = (*OUTLINE, 255)
    s[:, [0, -1]] = (*OUTLINE, 255)
    return {'quilt': _save(Image.fromarray(q, 'RGBA'), 'quilt.png'), 'sheet': _save(Image.fromarray(s, 'RGBA'), 'sheet.png')}


def critters():
    sp = np.zeros((12, 14, 4), np.uint8)
    yy, xx = np.mgrid[0:12, 0:14]
    body = ((xx + 0.5 - 7) / 6) ** 2 + ((yy + 0.5 - 7) / 4.5) ** 2 <= 1
    head = ((xx + 0.5 - 7) / 3) ** 2 + ((yy + 0.5 - 2.5) / 2.2) ** 2 <= 1
    sp[body | head] = (*_hex('#2a1f3d'), 255)
    sp[body & (yy <= 6)] = (*_hex('#3a2d54'), 255)
    sp[(yy == 2) & ((xx == 5) | (xx == 8))] = (*_hex('#ff8a3d'), 255)
    sp = _outline(sp)
    bird = Image.new('RGBA', (9 * 3, 6))
    for f, wing in enumerate((0, -2, 1)):
        b = np.zeros((6, 9, 4), np.uint8)
        b[3, 1:8] = (*_hex('#3a3046'), 255)
        b[2, 6:8] = (*_hex('#3a3046'), 255)
        for dx in range(2, 6):
            b[max(0, min(5, 3 + wing - (1 if dx in (3, 4) else 0))), dx] = (*_hex('#4a4058'), 255)
        bird.alpha_composite(Image.fromarray(b, 'RGBA'), (9 * f, 0))
    fish = Image.new('RGBA', (8 * 2, 4))
    for f in range(2):
        a = np.zeros((4, 8, 4), np.uint8)
        a[1:3, 1:6] = (*_hex('#1d3a44'), 255)
        a[1 + f, 6:8] = (*_hex('#1d3a44'), 255)
        a[0 + (1 - f), 7] = (*_hex('#1d3a44'), 255)
        fish.alpha_composite(Image.fromarray(a, 'RGBA'), (8 * f, 0))
    return {'spider': _save(Image.fromarray(sp, 'RGBA'), 'spider.png'), 'bird': _save(bird, 'bird.png'),
            'fish': _save(fish, 'fish.png')}


def app_icon():
    """The app icon, 1024 px: Lio and his lantern's glow on the dusk, the sprite at exactly 20x (whole-number
    scaling keeps it pixel art). Godot makes every iOS size from it."""
    lio = Image.open(os.path.join(ROOT, 'sprites', 'hero', 'full', 'male-wick.png')).convert('RGBA').crop((0, 0, 64, 56))
    lio = lio.crop(lio.getbbox())
    small = Image.new('RGBA', (51, 51))
    px = small.load()
    for y in range(51):
        for x in range(51):
            px[x, y] = (*_sky_row(int(y / 51 * 640), 640), 255)
            r = math.hypot(x - 25, y - 30)
            for k, rad in enumerate((22, 16, 11)):           # the lantern's light in three hard steps
                if r < rad:
                    c = _hex(('#58305a', '#a85c62', '#e9a878')[k])
                    px[x, y] = (*c, 255)
    small.alpha_composite(lio, ((51 - lio.width) // 2, 46 - lio.height))
    big = small.resize((1020, 1020), Image.NEAREST)
    icon = Image.new('RGBA', (1024, 1024), (*_hex(SKY[0]), 255))
    icon.alpha_composite(big, (2, 2))
    return _save(icon.convert('RGB').convert('RGBA'), 'app-icon.png')


def build():
    data = {'icon': app_icon(),'rune': rune(), 'title': title(), 'ui': ui(), 'boat': boat(), 'cloth': cloth(), 'critters': critters()}
    with open(out('sprites', 'extras', 'extras.json'), 'w') as f:
        json.dump(data, f, indent=1)
    print(f'extras: rune, {len(data["title"])} title layers, {len(data["ui"]["items"])} items, boat x16, cloth, critters')
