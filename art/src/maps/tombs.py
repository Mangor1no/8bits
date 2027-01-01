"""The graves that the shades come out of ("These tombs are ugly, need changes"): a crypt with its door open, a chest of stone whose lid has been pushed across, a grave that was dug open. One knows each
of them at a glance, each stands on the ground as a house does, and the Night's light comes up out of all three."""
import math

import numpy as np

from maps import flora as F
from maps import houses as Q
from maps.kit import makers, trim
from maps.slant import IRON, WOOD, Pad, hash_

OLDSTONE = ['#2a2640', '#45475f', '#62687e', '#828a9c', '#a4adb8', '#c9d0d2', '#e4e8e0']        # stone that has stood in the rain for two hundred years
MOSS = ['#2f4030', '#47603a', '#688544', '#8fa850', '#b8c468']
SLAB = ['#35364c', '#4d5268', '#666c82', '#7f879a', '#a6aeba']                                 # a roof of stone slabs
DEEP = ['#120c20', '#1f1636', '#35265c', '#543c8a', '#8060bc', '#b294e8', '#dcc8fc', '#f4ecff']  # down there: dark, and the Night's light
EARTH = ['#2c1e28', '#4a3230', '#684638', '#875f44', '#a67c56', '#c49a70']


def sun(p, x, y, r, a, b):
    """The sun of the old faith, cut into stone: a disc and eight rays."""
    for i in range(8):
        u = i * math.tau / 8
        p.line(x + math.cos(u) * (r + 1.5), y + math.sin(u) * (r + 1.5), x + math.cos(u) * (r + 3.2), y + math.sin(u) * (r + 3.2), a)
    p.disc(x, y, r, r, a)
    p.disc(x - 0.3, y - 0.3, r - 1, r - 1, b)


