"""Things that several maps use, cut from the packs or put together out of their pieces: walls, gates, lamps, the statue, a tower."""
import math
import os

import numpy as np
from PIL import Image

from maps.kit import alone, RED, SPRITES, lum, ramped, rgb, tiled, trim, vendor

HOME = lambda *box: alone(vendor('main-characters-home', 'PNG', 'exterior.png').crop(box))
GLASS = lambda *box: vendor('glassblowers-workshop', 'PNG', 'Exterior_house.png').crop(box)
CHAPEL = lambda *box: vendor('chapel', 'PNG', 'Exterior.png').crop(box)
STREET = lambda *box: vendor('chapel', 'PNG', 'Walls_street.png').crop(box)
BRIDGE = lambda *box: vendor('bridges', 'PNG_n_Tiled', 'Bridges.png').crop(box)
TREE = lambda n: vendor('trees', 'PNG', 'Assets_separately', 'Trees', n + '.png')
BUSH = lambda n: vendor('bushes', 'PNG', 'Assets', n + '.png')
ROCK = lambda n: vendor('rocks-and-stones', 'PNG', 'Objects_separately', n + '.png')

SLATE = ['#2c3450', '#3a4766', '#4c5f82', '#637ca0', '#86a2c0']                # roofs in other colours than the packs' red
MOSS = ['#26402e', '#35583a', '#477247', '#5f8f55', '#82ad68']
PLUM = ['#38243c', '#54324e', '#74445e', '#96606e', '#b98280']
BRONZE = ['#1f2b33', '#2c4448', '#41625e', '#5d8478', '#80a792', '#adcbae', '#dcebd0']                   # old bronze: green with the years

# what is glass: the packs paint their panes in cold blue
PANES = lambda a: (a[..., 2].astype(int) > a[..., 0].astype(int) + 71) & (a[..., 2] > 120)
LAMP_GLASS = lambda a: np.isin(a[..., 0], (143, 115, 159)) & np.isin(a[..., 2], (208, 184, 220))                 # and of a street lamp
LAMP_ROOM = lambda a: np.isin(a[..., 0], (90, 115, 143)) & np.isin(a[..., 2], (156, 184, 208)) | (a[..., 0] > 240) & (a[..., 1] > 200)      # the glass of the Keeper's Tower


GREENS = lambda h, s, l: (h > 72) & (h < 178) & (s > 0.22)


def muted(im):
    """A pack's tree in the greens of our own."""
    from maps.flora import LEAF
    return ramped(im, LEAF, GREENS)


def bricks():
    """The sand-coloured paving, whole."""
    return STREET(192, 240, 240, 288)


def flags():
    return STREET(224, 128, 272, 176)


def leaves():
    """The tufts of the pack, cut out one by one."""
    from builders.overworld_assets import _components
    im = STREET(208, 176, 336, 240)
    got = []
    for x0, y0, x1, y1, px in _components(im, 5):
        a = np.array(im.crop((x0, y0, x1, y1)))
        got.append(a)
    return got


def _walls(*box):
    """The chapel yard's stones, without the weeds in their joints: some single green pixels that would be a dotted line on a high wall."""
    g = np.array(tiled('chapel', ['Floor', 'Grass_Walls']).crop(box))
    weeds = (g[..., 1] > g[..., 2]) & (g[..., 1] > g[..., 0].astype(int) + 12) & (g[..., 3] > 0)
    for y, x in zip(*np.nonzero(weeds)):
        g[y, x] = g[y, x - 1] if x else g[y - 1, x]
    return Image.fromarray(g, 'RGBA')


def wall(wide, face=52):
    """A piece of the town's wall, seen from the town: the battlement and so much of its face. (The pack's own is 30 high: rows of its stones are laid
    again.)"""
    src = _walls(134, 26, 326, 58)                                               # 192 wide: battlement 0..5, stones below
    top, body = src.crop((0, 0, 192, 7)), src.crop((0, 7, 192, 31))
    one = Image.new('RGBA', (192, face))
    for y in range(7, face, 24):
        one.alpha_composite(body.crop((0, 0, 192, min(24, face - y))), (0, y))
    one.alpha_composite(top, (0, 0))
    a = np.array(one).astype(float)                                              # darker towards its foot
    for y in range(face - 14, face):
        a[y, :, :3] *= 1 - 0.022 * (y - face + 14)
    one = Image.fromarray(a.astype(np.uint8), 'RGBA')
    im = Image.new('RGBA', (wide, face))
    for x in range(0, wide, 192):
        im.paste(one.crop((0, 0, min(192, wide - x), face)), (x, 0))
    return im


