"""What there is besides the Guardian in its fight. From art/src:

    python3 -m handdrawn.codex.things [sheet ...]      writes art/sprites/enemies/codex-<sheet>.png

    ground    the deepest vault of the library, 800 x 400, and below it the two pages that lie on its floor once it has turned them, 640 x 216 each, one under the other, and the same two for the preview page, 540 wide (vault.py)
    pedestal  2 as it stands there, its writing under the ink that runs over it; 6 the ink runs down into the letters; 2 one can read it
    quill     its nib is the cell's anchor: 4 it hangs in the air; 2 it writes to the right, 2 to the left; 4 it has been struck, and tumbles; 2 it stands up straight, and shakes a drop off
    drop      a drop of ink: 3 it falls; 5 it bursts; 4 what flies when something is torn, or washed away
    blot      wet ink on the floor, one kind a row (the smallest first, the fifth is what a hand leaves): 2 it glints, 2 it dries, 1 it is all but gone
    splat     ink bursts out under its finger (42 px over the ground, all round), and under the flat of its hand (86): 7
    stroke    what is crossed out, three rows: \\ and / and straight through: 2 wet, 2 it dries, 1 all but gone
    print     what boots leave, sixteen ways: rows: the left one, the right one; wet, dry, and read
    script    the letters it writes, two rows: wet, dry
    leaf      a loose page: 8 it flutters; 4 it lies; 2 it stands up on its edge
    dart      a page that flies edge on, sixteen ways
    snail     from the margin, two rows (to the right, to the left): 4 it is drawn, 2 it stands up, 6 it crawls, 2 it draws itself in, 8 it rolls, 3 it lies there in its shell, 4 it bursts; and
              a third: 6 it rolls away from us, or, the other way round, towards us
    moth      4 it flies, 2 it sits
    dust      7 what flies out between its hands when it claps them shut (56 px over the ground, all round): the dust of a thousand years, and scraps of paper
    hole      what moths have eaten into a page, and what a sword has cut: 3 and 1; below them the same, as what is not there
    word      the letters of what is said
"""
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from builders.common import out
from handdrawn.blackknight.things import LETTERS
from lib.pen import Part, curve, ribbon
from lib.plate import Frame, unit

from .canvas import DIM, INK, RIM, cell, cloud, mess, put, room, stamp
from .drawing import TAU, Eye, ball, hose, loft, rod, torn, wet, written
from .skeleton import clamp, near
from .vault import ground
from .views import VIEWS

FRONT = VIEWS['down']


def oval(rx, ry, x, z, n=16):
    return [(x + rx * math.cos(TAU * k / n), z + ry * math.sin(TAU * k / n)) for k in range(n)]


# ---- the pedestal
WORDS = 'WHOEVER', 'READS,', 'PAYS.'
CUT = {'W': ['#...#', '#...#', '#.#.#', '#.#.#', '.#.#.'], 'H': ['#.#', '#.#', '###', '#.#', '#.#'], 'O': ['.#.', '#.#', '#.#', '#.#', '.#.'], 'E': ['##', '#.', '##', '#.', '##'], 'V': ['#.#', '#.#', '#.#', '#.#', '.#.'],
       'R': ['##.', '#.#', '##.', '#.#', '#.#'], 'A': ['.#.', '#.#', '###', '#.#', '#.#'], 'D': ['##.', '#.#', '#.#', '#.#', '##.'], 'S': ['.##', '#..', '.#.', '..#', '##.'], 'P': ['##.', '#.#', '##.', '#..', '#..'],
       'Y': ['#.#', '#.#', '.#.', '.#.', '.#.'], ',': ['.', '.', '.', '#', '#'], '.': ['.', '.', '.', '.', '#']}


