"""The end of one who was only a reflection (arc-2-which-one-is-you.md, chapter 5): he lies cracked, the light stands in the
cracks, and he goes to pieces like a pane. The shards fly out tumbling, now dark, now bright, and burn down to gold sparks.
Nobody is left standing there. Twelve drawings a second.

    drawings(cell, anchor)   the last drawing of his fall -> the drawings of his shattering, in cells of the same size
    GLASS                    who ends like this

In the first drawings his own picture breaks along straight edges and its pieces move by whole pixels; from then on each shard is a
shape of the pen's (lib/pen.py), drawn anew as it turns. Nothing is ever turned or shrunk as an image.
"""
import math

from PIL import Image

from lib.pen import Canvas, Part, compose, flat

GLASS = {'mirror-knight'}
MS = 83
N = 9                                                   # drawings
RIM = 8                                                 # px of canvas round the cell, so that the pen has room at its edges
SHARDS = 30
FLY = 3                                                 # from this drawing on they are shards of their own
OUT = (0, 0, 3, 9, 16, 21, 24, 26, 27)                  # how far they have flown, drawing by drawing: fast, then slower
PAL = {'o': (28, 18, 42), 'a': (40, 40, 82), 'b': (62, 70, 122), 'c': (98, 114, 170), 'd': (156, 178, 222), 'f': (246, 250, 255),       # glass
       'u': (42, 28, 80), 'v': (130, 56, 178), 'w': (214, 104, 238),                                                                    # shadow
       'g': (140, 84, 62), 'h': (204, 144, 74), 'i': (255, 214, 110), 'j': (255, 246, 206)}                                              # gold, and light
DARK = {'f': 'd', 'd': 'c', 'c': 'b', 'b': 'a', 'a': 'o', 'w': 'v', 'v': 'u', 'u': 'o', 'j': 'i', 'i': 'h', 'h': 'g', 'g': 'o'}
FACES = {'glass': ('ad', 'bf', 'cf'), 'shadow': ('uv', 'uw', 'vw'), 'gold': ('gi', 'hj', 'hj')}      # each shard's dark side and its bright one


def _rnd(*k):
    """The same number, 0 to 1, for the same place."""
    n = 0
    for v in k:
        n = n * 157 + int(v) + 71
    return (math.sin(n * 12.9898) * 43758.5453) % 1.0


def _pieces(cell):
    """His picture in pieces with straight edges: [(its middle, its pixels), ...]"""
    px = cell.load()
    solid = [(x, y) for y in range(cell.height) for x in range(cell.width) if px[x, y][3]]
    seeds = []
    for k in range(4000):                               # spread out: none within 6 px of another
        q = solid[int(_rnd(k, 1) * len(solid))]
        if all(math.dist(q, s) > 6 for s in seeds):
            seeds.append(q)
        if len(seeds) == SHARDS:
            break
    lots = {s: [] for s in seeds}
    for q in solid:
        lots[min(seeds, key=lambda s: math.dist(q, s))].append(q)
    return [((sum(x for x, _ in lot) / len(lot), sum(y for _, y in lot) / len(lot)), lot) for lot in lots.values() if lot]


def _kind(cell, lot):
    """What a piece is made of, by most of its pixels."""
    n = {'glass': 0, 'shadow': 0, 'gold': 0}
    for q in lot:
        r, g, b, _ = cell.getpixel(q)
        n['shadow' if b > g * 1.7 and r > g else 'gold' if r > b * 1.15 else 'glass'] += 1
    return max(n, key=n.get)


def _shard(cv, k, x, z, size, turn, kind, burnt):
    """A splinter of glass, turned so far, one side of it dark, the other bright; as it burns out it is gold, then light."""
    p = Part(cv, f'shard {k}', edge='g' if burnt else 'o')
    n = 3 + int(_rnd(k, 5) * 2)
    at = [(x + size * (.65 + .6 * _rnd(k, i, 6)) * math.cos(a), z + size * (.65 + .6 * _rnd(k, i, 6)) * math.sin(a))
          for i in range(n) for a in [turn + math.tau * (i + .5 * _rnd(k, i, 7)) / n]]
    dark, bright = 'hj' if burnt else FACES[kind][int(_rnd(k, 8) * 3)]
    if math.sin(turn * 2 + k) > .2:                     # it glints as it turns
        dark, bright = bright, bright
    p.fill(at, dark)
    p.tone(at[:3], bright)
    return p