def _round(tex, wide, high, light=(1.10, 1.06, 0.98, 0.88, 0.76, 0.64)):
    """A texture wrapped round a pillar: narrower towards its edges, and darker there in hard steps."""
    t = np.array(tex.convert('RGBA'))
    a = np.zeros((high, wide, 4), np.uint8)
    for x in range(wide):
        u = (x + 0.5) / wide * 2 - 1
        col = int((math.asin(u) / math.pi + 0.5) * wide * 1.45) % t.shape[1]
        k = light[int(abs(u) * 5.99)]
        c = t[np.arange(high) % t.shape[0], col].astype(float)
        c[:, 0] *= k
        c[:, 1] *= k
        c[:, 2] *= k ** 0.8
        a[:, x] = np.clip(c, 0, 255)
        a[:, x, 3] = 255
    return Image.fromarray(a, 'RGBA').copy()


def _stones():
    return _walls(150, 34, 246, 58)


def keepers_tower():
    """The Keeper's Tower: round, of the wall's own stone, a gallery, and over it the lamp room with the Great Lantern."""
    W, H = 92, 190
    im = Image.new('RGBA', (W, H))
    dark, rim, pale = rgb('#1e2132'), rgb('#6f87a8'), rgb('#93abc6')
    def box(x0, y0, x1, y1, c):
        im.paste((*c, 255), (x0, y0, x1, y1))
    body = _round(_stones(), 58, 104)
    im.paste(body, (17, 78))
    foot = _round(_stones(), 66, 14)
    im.paste(foot, (13, 174))
    box(13, 173, 79, 174, rim)
    for x0, x1, y0, y1 in ((16, 17, 78, 174), (75, 76, 78, 174), (12, 13, 173, 188), (79, 80, 173, 188), (13, 79, 188, 189)):
        box(x0, y0, x1, y1, dark)
    # the gallery: a ring of stone that stands out, a rail round it
    ring = _round(_stones(), 78, 12)
    im.paste(ring, (7, 68))
    box(7, 67, 85, 69, pale)
    box(7, 79, 85, 80, dark)
    box(6, 67, 7, 80, dark)
    box(85, 67, 86, 80, dark)
    for x in range(12, 84, 8):                                                    # the corbels under it
        box(x, 80, x + 4, 83, rgb('#39445c'))
        box(x, 83, x + 3, 84, dark)
    # the lamp room: panes between bars of iron
    glass = [rgb(c) for c in ('#5a6c9c', '#7388b8', '#8fa6d0')]
    for x in range(24, 68):
        box(x, 42, x + 1, 67, glass[2] if x < 36 else glass[1] if x < 54 else glass[0])
    for x in (23, 33, 44, 47, 58, 68):
        box(x, 41, x + 1, 67, dark)
    box(23, 53, 69, 54, dark)
    box(20, 39, 72, 42, rim)
    box(20, 42, 72, 43, dark)
    for y in range(47, 64):                                                       # the lantern itself, as big as a man
        r = 5 if 50 < y < 61 else 3
        box(46 - r, y, 46 + r, y + 1, rgb('#ffd268') if r == 5 else rgb('#8a6434'))
    box(44, 52, 48, 59, rgb('#fff6cf'))
    for x in range(8, 85, 6):                                                     # the rail
        box(x, 58, x + 1, 67, rgb('#2f3a54'))
    box(7, 57, 85, 59, rgb('#4d607e'))
    box(7, 57, 85, 58, pale)
    # the roof: tiles of the houses', round, up to a point
    tiles = np.array(ramped(GLASS(300 - 0, 120, 340, 160), ['#4c1626', '#6e1c2c', '#8f2834', '#ac3a3e', '#c4574c']))
    for y in range(5, 41):
        half = int(1 + (y - 5) / 35 * 28 + (3 if y > 36 else 0))
        for x in range(46 - half, 46 + half):
            u = (x + 0.5 - 46) / half
            c = tiles[(y * 1) % tiles.shape[0], int((u * 0.5 + 0.5) * 38)][:3].astype(float)
            k = 1.18 if u < -0.35 else 1.02 if u < 0.15 else 0.84 if u < 0.6 else 0.66
            im.putpixel((x, y), (*[min(255, int(v * k)) for v in c], 255))
        im.putpixel((46 - half - 1, y), (*rgb('#3a1220'), 255))
        im.putpixel((46 + half, y), (*rgb('#3a1220'), 255))
    box(15, 41, 78, 42, rgb('#3a1220'))
    box(45, 0, 47, 6, rgb('#e8b84a'))
    box(44, 2, 48, 4, rgb('#ffe08a'))
    # a door, two windows, ivy
    gate = CHAPEL(176, 116, 209, 153)
    im.alpha_composite(gate.crop((2, 2, 31, 36)), (32, 154))
    for wx, wy in ((43, 98), (30, 126), (56, 126)):
        box(wx - 1, wy - 2, wx + 6, wy + 11, dark)
        box(wx, wy, wx + 5, wy + 10, glass[1])
        box(wx, wy, wx + 2, wy + 10, glass[2])
        box(wx, wy + 4, wx + 5, wy + 5, dark)
        box(wx - 2, wy + 11, wx + 7, wy + 12, pale)
    return im


