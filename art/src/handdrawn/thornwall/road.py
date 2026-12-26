"""The ground the Sentinel stands on: the old road to Sylvanreach and what has overgrown it, 800 x 400 px (lib/wide.py). Behind the wall, above FOOT, lies the silver forest: one sees its crowns over it, a
strip of it through the gap, and all of it when the wall walks. Along the wall runs a trodden path, from those who walked by it for seventy years and looked for a way in. And on both sides the wall has
crept out: its canes arch over the grass and take root again where they come down, as brambles do. Everything on the ground itself is flat; nobody has to walk round it.
"""
import math

from PIL import Image

from lib.pen import Part
from lib.plate import Frame
from lib.wide import HIGH, WIDE, X0, Y0, darker

from .canvas import DIM, INK, cell, cloud, mess, room
from .drawing import Eye, hose, thorn, tone
from .skeleton import DEPTH, clamp, near
from .views import VIEWS

FOOT = 88                                           # the row where the wall stands, at home
GAP = 84, 156                                       # and there its gate was
FRONT = VIEWS['down']


# ---- the road
def middle(y):
    return 120 + 8 * math.sin((y - FOOT) / 52) * clamp((y - FOOT) / 60, 0, 1)


def side(x, y):
    """How far beyond the edge of the road that is; less than 0 on it."""
    return abs(x + .5 - middle(y)) - 33 - 3.4 * math.sin(y / 19 + (1 if x > 120 else 3)) - 5 * (cloud(x, y, 9, 3) - .5)


def slabs():
    """Its flagstones: the middle of each, row by row, no two alike. Some have sunk, some are gone."""
    res = []
    for j in range(-1, 26):
        y = FOOT + 5 + j * 11
        n = 6
        for i in range(-1, n + 1):
            x = middle(y) + (i - (n - 1) / 2) * 13.4 + (6.4 if j % 2 else 0) + 5 * (mess(i + 9, j + 9, 1) - .5)
            res.append((x, y + 5 * (mess(i + 9, j + 9, 2) - .5), mess(i + 9, j + 9, 4)))
    return res


SLABS = slabs()