def lectern(cv, i, sway=0):
    """A lectern of stone, 42 px wide. The ink of a thousand years has run over it. i: 0 and 1 it still does; 2 to 5 it runs down into the letters; from 6 on one can read them; from 7 on there hangs one
    ribbon, that marks no page any more, sway px off to its right."""
    e = Eye(cv, FRONT)
    snap = (0, 0)
    g = Frame()
    tones = '56789@'

    def slab(part, z0, z1, wide, deep, more=0.0, top='9'):
        rings = [[(x, y, z) for x, y in ((deep, -wide), (deep, wide), (-deep, wide), (-deep, -wide))] for z in (z0, z1)]
        e.lay(part, loft(e, g, rings, snap, hard=True), lambda s: ('@' if s.p[0] > deep - 1.6 else top) if s.cap else tones[clamp(int(2.2 + 2.4 * s.light + more), 0, 5)])
    slab('foot', 0, 3, 21, 11)
    slab('foot', 3, 6, 19, 9.4, .8)
    slab('stem', 6, 28, 17, 7)
    slab('head', 28, 30, 18.6, 8.4, .8)
    slab('head', 30, 33, 21, 10, .3)
    parts = list(e.parts(['foot', 'stem', 'head']).values())
    cut = Part(cv, 'letters', edge=None, crease=False)
    full = {2: .05, 3: .3, 4: .55, 5: .8}.get(i, 1)                                           # so much of its letters is filled
    for row, word_ in enumerate(WORDS if i > 1 else ()):
        x = -((sum(len(CUT[c][0]) + 1 for c in word_) - 1) // 2)
        for c in word_:
            for b, line in enumerate(CUT[c]):
                for a, ch in enumerate(line):
                    if ch == '#':
                        cut.stamp(['a' if (row + b / 5) / 3 < full else '6'], x + a, 21 - row * 6 - b)
            x += len(CUT[c][0]) + 1
    parts.append(cut)
    cover = {0: 1, 1: 1, 2: .82, 3: .5, 4: .24, 5: .08}.get(i, 0)                             # what the ink still hides
    if cover:
        p = Part(cv, 'ink', edge='o', crease=False)
        down = [(-18, 15), (-11, 23), (-4, 18), (3, 26), (10, 20), (17, 13)]
        z1 = 33
        line = [(-21.6, z1 + 3)]
        for k, (x, long) in enumerate(down):
            d = max(1.4, long * cover + (1.4 if (i + k) % 2 else 0))
            line += [(x - 3.3, z1 - 5 - d * .5), (x - 1.8, z1 - 6 - d), (x + 1.6, z1 - 6 - d), (x + 3.0, z1 - 5 - d * .4)]
        line += [(21.6, z1 + 3), (17, z1 + 6.4), (-17, z1 + 6.4)]
        p.fill(line, 'a')
        p.tone([(-19, z1 + 3.4), (-15, z1 + 5.6), (4, z1 + 5.6), (-4, z1 + 3.6)], 'c')
        p.stamp(['ee', 'f.'], -15, near(z1 + 5))
        for k, (x, long) in enumerate(down):
            d = long * cover
            if d > 5:
                p.stamp(['d', 'e', 'd'] if (k + i) % 3 else ['c', 'd'], near(x - 1.6), near(z1 - 4 - d * .5))
        parts.append(p)
    if i > 6:
        p = Part(cv, 'ribbon', edge='o')
        s = sway
        p.fill([(17, 33), (20.4, 33), (20.8, 27), (20.6 + s, 15), (19 + s, 12.6), (17.4 + s, 15), (16.6 + s, 13), (17.4, 27)], 'S')
        p.tone([(17, 33), (18.8, 33), (19.2, 27), (18.8 + s, 16), (17.4 + s, 16), (17.6, 27)], 'T')
        p.stamp(['U', 'U'], 18, 27)
        parts.append(p)
    return parts


def pedestal(i):
    cv = room(64, 60, 32, 50)
    return cell(cv, lectern(cv, i, i % 2), least=(), cut=True)


# ---- its quill
def feather(cv, tilt, bend=0.0, wide=1.0, name='quill', at=(0, 0)):
    """A great grey goose's feather, its nib at the anchor. tilt: how far it leans over to the right, from upright; bend: how far its end hangs back."""
    a = math.radians(90 - tilt)
    u, v = (math.cos(a), math.sin(a)), (math.sin(a), -math.cos(a))

    def q(t, s):
        """t: along it, from its nib; s: to its right."""
        s += bend * (max(0, t) / 48) ** 2.2
        return at[0] + u[0] * t + v[0] * s, at[1] + u[1] * t + v[1] * s
    p = Part(cv, name, edge='o')
    left = [(11, .6), (13, 3.2), (16, 2.2), (17, 4.8), (22, 6.8), (28, 7.6), (28.6, 4.2), (30.6, 7.8), (37, 7.6), (43, 5.8), (43.4, 3.4), (45.4, 4.8), (49, 1.8), (51, -1.2)]      # (where its vane has split it goes in, and out again)
    right = [(49.6, -2.4), (45, -3.8), (38, -4.4), (37.4, -2.4), (35.4, -4.6), (28, -4.8), (20, -3.8), (15.4, -2.8), (14.6, -1.4), (12.4, -2.4), (11, -.6)]
    p.fill([q(t, -s * wide) for t, s in left + right], 'r')
    p.tone([q(t, -s * wide) for t, s in left] + [q(t, -.5) for t in (50, 40, 28, 16, 11)], 's')
    p.tone([q(t, -s * wide) for t, s in ((18, 4.8), (22, 6.8), (27.6, 7.6), (27, 4.6), (22, 3.4))], 't')
    p.tone([q(t, -s * wide) for t, s in ((31, 7.4), (37, 7.6), (41, 6.2), (39, 4), (32, 4.2))], 't')
    for t0, t1, a, b in ((39, 52, 'q', 'p'), (30.6, 33.4, 'r', 'q'), (22.6, 25, 'r', 'q')):    # its dark tip, and two bars
        p.tone([q(t0, -8), q(t1, -9.4), q(t1 - 1, 0), q(t0 - 2, 0)], a)
        p.tone([q(t0 - 2, 0), q(t1 - 1, 0), q(t1 - 2, 6), q(t0 - 3, 6)], b)
    p.line([q(t, .7) for t in (48, 40, 32, 24, 16)], 'p')
    p.line([q(t, -.3) for t in (49, 40, 32, 24, 12)], 't')
    shaft = Part(cv, name, edge='o')
    shaft.fill([q(15, -.9), q(15, .9), q(6, 1.3), q(6, -1.3)], 'q')
    shaft.tone([q(15, -.9), q(15, 0), q(6, 0), q(6, -1.3)], 's')
    nib = Part(cv, name, edge='o')
    nib.fill([q(7.4, -1.7), q(7.4, 1.7), q(3.4, 1.9), q(-.4, .3), q(-.4, -.3), q(3.4, -1.9)], '2')
    nib.tone([q(7.4, -1.7), q(7.4, -.2), q(1.2, -.2), q(3.4, -1.9)], '4')
    nib.tone([q(2.2, -1.1), q(2.2, 1.1), q(-.4, .3), q(-.4, -.3)], 'a')
    return [p, shaft, nib]


QUILL = [[(22, 7), (26, 9), (30, 6), (26, 3)], [(40, 13), (36, 14)], [(2, -8), (6, -10)], [(76, 8), (128, 9), (196, 7), (300, 6)], [(6, 4), (1, 0)]]


def quill(row, i):
    tilt, bend = QUILL[row][i]
    if row == 3:                                    # struck, it tumbles round its middle
        a = math.radians(90 - tilt)
        cv = room(96, 72, 40, 58)
        return cell(cv, feather(cv, tilt, bend, at=(-24 * math.cos(a) + 2, 22 - 24 * math.sin(a))), cut=True)
    cv = room(96, 72, 40, 58)
    return cell(cv, feather(cv, tilt, bend))


# ---- ink
def drop(i):
    cv = room(44, 40, 22, 30)
    if i < 3:                                       # it falls
        p = Part(cv, 'drop', edge='o')
        long = (7, 9, 11)[i]
        p.fill(curve([(0, long, True), (2.6, 3, False), (2, -.6, False), (-2, -.6, False), (-2.6, 3, False)]), 'a')
        p.tone(curve([(0, long - 1, True), (1.4, 3, False), (.4, .8, False), (-1.4, 3, False)]), 'c')
        p.stamp(['f', 'e'], -1, 4)
        return cell(cv, [p], least=())
    parts = []
    if i < 8:                                       # it bursts: a crown of it, that falls apart
        k = i - 3
        r, high = ((7, 5), (11, 12), (14, 13), (16, 8), (17, 3))[k]
        back, front = Part(cv, 'far', edge='o'), Part(cv, 'near', edge='o')
        for n in range(9):
            a = TAU * (n + .3) / 9
            x, z = r * math.cos(a), r * .46 * math.sin(a)
            tall = high * (.72 + .5 * mess(n, 3)) * (1 if k < 3 else .8)
            lean = 1.2 * math.cos(a) * (k + 1)
            p = back if z > 0 else front
            if k < 4:
                p.fill(ribbon([(x, z), (x + lean * .4, z + tall * .55), (x + lean, z + tall)], [4.8 - .5 * k, 2.6, .8]), 'b' if z > 0 else 'a')
            if k and (n + k) % 2:                   # its beads come off
                q = Part(cv, 'bead', edge='o')
                up = (0, 3, 6, 5, 2)[k]
                q.fill(oval(1.6, 1.6, x + lean * 1.3, z + tall + up, 8), 'b')
                q.stamp(['e'], x + lean * 1.3 - 1, z + tall + up + 1)
                parts.append(q)
        if k < 4:
            ring = Part(cv, 'ring', edge='o')
            ring.fill(oval(r + 2.4, (r + 2.4) * .46, 0, 0), 'a')
            ring.tone(oval(r - 1, (r - 1) * .4, 0, .4), 'b')
            parts = [back, ring, *parts, front] if k < 2 else [ring, back, *parts, front]
            front.stamp(['ee', 'f.'], -r * .6, 2 + high * .3)
        return cell(cv, parts, least=(), cut=True)
    k = i - 8                                       # flecks
    p = Part(cv, 'flecks', edge=None)
    for n in range(7):
        a = TAU * (n + mess(n, 5)) / 7
        r = (4, 8, 12, 15)[k] * (.7 + .5 * mess(n, 6))
        p.stamp([['ab', 'aa'], ['aa', 'ab'], ['a', 'a'], ['a']][min(3, k + n % 2)], r * math.cos(a), 6 + r * .8 * math.sin(a) + (0, 3, 3, 0)[k])
    return cell(cv, [p], least=())


PUFFS = (20, 14, 7), (36, 15, 9), (47, 12.5, 10), (53, 9, 12), (57, 5.6, 14), (59, 3, 17)                                  # how far out it is, how thick, how high


def dust(i):
    """One ragged cloud rolls out over the ground from where its hands met, tears, and thins out; and scraps of paper fly up out of the middle."""
    cv, parts = room(160, 100, 80, 62), []
    if i < 6:
        out_, big, up = PUFFS[i]
        lumps = []
        for n in range(38):                         # large ones and small ones by turns, so that its edge is torn and no string of pearls
            a = TAU * (n + .8 * mess(n, 42)) / 38
            far = max(0.0, math.sin(a))
            b = big * ((.95 if n % 2 else .56) + .5 * (mess(n, 44) - .5))
            if mess(n, 45) < (0, 0, .06, .3, .5, .62)[i]:
                continue
            r = out_ * (.86 + .26 * mess(n, 43))
            lumps.append((r * math.cos(a), r * .5 * math.sin(a) + up * (.25 + .5 * mess(n, 46) + .6 * far), b))
        for near_, name in ((False, 'far'), (True, 'near')):
            p = Part(cv, name, edge='p' if i < 5 else None, crease=False)
            mine = [q for q in lumps if (q[1] < up * .6) == near_]
            for x, z, b in mine:
                p.fill(oval(b * 1.15, b * .82, x, z, 14), 'q')
            for x, z, b in mine:
                if b > 2.4:
                    p.tone(oval(b * .95, b * .56, x - .2 * b, z + .26 * b, 12), 'r')
            for n, (x, z, b) in enumerate(mine):
                if b > 4.4 and n % 3 != 1:
                    p.tone(oval(b * .62, b * .3, x - .3 * b, z + .5 * b, 10), 's')
            parts.append(p)
        if i < 2:                                   # and through the middle of it one sees that it was squeezed out there
            p = Part(cv, 'burst', edge=None)
            for n in range(13):
                a = TAU * (n + .3 * mess(n, 41)) / 13
                r0, r1 = (3, 22)[i], (28, 47)[i]
                p.fill(ribbon([(r0 * math.cos(a), 6 + r0 * .5 * math.sin(a)), (r1 * math.cos(a), 6 + r1 * .5 * math.sin(a))], [4 - i, .8]), 't')
            parts.insert(1, p)
    p = Part(cv, 'scraps', edge='o' if i < 5 else None)
    for n in range(16):
        a, t = TAU * (n + .7 * mess(n, 47)) / 16, (i + .7) / 7
        r = (12 + 46 * t ** .7) * (.4 + .7 * mess(n, 48))
        x, z = r * math.cos(a), r * .4 * math.sin(a) + 46 * t * (1.25 - t) * (.5 + .8 * mess(n, 49)) + 2
        p.stamp((['.tts', 'tvs.', 'ss..'], ['tts', 'tvs', 'sss'], ['ts.', 'tvs', '.ss'], ['tttt', 'svvs'])[(n + i) % 4] if i < 5 else ['ts', 's.'] if i < 6 else ['s'], x - 1, z + 1)
    return cell(cv, [*parts, p], least=())


SIZES = (13, 6.2), (20, 9.6), (28, 13.2), (42, 20), (62, 29.5)


def shore(rx, ry, seed, n=30):
    """The edge of a blot: it has run out in round tongues, no two alike."""
    pts = []
    more = rx > 30                                  # (a big one has more of them)
    for k in range(n + 14 * more):
        a = TAU * k / (n + 14 * more)
        r = .9 + (.045 if more else .085) * math.sin(3 * a + seed) + .06 * math.sin(5 * a + seed * 2.1) + .045 * math.sin(8 * a + seed * 1.3) + .035 * more * math.sin(13 * a + seed * .7)
        pts.append((rx * r * math.cos(a), ry * r * math.sin(a), False))
    return curve(pts)


def blot(kind, i):
    rx, ry = SIZES[kind]
    cv = room(144, 76, 72, 38)
    p = Part(cv, 'blot', edge='o' if i < 2 else None, crease=False)
    line = shore(rx, ry, (1, 3, 5, 16.4, 22.3)[kind])
    p.fill(line, 'abab5'[i] if i != 2 else 'b')
    if i < 2:                                       # wet: the light lies in it
        s = .9 if i else 1
        p.tone(curve([(-rx * .74, ry * .1, False), (-rx * .5, ry * .62, False), (rx * .1, ry * .74, False), (-rx * .2, ry * .46, False), (-rx * .52, ry * .3, False)]), 'c')
        p.tone(curve([(-rx * .6, ry * .24, False), (-rx * .42, ry * .54, False), (-rx * .1 * s, ry * .62, False), (-rx * .34, ry * .42, False)]), 'e')
        p.stamp(['gg', 'f.'] if kind < 3 else ['.ggg', 'ggf.', 'f...'], -rx * .44 + 2 * i, ry * .5)
        p.stamp(['d'], rx * .5 - i, -ry * .3)
        p.stamp(['dd'], rx * .3, -ry * .56)
        if kind > 2:
            for n, (u, v, w) in enumerate(((.42, .34, 7), (.62, -.1, 5), (-.1, -.62, 9), (.18, -.7, 6), (-.62, -.42, 5))):
                p.stamp(['c' * w, '.' + 'd' * (w - 3)], rx * u + i, ry * v)
    count = (5, 7, 9, 14, 19)[kind]
    for n in range(count):                          # what has spattered round it
        a = TAU * (n + .8 * mess(n, kind, 11)) / count
        x, z = (rx + 3 + (3 if kind < 3 else 6) * mess(n, kind, 12)) * math.cos(a), (ry + 2 + (2 if kind < 3 else 4) * mess(n, kind, 13)) * math.sin(a)
        p.stamp(([['aa', 'aa'], ['a'], ['aa']] if kind < 3 else [['.aa.', 'aaaa', '.aa.'], ['aa', 'aa'], ['aaa', 'aaa']])[n % 3] if i < 3 else [['5']], x, z)
    im = cell(cv, [p], least=())
    if i >= 3:                                      # it has gone into the ground: a stain, and then only its rim
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                if px[x, y][3] and ((x + y) % 2 if i == 3 else (x + y) % 2 or (x // 2 + y) % 3):
                    px[x, y] = (0, 0, 0, 0)
    return im


# ---- its hands on the page
SPLATS = 42, 86                                     # px over the ground, all round


def splat(k, i):
    """Ink under a finger, or under the flat of a hand: a crown of it opens, falls outwards, and reaches the ring's edge in tongues with round heads; they tear off."""
    big, n = SPLATS[k], (13, 22)[k]
    cv = room(2 * big + 28, big + 58, big + 14, big // 2 + 44)
    far, near_, flat_, beads = Part(cv, 'far', edge='o'), Part(cv, 'near', edge='o'), Part(cv, 'flat', edge='o'), Part(cv, 'beads', edge='o')
    out_ = (.5, .84, 1, 1, 1, 1, 1)[i]              # so far it has come,
    high = ((13, 21), (12, 20), (3, 5), (0, 0), (0, 0), (0, 0), (0, 0))[i][k]                                               # and so high its rim stands
    if i < 4:
        heart = big * (.3, .46, .56, .42)[i]
        flat_.fill(shore(heart, heart * .5, 16.4 + 6 * k), 'a')
        flat_.tone([(x * .8, z * .74 + 1) for x, z in shore(heart, heart * .5, 16.4 + 6 * k)], 'b')
        flat_.tone([(x * .62, z * .5 - .5) for x, z in shore(heart, heart * .5, 16.4 + 6 * k)], 'a')
    for q in range(n):
        a = TAU * (q + .55 * mess(q, k, 61)) / n
        long = big * out_ * (.8 + .2 * mess(q, k, 62))
        c, s = math.cos(a), math.sin(a)
        head = (4.6, 7.4)[k] * (.6 + .7 * mess(q, k, 63)) * (.8, 1, 1.05, .95, .7, .45, 0)[i]
        neck = (.95, .7, .5, .26, 0, 0, 0)[i]

        def at(r, w=0.0, up=0.0):                   # out along it, across it, and up: seen at a slant
            return r * c - w * s, (r * s + w * c) * .5 + up
        tip = long - head
        if neck:
            m = 7
            left, right = [], []
            for j in range(m + 1):
                t = j / m
                r = tip * (.3 + .7 * t)
                w = head * (1.25 * (1 - t) ** 1.6 + neck * .75) + .9
                lift = high * t ** 2 * (1.15 - .5 * mess(q, 64))
                left.append((*at(r, w, lift), False))
                right.append((*at(r, -w, lift), False))
            p = (far if s > 0 else near_) if high > 6 else flat_
            p.fill(curve(left + right[::-1]), 'b' if s > 0 and high > 6 else 'a')
        if head > 1:
            lift = high * (1.15 - .5 * mess(q, 64)) if neck else 0
            p = (far if s > 0 else near_) if high > 6 else flat_
            x, z = at(tip, 0, lift)
            p.fill(oval(head, head * (.62 if high < 6 else .8), x, z, 12), 'a')
            if head > 2.6:
                p.tone(oval(head * .5, head * .26, x - head * .25, z + head * .26, 8), 'c')
                p.stamp(['g'] if head < 4 else ['gf'], x - head * .4, z + head * .36)
        if 1 <= i < 6 and q % 2 == (0 if k else 1):  # and what flies on beyond it, and comes down at the edge
            t = (i - 1) / 4
            r, z = long * (.92 + .12 * t), (10 + 9 * k) * 4 * t * (1 - t) + 3 * (1 - t)
            x, z0 = at(r + 3)
            b = (2.2 + .8 * k) * (1 - .45 * t)
            beads.fill(oval(b, b * .9, x, z0 + z, 8), 'a')
            beads.stamp(['e'], x - 1, z0 + z + 1)
    if i < 2:                                       # where it struck
        p = Part(cv, 'hit', edge=None)
        for q in range(9 + 4 * k):
            a = TAU * (q + .4 * mess(q, 66)) / (9 + 4 * k)
            if math.sin(a) < .06:                   # (on the near side its own wall stands before it)
                continue
            r0, r1 = big * (.06, .3)[i], big * (.34, .52)[i] * (.7 + .5 * mess(q, 67))
            p.fill(ribbon([(r0 * math.cos(a), r0 * .5 * math.sin(a) + 1), (r1 * math.cos(a), r1 * .5 * math.sin(a) + 2 + 3 * i)], [(3, 1.8)[i], .7]), 'g' if q % 2 else 'e')
        return cell(cv, [flat_, far, p, near_, beads], least=(), cut=True)
    return cell(cv, [far, flat_, near_, beads], least=(), cut=True)


LONG = (112, 56), (112, -56), (124, 0)              # from the middle of a stroke to its end, on the screen
HALF = 26                                           # and half as wide it is, over the ground
HAIR = 2.2                                          # px: one hair of the brush


def stroke(kind, i):
    """Struck out, with a brush as broad as somebody's shoulders: it sets on round and full, its hairs draw their lines, run dry one after another, and part."""
    ex, ey = LONG[kind]
    slope = ey / ex
    tall = HALF * .5 * (math.sqrt(2) if ey else 1)  # up and down from its middle line
    w, h = 2 * ex + 24, 2 * abs(ey) + 2 * near(tall) + 14
    im = Image.new('RGBA', (w, h))
    cx, cy = w // 2, h // 2
    hairs = int(2 * tall / HAIR)

    def even(n, u, seed):                           # a number from 0 to 1 that changes slowly along a hair
        j = math.floor(u)
        k = u - j
        k *= k * (3 - 2 * k)
        return mess(n, j + 40, seed) * (1 - k) + mess(n, j + 41, seed) * k

    def ink(x, y):
        """Whether there is any here, and which hair drew it."""
        u = (x + .5 - cx) / ex
        v = ((y + .5 - cy) - slope * (x + .5 - cx)) / tall + .05 * math.sin(3.1 * u + kind * 2)
        if abs(v) >= 1:
            return None
        n = int((v + 1) / 2 * hairs)
        edge = abs(v) ** 3
        since = -1 + .1 * abs(v) ** 2.6 + .012 * mess(n, kind, 71)                                                         # round where it sets on,
        till = 1 - .3 * mess(n // 3, kind, 72) - .2 * mess(n, kind, 73) - .1 * edge                                        # torn where it lets go
        if not since < u < till:
            return None
        if u > .05 and .55 * even(n, u * 5.2, kind + 75) + .45 * even(n // 3, u * 3.1, kind + 76) < (u - .05) * .56:      # they run dry, one here and one there
            return None
        return n, u, v
    for y in range(h):
        for x in range(w):
            q = ink(x, y)
            if q is None:
                if i < 2 and any(ink(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    put(im, x, y, 'o')
                continue
            n, u, v = q
            if i == 0 or i == 1:
                line = mess(n, kind, 77)
                ch = 'a'
                if line < .34:                      # the light lies along some of its hairs
                    seg = int((u + 1) * 9 + 5 * line + .22 * i)
                    ch = 'b' if mess(n, seg, 78) < .72 else 'c'
                if -.74 < v < -.5:
                    seg = int((u + 1) * 7 + .3 * i)
                    ch = 'c' if mess(seg, kind, 79) < .8 else 'b'
                    if -.68 < v < -.58 and mess(seg, kind, 80) < .62 and .15 < ((u + 1) * 7 + .3 * i) % 1 < .75:
                        ch = 'e' if mess(seg, 81) < .7 else 'f'
                put(im, x, y, ch)
            elif i == 2:
                put(im, x, y, 'b')
            elif (x + y) % 2 == 0 and (i == 3 or (x // 2 + y) % 3 == 0):
                put(im, x, y, 'b' if i == 3 else '5')
    if i < 2:                                       # hard lights on it, where it is thickest
        for k in range(7):
            u = -.86 + .26 * k + .05 * mess(k, kind, 82) + .012 * i
            x, y = cx + u * ex, cy + slope * u * ex - tall * .62
            if ink(near(x), near(y)) and ink(near(x) + 3, near(y) + 1):
                stamp(im, ['.gg', 'gf.'] if k % 2 else ['ggg', 'f..'], near(x), near(y))
    return im


def print_(row, i):
    """A boot's: its sole and its heel, turned sixteen ways, seen from above at a slant."""
    im = Image.new('RGBA', (17, 13))
    side_, state = (-1 if row % 2 == 0 else 1), row // 2
    a = TAU * i / 16
    c, s = math.cos(a), math.sin(a)
    for y in range(13):
        for x in range(17):
            p, q = x - 8, (y - 6) * 2                # (back onto the ground)
            along, across = p * c + q * s, -p * s + q * c
            toe = ((along - 1.8) / 4.5) ** 2 + ((across - .4 * side_) / 3.1) ** 2 < 1
            heel = ((along + 5.2) / 2.3) ** 2 + (across / 2.7) ** 2 < 1
            if toe or heel:
                if state == 0:
                    put(im, x, y, 'c' if toe and abs(along - 2) < 1.4 and abs(across) < 1.4 else 'a')
                elif state == 1:
                    put(im, x, y, 'b')
                elif (x + y) % 2:                   # it has been read: there is hardly anything left of it
                    put(im, x, y, '5')
    return im


# the hand it writes: a round one, as they wrote for a thousand years. Two rows over the line for the long ones, two under it for the tails
HAND = {
    'a': ['.##.', '...#', '.###', '#..#', '.###'], 'b': ['#...', '#...', '###.', '#..#', '#..#', '#..#', '###.'], 'c': ['.##', '#..', '#..', '#..', '.##'], 'd': ['...#', '...#', '.###', '#..#', '#..#', '#..#', '.###'],
    'e': ['.##.', '#..#', '####', '#...', '.###'], 'f': ['.##', '#..', '###', '#..', '#..', '#..', '#..'], 'g': ['.###', '#..#', '#..#', '.###', '...#', '...#', '.##.'], 'h': ['#...', '#...', '###.', '#..#', '#..#', '#..#', '#..#'],
    'i': ['#', '.', '#', '#', '#', '#', '#'], 'j': ['.#', '..', '.#', '.#', '.#', '.#', '.#', '#.'], 'k': ['#...', '#...', '#..#', '#.#.', '##..', '#.#.', '#..#'], 'l': ['#.', '#.', '#.', '#.', '#.', '#.', '.#'],
    'm': ['##.#.', '#.#.#', '#.#.#', '#.#.#', '#.#.#'], 'n': ['###.', '#..#', '#..#', '#..#', '#..#'], 'o': ['.##.', '#..#', '#..#', '#..#', '.##.'], 'p': ['###.', '#..#', '#..#', '#..#', '###.', '#...', '#...'],
    'q': ['.###', '#..#', '#..#', '#..#', '.###', '...#', '...#'], 'r': ['#.##', '##..', '#...', '#...', '#...'], 's': ['.###', '#...', '.##.', '...#', '###.'], 't': ['.#.', '.#.', '###', '.#.', '.#.', '.#.', '..#'],
    'u': ['#..#', '#..#', '#..#', '#..#', '.###'], 'v': ['#..#', '#..#', '#..#', '.##.', '.##.'], 'w': ['#.#.#', '#.#.#', '#.#.#', '#.#.#', '.#.#.'], 'x': ['#..#', '.##.', '.##.', '.##.', '#..#'], 'y': ['#..#', '#..#', '#..#', '.###', '...#', '.##.'],
    'z': ['####', '..#.', '.#..', '#...', '####'], '.': ['#'], ',': ['.#', '.#', '#.'], "'": ['#', '#'], '?': ['##.', '..#', '.#.', '...', '.#.']}
TALLS, TAILS = 'bdfhiklt', 'gjpqy'
ORDER = 'abcdefghijklmnopqrstuvwxyz.,\'?'


def script(row, i):
    c = ORDER[i]
    lines = HAND[c]
    im = Image.new('RGBA', (7, 11))
    y = {'.': 7, ',': 6, "'": 1, '?': 3}.get(c, 1 if c in TALLS or c == 'j' else 3)
    for j, line in enumerate(lines):
        for k, ch in enumerate(line):
            if ch == '#':
                put(im, 1 + k, y + j, ('a' if j + k < 3 or (j + k) % 3 else 'c') if row == 0 else '5' if (j + k + i) % 4 else '6')
    return im


# ---- loose pages
def leaf(i):
    """It flutters: from the one side to the other, and shows its back as it turns over."""
    cv = room(22, 18, 11, 9)
    p = Part(cv, 'leaf', edge='o')
    if i < 8:
        a = TAU * i / 8
        wide = 6.4 * abs(math.cos(a)) + 1.2
        lean = 2.6 * math.sin(a * 2)
        back = 2 <= i < 6
        q = [(-wide, 3.6 - lean), (wide, 4.6 + lean), (wide - .6, -3.8 + lean), (-wide - .4, -4.4 - lean)]
        p.fill(q, 'r' if back else 's')
        p.tone([q[0], ((q[0][0] + q[1][0]) / 2, q[0][1]), ((q[2][0] + q[3][0]) / 2, q[3][1]), q[3]], 's' if back else 't')
        if not back and wide > 3:
            for z in (2, -1):
                p.line([(-wide + 1.6, z - lean * .5), (wide - 2, z + lean * .4)], 'v')
    elif i < 12:                                    # it lies there
        k = i - 8
        turn = (.2, -.5, .9, -1.2)[k]
        c, s = math.cos(turn), math.sin(turn)
        q = [(x * c - y * s, (x * s + y * c) * .56) for x, y in ((-6.4, 5), (4 if k % 2 else 6.4, 5), (6.4, 3 if k % 2 else 5), (6.4, -5), (-6.4, -5))]
        p.fill(q, 's')
        p.tone([q[0], q[1], q[3]], 't')
        for z in (2.2, -.6):
            p.line([((-4 * c - z * s), (-4 * s + z * c) * .56), ((3.6 * c - z * s), (3.6 * s + z * c) * .56)], 'v')
    else:                                           # it stands up on its edge
        k = i - 12
        h = (5, 9)[k]
        p.fill([(-6, -4), (6, -3), (6.4 - k, h - 3), (-5.6 + k, h - 4)], 's')
        p.tone([(-6, -4), (0, -3.6), (-5.6 + k, h - 4)], 't')
        p.line([(-3.4, -4 + h * .5), (3.4, -3.2 + h * .5)], 'v')
    return cell(cv, [p], least=())


def dart(i):
    """Edge on, and fast: one can shave with it."""
    im = Image.new('RGBA', (23, 23))
    a = TAU * i / 16
    c, s = math.cos(a), math.sin(a)
    for y in range(23):
        for x in range(23):
            p, q = x - 11, y - 11
            along, across = p * c + q * s, -p * s + q * c
            if abs(along) < 10.6:
                w = 1.5 * min(1, (10.6 - along) / 6, (10.6 + along) / 3)
                if abs(across) < w + 1:
                    put(im, x, y, 'o' if abs(across) > w else 't' if across * (1 if c > 0 or c == 0 and s < 0 else -1) < .3 else 's')
    return im


# ---- from the margin
WHORL = 17.0                                        # px: the shell, from its middle to its rim
DRAWS, STANDS, CRAWLS, TUCKS, ROLLS, LIES, BURSTS = 0, 4, 6, 12, 14, 22, 25                                                # where its drawings begin


def shell(cv, x0, z0, turn, pale=False, tilt=0.0, name='shell'):
    """Red chalk, wound up twice and a half, with ink for its line. turn: how far it has rolled: the winding goes round, the light doesn't."""
    r = WHORL
    p = Part(cv, name, edge='o')
    rim = [(x0 + r * (1 + .025 * math.cos(2 * a + turn)) * math.cos(a), z0 + r * (1 + .025 * math.cos(2 * a + turn)) * math.sin(a) * (1 - tilt)) for a in (TAU * k / 28 for k in range(28))]
    p.fill(rim, 'r' if pale else 'Y')
    if pale:
        return p, [(x0 + (1 - t) * (r - 1) * math.cos(TAU * 2.4 * t + turn), z0 + (1 - t) * (r - 1) * math.sin(TAU * 2.4 * t + turn) * (1 - tilt)) for t in (k / 46 for k in range(45))]
    up = 1 - tilt
    p.tone(curve([(x0 - r * .86, z0 + 1 * up, False), (x0 - r * .62, z0 + r * .62 * up, False), (x0 - r * .02, z0 + r * .88 * up, False), (x0 + r * .3, z0 + r * .74 * up, False), (x0 - r * .12, z0 + r * .5 * up, False), (x0 - r * .5, z0 + r * .12 * up, False)]), 'Z')
    p.tone(curve([(x0 + r * .94, z0 + r * .16 * up, False), (x0 + r * .72, z0 - r * .6 * up, False), (x0 + r * .1, z0 - r * .95 * up, False), (x0 - r * .5, z0 - r * .8 * up, False), (x0 + r * .06, z0 - r * .62 * up, False), (x0 + r * .52, z0 - r * .22 * up, False)]), 'X')
    for k in range(13):                             # the ridges that it has grown by
        t = .03 + .052 * k
        a = TAU * 2.4 * t + turn - .26
        r0, r1 = (1 - t) * (r - 1.4), max(2.0, (1 - t - 1 / 2.4) * (r - 1.4))
        if r0 - r1 > 3.4:
            n = 5
            ridge = [(x0 + (r1 + 1.6 + (r0 - r1 - 2.4) * j / n) * math.cos(a + .16 * math.sin(math.pi * j / n)), z0 + (r1 + 1.6 + (r0 - r1 - 2.4) * j / n) * math.sin(a + .16 * math.sin(math.pi * j / n)) * up) for j in range(n + 1)]
            lit = math.cos(a) * -.6 + math.sin(a) * .8 > .15
            p.line(ridge, 'Y' if lit else 'X')
    line = [(x0 + (1 - t) * (r - 1) * math.cos(TAU * 2.4 * t + turn), z0 + (1 - t) * (r - 1) * math.sin(TAU * 2.4 * t + turn) * up) for t in (k / 60 for k in range(59))]
    p.line(line, 'a')
    p.stamp(['.tt', 'tZ.'], x0 - r * .52, z0 + r * .66 * up)
    return p, line


def snail(row, i):
    """A snail out of a book of hours: parchment, an ink outline, a shell in red chalk, and as big as a calf. Knights have fought them in the margins for seven hundred years, and lost."""
    if row == 2:
        return end_on(i)
    s = 1 if row == 0 else -1
    cv = room(88, 60, 44, 50)

    def m(pts):
        return [(x * s, z, *r) for x, z, *r in pts]

    def eyes(parts, at, tips, back=False):
        p = Part(cv, 'horns', edge=None)
        for (x0, z0), (x1, z1) in zip(at, tips):
            n = max(2, int(math.dist((x0, z0), (x1, z1)) * 1.4))
            for q in range(n + 1):
                t = q / n
                x, z = (x0 + (x1 - x0) * t + 1.2 * math.sin(math.pi * t)) * s, z0 + (z1 - z0) * t
                p.stamp(['oto'] if t < .82 else ['o.o'], x - 1, z)
            p.stamp(['.oo.', 'ogao', 'oaao', '.oo.'] if s > 0 else ['.oo.', 'oago', 'oaao', '.oo.'], x1 * s - 1.5, z1 + 2)
        parts.append(p)
    if i >= BURSTS:                                 # it bursts, and was only ink
        n = i - BURSTS
        parts = []
        for q in range(15):
            a = TAU * (q + .5 * mess(q, 21)) / 15
            r = (10, 20, 28, 33)[n] * (.66 + .44 * mess(q, 22))
            x, z = r * math.cos(a), max(-3, 16 + r * .8 * math.sin(a) - (0, 0, 5, 14)[n])
            p = Part(cv, f'bit {q}', edge='o')
            size = (7, 5.6, 4, 2.6)[n]
            if q % 3 == 0:
                p.fill([(x - size, z), (x - size * .2, z + size), (x + size * .8, z + size * .7), (x + size, z - size * .5), (x, z - size * .7)], 'Y')
                p.tone([(x - size, z), (x - size * .2, z + size), (x + size * .3, z + size * .6), (x - size * .2, z)], 'Z')
                if n < 2:
                    p.line([(x - size * .5, z - size * .2), (x + size * .2, z + size * .4)], 'a')
            else:
                b = size * (.55 + .4 * mess(q, 23))
                p.fill(oval(b, b, x, z, 10), 'a')
                p.stamp(['ge'] if n < 2 else ['e'], x - b * .4, z + b * .5)
            parts.append(p)
        if n < 2:
            p = Part(cv, 'burst', edge='o')
            p.fill([((9 + 14 * (q % 2)) * (1 + .4 * n) * math.cos(TAU * q / 18), 16 + (7 + 9 * (q % 2)) * (1 + .3 * n) * math.sin(TAU * q / 18)) for q in range(18)], 'a')
            p.tone(oval(8, 6, -2, 18), 'c')
            p.tone(oval(4, 3, -3, 19), 'e')
            parts.insert(0, p)
        return cell(cv, parts, least=(), cut=True)
    parts = []
    drawn_ = i < STANDS                             # it is being drawn: only its lines, and no colour yet
    if ROLLS <= i < LIES:                           # it rolls: only the winding goes round, and it throws up ink behind it
        k = i - ROLLS
        sh, _ = shell(cv, 0, WHORL, (-TAU * k / 8 + 1) if s > 0 else (math.pi + TAU * k / 8 - 1))
        p = Part(cv, 'spray', edge='o')
        for q in range(5):
            t = ((k * 3 + q * 5) % 8) / 8
            x, z = -(9 + 27 * t) + 2 * mess(q, 24), 3 + (30 + 12 * mess(q, 25)) * t * (1.15 - t) * 1.5
            b = (2.9, 2.2, 1.8)[q % 3] * (1 - .5 * t)
            p.fill(oval(b, b, x * s, z, 8), 'a')
            p.stamp(['e'], x * s - 1, z + 1)
        air = Part(cv, 'air', edge=None)            # and one sees how fast it goes by
        for q, (r, a0, a1) in enumerate(((WHORL + 3.4, 1.9, 2.8), (WHORL + 6.4, 2.15, 2.7), (WHORL + 3.4, .5, 1.0))):
            a0, a1 = a0 + .12 * (k % 2), a1 + .12 * (k % 2)
            air.fill(ribbon([(r * math.cos(a0 + (a1 - a0) * j / 9) * s, WHORL + r * math.sin(a0 + (a1 - a0) * j / 9)) for j in range(10)], [.6 + 1.5 * math.sin(math.pi * j / 9) for j in range(10)]), ('t', 's', 's')[q])
        return cell(cv, [air, p, sh], least=(), cut=True)
    hid = i >= LIES
    tucks = i - TUCKS if TUCKS <= i < ROLLS else -1
    k = i - CRAWLS
    crawl = 0 <= k < 6
    wave_ = math.sin(TAU * k / 6) if crawl else 0
    lift = 3.6 if i == 5 else 0
    pulled = (0, .5, .86)[tucks + 1]                # so far it has drawn itself in
    if not hid:
        up, rise = 2 * wave_, (-3, 4)[i - STANDS] if STANDS <= i < CRAWLS else 0
        x1, top = 24 - 17 * pulled, 25 - 14 * pulled + up + rise
        b = Part(cv, 'body', edge='o')
        b.fill(curve(m([(-28 - 1.6 * wave_ + 12 * pulled, .2, True), (-20 + 8 * pulled, 4.4, False), (-6, 8, False), (8, 9, False), (x1 - 9, 14 + (top - 25) * .4, False), (x1 - 7, top - 3, False), (x1 - 3, top + 1.6, False), (x1 + 3, top + .8, False), (x1 + 5.4, top - 3.6, False),
                        (x1 + 3.6, top - 8, False), (x1 + 1, 8, False), (x1 + 4 + 1.6 * wave_, .6, False), (12 * (1 - pulled), -1, False)])), 't' if not drawn_ else 'r')
        if not drawn_:
            b.tone(curve(m([(-22 + 8 * pulled, 1, False), (-4, 3.4, False), (10, 4.4, False), (x1 - 4, 8, False), (x1 + 1, 3, False), (x1 + 2, .6, False), (4, -.8, False)])), 'r')
            b.tone(curve(m([(x1 - 8, 11, False), (x1 - 6, top - 4, False), (x1 - 3.4, top - 1, False), (x1 - 3, 12, False)])), 's')
            for q in range(5 - 2 * (tucks > 0)):    # its foot goes along under it in waves
                x = -18 + 8.4 * q + 1.4 * (k % 6) + 6 * pulled
                b.stamp(['qq'], x * s - (0 if s > 0 else 1), 1.6)
            b.stamp(['a.a', '.a.'] if s < 0 else ['a.a', '.a.'], (x1 + 2.6) * s - 1, top - 4.6)                             # a mouth that has seen everything
        parts.append(b)
        if tucks < 1:
            eyes(parts, [(x1 - 2, top), (x1 + 2.6, top - .4)], [(x1 - 6 + 1.4 * wave_ + 5 * pulled, top + 12 - 7 * pulled), (x1 + 6 + 1.4 * wave_ - 2 * pulled, top + 10 - 6 * pulled)])
            horns = parts.pop()
            parts.insert(0, horns)
        else:
            eyes(parts, [(12, 6), (14, 4)], [(16, 11), (19, 8)])
    x0 = -6 + 6 * pulled if not hid else (0, -1.6, 1.2)[i - LIES]
    z0 = WHORL + (5 + lift) * (1 - pulled) if not hid else WHORL - .6
    sh, line = shell(cv, x0 * s, z0, 1.0 if s > 0 else math.pi - 1.0, pale=drawn_, tilt=0 if not hid else (.05, .02, .02)[i - LIES])
    if drawn_:
        sh.line(line, 'o')
    parts.append(sh)
    if hid:
        eyes(parts, [(12, 7), (13, 5)], [((17, 12), (15.5, 10), (17, 12))[i - LIES], ((20, 7), (18, 6), (20, 7))[i - LIES]])
    im = cell(cv, parts, least=(), cut=True)
    if drawn_:                                      # stroke by stroke
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                q = px[x, y]
                if q[3] and q[:3] == INK['r']:
                    px[x, y] = (*INK['s'], 255) if i == 3 and (x + y) % 2 else (0, 0, 0, 0)
                elif q[3] and (x - 44) * s > (-14, 4, 20, 60)[i]:
                    px[x, y] = (0, 0, 0, 0)
    return im


def end_on(i):
    """The shell from behind, as it rolls away: narrow, with its ridges going down over it."""
    cv = room(88, 60, 44, 50)
    if i >= 6:
        return cell(cv, [Part(cv, 'none', edge=None)], least=(), cut=True)
    r, w = WHORL, 9.6
    p = Part(cv, 'shell', edge='o')
    p.fill(oval(w, r, 0, r, 24), 'Y')
    p.tone(oval(w * .5, r * .8, -w * .34, r * 1.14, 20), 'Z')
    p.tone(curve([(w * .96, r, False), (w * .66, r * .36, False), (0, .6, False), (-w * .5, r * .28, False), (w * .16, r * .3, False), (w * .56, r * .7, False)]), 'X')
    for n in range(7):
        a = math.pi * (n + 1 - i / 6) / 7           # from its top (0) down to its foot
        if .12 < a < math.pi - .12:
            z, half = r + r * math.cos(a), .56 * w * math.sin(a)
            p.line([(-half + 2 * half * j / 6, z - 1.6 * math.sin(a) * (1 - (2 * j / 6 - 1) ** 2)) for j in range(7)], 'X')
    for side in (-1, 1):                            # its last winding goes round it like a tyre
        p.line([(side * .56 * w * math.sqrt(max(0, 1 - ((z - r) / (r - .6)) ** 2)), z) for z in (1 + (2 * r - 2) * j / 30 for j in range(31))], 'a')
    p.stamp(['tt', 'tZ'], -w * .5, r * 1.5)
    q = Part(cv, 'spray', edge='o')
    for n in range(4):
        t = ((i * 2 + n * 3) % 6) / 6
        q.fill(oval(2.2 * (1 - .4 * t), 2.2 * (1 - .4 * t), (-9, 8, -13, 13)[n] * (.6 + .6 * t), 2 + 24 * t * (1.1 - t), 8), 'a')
    return cell(cv, [q, p], least=(), cut=True)


MOTH = [['.HH.....HH.', 'HIIH...HIIH', 'HIJIH.HIJIH', '.HIJIGIJIH.', '..HIJGJIH..', '....GJG....', '.....G.....'], ['...........', '.HHHH.HHHH.', 'HIJIIGIIJIH', 'HIIJIGIJIIH', '.HHIJGJIHH.', '....GJG....', '.....G.....'],
        ['...........', '....GGG....', '..HIIGIIH..', '.HIJIGIJIH.', 'HIJIH.HIJIH', 'HIIH...HIIH', '.HH.....HH.'], ['...........', '.HHHH.HHHH.', 'HIIIIGIIIIH', 'HIJJIGIJJIH', '.HHIIGIIHH.', '....GGG....', '...........'],
        ['....G.G....', '....HG.....', '...HIIG....', '..HIJIG....', '..HIIJG....', '...HIIG....', '....HH.....'], ['...........', '.HHH.G.HHH.', 'HIIIHGHIIIH', 'HIJJIGIJJIH', '.HIIIGIIIH.', '..HHHGHHH..', '.....G.....']]


def moth(i):
    im = Image.new('RGBA', (11, 7))
    stamp(im, MOTH[i], 0, 0)
    return im


# ---- what is not there
def hole(row, i):
    """Eaten by moths: a hole of several bites, 40 x 22. The last one is a cut: a sword's. row 1: what is missing, all of it white."""
    im = Image.new('RGBA', (52, 32))
    bites = [[(0, 0, 13, 7.6), (-9, 2, 9, 6), (9, -2, 9, 5.6), (3, 4, 9, 5)], [(-6, -1, 11, 6.6), (7, 1, 11, 7), (-13, 2, 6, 4.4), (1, -5, 7, 4)], [(0, 1, 14, 7.4), (-10, -3, 8, 4.8), (11, 3, 7.4, 4.6), (4, -4, 8, 4.6)], []][i]

    def gone(x, y):
        p, q = x + .5 - 26, y + .5 - 16
        if i < 3:
            return any(((p - a) / (rx + .5 * math.sin(3 * math.atan2(q - b, p - a) + a))) ** 2 + ((q - b) / ry) ** 2 < 1 for a, b, rx, ry in bites)
        u = p / 20
        return abs(u) < 1 and abs(q - p * .16) < 8.4 * (1 - u * u) + .8 * math.sin(p * 1.1)
    for y in range(32):
        for x in range(52):
            if row:
                if gone(x, y):
                    im.putpixel((x, y), (255, 255, 255, 255))
            elif not gone(x, y):
                d = min((math.hypot(a, b * 1.6) for a in range(-3, 4) for b in range(-3, 4) if gone(x + a, y + b)), default=9)
                if d < 2.4:                         # its edge has curled, and is lit
                    under = gone(x, y - 1) or gone(x, y - 2)
                    put(im, x, y, ('$' if d < 1.5 else '@') if under else ('6' if d < 1.5 else '7'))
            elif y and not gone(x, y - 1) or y > 1 and not gone(x, y - 2):                       # the page throws its shadow into it
                put(im, x, y, 'o' if not gone(x, y - 1) else '0')
    return im


# ---- what it says
SPOKEN = sorted(set('WHOREADS?.')) + sorted(set('PAYSINTHEDARK') - set('WHOREADS?.'))


def word(i):
    """A letter as it says it: pale as a page, with ink round it that runs."""
    im = Image.new('RGBA', (12, 14))
    got = {(2 + x, 2 + y) for y, line in enumerate(LETTERS[SPOKEN[i]]) for x, c in enumerate(line) if c == '#'}
    for x, y in got:
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if (x + a, y + b) not in got:
                    put(im, x + a, y + b, 'o')
    for x, y in got:
        put(im, x, y, 't' if y < 5 else 's' if y < 7 else 'r')
    low = max(y for _, y in got)
    for n, x in enumerate(sorted(x for x, y in got if y == low)):
        if (n + i) % 2 == 0:                        # it runs
            put(im, x, low + 2, 'a')
            if (n + i) % 4 == 0:
                put(im, x, low + 3, 'a')
    return im


ROWS = {
    'ground': [[(ground,)]],
    'pedestal': [[(pedestal, i) for i in range(10)]],
    'quill': [[(quill, r, i) for i in range(len(row))] for r, row in enumerate(QUILL)],
    'drop': [[(drop, i) for i in range(12)]],
    'blot': [[(blot, r, i) for i in range(5)] for r in range(5)],
    'splat': [[(splat, r, i) for i in range(7)] for r in range(2)],
    'stroke': [[(stroke, r, i) for i in range(5)] for r in range(3)],
    'print': [[(print_, r, i) for i in range(16)] for r in range(6)],
    'script': [[(script, r, i) for i in range(len(ORDER))] for r in range(2)],
    'leaf': [[(leaf, i) for i in range(14)]],
    'dart': [[(dart, i) for i in range(16)]],
    'snail': [[(snail, r, i) for i in range(29)] for r in range(3)],
    'moth': [[(moth, i) for i in range(6)]],
    'dust': [[(dust, i) for i in range(7)]],
    'hole': [[(hole, r, i) for i in range(4)] for r in range(2)],
    'word': [[(word, i) for i in range(len(SPOKEN))]],
}


def drawn(job):
    fn, *args = job
    return fn(*args)


def build(names):
    with ProcessPoolExecutor() as ex:
        done = {n: [ex.submit(drawn, job) for row in ROWS[n] for job in row] for n in names}
        for n in names:
            ims = iter([f.result() for f in done[n]])
            rows = [[next(ims) for _ in row] for row in ROWS[n]]
            w, h = max(im.width for row in rows for im in row), max(im.height for row in rows for im in row)
            sheet = Image.new('RGBA', (w * max(map(len, rows)), h * len(rows)))
            for j, row in enumerate(rows):
                for i, im in enumerate(row):
                    sheet.paste(im, (i * w, j * h))
            path = out('sprites', 'enemies', f'codex-{n}.png')
            sheet.save(path)
            print('wrote', os.path.relpath(path), sheet.size, 'cells', (w, h))


if __name__ == '__main__':
    build([a for a in sys.argv[1:] if a in ROWS] or list(ROWS))