def tower(high=94):
    """A tower of the wall, higher than the wall is (the pack's own is lower: rows of its stones are laid again)."""
    t = trim(STREET(176, 6, 208, 80))
    im = Image.new('RGBA', (t.width, high))
    im.paste(t.crop((0, 0, t.width, 46)), (0, 0))
    foot = t.height - 46
    for y in range(46, high - foot, 22):
        im.paste(t.crop((0, 40, t.width, 40 + min(22, high - foot - y))), (0, y))
    im.paste(t.crop((0, 46, t.width, t.height)), (0, high - foot))
    return im


def gatehouse(shut=True):
    """The gate of Wickhaven, from outside: two towers, an arch, and at night two leaves of oak with iron bands (by day one sees through). In the right one is the small window through which
    Sal of the merfolk has been selling shells for bread, ten years long."""
    W, H = 112, 112
    im = Image.new('RGBA', (W, H))
    tower = STREET(176, 6, 208, 80)
    mid = wall(60, 78)
    im.alpha_composite(mid, (26, 16))
    dark = (*rgb('#171a28'), 255)
    px = im.load()
    wood = [rgb(c) for c in ('#3e2620', '#5c3a2a', '#754c34', '#8f6242', '#a87850')]
    for y in range(44, 94):
        for x in range(34, 78):
            u, v = (x - 55.5) / 22, (y - 60) / 16
            if y < 60 and u * u + v * v > 1:
                continue
            edge = (y < 60 and u * u + v * v > 0.80) or x < 36 or x > 75
            if edge:                                                             # the arch's own stones
                px[x, y] = (*(rgb('#8ea6c2') if (x * 3 + y * 5) % 11 else rgb('#4d607e')), 255)
                continue
            if not shut:                                                         # the way through, dark under the vault
                if y < 66:
                    px[x, y] = (*rgb('#171a28' if y < 58 or (x + y) % 2 else '#262b40'), 255)
                elif x < 40 or x > 71:                                           # the leaves, folded back against the wall
                    px[x, y] = (*wood[1 if x in (39, 72) else 2], 255)
                else:
                    px[x, y] = (0, 0, 0, 0)
                continue
            plank = (x - 36) % 5
            c = wood[1] if plank == 0 else wood[3] if plank == 1 else wood[2]
            if (x * 13 + y * 7) % 29 == 0:
                c = wood[1]
            if x in (55, 56):
                c = wood[0]
            if y in (58, 59, 80, 81):                                             # iron
                c = rgb('#39445c') if y % 2 else rgb('#6f87a8')
                if (x - 38) % 8 == 0:
                    c = rgb('#b9cbe0')
            px[x, y] = (*c, 255)
    for x in range(60, 70) if shut else ():                                       # Sal's window, its shutter down: a shelf
        for y in range(64, 73):
            px[x, y] = dark if x in (60, 69) or y == 64 else (*rgb('#7388b8'), 255) if y < 72 else (*wood[4], 255)
    for x in range(59, 71) if shut else ():
        px[x, 73] = (*wood[4], 255)
        px[x, 74] = (*wood[0], 255)
    for x in range(52, 54) if shut else ():
        px[x, 70] = px[x, 71] = (*rgb('#e8b84a'), 255)
    big = Image.new('RGBA', (32, 100))
    t = trim(tower)
    big.paste(t.crop((0, 0, t.width, 46)), (0, 0))
    big.paste(t.crop((0, 40, t.width, 62)), (0, 46))
    big.paste(t.crop((0, 40, t.width, t.height)), (0, 64))
    im.alpha_composite(big, (4, 0))
    im.alpha_composite(big, (81, 0))
    return trim(im)


