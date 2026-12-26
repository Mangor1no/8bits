"""What his games are played with, for the game (game/scripts/actors/bedtime.gd) and the preview page (page/js/combat-bedtime.js):

    sprites/enemies/pip-candle.png   the candlesticks that mother left on the floor, in cells of 24 x 40, their foot at (12, 36): the flame
                                     in four drawings, out, its smoke in three, and three in which it flares up
    sprites/enemies/pip-hand.png     a giant hand of the dark, out of the floor, in cells of 56 x 72, its wrist at (28, 67): a row each
                                     for the one from the left, the one from the right (they clap), the one from above, the one from
                                     below, and the one that grabs; six drawings: its finger tips, half out, out, drawn back, a smear, shut
    sprites/enemies/pip-big.png      the same hands half as big again, for the games in which they strike: cells of 84 x 108, the wrist at
                                     (42, 101)
    sprites/enemies/pip-heap.png     a heap of blanket with nobody under it (no toes), four drawings, and a row in which it jumps up, six: in
                                     cells like his own sheet's
    sprites/enemies/pip-boo.png      BOO!, in letters of the dark, four drawings of 88 x 44
    sprites/enemies/pip-eyes.png     eyes that open in the dark, in cells of 15 x 9: a row each for three sorts, five drawings: a slit, half
                                     open, open, looking to the right, looking to the left
    sprites/enemies/pip-shadows.json and page/js/pip-shadows.js: the shadows that he throws on the floor, as outlines: a wolf's head and a
                                     bird, made with hands, his toy guard, and the sole of her boot

    python3 -m handdrawn.pip.things
"""
import json
import math
import os

from PIL import Image

from builders.common import ROOT, out
from lib.pen import Canvas, Part, compose, curve, flat, lick, ribbon

from .drawing import CX, GY, ink
from .palette import DARK, PAL
from .poses import boo, hide
from .skeleton import Pose
from .views import DRAW

BRASS = {'o': PAL['o'], 'j': (84, 50, 46), 'l': (140, 84, 62), 'm': (204, 144, 74), 'n': (255, 214, 110), 'V': (150, 128, 132), 'w': (214, 198, 188), 'W': (250, 242, 224), 'x': (92, 72, 108), 'y': (140, 116, 156),
         'k': (30, 20, 32), 'u': (126, 38, 46), 'v': (255, 122, 48), 'Y': (255, 214, 110), 'X': (255, 246, 206)}
BRASS_DARK = {'n': 'l', 'm': 'l', 'l': 'j', 'j': 'k', 'W': 'V', 'w': 'V', 'V': 'j', 'Y': 'v', 'X': 'Y', 'v': 'u', 'y': 'x'}
RIM = 12                                            # px of canvas round a cell, so that the pen has room at its edges
CELL = 100                                          # of his own sheet, and his feet in it (bosses.json)
FEET = 50, 89


def disc(x, z, a, b, n=20):
    return [(x + a * math.cos(math.tau * k / n), z + b * math.sin(math.tau * k / n)) for k in range(n)]


# ---- the candles
FLAMES = [['..Y..', '..Y..', '.YXY.', '.YXY.', 'YXXXY', 'YXXXY', '.vYv.', '..k..'], ['...Y.', '..Y..', '.YXY.', '.YXXY', 'YXXXY', '.YXXY', '.vYv.', '..k..'],
          ['.....', '..Y..', '..XY.', '.YXY.', 'YXXXY', 'YXXXY', '.vYv.', '..k..'], ['.Y...', '..Y..', '.YXY.', 'YXXY.', 'YXXXY', 'YXXY.', '.vYv.', '..k..']]
FLARES = [['..Y..', '.YXY.', '.vXv.', '..k..'],
          ['...Y...', '..Y....', '..YXY..', '.YXXY..', '.YXXXY.', 'YXXXXXY', 'YXXXXXY', 'YXXXXXY', '.vXXXv.', '..vYv..', '...k...'],
          ['...Y...', '...Y...', '..YXY..', '..YXY..', '.YXXXY.', '.YXXXY.', 'YXXXXXY', '.YXXXY.', '..vYv..', '...k...']]
