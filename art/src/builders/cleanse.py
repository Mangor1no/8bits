"""The cleansing of a boss whose fall is drawn (villains-and-bosses.md §1): the smoke burns off from the outside in with gold
sparks, and what it was is left there. Its violet fire lights up gold; the gold eats its coat from the edges; the light fills
it, the flames close over it, stand up tall, and part. Twelve drawings a second, every flame a lick of the pen (lib/pen.py),
like its mane.

    drawings(cell, anchor)   the last drawing of its fall -> the drawings of its cleansing, in cells of the same size
    REVEAL                   the drawing from which the creature it was stands in the blaze: the game shows it from there
    WAS                      who each of them was, by name in npc/cast.json: it shakes itself off (its 'shake', if it has one)
    BIG                      how much bigger the blaze is than the hound's: it has to hide what stands up in it
"""
import math

from PIL import Image, ImageChops, ImageFilter

from lib.pen import Canvas, Part, both, compose, flat, grow, lick, minus, ribbon, shorter, taper

WAS = {'gloomhound': 'Biscuit', 'thornmother': 'Old Mother Oak', 'sentinel': 'The Empty Armour', 'bramblebeast': 'Truffle', 'pip': 'Pip', 'caravan': 'Caravan Crew', 'siren': 'Teacher Maris', 'bog-wyrm': 'The Marshmother', 'avalanche-troll': 'Old Grumbles', 'ice-warden': 'The Old Runner', 'sandshade-scorpion': 'A Small Scorpion', 'cinder-golem': 'The Forge Warden', 'magma-drake': 'Ember', 'echo': 'The Council Stone', 'vanguard': 'The Banner of Concord', 'thornwall': 'The Gate of Sylvanreach'}
BIG = {'thornmother': 1.5, 'sentinel': 1.2, 'bramblebeast': 1.15, 'caravan': 1.9, 'siren': 1.3, 'bog-wyrm': 1.7, 'avalanche-troll': 1.7, 'ice-warden': 1.35, 'sandshade-scorpion': 1.5, 'cinder-golem': 1.8, 'magma-drake': 1.3, 'echo': 1.5, 'vanguard': 1.35, 'thornwall': 1.9}
MS = 83
BURNT = (0, .08, .24, .42)                              # how much of it is gone in each of the first drawings
CLOSE, REVEAL, LAST = 4, 6, 8                           # the flames close over it; they part; only sparks are left
HEART = 13                                              # how high over its feet the last of it burns
PAL = {'g': (134, 74, 28), 'G': (228, 156, 48), 'Y': (255, 200, 84), 'h': (255, 234, 148), 'W': (255, 250, 226),   # the light
       'u': (66, 28, 104), 'v': (102, 42, 146)}                                                                    # the smoke
DARK = {'W': 'h', 'h': 'Y', 'Y': 'G', 'G': 'g', 'v': 'u'}
FIRE = {(66, 28, 104): 'G', (102, 42, 146): 'Y', (148, 62, 188): 'h', (202, 98, 220): 'W',
        (242, 164, 242): 'W'}                           # its violet fire's tones, in gold
LIT = {3: 'gGGYh'}                                      # the light fills it: the gold for its coat's darkest tones ... its palest
# the blaze where its heart was, drawing by drawing: licks as (x, z, the way it burns, its length, its width, its curl)
BLAZE = {
    5: [(-20, 0, 118, 24, 11, -44), (19, 0, 64, 32, 12, 46), (-11, 0, 106, 46, 16, 36), (11, 0, 76, 38, 15, -34), (1, 0, 84, 60, 21, 24)],
    6: [(-22, 1, 118, 24, 10, -56), (21, 0, 60, 29, 11, 60), (-17, 17, 108, 30, 10, 50), (15, 25, 74, 24, 9, -54), (-3, 42, 98, 22, 9, 48)],
    7: [(-27, 14, 114, 14, 6, -64), (26, 19, 64, 17, 7, 64), (-14, 45, 106, 17, 6, 56), (9, 54, 78, 12, 5, -64)],
}


def _rnd(*k):
    """The same number, 0 to 1, for the same place."""
    n = 0
    for v in k:
        n = n * 157 + int(v) + 71
    return (math.sin(n * 12.9898) * 43758.5453) % 1.0


def _wave(x, y):
    """A slow, smooth unevenness, so the edge of the burn runs in tongues."""
    u, v = x / 9.0, y / 11.0
    i, j = math.floor(u), math.floor(v)
    a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    top, low = (_rnd(i, k, 5) * (1 - a) + _rnd(i + 1, k, 5) * a for k in (j, j + 1))
    return top * (1 - b) + low * b


def _pixels(m):
    px, w = m.load(), m.size
    return [(x, y) for y in range(w[1]) for x in range(w[0]) if px[x, y]]