def paved(x, y):
    """The tone of the road there."""
    d = sorted((math.hypot(x + .5 - a, (y + .5 - b) * 1.18), k, a, b, q) for k, (a, b, q) in enumerate(SLABS) if abs(a - x) < 22 and abs(b - y) < 20)
    if len(d) < 2:
        return 'S'
    (r, k, a, b, q), r2 = d[0], d[1][0]
    edge = r2 - r
    if q > .84 or edge < 1.9 + 1.1 * cloud(x, y, 5, 8):                                     # one of them is gone, or it is a joint
        return 'NMSSR'[int(5 * cloud(x, y, 6, 12) * .999)] if q > .84 else ('M' if cloud(x, y, 8, 2) > .56 else 'R')
    base = 1 + (q > .3) + (q > .62)
    up = (x + .5 - a) * .5 + (y + .5 - b) * .86     # its upper left edge catches the light
    if edge < 3.6:
        base += 1 if up < -1 else -1 if up > 1 else 0
    if q < .2 and abs(math.sin(x * .4 + 1.4 * math.sin(y * .5) + q * 40)) < .12:            # cracked
        base = 0
    if mess(x // 2, y, 6) > .972:
        base -= 1
    return 'STUVW'[clamp(base, 0, 4)]


# ---- and what is beside it
def track(x, y):
    """How far beyond the edge of the trodden path that is; less than 0 on it. It keeps away from the wall, as they did, and fades out to both sides."""
    way = 126 + 6 * math.sin(x / 47) + 3 * math.sin(x / 19 + 1)
    return abs(y + .5 - way) - 9.5 - 2.5 * math.sin(x / 13 + (1 if y > way else 4)) - 7 * (cloud(x, y, 8, 44) - .5) + 11 * clamp((abs(x - 120) - 190) / 90, 0, 1)


def trodden(x, y, d):
    k = .6 * cloud(x, y, 9, 45) + .4 * cloud(x, y, 4, 46) + .04 * ((x + y) % 2)
    if cloud(x, y, 11, 47) > .74 and d > -7:        # grass has come back in places
        return 'M' if k < .5 else 'N'
    if d > -1.8:
        return 'R'
    if mess(x // 2, y // 2, 48) > .975:             # a pebble
        return 'U' if (x + y) % 2 else 'V'
    return 'R' if k < .33 else 'T' if k > .7 else 'S'


TUFTS = [['..P..', 'P.PQ.', 'NPNPN'], ['.P...', '.QP.P', 'NPNPN'], ['...Q.', '.P.P.', 'PNPPN'], ['.Q.', 'PNP', 'NPN'], ['P..P', 'NQPN', 'MNNM']]
FLOWERS = [['.y.', 'yzy', '.y.'], ['.x.', 'xzx', '.w.'], ['y.', '.w']]
LEAVES = [['.k', 'kl'], ['l.', 'lk'], ['klm']]
FERNS = [['....m....', '.m..l..m.', '..l.l.l..', 'm.kllklm.', '.lkklkkl.', '..kkkkk..'], ['..m...m..', '...l.l...', 'm.lklkl.m', '.lkkkkkl.', '..kkkkk..'], ['.m....', '..l.m.', 'mkllk.', '.kkkkl', '..kkk.']]
STONE = ['....VV.....', '...VWUT....', '..VUUUTS...', '..VUUUTS...', '..UUDUTS...', '..UDEDTS...', '..UUDUTR...', '..UUDUTR...', '..UUUUTR...', '..UTUUTR...', '..UUUTSR...', '.PUUUTSRP..', 'PNPUTSRPNP.', 'NPNPNPNPNPN']
FALLEN = ['.......VVVVVV.....', '....VVVUUUUUUTT...', '..PVUUUUUDUUUTTS..', '.PNUTUUUDEDUTTSSP.', 'NPNPTTTUUDUTSSPNPN', 'MNPNPNPNPNPNPNPNPM']


STONES = (-101, 196, STONE), (330, 248, FALLEN), (329, 152, STONE)           # they showed the way: a silver leaf on each


def meadow(x, y):
    """The tone of the grass there."""
    k = .7 * cloud(x, y, 31, 5) + .3 * cloud(x, y, 7, 6) + (.035 if (x + y) % 2 else -.035)                                                                      # (one tone goes over into the next in a chequer)
    return 'M' if k < .29 else 'O' if k > .66 else 'N'


# ---- the silver forest
def crowns(x, y):
    """The tone of its leaves there: clumps of them, the lower ones before the upper, each lit from the upper left. None: no leaves there."""
    best = None
    i, j = x // 15, y // 11
    for b in range(j - 2, j + 3):
        for a in range(i - 2, i + 3):
            cx, cy, r = a * 15 + 7 + 8 * (mess(a + 90, b + 90, 51) - .5), b * 11 + 5 + 6 * (mess(a + 90, b + 90, 52) - .5), 10 + 5 * mess(a + 90, b + 90, 53)
            if cy > -9 + 13 * (cloud(a * 15, 3, 40, 54) - .5):                               # (as far down as they hang)
                continue
            dx, dy = (x + .5 - cx) / r, (y + .5 - cy) / (r * .82)
            if math.hypot(dx, dy) > 1 - .3 * cloud(x, y, 3, 55):
                continue
            if best is None or cy > best[0]:
                best = cy, 1.9 - 1.5 * dx * .55 - 1.5 * dy * .8 + 1.1 * (cloud(x, y, 4, 56) - .5) - .6 * mess(a + 90, b + 90, 57)
    return best and best[1]


def silver(x, y):
    """The silver forest behind the wall: pale trunks in a mist, and a path."""
    mist = clamp((y - 8) / (FOOT - 8), 0, 1)
    ramp = '0789!@$'
    t = 1 + 1.6 * mist
    for far, (every, wide, seed) in enumerate(((13, 3.0, 1), (21, 5.0, 2), (37, 8.0, 3))):                                                                      # the far ones, the near ones
        i = math.floor(x / every)
        for k in (i - 1, i, i + 1):
            c = (k + .5) * every + every * .5 * (mess(k + 20, seed, 7) - .5) + 1.8 * math.sin(y / 19 + k)
            w = wide * (.8 + .4 * mess(k + 20, seed, 9)) / 2 * (1 + .5 * clamp((y - FOOT + 18) / 18, 0, 1) ** 2)
            u = (x + .5 - c) / w
            if abs(u) < 1 and abs(c - 121) > 17 - far * 4:
                t = 2 + far * .8 + 1.0 * mist + (1.1 if u < -.3 else -.9 if u > .5 else 0) - (.8 if mess(k, y // 3, x // 2) > .86 else 0)
    p = abs(x + .5 - 121 - 6 * math.sin((FOOT - y) / 21)) - (5 + 17 * mist ** 2)            # the path
    if y > 30 and p < 0:
        t = max(t, 2.7 + 2.0 * mist + (.8 if p < -3 else 0) + (.7 if p < -8 else 0) + .8 * (cloud(x, y, 6, 14) - .5))
    leaves = crowns(x, y) if y < 14 else None
    if leaves is not None:
        t = leaves
    if mess(x, y, 31) > .9955:                      # and lights between them
        t = 6
    f = t - math.floor(t)                           # (in between two tones it goes over in a chequer)
    return ramp[clamp(math.floor(t) + (f > .62 or f > .38 and (x + y) % 2), 0, 6)]


# ---- what the wall has sent out
def runner(n, long, high, deep, bloom):
    """One of its canes, with the thorns and leaves on it, that has gone over the grass and taken root again: (the picture, where its first root is in it). It ends so many px to the right (less than 0: to
    the left) and so many further down the picture."""
    left, right = 14 + max(0, -long), 14 + max(0, long)
    cv = room(left + right, high + 26 + max(0, deep), left, high + 18)
    e = Eye(cv, FRONT)
    pts = [(deep * u / DEPTH, -(long * u + 2.4 * math.sin(u * 7 + n) * math.sin(math.pi * u)), high * math.sin(math.pi * u ** .86) ** .8 - 1.5 if 0 < u < 1 else -1.5) for u in (k / 14 for k in range(15))]
    thick = [(2.1 + high / 40) * (1 - .55 * k / 14) for k in range(15)]
    size = math.hypot(long, high * 2)

    def bark(s):
        p = s.a / 360 * 3 + s.t * size / 7
        y = p - math.floor(p)
        return 'aab'[2 if s.light > .55 else 0] if y < .17 else tone(s.light - .5 * (2 * y - 1.1) * (1 if s.light > .2 else .6), dim=n % 3 == 0)
    e.lay('cane', hose(e, pts, thick, (1, 0, 0), (0, 0), n=12), bark)
    way = 1 if long > 0 else -1
    for k in range(1, 14, 2):
        s = 1 if k // 2 % 2 else -1
        thorn(e, 'cane', Frame(pts[k]), (0, 0, s * thick[k] * .5), (.35, -.5 * way, s), 4.6, 1.1, (0, 0))
    top = Part(cv, 'leaves', edge='o', crease=False)
    for k in range(1, 14):
        x, y = FRONT.at(*pts[k])
        if mess(n, k, 81) > .4:
            top.stamp([['.lm.', 'klml', '.kk.'], ['.ll', 'klm', 'kk.'], ['ml.', 'llk', '.k.']][(n + k) % 3], near(x) - 1 + k % 3, near(y) + 1 - k % 2 * 4)
        if bloom and mess(n, k, 82) > .3:
            top.stamp([['.x.', 'xzx', '.x.'], ['.yy.', 'yxzy', 'yzxy', '.yy.'], ['xyx', 'yzy', 'xyx']][(n + k) % 3], near(x) - 2 + k * 5 % 4, near(y) - 2 + k * 7 % 5)
    return cell(cv, [*e.parts(['cane']).values(), top], cut=True), (left, high + 18)


def runners():
    """[(where one of them comes up, its number, how far it goes to the right, how high, how far down the picture)], the far ones first. All of them stand in the thicket."""
    res = []
    for s in (-1, 1):
        for i in range(17):
            def by(k, i=i, s=s):
                return mess(i, s + 5, k)
            y = 98 + 15.2 * i + 9 * by(83)
            x = (212 + 12 * by(84), 236 + 22 * by(84), 224 + 40 * by(84))[i % 3]                  # how far from the middle: at the edge, or deeper in it
            long = (34 + 40 * by(85), -(20 + 22 * by(85)) if x > 246 else 16 + 20 * by(85), 26 + 26 * by(85))[i % 3]                             # out of it, back into it, or along it
            res.append((120 + s * x, y, i + (50 if s > 0 else 0), round(s * long) or 1, round((20 + 13 * by(86), 15 + 9 * by(86), 24 + 9 * by(86))[i % 3]), round((20 * (by(87) - .3), 14 * by(87), 22 - 40 * by(87))[i % 3])))
    return sorted(res, key=lambda q: q[1])


def thicket(x, y):
    """The tone of the brambles' leaves there: clumps of them, each lit from the upper left. None: there are none."""
    best = None
    far = abs(x + .5 - 120) - 207 - 26 * cloud(9 if x > 120 else 60, y, 23, 61) ** 1.6
    if far < -9 or far > 66 + 50 * (cloud(3 if x > 120 else 80, y, 29, 62) - .5) or y < FOOT:
        return None
    i, j = x // 9, y // 7
    for b in range(j - 2, j + 3):
        for a in range(i - 2, i + 3):
            n = a + 90, b + 90
            cx, cy, r = a * 9 + 4 + 6 * (mess(*n, 63) - .5), b * 7 + 3 + 4 * (mess(*n, 64) - .5), 5.4 + 2.8 * mess(*n, 65)
            if abs(cx - 120) < 212 + 26 * cloud(9 if x > 120 else 60, cy, 23, 61) ** 1.6 + 7 * (mess(*n, 66) - .5) or mess(*n, 67) > .9:
                continue
            dx, dy = (x + .5 - cx) / r, (y + .5 - cy) / (r * .8)
            if math.hypot(dx, dy) < 1 - .34 * cloud(x, y, 2, 68) and (best is None or cy > best[0]):
                best = cy, 1.35 + .9 * (cloud(cx, cy, 24, 71) - .4) - .8 * dx - 1.2 * dy + 1.2 * (cloud(x, y, 2, 69) - .5) - .8 * mess(*n, 70)
    if best is None:
        return 'o' if far > 5 else None
    return 'oLkklm'[clamp(near(best[1] + .8), 0, 5)]


def ground(k):
    clean = k == 1
    seen = [[None] * WIDE for _ in range(HIGH)]     # the letter of every pixel

    def dot(x, y, ch):
        if X0 <= x < X0 + WIDE and Y0 <= y < Y0 + HIGH:
            seen[y - Y0][x - X0] = ch

    def stamp(lines, x, y):
        for j, line in enumerate(lines):
            for i, ch in enumerate(line):
                if ch != '.':
                    dot(near(x) + i, near(y) + j, ch)
    for y in range(Y0, Y0 + HIGH):
        for x in range(X0, X0 + WIDE):
            if y < FOOT:
                ch = silver(x, y)
                if y > FOOT - 4 - 5 * cloud(x, 5, 6, 26) and not GAP[0] + 6 < x < GAP[1] - 6:          # undergrowth
                    ch = 'L' if cloud(x, y, 3, 27) > .6 else '0'
            else:
                d, w = side(x, y), track(x, y)
                ch = paved(x, y) if d < 0 else trodden(x, y, w) if w < 0 else meadow(x, y)
                if 0 <= d < 2.4 and w > 0 or d > 0 and 0 <= w < 1.6:
                    ch = 'L' if d < 1.2 or w < .8 else 'M'
                near_ = y - FOOT - 3 - 5 * cloud(x, 1, 10, 21)                                    # under the wall it is darker
                if near_ < 0 and not GAP[0] + 4 < x < GAP[1] - 4:
                    ch = DIM.get(ch, 'o')
                torn = math.hypot((x + .5 - 120) / 37, (y + .5 - FOOT) / (7 + 4 * cloud(x, 2, 7, 22)))                 # where its roots were
                if torn < 1:
                    ch = 'R' if torn < .72 or cloud(x, y, 4, 3) > .5 else 'S'
                if not clean:                       # the rot creeps out from under the wall
                    reach = 7 + 17 * cloud(x, 4, 12, 23) ** 2 + 7 * max(0, math.sin(x / 7.3 + 2 * math.sin(x / 19))) - 8 * (abs(x - 120) < 40)
                    if y - FOOT < reach:
                        ch = 'pqr'[clamp(int(3 * cloud(x, y, 4, 24) + (y - FOOT > reach - 1.6) * 1.2 - .5), 0, 2)]
                ch = thicket(x, y) or ch
            seen[y - Y0][x - X0] = ch
    for n in range(230):                            # along its edges the grass hangs over the stones
        y = round(FOOT + 6 + (n // 2) * 2.3)
        s = 1 if n % 2 else -1
        x = next((x for x in range(int(middle(y)) + s * 20, int(middle(y)) + s * 56, s) if side(x, y) >= 0), None)
        if x is None or mess(n, 5) > .82:
            continue
        x -= s * (1 + int(2.4 * mess(n, 7)))
        stamp([['P', 'N'], ['QP', '.N'], ['P.', 'PN']][n * 7 % 3], x, y)
    for n in range(1500):
        x, y = X0 + WIDE * mess(n, 1, 40), FOOT + 12 + 256 * mess(n, 2, 40)
        if side(x, y) > 5 and side(x + 5, y) > 5 and track(x, y + 1) > 0 and thicket(round(x), round(y)) is None:
            lines = TUFTS[n % len(TUFTS)]
            if n % 23 == 0 or clean and n % 4 == 0:
                lines = FLOWERS[n % len(FLOWERS)]
            elif n % 17 == 5 and y < 190:           # leaves that blew over the wall
                lines = [['!@'], ['@', '!'], ['!$', '.!']][n % 3]
            stamp(lines, x, y)
        elif side(x, y) < -4 and (n % 9 == 0 or clean and n % 4 == 0):
            lines = LEAVES[n % 3] if not clean or n % 9 == 0 else FLOWERS[2]
            stamp([''.join({'k': 'S', 'l': 'T', 'm': 'U'}.get(ch, ch) for ch in line) for line in lines] if n % 18 == 0 else lines, x, y)
    im = Image.new('RGBA', (WIDE, HIGH))
    px = im.load()
    for n in range(64):                             # ferns, along the thicket's edge
        s = -1 if n % 2 else 1
        y = FOOT + 14 + 250 * mess(n, 4, 41)
        x = 120 + s * (204 + 26 * cloud(9 if s > 0 else 60, y, 23, 61) ** 1.6 + 9 * mess(n, 3, 41))
        lines = FERNS[n % 3]
        stamp(lines, x - len(lines[0]) / 2, y - len(lines))
    for x, y, lines in STONES:
        stamp(lines, x, y - len(lines))
    canes = [q for q in runners() if not any(abs(q[0] - x - 5) < 21 and -8 < q[1] - y < 22 for x, y, _ in STONES)]                                          # (none stands before a stone)
    for x, y, n, long, high, deep in canes:         # it has rotted where it has gone in
        for a, b in ((x, y), (x + long, y + deep)):
            for i in range(-6, 7):
                for j in range(-3, 4):
                    far = math.hypot(i / 6.4, j / 3.2) + .5 * (cloud(near(a) + i, near(b) + j, 3, 88) - .5)
                    if far < 1:
                        dot(near(a) + i, near(b) + j, ('SR' if clean else 'rq')[far < .7])
    for j in range(HIGH):
        for i in range(WIDE):
            px[i, j] = (*INK[seen[j][i]], 255)
    for x, y, n, long, high, deep in canes:
        cane, (ax, ay) = runner(n, long, high, deep, clean)
        a, b = near(x) - ax - X0, near(y) - ay - Y0
        x0, y0 = max(0, -a), max(0, -b)
        im.alpha_composite(cane.crop((x0, y0, min(cane.width, WIDE - a), min(cane.height, HIGH - b))), (a + x0, b + y0))
    for j in range(HIGH):                           # and it all runs out into the Night
        y = j + Y0
        for i in range(WIDE):
            px[i, j] = darker(px[i, j], i + X0, y, side=205, over=66 if y < FOOT else 54, first=0)
    return im