def lamp_post():
    """A street lamp: the pack's iron post, a lantern on it."""
    im = Image.new('RGBA', (13, 46))
    im.alpha_composite(CHAPEL(90, 164, 95, 192), (4, 16))
    px = im.load()
    dark, iron, pale = (*rgb('#1e2132'), 255), (*rgb('#4d607e'), 255), (*rgb('#8fa9c4'), 255)
    rows = {0: (6, 6), 1: (5, 7), 2: (4, 8), 3: (3, 9), 4: (2, 10), 14: (3, 9), 15: (4, 8), 16: (5, 7)}
    for y, (a, b) in rows.items():
        for x in range(a, b + 1):
            px[x, y] = dark if x in (a, b) or y in (0, 16) else pale if x == a + 1 else iron
    for y in range(5, 14):
        for x in range(3, 10):
            px[x, y] = dark if x in (3, 9) else (*rgb('#8fa6d0' if x < 6 else '#7388b8'), 255)
    for y in range(8, 13):
        px[6, y] = (*rgb('#9fb4dc'), 255)
    return im


def statue():
    """Aldric in bronze, the lantern held high (*"Humanity's Savior"*): the armour is the one that the Mirror Knight wears in Lio's bad dream."""
    sheet = Image.open(os.path.join(SPRITES, 'enemies', 'mirror-knight-2.png')).convert('RGBA')
    im = sheet.crop((0, 2 * 128, 128, 3 * 128))
    a = np.array(im)
    ys, xs = np.nonzero(a[..., 3])
    fist = None
    x1 = xs.max()
    cold = (np.abs(a[..., 0].astype(int) - a[..., 2]) < 60) & (lum(a) > 110)       # the blade: all that is pale and lies right of the fist, up there
    blade = cold & (np.mgrid[0:128, 0:128][1] > x1 - 27) & (np.mgrid[0:128, 0:128][0] < ys.min() + 30)
    zone = (np.mgrid[0:128, 0:128][1] > x1 - 24) & (np.mgrid[0:128, 0:128][0] < ys.min() + 24)
    a[zone] = 0
    fy, fx = ys.min() + 23, x1 - 25                                              # the fist
    im = ramped(Image.fromarray(a, 'RGBA'), BRONZE)
    px = im.load()
    out_, br = (*rgb(BRONZE[0]), 255), [(*rgb(c), 255) for c in BRONZE]
    for y in range(7):                                                            # the fist, and the lantern that hangs from it, held out over the square
        for x in range(8):
            px[fx + 1 + x, fy - 4 + y] = out_ if x in (0, 7) or y in (0, 6) else br[4 if x < 4 and y < 3 else 3]
    for i in range(4):
        px[fx + 5, fy + 3 + i] = br[4 if i % 2 else 2]
    for y in range(15):
        half = (1, 2, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 3, 2)[y]
        for x in range(-half, half + 1):
            c = out_ if abs(x) == half or y in (0, 14) else br[2] if x == 0 and y < 3 else (*rgb('#ffcf66'), 255) if 4 <= y <= 11 and abs(x) < 3 else br[4]
            px[fx + 5 + x, fy + 7 + y] = c
    return trim(im)