SMOKE = [['.y..', 'yy..', '.x..', 'k...'], ['..y.', '.yy.', 'yx..', '.y..', '....', 'k...'], ['.y..', '..x.', '....', '....', '....', 'k...']]


def candle(i):
    cv = Canvas(24, 40, 12, 37)
    dish = Part(cv, 'dish')
    dish.fill(curve([(x, z, False) for x, z in disc(0, 2.4, 7.4, 3)]), 'l')
    dish.tone(curve([(x, z, False) for x, z in disc(0, 3.2, 6, 2)]), 'm')
    dish.tone(ribbon([(-6, 3.4), (-3, 4.6), (0, 5)], [.6, 1, .6]), 'n')
    ring = Part(cv, 'ring')
    ring.stamp(['.ll.', 'l..l', 'm..l', '.mm.'], 7, 6)
    stick = Part(cv, 'candle')
    stick.fill([(-2.5, 3), (-2.5, 14), (2.5, 14), (2.5, 3)], 'w')
    stick.tone([(-2.5, 3), (-2.5, 14), (.5, 14), (.5, 3)], 'W')
    stick.stamp(['W', 'W'], -3, 12)                     # a drip down its side
    stick.stamp(['w', 'w', 'V'], 2, 13)
    parts = [ring, dish, stick]
    light = Part(cv, 'flame', edge=None, crease=False)
    rows = FLAMES[i] if i < 4 else ['..k..'] if i == 4 else SMOKE[i - 5] if i < 8 else FLARES[i - 8]
    wide = len(rows[0])
    left = 0 if 4 < i < 8 else -(wide // 2)
    light.stamp(rows, left, 14 + len(rows) - 1)
    return flat(compose(parts + [light], BRASS_DARK), BRASS)


# ---- the giant hands: (which way it points, as it is drawn; each finger: its way from that, its length, how far it curls; the thumb)
OPEN = [(-30, 20, 14), (-10, 24, 6), (9, 23.4, -6), (28, 18.6, -14)]
SIDE = [(-13, 20, 10), (-4, 24, 8), (5, 23, 6), (14, 18, 4)]
CLAW = [(-46, 21, 74), (-18, 25, 60), (12, 24.4, -52), (40, 20, -72)]
SHUT = [(-40, 18, 118), (-15, 20, 110), (12, 19.4, -108), (38, 17, -120)]


class Big(Part):
    """The same shape so much bigger: its corners lie further apart, its line stays a pixel wide."""
    K = 1.5

    def fill(self, pts, tone):
        return super().fill([(p[0] * self.K, p[1] * self.K) for p in pts], tone)

    def tone(self, pts, tone):
        return super().tone([(p[0] * self.K, p[1] * self.K) for p in pts], tone)


def fingers(cv, x, z, way, how, thumb, palm, side, part=Part):
    """A hand, its palm at (x, z)."""
    p = part(cv, 'hand', edge='O')
    a = math.radians(way)
    for off, long, curl in how:
        b = math.radians(way + off)
        fx, fz = x + palm[0] * .62 * math.cos(b) + 0, z + palm[1] * .62 * math.sin(b)
        p.fill(lick(fx, fz, way + off, long, 7.2, curl, belly=.62), '3')
    b = math.radians(way + thumb[0])
    p.fill(lick(x + palm[0] * .5 * math.cos(b), z + palm[1] * .5 * math.sin(b), way + thumb[0], thumb[1], 7, thumb[2], belly=.6), '3')
    p.fill(curve([(u, w, False) for u, w in disc(x, z, *palm)]), '3')
    for k, (off, long, curl) in enumerate(how):             # the light comes from the upper left: along that side of each
        b = math.radians(way + off)
        fx, fz = x + palm[0] * .62 * math.cos(b), z + palm[1] * .62 * math.sin(b)
        p.tone(lick(fx - 1.1, fz + 1, way + off, long * .94, 3.4, curl, belly=.6), '4')
        p.tone(lick(fx - 1.6, fz + 1.4, way + off, long * .86, 1.5, curl, belly=.6), '5')
    p.tone(lick(x + palm[0] * .5 * math.cos(math.radians(way + thumb[0])) - 1, z + palm[1] * .5 * math.sin(math.radians(way + thumb[0])) + 1, way + thumb[0], thumb[1] * .9, 2.8, thumb[2], belly=.6), '4')
    p.tone(curve([(u, w, False) for u, w in disc(x - 1.6, z + 1.4, palm[0] * .72, palm[1] * .72)]), '4')
    if side == 'palm':
        p.tone(curve([(u, w, False) for u, w in disc(x + 1, z - 1, palm[0] * .5, palm[1] * .52)]), '3')
        p.tone(ribbon([(x - 5, z - 1), (x, z + 2), (x + 5, z + 1)], [.5, .9, .5]), '2')
    elif side == 'back':
        for off, _, _ in how:                               # its knuckles
            b = math.radians(way + off)
            p.tone(curve([(u, w, False) for u, w in disc(x + palm[0] * .8 * math.cos(b) - .6, z + palm[1] * .8 * math.sin(b) + .6, 1.9, 1.5, 8)]), '5')
    return p.tidy(gap=2, passes=1)


def sleeve(cv, x, z, wide=8.4, part=Part):
    """The blanket's edge at its wrist, and the hole in the floor that it comes from."""
    hole = part(cv, 'hole', edge='O')
    hole.fill(curve([(u, w, False) for u, w in disc(0, 1.6, 14.4, 4.6)]), '1')
    hole.tone(curve([(u, w, False) for u, w in disc(0, 1, 11.4, 3)]), 'O')
    cuff = part(cv, 'sleeve')
    cuff.fill([(-wide - 1, 1), (-wide * .72 + x * .5, z - 1), (wide * .72 + x * .5, z - 1), (wide + 1, 1)], 'b')
    cuff.tone([(-wide - 1, 1), (-wide * .72 + x * .5, z - 1), (-wide * .1 + x * .5, z - 1), (-wide * .3, 1)], 'c')
    cuff.tone(ribbon([(-wide * .8 + x * .5, z - 3.4), (x * .5, z - 4.4), (wide * .8 + x * .5, z - 3)], [3, 3.4, 3]), 'g')
    cuff.tone(ribbon([(-wide * .8 + x * .5, z - 3), (x * .5 - 2, z - 3.8)], [1.4, 1.2]), 'h')
    low = part(cv, 'hole edge', edge=None, crease=False)
    low.fill([(-12, 1.6), (12, 1.6), (9, -2), (0, -3), (-9, -2)], 'O')
    return hole, cuff, low


def hand(row, i, part=Part):
    k = getattr(part, 'K', 1)
    w, h, foot = round(56 * k), round(72 * k), round(68 * k)
    cv = Canvas(w + 2 * RIM, h + 2 * RIM, w // 2 + RIM, foot + RIM)
    out_ = (.3, .7, 1, 1, 1, 1)[i]                          # how far it is out
    lean, x = 0, 0.0
    if row in (0, 1):                                       # from the left, and the right: the hands that clap
        s = 1 if row == 0 else -1
        lean = s * (0, 4, 4, 20, -30, -6)[i]                # drawn back, then thrown at the other
        x = -s * (0, 0, 0, 3, -5, -1)[i]
        how = [(o * (1 if s > 0 else -1), n, -s * c) for o, n, c in (SIDE if i > 3 else [(o * 1.5, n, c * 2) for o, n, c in SIDE])]
        thumb, palm, side = (s * (-56 if i < 5 else -34), 13, s * 20), (7, 9.6), 'edge'
    elif row in (2, 3):
        how, thumb, palm, side = OPEN if i < 5 else SIDE, ((66 if row == 2 else -66), 14, -22 if row == 2 else 22), (9.6, 9.6), 'palm' if row == 2 else 'back'
        if i == 3:
            how = [(o * 1.12, n * .94, c) for o, n, c in how]
        if i == 4:
            how = [(o * .7, n * 1.14, c) for o, n, c in how]
    else:
        how, thumb, palm, side = SHUT if i == 5 else [(o * .7, n * 1.1, c * .4) for o, n, c in CLAW] if i == 4 else CLAW, (74, 13, -60), (9, 8.6), 'back'
    z = -20 + 41 * out_ + (3 if i == 4 else 0)
    palm_ = (x, z + 8)
    hole, cuff, low = sleeve(cv, x, max(2.4, z + 1), part=part)
    it = fingers(cv, *palm_, 90 + lean, how, thumb, palm, side, part)
    parts = [hole] + ([cuff] if z > 4 else []) + [it, low]
    for p in parts:                                         # nothing is seen that is still in the floor
        floor = foot + (round(3 * k) if p is low or p is hole else 0)
        for y in range(floor + RIM, cv.h):
            for u in range(cv.w):
                p.mask.putpixel((u, y), 0)
    parts = [p for p in parts if p.mask.getbbox()]
    return flat(compose(parts, DARK), PAL).crop((RIM, RIM, w + RIM, h + RIM))


# ---- the empty blankets
NOBODY = ('head', 'hair', 'tunic', 'toy', 'left arm', 'right arm', 'legs')


def heap(row, i):
    if row == 0:
        p = Pose(**{**hide((4, 5, 6, 7)[i]), 'look_': 'none'})
    else:
        q = boo(i)
        p = Pose(**{**q, 'gone': NOBODY, 'look_': 'none' if q.get('lump') else q['look_']})
    return ink(DRAW['down'], p).crop((CX - FEET[0], GY - 1 - FEET[1], CX - FEET[0] + CELL, GY - 1 - FEET[1] + CELL))


# ---- BOO!
LETTERS = {'B': [(0, 0), (0, 20), (8, 20), (12.6, 15.4), (9.6, 10.6), (14, 5.4), (9, 0)], 'O': disc(8, 10, 8.4, 10.4, 14), '!': [(1, 7.4), (0, 21), (6, 21), (4.6, 7.4)]}
HOLES = {'B': [disc(5.6, 14.6, 2.1, 2, 8), disc(6.2, 5.4, 2.6, 2.2, 8)], 'O': [disc(8, 10, 3.4, 4.9, 12)], '!': []}


def boo_(i):
    cv = Canvas(88 + 2 * RIM, 44 + 2 * RIM, 44 + RIM, 38 + RIM)
    k = (.55, 1.22, 1, 1)[i]
    parts = []
    for n, (ch, x) in enumerate((('B', -37), ('O', -21), ('O', -2.4), ('!', 17))):
        tilt = math.radians((-9, 6, -5, 12)[n] * (1.4 if i == 1 else 1) + (3 if i == 3 else 0) * (-1) ** n)
        up = (1, 4, 0, 3)[n] * k + (1 if i == 3 and n % 2 else 0)
        q = Part(cv, f'{ch}{n}', edge='o')

        def at(p, x=x, tilt=tilt, up=up):
            u, w = (p[0] - 7) * k, (p[1] - 10) * k
            return (x + 9) * (.78 + .22 * k) + u * math.cos(tilt) - w * math.sin(tilt), 13 + up + u * math.sin(tilt) + w * math.cos(tilt)
        body = [at(p) for p in LETTERS[ch]]
        q.fill(curve([(*p, ch in 'B!' and j in (0, 1, 3)) for j, p in enumerate(body)]), 'v')
        q.tone(curve([(*at((p[0] * .92 - .2, p[1] * .5 + 10.4)), False) for p in LETTERS[ch]]), 'w')
        for h in HOLES[ch]:
            q.tone(curve([(*at(p), False) for p in h]), 'O')
        parts.append(q)
        if ch == '!':
            d = Part(cv, 'dot', edge='o')
            d.fill(curve([(*at(p), False) for p in disc(2.8, 2.6, 2.9, 2.7, 10)]), 'v')
            d.tone(curve([(*at(p), False) for p in disc(2.4, 3.4, 1.8, 1.5, 8)]), 'w')
            parts.append(d)
    return flat(compose(parts, DARK), PAL).crop((RIM, RIM, 88 + RIM, 44 + RIM))


# ---- eyes in the dark
LOOK = {0: [(3, 'vwwv'), (4, 'vwwv')], 1: [(2, '.vv.'), (3, 'vwwv'), (4, 'vwwv'), (5, '.vv.')], 2: [(2, 'vv..'), (3, 'vwwv'), (4, '..vv')]}


def eyes(row, i):
    im = Image.new('RGBA', (15, 9))
    px = im.load()
    gap = (4, 5, 3)[row]
    lid = (4, 4, 3)[row]                                    # where they shut
    for side in (0, 1):
        for y, line in LOOK[row]:
            if side:
                line = line[::-1]
            if i == 0:
                line = 'u' * len(line) if y == lid else '.' * len(line)
            elif i == 1 and y < lid:
                line = '.' * len(line)
            if i > 2:                                       # its light lies on the side it looks to
                line = line.replace('w', 'v', 1) if i == 3 else line[::-1].replace('w', 'v', 1)[::-1]
            x0 = 7 - gap // 2 - len(line) if side == 0 else 7 + (gap + 1) // 2
            for k, ch in enumerate(line):
                if ch != '.':
                    px[x0 + k, y] = PAL[ch] + (255,)
    return im


# ---- the shadows on the floor. Each is made of parts: its joint, on the floor from where the shadow begins (u away from him, w across, up
# the picture), and its outline from that joint. The fight turns each part about its joint. `eyes`: where the light comes through.
SHADOWS = {
    'wolf': {'size': 1.3, 'parts': {
        'arm': [(0, 0), [(-8, -6), (18, -7), (32, -9), (35, -17), (40, -12), (43, -21), (48, -14), (54, 0), (50, 14), (45, 13), (42, 21), (39, 12), (34, 16), (31, 9), (18, 7), (-8, 6)]],
        'jaw': [(58, 0), [(0, 0), (9, .2), (11, 3.6), (13.4, 0), (20, -.4), (22.2, 3.4), (24.8, -.6), (29, -.8), (31.4, 5), (34, -1.6), (34, -5.6), (29, -9.6), (16, -12.4), (4, -16), (-9, -18), (-18, -13), (-16, -6)]],
        'skull': [(58, 0), [(-16, -6), (-21, 6), (-19, 16), (-13, 22), (-13, 38), (-4, 26.5), (0, 26), (6, 37), (10, 23), (15, 18), (20, 14), (33, 11.6), (39, 10), (41.6, 6.6), (40, 3), (37.4, 2.6),
                            (35.6, -4.4), (32.6, 2.4), (26, 2), (24, -2), (21.6, 1.8), (14, 1.2), (12, -2.2), (9.6, .8), (0, 0)]]},
        'eyes': [('skull', (13, 11), 2.3)]},
    'bird': {'size': 1.25, 'parts': {
        'body': [(0, 0), [(-26, -7), (-17, -3.6), (-6, -7), (8, -6), (15, -4.4), (21, -5.4), (26, -3), (33, 0), (26, 3), (21, 5.4), (15, 4.4), (8, 6), (-6, 7), (-17, 3.6), (-26, 7), (-22, 0)]],
        'left': [(3, 4), [(8, 0), (12, 12), (12, 25), (5, 40), (-3, 47), (-3, 37), (-10, 42), (-9, 31), (-16, 34), (-14, 23), (-20, 23), (-14, 11), (-8, 0)]],
        'right': [(3, -4), [(8, 0), (12, -12), (12, -25), (5, -40), (-3, -47), (-3, -37), (-10, -42), (-9, -31), (-16, -34), (-14, -23), (-20, -23), (-14, -11), (-8, 0)]]},
        'eyes': [('body', (23, 1.6), 1.2)]},
    'guard': {'size': 1.0, 'parts': {
        'legs': [(0, 0), [(0, 3), (0, 18), (5, 19), (10, 14), (32, 14), (32, -14), (10, -14), (5, -19), (0, -18), (0, -3), (10, -4), (24, -3), (24, 3), (10, 4)]],
        'coat': [(26, 0), [(0, -19), (4, -20), (24, -14), (40, -15), (47, -11), (51, 0), (47, 11), (40, 15), (24, 14), (4, 20), (0, 19), (3, 0)]],
        'hang': [(66, -13), [(3, 3), (3, -4), (-4, -7), (-22, -9), (-28, -7), (-28, -1), (-21, 0), (-6, 3)]],
        'tail': [(105, -4), [(-3, 6), (3, 5), (6, 1), (12, 1), (17, -5), (18, -14), (14, -24), (6, -31), (-5, -35), (0, -29), (-13, -34), (-6, -26), (-19, -28), (-9, -20), (-1, -15), (3, -9), (1, -4), (-4, -6)]],
        'head': [(74, 0), [(0, -7), (5, -14), (14, -18), (24, -17.4), (32, -11), (35, 0), (32, 11), (24, 17.4), (14, 18), (5, 14), (0, 7)]],
        'sword': [(67, 13), [(-5, 0), (-3, -5), (3, -5.4), (20, -4.4), (24, -11), (28.4, -11), (28.4, -4), (86, -4), (96, 0), (86, 4), (28.4, 4), (28.4, 11), (24, 11), (20, 4.4), (3, 5.4), (-3, 5)]]},
        'eyes': [('head', (14, -6.6), 2.2), ('head', (14, 6.6), 2.2)]},
    'boot': {'size': 1.2, 'parts': {
        'sole': [(0, 0), [(-27, -8), (-22, -13), (-9, -12), (-3, -8), (6, -12), (18, -14), (27, -8), (30, 0), (27, 8), (18, 13), (6, 10), (-3, 7), (-9, 11), (-22, 12), (-27, 8)]]}, 'eyes': []}}


def shadows():
    data = {k: {'size': v['size'], 'parts': {n: {'at': list(at), 'points': [list(p) for p in pts]} for n, (at, pts) in v['parts'].items()},
                'eyes': [{'part': n, 'at': list(at), 'r': r} for n, at, r in v['eyes']]} for k, v in SHADOWS.items()}
    text = json.dumps(data, separators=(',', ':'))
    with open(out('sprites', 'enemies', 'pip-shadows.json'), 'w') as f:
        f.write(text + '\n')
    with open(os.path.join(ROOT, '..', 'page', 'js', 'pip-shadows.js'), 'w') as f:
        f.write('// The shadows that Pip throws on the floor, as outlines. Written by art/src/handdrawn/pip/things.py: change them there.\nconst PIP_SHADOWS = ' + text + ';\n')


def strip(name, rows, w, h, draw):
    im = Image.new('RGBA', (w * max(rows), h * len(rows)))
    for r, n in enumerate(rows):
        for i in range(n):
            im.alpha_composite(draw(r, i), (i * w, r * h))
    im.save(out('sprites', 'enemies', f'pip-{name}.png'))
    print('wrote', f'pip-{name}.png', im.size)


if __name__ == '__main__':
    strip('candle', [11], 24, 40, lambda r, i: candle(i))
    strip('hand', [6] * 5, 56, 72, hand)
    strip('big', [6] * 5, 84, 108, lambda r, i: hand(r, i, Big))
    strip('heap', [4, 6], CELL, CELL, heap)
    strip('boo', [4], 88, 44, lambda r, i: boo_(i))
    strip('eyes', [5] * 3, 15, 9, eyes)
    shadows()