def _depth(m):
    """{pixel: how deep it lies inside the mask}, 1 on its edge."""
    out, k = {}, 0
    while m.getbbox():
        k += 1
        inner = m.filter(ImageFilter.MinFilter(3)) if k % 2 else minus(m, grow(ImageChops.invert(m)))   # by turns: round
        out.update({q: k for q in _pixels(minus(m, inner))})
        m = inner
    return out


def _order(mask, ax, ay, heart):
    """Its pixels in the order they burn: from the outside in, the heart of it last; what is under that stays on the ground."""
    deep = _depth(mask)

    def off(x, y):
        dy = y - ay + heart
        return math.hypot(x - ax, dy * (.5 if dy > 0 else 1.3))
    far, most = max(off(*q) for q in deep), max(deep.values())
    return sorted(deep, key=lambda q: -(off(*q) / far + .35 * (1 - deep[q] / most) + .34 * (_wave(*q) - .5)))


def _left(size, order, gone):
    """The mask of what is still there, in one piece, smooth where it burns; and the mask of what is burnt."""
    n = int(len(order) * gone)
    m, burnt = Image.new('L', size), Image.new('L', size)
    for k, q in enumerate(order):
        (burnt if k < n else m).putpixel(q, 255)
    if n:
        near = burnt.filter(ImageFilter.MaxFilter(7))
        m = Image.composite(both(m.filter(ImageFilter.MedianFilter(5)), ImageChops.lighter(m, burnt)), m, near)
    todo, best = set(_pixels(m)), []
    while todo:
        heap = [todo.pop()]
        piece = list(heap)
        while heap:
            x, y = heap.pop()
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in todo:
                    todo.remove(q)
                    heap.append(q)
                    piece.append(q)
        best = max(best, piece, key=len)
    keep = Image.new('L', size)
    for q in best:
        keep.putpixel(q, 255)
    return keep, burnt


def _flames(cv, licks, mane):
    """Licks of gold, the longest first, each with a brighter heart (as drawing.mane_part lays the violet ones); they and the
    fire it had, {pixel: tone}, are one."""
    p = Part(cv, 'fire', edge='g', crease=False)
    for q, ch in mane.items():
        p.mask.putpixel(q, 255)
        p.ink.putpixel(q, ord(ch))
    lines = []
    for x, z, way, long, wide, curl in sorted(licks, key=lambda q: -q[3]):
        a, pts, n = math.radians(way), [(x, z)], 9
        for i in range(n):
            x, z = x + math.cos(a) * long / n, z + math.sin(a) * long / n
            a += math.radians(curl) / n * (.5 + i / n)
            pts.append((x, z))
        lines.append((pts, wide))
    for length, width, ch, put in ((1, 1, 'G', p.fill), (.78, .62, 'Y', p.tone), (.58, .38, 'h', p.tone), (.4, .2, 'W', p.tone)):
        for pts, wide in lines:
            q = shorter(pts, length) if length < 1 else pts
            put(ribbon(q, taper(len(q) - 1, wide * width)), ch)
    return p.tidy()


def _edge(left, pic, ax, ay, i, heart):
    """The licks along the edge of the burn: at the same bearings round its heart in every drawing, long and short by turns."""
    px, out = left.load(), []
    w, h = left.size
    for k in range(-1, 14):
        way = 15 * k + 4 + 5 * _rnd(k, 2)
        if i < 2 and not 25 < way < 155:                # it catches along its back first
            continue
        dx, dz = math.cos(math.radians(way)), math.sin(math.radians(way))
        r = next((r for r in range(90, 0, -1) if 0 <= round(ax + dx * r) < w and 0 <= round(ay - heart - dz * r) < h
                  and px[round(ax + dx * r), round(ay - heart - dz * r)]), None)
        if r is None or not i and pic[round(ax + dx * (r - 2)), round(ay - heart - dz * (r - 2))][:3] not in FIRE:
            continue                                    # (at first only the fire it had burns up)
        long = (7 + 2 * i) * (1.3 if (k + i) % 2 else .8) * (.85 + .3 * _rnd(k, i))
        lean = way + (90 - way) * .72                   # up, and a little out
        out.append((dx * (r - 3), heart + dz * (r - 3), lean + 9 * math.sin(k * 2.1 + i * 2.6), long, 2.4 + .34 * long, 34 * math.sin(k + i * 1.9)))
    return out


def _over(left, ax, ay):
    """The licks that close over what is left of it: they stand along the foot of it, and reach past its top."""
    px, (x0, y0, x1, y1) = left.load(), left.getbbox()
    out, n = [], max(5, round((x1 - x0) / 9) | 1)       # an odd number: one of them stands in the middle
    for k in range(n):
        x = x0 + 3 + (x1 - x0 - 7) * k / (n - 1)
        ys = [y for y in range(y0, y1) if px[round(x), y]] or [ay]
        side = 2 * k / (n - 1) - 1                      # -1 at its left end, 1 at its right
        long = (max(ys) - min(ys)) * .8 + (9 if k % 2 else 17) + 12 * (1 - abs(side))
        out.append((x - ax, max(-10, ay - max(ys)), 90 - 24 * side + 4 * math.sin(k * 2.3), long, 16 - 3 * abs(side), 30 * side + 9 * math.sin(k * 1.7)))
    return out