def plinth(im):
    """The statue on its stone."""
    st = im
    W, H = 58, 34
    feet = int(np.nonzero(np.array(st)[-4:, :, 3].any(0))[0].mean())
    half = max(W // 2, feet, st.width - feet) + 2
    o = Image.new('RGBA', (half * 2, st.height + H - 7))
    cx = half
    s = _stones()
    ped = Image.new('RGBA', (W, H))
    ped.paste(s.crop((0, 0, 46, 20)), (6, 8))
    ped.paste((*rgb('#8ea6c2'), 255), (3, 0, 55, 9))
    ped.paste((*rgb('#b9cbe0'), 255), (3, 0, 55, 2))
    ped.paste((*rgb('#6f87a8'), 255), (3, 7, 55, 9))
    ped.paste((*rgb('#7d95b2'), 255), (1, 27, 57, 33))
    ped.paste((*rgb('#a9bed4'), 255), (1, 27, 57, 28))
    ped.paste((*rgb('#1e2132'), 255), (0, 33, 58, 34))
    for x, y0, y1 in ((2, 0, 9), (55, 0, 9), (5, 9, 27), (52, 9, 27), (0, 27, 34), (57, 27, 34)):
        ped.paste((*rgb('#1e2132'), 255), (x, y0, x + 1, y1))
    ped.paste((*rgb('#4a3024'), 255), (15, 12, 43, 23))                              # the plate
    ped.paste((*rgb('#be8e4c'), 255), (16, 13, 42, 22))
    for y in (15, 18):
        for x in range(18, 40):
            if (x * 7 + y) % 5:
                ped.putpixel((x, y), (*rgb('#6e4a2c'), 255))
    o.alpha_composite(ped, (cx - W // 2, o.height - H))
    o.alpha_composite(st, (cx - feet, 0))
    return o


def bridge(deck):
    """The pale bridge with the slate rail, its deck so long: (far rail and deck, near rail)."""
    whole, rail = BRIDGE(64, 482, 208, 527), BRIDGE(64, 458, 208, 475)
    def fit(im):
        mid = im.crop((19, 0, 125, im.height))
        n = Image.new('RGBA', (deck, im.height))
        n.paste(im.crop((0, 0, 16, im.height)), (0, 0))
        inner = deck - 32
        for x in range(0, inner, 64):
            n.paste(mid.crop((1, 0, 1 + min(64, inner - x), im.height)), (16 + x, 0))
        n.paste(im.crop((128, 0, 144, im.height)), (deck - 16, 0))
        return n
    return fit(whole), fit(rail)


def guild():
    """The guild hall of the pack without its sign: an inn, a school."""
    return trim(tiled('guild-hall', ['House', 'Roof']))


def town_hall():
    """The guild hall of the pack, with another sign: TOWN HALL."""
    im = tiled('guild-hall', ['House', 'Flags', 'Roof', 'Sign'])
    a = np.array(im)
    x0, y0 = 39, 80
    sign = a[y0 - 1:y0 + 9, x0 - 1:x0 + 24]
    ink = (lum(sign) < 62) & (sign[..., 2] > sign[..., 0])
    colour = np.median(sign[ink], axis=0)
    for row, m in zip(sign, ink):                                                 # the old letters go, the board stays
        row[m] = np.median(row[~m], axis=0) if (~m).any() else np.median(sign[~ink], axis=0)
    letters = {'T': ['#####', '  #  ', '  #  ', '  #  ', '  #  ', '  #  ', '  #  '], 'O': [' ### ', '#   #', '#   #', '#   #', '#   #', '#   #', ' ### '],
               'W': ['#   #', '#   #', '#   #', '# # #', '# # #', '## ##', '#   #'], 'N': ['#   #', '##  #', '##  #', '# # #', '#  ##', '#  ##', '#   #']}
    top = int(np.nonzero(ink.any(1))[0][0]) + y0 - 1
    for i, c in enumerate('TOWN'):
        for y, line in enumerate(letters[c]):
            for x, p in enumerate(line):
                if p == '#':
                    a[top + y, x0 + i * 6 + x] = colour
    return Image.fromarray(a, 'RGBA').copy()


def stall(ramp):
    """A market stall: the awning on two posts, a table with wares under it."""
    im = Image.new('RGBA', (54, 60))
    aw = GLASS(267, 15, 316, 77)
    im.alpha_composite(aw.transpose(Image.FLIP_LEFT_RIGHT).crop((0, 30, 8, 62)), (3, 28))
    crate = GLASS(338, 13, 379, 55)
    im.alpha_composite(crate, (6, 17))
    im.alpha_composite(ramped(aw, ramp, lambda h, s, l: l > 120), (4, 0))
    return im
