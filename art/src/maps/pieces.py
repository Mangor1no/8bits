"""Things that several maps use, cut from the packs or put together out of their pieces: bridges, lamps, and the great gate. (What people made is drawn in maps/goods.py, their houses in maps/houses.py.)"""
import math

import numpy as np
from PIL import Image

from maps.kit import alone, makers, named, ramped, rgb, tiled, vendor

HOME = lambda *box: alone(vendor('main-characters-home', 'PNG', 'exterior.png').crop(box))
GLASS = lambda *box: vendor('glassblowers-workshop', 'PNG', 'Exterior_house.png').crop(box)
CHAPEL = lambda *box: vendor('chapel', 'PNG', 'Exterior.png').crop(box)
STREET = lambda *box: vendor('chapel', 'PNG', 'Walls_street.png').crop(box)
TREE = lambda n: vendor('trees', 'PNG', 'Assets_separately', 'Trees', n + '.png')
BUSH = lambda n: vendor('bushes', 'PNG', 'Assets', n + '.png')
ROCK = lambda n: vendor('rocks-and-stones', 'PNG', 'Objects_separately', n + '.png')
RUIN = lambda n: named('rubble' if n[-1] == '5' else 'ruin', vendor('ruins', 'PNG', 'Assets', n + '.png'))
SCARE, APPLE = named('scarecrow', HOME(4, 547, 56, 603)), named('tree', HOME(135, 336, 186, 400))

SLATE = ['#2c3450', '#3a4766', '#4c5f82', '#637ca0', '#86a2c0']                # roofs in other colours than the packs' red
MOSS = ['#26402e', '#35583a', '#477247', '#5f8f55', '#82ad68']
PLUM = ['#38243c', '#54324e', '#74445e', '#96606e', '#b98280']

# what is glass has colours that nothing else has (blue bricks and blue doors shone at night as long as every strong blue was taken for a pane)
PANE = ['#3c4a94', '#5868c0', '#7186d8', '#9cc8f4', '#b4dcff']
PANES = lambda a: np.any([(a[..., :3] == np.array(rgb(c))).all(-1) for c in PANE], 0)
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


def _stones():
    return _walls(150, 34, 246, 58)