SPARKS = 46


def _sparks(cv, edges, i, heart, big):
    """Gold sparks: thrown off where it burns, quick at first, then drifting up as they cool; the last ones off the top of the
    blaze, clear of the face in it."""
    p = Part(cv, 'sparks', edge=None)
    for k in range(SPARKS):
        born = int(_rnd(k, 1) ** .8 * 7.4)
        age, life = i - born, 3 + int(_rnd(k, 3) * 3)
        if not 0 <= age <= life:
            continue
        a = math.radians(20 + 140 * _rnd(k, 4))
        r = edges[born] * (.55 + .5 * _rnd(k, 5)) if born <= CLOSE else (24 + 8 * _rnd(k, 5)) * big
        rise = sum((9, 7, 5, 4, 3, 2, 2)[:age]) * (.7 + .6 * _rnd(k, 6))
        x = r * math.cos(a) + 2.2 * math.sin(age * 1.3 + k)
        z = heart + r * math.sin(a) * .8 + rise
        ch = 'WhYGgg'[min(5, age + (life < 4))]
        p.stamp({0: ['.Y.', 'YWY', '.Y.'], 1: [ch * 2, ch * 2], 2: [ch, ch]}.get(age, [ch]) if k % 3 else [ch], round(x), round(z))
    return p


def _smoke(cv, edges, i, heart):
    """What it was made of goes up between the flames: a few wisps of violet, thinner and higher in every drawing."""
    p = Part(cv, 'smoke', edge=None, crease=False)
    for k in range(8):
        born = math.ceil(k * .6)
        age = i - born
        if not 0 <= age <= 3:
            continue
        side = 1 if k % 2 else -1
        r = edges[min(born, CLOSE)] * (.35 + .5 * _rnd(k, 8))
        x, z = side * r + side * 1.5 * age, heart + 8 + 9 * _rnd(k, 9) + 9 * age
        way, long, wide = 90 - side * (34 - 8 * age), 15 - 2.6 * age, 6.6 - 1.4 * age
        p.fill(lick(x, z, way, long, wide, side * 110, belly=.42), 'u')
        if age < 2:
            p.tone(lick(x, z + 1, way, long * .62, wide * .45, side * 100, belly=.42), 'v')
    return p


def drawings(cell, anchor, big=1):
    ax, ay = anchor
    heart = round(HEART * big)
    size, px = cell.size, cell.load()
    cv = Canvas(*size, ax, ay)
    order = _order(cell.getchannel('A').point(lambda v: 255 if v else 0), ax, ay, heart)
    masks = [_left(size, order, gone) for gone in BURNT]
    edges = [.8 * max(math.hypot(x - ax, y - ay + heart) for x, y in _pixels(m)) for m, _ in masks] + [22 * big]
    out = []
    for i in range(LAST + 1):
        left, burnt = masks[i] if i < CLOSE else (None, None)
        layers, mane = [_smoke(cv, edges, i, heart)], {}
        licks = [(x * big, z * big, way, long * big, wide * big, curl) for x, z, way, long, wide, curl in BLAZE.get(i, [])]
        if left:
            body = Image.new('RGBA', size)
            body.paste(cell, (0, 0), left)
            grey = cell.convert('L')
            for k, ch in enumerate(LIT.get(i, '')):
                body.paste(PAL[ch], (0, 0), both(left, grey.point(lambda v, k=k: 255 if min(4, v // 34) == k else 0)))
            hot = burnt
            for ch in 'hGg':                            # it glows where the fire is eating it
                rim = both(minus(grow(hot), hot), left)
                body.paste(PAL[ch], (0, 0), rim)
                hot = ImageChops.lighter(hot, rim)
            layers.append(body)
            mane = {q: FIRE[px[q][:3]] for q in _pixels(left) if px[q][:3] in FIRE}
            licks = _edge(left, px, ax, ay, i, heart)
        elif i == CLOSE:
            licks = _over(masks[-1][0], ax, ay)
        fire = [_flames(cv, licks, mane)] if licks or mane else []
        layers += fire + [_sparks(cv, edges, i, heart, big)] if i <= CLOSE else [_sparks(cv, edges, i, heart, big)] + fire   # (the blaze hides those in it)
        im = Image.new('RGBA', size)
        for lay in layers:
            if isinstance(lay, Part):
                lay = flat(compose([lay], DARK, shade='G'), PAL) if lay.mask.getbbox() else None
            if lay:
                im.alpha_composite(lay)
        out.append(im)
    return out