def _star(cv, x, z, r, name):
    """A glint: a star of four thin rays."""
    p = Part(cv, name, edge=None, crease=False)
    x, z = round(x), round(z)
    for i in range(-r, r + 1):
        for q in ((x + i, z), (x, z + i)):
            p.stamp(['j' if abs(i) <= r / 2 else 'i'], *q)
    return p


def drawings(cell, anchor, big=1):
    ax, ay = anchor
    w, h = cell.size
    cv = Canvas(w + 2 * RIM, h + 2 * RIM, ax + RIM, ay + RIM)
    pieces = _pieces(cell)
    mx, my = (sum(m[i] * len(lot) for m, lot in pieces) / sum(len(lot) for _, lot in pieces) for i in (0, 1))
    spread = max(math.dist((mx, my), m) for m, _ in pieces)
    lot_of = {q: k for k, (_, lot) in enumerate(pieces) for q in lot}
    ways = []                                           # (the way each flies, how far compared with the others)
    for k, (m, _) in enumerate(pieces):
        a = math.atan2(my - m[1], m[0] - mx) + .5 * (_rnd(k, 2) - .5)
        ways.append((math.cos(a), math.sin(a) * .8 + .16, .55 + .55 * math.dist((mx, my), m) / spread + .3 * _rnd(k, 3)))
    out = []
    for i in range(N):
        im = Image.new('RGBA', (w, h))
        px = im.load()
        if i < FLY:
            for k, (m, lot) in enumerate(pieces):
                dx, dz, far = ways[k]
                sx, sy = round(dx * far * OUT[i]), -round(dz * far * OUT[i])
                for x, y in lot:
                    seam = any(lot_of.get((x + a, y + b), k) != k for a, b in ((1, 0), (0, 1)))
                    c = cell.getpixel((x, y))
                    if seam:                            # the light stands in the cracks
                        c = (*PAL['j' if i else 'i'], 255)
                    elif i == 2 and any(lot_of.get((x + a, y + b), k) != k for a, b in ((-1, 0), (0, -1))):
                        c = (*PAL['f'], 255)
                    if 0 <= x + sx < w and 0 <= y + sy < h:
                        px[x + sx, y + sy] = c
        parts = []
        if i >= FLY:
            for k, (m, lot) in enumerate(pieces):
                dx, dz, far = ways[k]
                age = i - FLY
                size = min(6.4, .62 * math.sqrt(len(lot))) * (1, .92, .78, .56, .36, 0, 0)[age] * (.8 + .4 * _rnd(k, 9))
                x = m[0] + dx * far * OUT[i] * 1.1 - ax
                z = max(1.3 * size - 15, ay - m[1] + dz * far * OUT[i] * 1.1 - .55 * age * age)
                turn = math.tau * _rnd(k, 4) + age * (1.1 if k % 2 else -.9) * (.6 + .8 * _rnd(k, 10))
                if size > 1.6:
                    parts.append(_shard(cv, k, x, z, size, turn, _kind(cell, lot), age >= 2 + (k % 3 == 0)))
                elif age < 6 and k % 6 != age:          # burnt down to a spark that drifts up
                    p = Part(cv, f'spark {k}', edge=None, crease=False)
                    p.stamp([('jj', 'ii', 'h', 'h')[min(3, max(0, age - 4) + k % 2)]], round(x + 1.6 * math.sin(k + age)), round(z + 2.4 * max(0, age - 3) ** 1.5))
                    parts.append(p)
        glints = {1: [(0, 0, 9)], 2: [(0, 0, 14), (-13, 12, 4), (12, -7, 4)], 3: [(0, 0, 8), (-22, 16, 4), (21, 7, 5)], 4: [(-27, 6, 4), (15, 25, 5)], 5: [(27, 14, 4), (-13, 28, 3)],
                  6: [(-24, 20, 3), (20, -4, 3)], 7: [(9, 22, 3)], 8: [(-10, 14, 2)]}.get(i, [])
        parts += [_star(cv, mx - ax + x, ay - my + z, r, f'glint {k}') for k, (x, z, r) in enumerate(glints)]
        parts = [p for p in parts if p.mask.getbbox()]
        if parts:
            im.alpha_composite(flat(compose(parts, DARK, shade='i'), PAL).crop((RIM, RIM, RIM + w, RIM + h)))
        out.append(im)
    return out