def great_gate(shut=True):
    """The great gate of Wickhaven, from outside: a round tower on either side, and over the road, as wide as a cart and its horses, an arch with the gatekeepers' room on it. At night two
    leaves of oak with iron bands (by day one sees through). In the right one is the small window where Sal of the merfolk has been selling shells for bread, ten years long."""
    from maps import houses as Q
    back, half, spring, eave, r, yc = 24, 46, 30, 72 + Q.TOP, 30, 33                      # the arch stands behind the towers' fronts: straight for 30 px, then a round vault, 62 high
    h = Q.House(3).at(back).wall(-52, 52, 0, 72, 'stone', plinth=False)
    U, z = h.U, h.V - round(Q.SLANT * back)

    def arch(grow):
        return (abs(U) < half + grow) & (z > 0) & ((z <= spring) | (U ** 2 / (half + grow) ** 2 + (z - spring) ** 2 / (32 + grow) ** 2 < 1))
    ring = arch(8) & ~arch(0)
    stone = np.where(z <= spring, z // 8, 100 + np.floor(np.arctan2(z - spring, U) * 9.6)).astype(int)
    h._put(ring, '#8ea6c2', back - 1)
    h._paint(ring & (stone % 2 == 0), '#a9bed4')
    h._paint(ring & ((np.roll(stone, 1, 0) != stone) | (np.roll(stone, 1, 1) != stone) & (z > spring)), '#54698a')
    h._paint(arch(8) & ~arch(7), '#39445c')
    h.wall(-54, 54, 72, Q.TOP, 'cream', True, plinth=False).windows(Q.bays(-54, 54)[::2], 77, 'win2', flowers=True)
    im = shield()
    h.pic(im, -(im.width // 2), 80, 'shield', 1)
    h.long_roof(-54, 54, eave, 46, 30, Q.TEAL, over=6).dormer(0, 1, eave, 46, 30, Q.TEAL)
    hole = arch(0)
    h.a[hole], h.near[hole] = 0, Q.FAR
    if shut:
        wood = ['#3e2620', '#5c3a2a', '#754c34', '#8f6242', '#a87850']
        plank = (h.X - Q.MID + 46) % 8
        z = h.V - round(Q.SLANT * (back + 6))                                        # (the leaves hang a little behind the arch)
        h._put(hole & (z > 0), wood[2], back + 6, 'w')
        for m, c in ((plank == 0, wood[0]), (plank == 1, wood[3]), ((h.X * 13 + h.Y * 7) % 41 == 0, wood[1]), (abs(U) < 1, wood[0])):
            h._paint(hole & m, c)
        for b in (10, 42):                                                          # iron
            band = hole & (z > b) & (z < b + 4)
            h._paint(band, '#39445c')
            h._paint(band & (z > b + 3), '#6f87a8')
            h._paint(band & (h.X % 8 == 4) & (z > b + 2) & (z < b + 3), '#b9cbe0')

        def box(x0, x1, z0, z1, c):
            h._paint(hole & (U > x0) & (U < x1) & (z > z0) & (z < z1), c)
        for x in (-4, 2):
            box(x, x + 2, 26, 30, '#e8b84a')
        for q in ((12, 32, 23, 38, '#1e2132'), (13, 31, 25, 37, '#7388b8'), (13, 31, 35, 37, '#8fa6d0'), (21, 23, 25, 37, '#1e2132'), (10, 34, 22, 25, '#a87850'), (10, 34, 21, 22, '#3e2620')):
            box(*q)                                                                 # Sal's window, its shutter down: a shelf
    for side in (-80, 80):
        h.seed = 5 + (side > 0)
        h.round_wall(side, r + 3, yc, 0, 10, 'stone', '#9fb2cb', 1.16).round_wall(side, r, yc, 10, 122, 'stone')
        wall = h.now
        h.round_wall(side, r + 3, yc, 126, 9, 'stone', '#9fb2cb', 1.1)                     # a ring of pale stone at its foot, and one under the roof
        h.now = wall
        h.at(yc - r).windows([side], 84, 'arch').windows([side], 34, 'slit').cone(side, r, yc, 138, 64, Q.TEAL)
    return h.done()['im']


def shield():
    """The arms of Wickhaven: a lantern on blue."""
    rows = ['ooooooooooooo', 'obbbbbybbbbbo', 'obbbbyyybbbbo', 'obbbyyyyybbbo', 'obbbygGgybbbo', 'obbbygGgybbbo', 'obbbygggybbbo', 'obbbyyyyybbbo', 'obbbbyyybbbbo', '.obbbbbbbbbo.', '..obbbbbbbo..', '...obbbbbo...', '....ooooo....']
    c = {'o': '#26304c', 'b': '#46609a', 'y': '#d9a441', 'g': '#ffe08a', 'G': '#fff6cf'}
    im = Image.new('RGBA', (13, 13))
    for y, row in enumerate(rows):
        for x, q in enumerate(row):
            if q != '.':
                im.putpixel((x, y), (*rgb(c[q]), 255))
    return im


def lamp_post():
    """A street lamp, nearly twice as high as a man: the pack's iron post, its shaft longer, and a lantern on it."""
    im, post = Image.new('RGBA', (13, 64)), CHAPEL(90, 164, 95, 192)
    im.alpha_composite(post.crop((0, 0, 5, 12)), (4, 16))
    for y in range(18):
        im.alpha_composite(post.crop((0, 11, 5, 12)), (4, 28 + y))
    im.alpha_composite(post.crop((0, 12, 5, 28)), (4, 46))
    im = im.crop((0, 0, 13, 62))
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


PARAPET, SIDE = 11, 23                                                           # px: so high are a bridge's walls over its deck, and so far down from that one sees its side, to the water


def bridge(long):
    """A bridge of the town's own stone from west to east, seen at the slant of everything else (slant.py): (its far wall, its near wall). Behind the deck stands the far wall: its coping, and the side that
    faces us. Before it the near one: its coping, its outer side, and below the deck the side of the bridge with its arches, down to the water. At each corner a pillar with a cap. The deck itself is
    paved like the streets, by the ground (lay.bridge). (Until 2027-01-01 it was a flat pale plate, and of its far rail only the posts were there: "Bridge is bugged".)"""
    from maps.slant import GREY, LINE, Pad, hash_
    moss = ['#3f5a34', '#5c7a3c', '#7e9a50']

    def wall(p, x0, y0, x1, y1, k, seed):
        """Dressed stones in courses of 6 px, light along their upper edges."""
        for y in range(y0, y1):
            j, q = divmod(y - y0, 6)
            for x in range(x0, x1):
                u = x + (j % 2) * 8 + int(hash_(j, 1, seed) * 5)
                n, v = divmod(u, 16)
                own = hash_(n, j, seed)
                t = k - (own < 0.22) + (own > 0.88) + (q == 0 and v > 0)
                p.dot(x, y, GREY[k - 1 if q == 5 or v == 0 else min(5, t)])

    def coping(p, x0, x1, y):
        for x in range(x0, x1):
            for q in range(5):
                p.dot(x, y + q, GREY[3] if (x - x0) % 19 == 18 else GREY[5] if q < 4 and hash_((x - x0) // 19, 3) < 0.8 or q == 0 else GREY[4])
            p.dot(x, y + 5, LINE)

    def pillar(p, x, foot, high):
        """14 wide; its cap stands out a little on every side."""
        p.box(x, foot - high, x + 14, min(p.h, foot + 1), LINE)
        for y in range(foot - high, foot):
            for u in range(1, 13):
                j, q = divmod(y - foot + 60, 7)
                p.dot(x + u, y, GREY[2] if q == 6 or u == (5 if j % 2 else 8) else GREY[4] if q == 0 else GREY[3])
        p.box(x + 1, foot - high, x + 2, foot, GREY[4])
        p.box(x + 12, foot - high, x + 13, foot, GREY[2])
        p.box(x - 2, foot - high - 11, x + 16, foot - high + 1, LINE)
        p.box(x - 1, foot - high - 10, x + 15, foot - high - 3, GREY[4])
        p.box(x - 1, foot - high - 3, x + 15, foot - high, GREY[2])
        p.box(x + 2, foot - high - 10, x + 12, foot - high - 5, GREY[5])
        p.box(x - 1, foot - high - 3, x + 15, foot - high - 2, GREY[3])
    ends = (3, long - 17)

    far = Pad(long, 40)
    foot = 39
    wall(far, 8, foot - PARAPET, long - 8, foot, 3, 5)
    far.box(8, foot - 1, long - 8, foot, GREY[1])
    coping(far, 8, long - 8, foot - PARAPET - 5)
    far.box(8, foot - PARAPET - 6, long - 8, foot - PARAPET - 5, LINE)
    for x in ends:
        pillar(far, x, foot, PARAPET + 8)

    up = 30                                                                      # rows over the edge of the deck
    near = Pad(long, up + SIDE + 1)
    low = up + SIDE
    wall(near, 4, up - PARAPET + 5, long - 4, up + 5, 3, 9)
    wall(near, 4, up + 8, long - 4, low, 2, 13)
    near.box(4, up + 5, long - 4, up + 8, GREY[4])                                # a band of stone runs along it where the deck lies
    near.box(4, up + 7, long - 4, up + 8, GREY[1])
    coping(near, 4, long - 4, up - PARAPET)
    near.box(4, up - PARAPET - 1, long - 4, up - PARAPET, LINE)
    room = long - 44                                                             # the arches, between the two ends that stand on the banks
    n = max(1, round(room / 62))
    half = room / n / 2 - (4 if n > 1 else 0)
    ring = half + 5, 18.6
    turn = np.linspace(0, math.pi, 240)
    along = np.concatenate([[0], np.cumsum(np.hypot(half * np.sin(turn[1:]), 14 * np.cos(turn[1:])) * (turn[1] - turn[0]))])         # how far along the arch
    each = along[-1] / max(5, 2 * round(along[-1] / 12) + 1)                       # (an odd number of stones: one stands at the top, and holds the others)
    for i in range(n):
        cx = 22 + room * (i + 0.5) / n
        for y in range(up + 8, low):
            for x in range(4, long - 4):
                d = math.hypot((x + 0.5 - cx) / half, (low - y - 0.5) / 14.0)
                e = math.hypot((x + 0.5 - cx) / ring[0], (low - y - 0.5) / ring[1])
                if d < 1:
                    near.dot(x, y, '#15222f' if y < low - 7 else '#1c3442' if y < low - 3 else '#21404f')
                elif e < 1:                                                      # the ring of stones that bears it
                    s = np.interp(math.atan2((low - y - 0.5) / 14, (x + 0.5 - cx) / half), turn, along) / each
                    near.dot(x, y, GREY[1] if s % 1 < 1.1 / each or e > 0.955 else GREY[3] if d < 1.05 else GREY[5] if int(s) == int(along[-1] / each / 2) else GREY[4])
    for x in range(4, long - 4):                                                 # the water stands at it: moss, and a line of light
        for q in range(3):
            if near.im.getpixel((x, low - 1 - q))[2] > 84 and hash_(x // 3, q, 7) > 0.34 + q * 0.24:
                near.dot(x, low - 1 - q, moss[min(2, q)])
    for x in ends:
        pillar(near, x, low, PARAPET + 8 + SIDE - 5)                                 # (one shaft from the water to its cap)
    return far.im, near.im


def lantern():
    """The great lantern that stands on a pillar (goods.pillar) where a road comes into the town."""
    im = Image.new('RGBA', (14, 14))
    rows = ['......oo......', '.....oioo.....', '....oiiiio....', '...oiiiiiio...', '..opppppppioo.', '.oooooooooooo.', '..oglogGogLo..', '..oglogGogLo..', '..oglogGogLo..', '..oglogGogLo..', '..oglogGogLo..', '..oglogGogLo..', '..oooooooooo..',
            '.oppiiiiiiiio.']
    ink = {'o': '#1e2132', 'i': '#4d607e', 'p': '#8fa9c4', 'g': '#8fa6d0', 'l': '#7388b8', 'G': '#9fb4dc', 'L': '#7388b8'}
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != '.':
                im.putpixel((x, y), (*rgb(ink[c]), 255))
    return im


makers(globals(), great_gate='gate')