def moss(p, x0, x1, y, seed=0, high=4, up=True):
    """It creeps up from a foot line, or hangs over an edge, in tongues."""
    for x in range(int(x0), int(x1)):
        n = int(hash_(x // 3, seed, 7) * (high + 1) + hash_(x, seed, 9) * 1.6)
        for d in range(n):
            p.dot(x, y - d if up else y + d, MOSS[3 if d == n - 1 and up or not up and d == 0 else 2 if d > n // 2 else 1])


def doorway(w=22, h=33):
    """An arch of stone; steps go down behind it into the light that comes up. Its door hangs inwards."""
    p = Pad(w, h)
    half = (w - 6) / 2
    inside = lambda x, y, g=0: abs(x + 0.5 - w / 2) < half + g and (y >= 3 - g + half or (x + 0.5 - w / 2) ** 2 + (y + 0.5 - 3 - half) ** 2 < (half + g) ** 2)
    for y in range(h):
        for x in range(w):
            if inside(x, y, 3):
                k = int((math.atan2(3 + half - y, x + 0.5 - w / 2) * 5) if y < 3 + half else y // 6)
                p.dot(x, y, OLDSTONE[5 if k % 2 else 4])
                if not inside(x, y - 1, 3) or not inside(x - 1, y, 3):
                    p.dot(x, y, OLDSTONE[6])
                if x + 0.5 > w / 2 + half + 1:
                    p.dot(x, y, OLDSTONE[3])
            if inside(x, y):
                t = (y - 3) / (h - 4)
                k = 0 if t < 0.34 else 1 if t < 0.5 else 2 if t < 0.62 else 3 if t < 0.74 else 4 if t < 0.84 else 5 if t < 0.93 else 6
                edge = abs(x + 0.5 - w / 2) / half
                p.dot(x, y, DEEP[max(0, k - (edge > 0.62) - (edge > 0.84))])
    for y, a in ((h - 2, 0.9), (h - 6, 0.66), (h - 9, 0.46)):                                     # the steps, each with its edge in the light
        for x in range(w):
            if abs(x + 0.5 - w / 2) < half * a and inside(x, y):
                p.dot(x, y, DEEP[7 if y == h - 2 else 6 if y == h - 6 else 5])
                if inside(x, y + 1) and y < h - 2:
                    p.dot(x, y + 1, DEEP[3])
    for y in range(3 + 4, h - 1):                                                                  # the leaf of its door, swung in: one sees it from its edge
        x0 = w / 2 - half
        for i in range(5):
            if inside(x0 + i, y) and y > 6 + i * 1.3 and y < h - 1 - i * 0.9:
                p.dot(x0 + i, y, OLDSTONE[(3, 2, 2, 1, 1)[i] - (y in (12, 13, 24, 25))])
    return p.im


def crypt(s=0):
    """A little house for the dead: walls of old stone, a roof of slabs with moss on them, a sun over its door, which stands open."""
    h = Q.House(30 + s)
    a, b = -26, 26
    h.solid(a - 3, b + 3, -9, 36, 0, 4, OLDSTONE[2], OLDSTONE[4], OLDSTONE[5], flat='s')
    for x in range(a + 6, b, 13):
        h._paint((abs(h.U - x) < 0.6) & (h.V - Q.S * -9 > 4), OLDSTONE[3])
    h.solid(-13, 13, -17, -9, 0, 2, OLDSTONE[2], OLDSTONE[4], OLDSTONE[5], flat='s')
    h.wall(a, b, 4, 36, 'stone', plinth=False)
    h.gable(a, b, 40, 24, 36, SLAB, 'stone', over=5, front=5, rear=3)
    for x0, x1 in ((a - 1, a + 7), (b - 7, b + 1)):                                                # a pillar at both its corners
        h.solid(x0, x1, -4, 0, 4, 38, OLDSTONE[3], OLDSTONE[4], None)
        for u, k in ((0, 4), (1, 5), (2, 4), (6, 2), (7, 2)):
            h._paint((h.U > x0 + u) & (h.U < x0 + u + 1), OLDSTONE[k])
        for z0, z1 in ((4, 8), (34, 38)):
            h.solid(x0 - 1, x1 + 1, -5, 0, z0, z1, OLDSTONE[3], OLDSTONE[5], OLDSTONE[5])
    h.at(0).pic(doorway(), -11, 4, 'door', back=0.4)
    e = Pad(13, 13)
    sun(e, 6, 6, 3, '#e0b458', '#f8dc8c')
    h.at(0).pic(e.im, -6.5, 39, 'sun', back=0.3)
    im = h.done()['im']
    roofs = im.roofs
    p = Pad(im.width, im.height)
    p.im.alpha_composite(im)
    a_ = np.array(p.im)
    on = a_[..., 3] > 0
    r = np.random.default_rng(s)
    for x in range(im.width):                                                                     # moss lies on the slabs where they are dampest, towards the eaves, and hangs over them
        ys = np.nonzero(roofs[:, x])[0]
        if not len(ys):
            continue
        u = abs(x - im.width / 2) / (im.width / 2)
        n = int((u - 0.42) * 22 * (0.5 + hash_(x // 4, s, 3)) + hash_(x, s, 5) * 2)
        for d in range(max(0, n)):
            y = ys[-1] - 1 - d
            if on[y, x] and roofs[y, x] and hash_(x // 2, y // 2, s) > 0.16:
                p.dot(x, y, MOSS[3 if d >= n - 1 else 2 if hash_(x // 3, y // 2, 4) > 0.45 else 1])
    for x0, y0, n, k in ((im.width - 15, im.height - 9, 26, 1), (im.width - 11, im.height - 9, 17, 2)):  # and ivy climbs one corner
        x, y = x0, y0
        for i in range(n):
            p.dot(x, y, '#3a3038')
            if i % 3 == 0:
                side = 1 if i % 2 else -1
                for dx, dy, t in ((0, 0, 2), (1, 0, 1), (0, -1, 3), (1, -1, 2), (2, 0, 1), (-1, 1, 1)):
                    p.dot(x + side * (1 + dx), y + dy, MOSS[t])
            y -= 1
            x += int(r.integers(-1, 2)) if i % 3 == 0 else 0
    moss(p, 3, 15, im.height - 2, 1 + s, 3)
    moss(p, im.width - 20, im.width - 3, im.height - 2, 4 + s, 4)
    out = p.im
    out.flat = roofs
    return trim(out)


def sarcophagus(s=0):
    """A chest of stone on a step, a row of arches carved into its side; its lid has been pushed across, and light stands in the gap."""
    p = Pad(104, 60)
    S = OLDSTONE
    x0, x1, base = 6, 70, 55
    p.box(x0, base - 17, x1, base - 4, S[4])                                                       # the step: what one sees of its top, and its front
    p.box(x0, base - 17, x1, base - 16, S[5])
    p.box(x0, base - 4, x1, base, S[2])
    p.box(x0, base - 4, x1, base - 3, S[6])
    for x in (20, 37, 55):
        p.box(x, base - 3, x + 1, base, S[1])
    c0, c1, top, foot = x0 + 5, x1 - 5, base - 35, base - 7                                         # the chest: its front runs from `top` + 10 to `foot`
    p.box(c0 - 1, foot, c1 + 1, foot + 2, S[1])                                                    # (its shade on the step)
    p.box(c0, top, c1, top + 11, S[5])
    p.box(c0, top + 11, c1, foot, S[3])
    p.box(c0, top + 11, c1, top + 13, S[5])
    p.box(c0, top + 13, c1, top + 14, S[2])
    p.box(c0, foot - 2, c1, foot, S[4])
    p.box(c0, foot - 3, c1, foot - 2, S[2])
    n = 5
    for i in range(n):                                                                             # the arches
        mid = c0 + (c1 - c0) * (i + 0.5) / n
        for y in range(top + 15, foot - 3):
            for x in range(int(mid) - 5, int(mid) + 6):
                u = (x + 0.5 - mid) / 4.2
                if abs(u) < 1 and (y > top + 18 or u * u + ((top + 19 - y) / 4.2) ** 2 < 1):
                    p.dot(x, y, S[1 if u < -0.5 or y < top + 17 else 2])
    p.box(c0 + 3, top + 2, c1 - 3, top + 10, DEEP[0])                                              # what is in it
    for x in range(c0 + 3, c1 - 3):
        for y in range(top + 2, top + 10):
            t = (y - top - 2) / 8
            k = 1 + int(t * 6.9)
            p.dot(x, y, DEEP[min(7, max(1, k - (abs(x - c0 - 14) > 9) - (abs(x - c0 - 14) > 15) * 2))])
    p.box(c0 + 3, top + 2, c1 - 3, top + 3, S[1])
    p.seal()
    q = Pad(72, 30)                                                                                # the lid: ridged like a roof, pushed across and a little round
    wide, deep = 52, 13
    for i in range(wide):
        for j in range(deep):
            y = 8 - i * 0.10 + j                                                                   # (its right end lies further back)
            x = 4 + i + (deep - 1 - j) * 0.42
            t = j / (deep - 1)
            edge = i in (0, 1) or i > wide - 3
            k = 6 if j == 0 else 5 if t < 0.44 else 6 if t < 0.54 else 4 if t < 0.9 else 5
            if edge:
                k = max(2, k - 1)
            if 4 < i < wide - 5 and (abs(t - 0.28) < 0.05 or abs(t - 0.74) < 0.05):
                k -= 1
            for e in (0, 0.5):
                p_ = (x + e, y)
                q.dot(*p_, S[k])
        for j in range(5):
            q.dot(4 + i, 8 - i * 0.10 + deep + j, S[3 if j == 0 else 2 if j < 4 else 1])
    for i, j in ((30, 1), (31, 2), (31, 3), (32, 4), (33, 5), (33, 6), (34, 7), (35, 8), (35, 9), (36, 10), (37, 11)):    # it has cracked as it fell
        q.dot(4 + i + (12 - j) * 0.42, 8 - i * 0.10 + j, S[1])
        if j % 3 == 0:
            q.dot(5 + i + (12 - j) * 0.42, 8 - i * 0.10 + j, S[6])
    q.seal()
    p.over(q.im, c0 + 17, top - 11, 3)
    r = Pad(p.w, p.h)
    r.im.alpha_composite(p.im)
    moss(r, x0 + 1, x0 + 19, base - 1, 3 + s, 5)
    moss(r, x1 - 16, x1 - 1, base - 1, 6 + s, 3)
    moss(r, c0 + 22, c0 + 32, top + 8, 9 + s, 5, False)
    return trim(r.im)


def dug(s=0):
    """A grave dug open: one looks down into it past its far side of earth; what came out lies in a heap, a spade still stands in it. And at its head the stone."""
    p = Pad(92, 76)
    S = OLDSTONE
    h = Pad(30, 36)                                                                                # the headstone, as thick as a hand is broad
    for d in range(4):
        for y in range(28):
            for x in range(22):
                u = (x + 0.5 - 11) / 11
                if abs(u) < 1 and y > 8 - math.sqrt(1 - u * u) * 8:
                    h.dot(4 + x, 4 + y - d, S[6 if d > 1 else 5] if d else S[3])
    for y in range(28):
        for x in range(22):
            u = (x + 0.5 - 11) / 11
            if abs(u) < 1 and y > 8 - math.sqrt(1 - u * u) * 8:
                rim = abs(u) > 0.78 or y > 8 - math.sqrt(max(0, 1 - (u / 0.8) ** 2)) * 6.6 - 0.2 and False
                k = 5 if u < -0.8 else 2 if u > 0.8 else 4 if hash_(x // 3, y // 3, s) > 0.2 else 3
                h.dot(4 + x, 4 + y, S[k])
    sun(h, 14.5, 12.5, 3, S[2], S[3])
    for y, a, b in ((20, 9, 21), (23, 10, 20), (26, 9, 18)):
        h.box(a, y, b, y + 1, S[2])
        h.box(a, y + 1, b, y + 2, S[5])
    moss(h, 4, 26, 31, 2 + s, 7)
    h.seal()
    p.im.alpha_composite(h.im, (12, 1))
    x0, x1, y0, y1 = 6, 48, 30, 66                                                                 # the hole
    r = np.random.default_rng(s + 3)
    def side(n):
        out, v = [], 0.0
        for y in range(y0, y1):
            v += (hash_(y // 3, n, s) - 0.5) * 1.4 - v * 0.12
            t = min(y - y0, y1 - 1 - y)
            out.append(int(round(1.5 + v + (5, 3, 2, 1, 1)[t] if t < 5 else 1.5 + v)))
        return out
    left, right = [x0 + v for v in side(1)], [x1 - v for v in side(2)]
    g = Pad(p.w, p.h)
    for y in range(y0 - 3, y1 + 4):                                                                # the trodden rim of earth round it
        i = min(max(0, y - y0), y1 - y0 - 1)
        for x in range(left[i] - 2 - int(hash_(y // 2, 7, s) * 4), right[i] + 2 + int(hash_(y // 2, 8, s) * 4)):
            g.dot(x, y, EARTH[4 if hash_(x // 3, y // 2, s) > 0.45 else 3])
    for i in range(26):                                                                            # crumbs of it all round
        u = i * 2.4
        g.disc((x0 + x1) / 2 + math.cos(u) * (x1 - x0) * (0.56 + hash_(i, 4, s) * 0.06), (y0 + y1) / 2 + math.sin(u) * (y1 - y0) * (0.56 + hash_(i, 5, s) * 0.08), 1.6 + hash_(i, 6, s) * 1.8, 1.2 + hash_(i, 7, s), EARTH[3 + i % 2])
    p.over(g.im, 0, 0, 0)
    for y in range(y0, y1):
        for x in range(left[y - y0], right[y - y0]):
            t = (y - y0) / (y1 - y0)
            if y < y0 + 16:                                                                        # its far side: turf, then layers of earth with a stone in them
                j = y - y0
                k = 1 if j < 2 else 3 if j < 6 else 2 if j < 11 else 1
                if hash_(x // 4, j // 3, s + 5) > 0.82:
                    k += 1
                if j in (6, 11) and hash_(x // 3, j, s) > 0.4:
                    k -= 1
                c = EARTH[max(0, k)]
            else:
                u, v = (x - (x0 + x1) / 2) / ((x1 - x0) / 2), (y1 + 2 - y) / (y1 - y0 - 14)              # a round light, deep down, towards us
                c = DEEP[max(0, min(7, int(7.9 - math.hypot(u * 1.05, v * 1.0) * 7.2)))]
            p.dot(x, y, c)
    for y in range(y0, y1):                                                                       # its edges: shade under the left one and the right one
        for d in range(2):
            p.dot(left[y - y0] + d, y, EARTH[0] if y < y0 + 16 else DEEP[0])
            p.dot(right[y - y0] - 1 - d, y, EARTH[0] if y < y0 + 16 else DEEP[0])
    p.box(x0 + 2, y0, x1 - 2, y0 + 1, EARTH[0])
    for x, y in ((15, 37), (33, 35), (40, 40), (22, 42)):                                          # stones in its side
        p.disc(x, y, 2, 1.4, S[2])
        p.dot(x - 1, y - 1, S[4])
    for x in range(x0 - 4, x1 + 5, 2):                                                             # the near edge: turf that hangs over, and grass at the sides
        n = int(2 + hash_(x, 2, s) * 4)
        for d in range(n):
            p.dot(x + (d > 2) * int(r.integers(-1, 2)), y1 + 3 - d, F.LEAF[2 if d < 1 else 4 if d > n - 2 else 3])
    for side_, x in ((0, x0 - 3), (1, x1 + 1)):
        for y in range(y0 + 3, y1, 6):
            for d in range(int(2 + hash_(y, side_, s) * 3)):
                p.dot(x + int(hash_(y, 5 + side_, s) * 3) + d % 2, y - d, F.LEAF[3 if d else 2])
    m = Pad(44, 34)                                                                                # the heap
    for y in range(4, 32):
        for x in range(1, 43):
            u = (x - 21.5) / 20.5
            t = (y - 4) / 27
            edge = 1 - abs(u) ** 2.1 - 0.12 * hash_(x // 4, 1, s)
            if t > 1 - edge and ((u * 0.98) ** 2 + max(0, (t - 0.72) / 0.3) ** 2) < 1:
                n = hash_(x // 3, y // 2, s + 2)
                lit = (t - (1 - edge)) * 27
                k = 4 if lit < 3 else 3 if lit < 10 + n * 4 else 2 if t < 0.86 else 1
                k += (n > 0.86) - (n < 0.14)
                m.dot(x, y, EARTH[max(1, min(5, k))])
    for x, y in ((9, 24), (19, 20), (30, 25), (25, 13), (14, 28), (35, 29), (22, 28)):              # clods
        m.disc(x, y, 2.2, 1.7, EARTH[1])
        m.disc(x - 0.4, y - 0.6, 1.6, 1.2, EARTH[4])
        m.dot(x - 1, y - 1, EARTH[5])
    m.seal()
    p.over(m.im, 46, 36, 2)
    t = Pad(16, 40)                                                                                # the spade, its blade in the earth
    t.line(9, 4, 6, 29, WOOD[3], 2)
    t.line(9, 4, 6, 29, WOOD[5], 1)
    t.box(6, 2, 13, 4, WOOD[2])
    t.box(6, 2, 13, 3, WOOD[4])
    t.box(3, 28, 10, 33, IRON[3])
    t.box(3, 28, 10, 29, IRON[5])
    t.box(8, 29, 10, 33, IRON[2])
    t.seal()
    p.over(t.im, 62, 11, 0)
    return trim(p.im)


makers(globals(), crypt='tomb', sarcophagus='tomb', dug='tomb', doorway='tomb')

# a tomb, the foot that stops one, what body it has for its shadow, and where its light comes out (from its middle, its foot; how high)
KINDS = [(crypt, (58, 18), 18, (0, 0, 8)), (dug, (78, 26), 'flat', (-16, -8, 0)), (sarcophagus, (66, 16), 15, (-22, -4, 26))]


def tomb(i=0):
    """[its picture, its foot, its shadow, its light]: one kind after the other."""
    draw, foot, form, light = KINDS[i % 3]
    return draw(i), foot, form, light

