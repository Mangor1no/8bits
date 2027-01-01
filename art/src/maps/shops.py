"""The shops of Wickhaven: whoever sells something to Lio has a house that no neighbour has ("Some of the houses are specified for selling stuff to the player (clothes/potions/weaponry/etc) so their looks need to be
different comparing to normal houses", the user, 2027-01-01). Until then a shop was a house like all others with a sign as big as a hand.

Each is known by four things, from far to near: **its shape and its roof** (a forge with a great chimney, a round tower, a roof on which flowers grow ...), **its emblem**, as big as a person (swords, a flask, a spool, a pretzel,
a flower, an egg), **its shop window** with what there is to buy, and what stands beside its door (`carts.py`, put there by `wickhaven.WARES`).

All of it is drawn with the pen of maps/slant.py and built with maps/houses.py, seen from the same 25 degrees."""
import functools
import math

import numpy as np
from PIL import Image

from maps import pieces as P
from maps.houses import BROWN, LOW, RED, S, STRAW, TEAL, TOP, House, bays, stuff
from maps.kit import makers, rgb, trim
from maps.slant import CRATE, GREY, IRON, LINE, WOOD, Pad, barrel, hash_

GOLD = ['#6e4420', '#a06a24', '#d09a34', '#f0c452', '#ffe89a']
STEEL = ['#39445c', '#66758f', '#93a4bc', '#c4d2e0', '#f4f9fc']
CRUST = ['#6e3a1e', '#a05a28', '#cc8438', '#e8ac58', '#fbd894']
GLASS = ['#5f8fa0', '#a8d0d4', '#d8f0ec', '#ffffff']
EMERALD = ['#124438', '#1d6a50', '#2f9a66', '#62c888', '#b8f4b8']
RUBY = ['#5e1228', '#96203a', '#cc3a4a', '#ec6e66', '#ffb8a0']
SKY = ['#22386e', '#345aa4', '#4c86d0', '#7cb4ec', '#c8e8ff']
AMBER = ['#7a3e14', '#b8661c', '#e8962c', '#ffc452', '#fff0a4']
ROSY = ['#6e2444', '#a43c5e', '#d4607c', '#f0929c', '#ffd0c8']
LEAFY = ['#1e3a2e', '#2e5a3a', '#4a7e42', '#76a450', '#aecb70']
CREAM = ['#8a7468', '#c4ac94', '#e6d4b4', '#f8ecd2', '#fffaee']
SLATE, PLUM = P.SLATE, P.PLUM


# ---- what hangs over the door, as big as a person: everybody knows from the other side of the square what is sold there

def stroke(p, points, ramp, wide, light=True):
    """A thick line through these points, round like a rope: dark at its edge, its light on the upper left."""
    fine = []
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) * 2))
        fine += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    fine.append(points[-1])
    for r, k, off in ((wide, 1, 0), (wide * 0.78, 2, 0.3), (wide * 0.5, 3, 0.9), (wide * 0.2, 4, 1.3)):
        if k == 4 and not light:
            continue
        for x, y in fine:
            p.disc(x - off, y - off, r, r, ramp[k])


def curve(points, n=10):
    """A smooth line through them (Catmull-Rom)."""
    got, q = [], [points[0]] + list(points) + [points[-1]]
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n):
            t = i / n
            got.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return got + [points[-1]]


def sword(p, x0, y0, x1, y1, wide=3, hilt=GOLD, grip='#7a2a30'):
    """From its pommel (x0, y0) to its tip (x1, y1)."""
    d = math.hypot(x1 - x0, y1 - y0)
    u, v = (x1 - x0) / d, (y1 - y0) / d
    a, g = d * 0.24, d * 0.30
    for i in range(int((d - g) * 3)):                                                    # the blade: a light edge, a dark one
        t = g + i / 3
        half = wide / 2 * min(1, (d - t) / (wide * 1.3) + 0.2)
        for k in range(-int(half * 3) - 1, int(half * 3) + 2):
            q = k / 3
            if abs(q) <= half:
                side = q * (1 if v < 0 or v == 0 and u > 0 else -1)
                p.dot(x0 + u * t - v * q, y0 + v * t + u * q, STEEL[4 if side < -half * 0.3 else 3 if side < half * 0.3 else 2])
    for i in range(int(a * 2)):
        t = i / 2
        for q in (-0.5, 0.5):
            p.dot(x0 + u * t - v * q, y0 + v * t + u * q, grip if int(t) % 3 else '#4a1a26')
    for k in range(-5, 6):                                                               # its cross-guard
        for q, c in ((0, hilt[3]), (1, hilt[2]), (-0.5, hilt[4])):
            p.dot(x0 + u * (a + 0.5 + q) - v * k * 0.9, y0 + v * (a + 0.5 + q) + u * k * 0.9, c)
    p.disc(x0, y0, 1.7, 1.7, hilt[2])
    p.dot(x0 - 0.5, y0 - 0.5, hilt[4])


def slanting(p, x, y, n, s, grip='#7a2a30'):
    """A sword that leans at 45 degrees, pixel by pixel, so that its edges are clean: its pommel at (x, y), `n` px long, up to the right (`s` 1) or to the left (-1)."""
    def at(u, v, c):                                                                     # u along it, v across (half pixels: every second pair is one)
        if (u + v) % 2 == 0:
            p.dot(x + s * (u + v) // 2, y - (u - v) // 2, c)
    for u in range(24, 2 * n):                                                           # the blade: light on its upper edge, a groove, dark below
        for v in range(-3, 4):
            if abs(v) <= min(3, (2 * n - u) // 2):
                at(u, v, STEEL[{-3: 4, -2: 4, -1: 3, 0: 2, 1: 3, 2: 2, 3: 1}[v]])
    for u in range(4, 20):
        for v in range(-1, 2):
            at(u, v, grip if u % 6 > 1 else '#3c1420')
    for v in range(-11, 12):
        for u, c in ((20, 2), (21, 3), (22, 4), (23, 2)):
            at(u, v, GOLD[c])
    p.disc(x, y, 2.4, 2.4, GOLD[2])
    p.disc(x - 0.5, y - 0.6, 1.2, 1.2, GOLD[4])


def shield(r=11, field=RED, star=True):
    p = Pad(int(r * 2) + 3, int(r * 2) + 3)
    c = r + 0.5
    for q, k in ((r, IRON[2]), (r - 0.8, IRON[4]), (r - 2.4, IRON[1])):
        p.disc(c, c, q, q, k)
    p.disc(c, c, r - 3, r - 3, field[2])
    p.disc(c - 0.8, c - 0.8, r - 4, r - 4, field[3])
    p.disc(c + 0.8, c + 1.0, r - 4.6, r - 4.6, field[2])
    if star:
        for i in range(-int(r) + 4, int(r) - 3):
            h = max(0, (r - 4.5 - abs(i)) * 0.28)
            for j in range(-int(h + 0.5), int(h + 0.5) + 1):
                p.dot(c + i, c + j, GOLD[3])
                p.dot(c + j, c + i, GOLD[3])
        p.disc(c, c, 2.2, 2.2, GOLD[4])
    for a in range(8):
        p.dot(c + math.cos(a * math.tau / 8 + 0.4) * (r - 1.4), c + math.sin(a * math.tau / 8 + 0.4) * (r - 1.4), IRON[5])
    return p.ink()


@functools.lru_cache(None)
def swords():
    """Two swords behind a shield: weapons and armour."""
    p = Pad(56, 54)
    for s in (1, -1):
        q = Pad(56, 54)
        slanting(q, 27 - s * 21, 47, 46, s)
        p.over(q.seal().im, 0, 0, 1)
    b = shield(10.5)
    p.over(b, 27 - b.width // 2, 24 - b.height // 2, 2)
    return trim(p.im)


@functools.lru_cache(None)
def flask(ramp=tuple(EMERALD), r=15, neck=11):
    """A round flask, corked, half full, and it bubbles: potions."""
    w, cy = r * 2 + 5, neck + 7 + r
    p, cx = Pad(w, cy + r + 3), w / 2 - 0.5
    for x in range(-4, 5):                                                               # its neck
        for y in range(7, cy - r + 4):
            p.dot(cx + x, y, GLASS[0] if abs(x) == 4 else GLASS[2] if x < -1 else GLASS[1])
    p.disc(cx, cy, r, r, GLASS[0])
    p.disc(cx, cy, r - 1, r - 1, GLASS[1])
    p.disc(cx - 1, cy - 1, r - 2.6, r - 2.6, GLASS[2])
    top = cy - 3
    for y in range(int(top), int(cy + r)):
        for x in range(-r, r + 1):
            d = math.hypot(x, y - cy)
            if d < r - 1.8:
                q = (x * 0.7 + (y - cy)) / r
                p.dot(cx + x, y, ramp[1 if d > r - 3.4 and q > 0 else 3 if q < -0.25 else 2])
    p.disc(cx, top, r - 2.6, 3, ramp[3])
    p.disc(cx, top - 0.5, r - 4, 1.8, ramp[4])
    for x, y, q in ((-5, 4, 1.8), (3, 7, 1.4), (6, 2, 1.1), (-1, 10, 1.0)):
        p.disc(cx + x, cy + y, q, q, ramp[4])
    for a in range(20):                                                                  # the light on its glass
        t = math.radians(200 + a * 3.4)
        for q in (r - 3, r - 4):
            p.dot(cx + math.cos(t) * q, cy + math.sin(t) * q, GLASS[3])
    p.box(cx - 5, 6, cx + 6, 9, GLASS[1])
    p.box(cx - 5, 6, cx + 6, 7, GLASS[3])
    p.box(cx - 3, 1, cx + 4, 6, '#a8703c')
    p.box(cx - 3, 1, cx + 4, 2, '#e0b070')
    p.box(cx + 2, 2, cx + 4, 6, '#7a4a2c')
    return p.ink()


@functools.lru_cache(None)
def spool(ramp=tuple(RUBY), r=12, high=21):
    """A spool of thread as big as a barrel, a needle stuck through it: clothes."""
    top, foot = 6 + r // 3, 6 + r // 3 + 4 + high
    p, cx = Pad(r * 2 + 6, foot + 12), r + 2
    ring = lambda t, u: CRATE[2 if u > 0.4 else 4 if u < -0.4 else 3]
    p.round(cx, foot, r, 3, ring)
    p.lid(cx, foot, r, CRATE[5])
    p.round(cx, top + 3, r * 0.76, high, lambda t, u: ramp[max(0, min(4, (3 if u < -0.5 else 2 if u < 0.45 else 1) + (1 if int(t * high) % 4 == 0 else -1 if int(t * high) % 4 == 3 else 0)))])
    p.round(cx, top, r, 3, ring)
    p.lid(cx, top, r, CRATE[5])
    p.lid(cx, top, r - 2.4, CRATE[4])
    p.lid(cx, top, 3.2, CRATE[1])
    im = p.ink()
    q = Pad(im.width + 18, im.height + 6)
    q.im.alpha_composite(im, (0, 6))
    x1, y1, x0, y0 = im.width + 8, 2, 7, im.height - 3                                       # the needle
    n = Pad(q.w, q.h)
    for i in range(160):
        t = i / 159
        half = 1.5 if t < 0.16 else 1.3 * (1 - t) + 0.4
        for k in (-1, 0, 1):
            if abs(k) <= half + 0.2:
                n.dot(x1 + (x0 - x1) * t + k * 0.8, y1 + (y0 - y1) * t + k * 0.7, STEEL[4 if k < 0 else 3 if k == 0 else 2])
    for t in (0.05, 0.08, 0.11):
        n.dot(x1 + (x0 - x1) * t, y1 + (y0 - y1) * t, LINE)
    q.over(n.seal().im, 0, 0, 2)
    for x, y in curve([(cx + r * 0.7, top + 14), (x1 - 6, top + 16), (x1 + 1, top + 9), (x1 + 2, top + 1), (x1 + 7, top - 2)], 8):          # and its thread, from the spool through its eye
        q.dot(x, y + 1, ramp[1])
        q.dot(x, y, ramp[3])
    return trim(q.im)


@functools.lru_cache(None)
def pretzel(k=1.0):
    """Golden brown, with salt: bread and buns."""
    at = lambda x, y: (25 * k + x * k, 18 * k + y * k)
    rope = curve([at(-11, 9), at(-4, 4), at(3, -2), at(9, -9), at(15, -11), at(20, -5), at(18, 3), at(11, 11), at(0, 14), at(-11, 11), at(-18, 3), at(-20, -5), at(-15, -11), at(-9, -9), at(-3, -2), at(4, 4), at(11, 9)], 8)
    p = Pad(int(50 * k) + 4, int(38 * k) + 4)
    r = 3.9 * k
    half = len(rope) // 2
    lay = Pad(p.w, p.h)
    stroke(lay, rope[:half + 4], CRUST, r)
    p.im.alpha_composite(lay.seal('#5a2c1c').im)
    lay = Pad(p.w, p.h)
    stroke(lay, rope[half - 4:], CRUST, r)
    b = lay.seal('#5a2c1c').im
    p.im.alpha_composite(b)
    lay = Pad(p.w, p.h)                                                                  # (the bottom is one piece: no line across it)
    stroke(lay, rope[half - 12:half + 12], CRUST, r)
    p.im.alpha_composite(lay.im)
    for i in range(6, len(rope) - 4, 9):
        x, y = rope[i]
        p.dot(x - 0.8 + (i % 2), y - 0.6, '#ffffff')
        p.dot(x + 0.2 + (i % 2), y + 0.4, '#c89858')
    return p.ink()


@functools.lru_cache(None)
def daisy(petal=tuple(ROSY), r=17):
    """One great flower with two leaves."""
    p, c = Pad(r * 2 + 4, r * 2 + 4), r + 1.5
    for s in (-1, 1):
        for i in range(24):
            t = i / 23
            w = 4.2 * math.sin(math.pi * (0.12 + 0.88 * t)) + 0.4
            x, y = c + s * (4 + t * (r - 3)), c + 8 + t * 6 - t * t * 4
            p.disc(x, y, 1, w, LEAFY[2])
            p.disc(x, y - w * 0.4, 1, w * 0.5, LEAFY[3])
            p.dot(x, y, LEAFY[1])
    p.seal()
    for ring, (n, out, wide, off) in enumerate(((8, r - 1.6, 5.0, 0.0), (8, r - 5.4, 4.0, 0.39))):
        for i in range(n):
            a = math.tau * i / n + off - 0.2
            q = Pad(p.w, p.h)
            for j in range(16):
                t = j / 15
                w = wide * math.sin(math.pi * (0.16 + 0.78 * t))
                q.disc(c + math.cos(a) * out * (0.28 + 0.60 * t), c - 1 + math.sin(a) * out * (0.28 + 0.60 * t), w * 0.72, w * 0.72, petal[2 + ring if math.sin(a) < 0.5 else 1 + ring])
            for j in range(10):
                t = j / 9
                q.dot(c + math.cos(a) * out * (0.5 + 0.34 * t) - 0.6, c - 1.6 + math.sin(a) * out * (0.5 + 0.34 * t), petal[4 if math.sin(a) < 0.3 else 3])
            p.im.alpha_composite(q.seal(petal[0]).im)
    p.disc(c, c - 1, 5.4, 5.2, GOLD[1])
    p.disc(c - 0.3, c - 1.5, 4.6, 4.4, GOLD[2])
    p.disc(c - 1, c - 2.4, 3, 2.6, GOLD[3])
    for x, y in ((-2, -3), (1, -4), (2, -1), (-1, 0)):
        p.dot(c + x, c - 1 + y, GOLD[4])
    return p.ink()


@functools.lru_cache(None)
def egg(wide=13, high=17, spots=tuple(TEAL)):
    """A spotted egg in its nest: pets."""
    p, cx, cy = Pad(48, 46), 23, 21
    r = np.random.default_rng(5)
    nest = ('#6e4620', '#9a6c2c', '#c0913e', '#dcb45a', '#f4d68a')
    def straws(y0, n, a, b, ramp):
        for i in range(n):
            t = r.uniform(0, math.tau)
            x, y = cx + math.cos(t) * a * r.uniform(0.82, 1.08), y0 + math.sin(t) * b * r.uniform(0.8, 1.1)
            k = 3 if math.sin(t) < -0.1 else 2
            p.line(x - 4 * math.sin(t) * 1.2, y + math.cos(t) * 1.6, x + 4 * math.sin(t) * 1.2, y - math.cos(t) * 1.6 + r.integers(-1, 2), ramp[max(0, min(4, k + int(r.integers(-1, 2))))])
    p.disc(cx, 31, 19, 9, nest[1])
    p.disc(cx, 30, 16, 6.5, nest[0])
    straws(31, 90, 17, 7.6, nest)
    e = Pad(48, 46)
    for y in range(-high, high + 1):
        t = y / high
        half = wide * math.sqrt(max(0, 1 - t * t)) * (1 + 0.16 * t)
        for x in range(-int(half), int(half) + 1):
            u = x / max(1, wide)
            k = 4 if u + t * 0.8 < -0.7 else 3 if u + t * 0.7 < 0.25 else 2 if u + t * 0.6 < 0.95 else 1
            e.dot(cx + x, cy + y, CREAM[k])
    for x, y, q in ((-6, -6, 2.6), (4, -9, 2.0), (6, -1, 3.0), (-2, 2, 2.2), (-8, 5, 1.8), (1, -4, 1.2), (3, 8, 2.2)):
        e.disc(cx + x, cy + y, q, q * 0.9, spots[3])
        e.disc(cx + x + 0.5, cy + y + 0.5, q * 0.6, q * 0.55, spots[2])
    e.seal('#5a4038')
    p.im.alpha_composite(e.im.crop((0, 0, 48, 33)))
    q = Pad(48, 46)
    p, back = q, p.im
    for i in range(70):                                                                  # its nearer edge lies before the egg
        t = r.uniform(0.08, math.pi - 0.08)
        x, y = cx + math.cos(t) * 18 * r.uniform(0.9, 1.06), 31 + math.sin(t) * 8.2 * r.uniform(0.78, 1.14)
        q.line(x - 4.4, y + r.integers(-1, 2), x + 4.4, y + r.integers(-1, 2) - math.cos(t) * 2, nest[int(r.integers(1, 5))])
    b = Pad(48, 46)
    b.im.alpha_composite(back)
    b.over(q.im, 0, 0, 0)
    return b.ink('#43281f')


# ---- what lies in the shop windows, each on the board it stands on: (picture) with its foot at its lower edge

def bottle(ramp, kind=0):
    p = Pad(15, 20)
    if kind == 0:                                                                        # round
        p.disc(6, 11, 5, 4.6, ramp[1])
        p.disc(5.6, 10.6, 4, 3.6, ramp[2])
        p.disc(4.6, 9.6, 2, 1.6, ramp[3])
        p.box(5, 3, 8, 7, GLASS[1])
        p.box(5, 1, 8, 3, '#a8703c')
        p.dot(4, 9, '#ffffff')
    elif kind == 1:                                                                      # tall
        p.box(3, 6, 9, 16, ramp[2])
        p.box(3, 6, 5, 16, ramp[3])
        p.box(8, 6, 9, 16, ramp[1])
        p.box(3, 10, 9, 14, '#f8ecd2')
        p.box(5, 2, 7, 6, GLASS[1])
        p.box(5, 0, 7, 2, '#a8703c')
        p.dot(4, 7, '#ffffff')
    else:                                                                                # small and broad
        for i in range(8):
            p.box(6 - 1 - i * 0.6, 7 + i, 7 + i * 0.6, 8 + i, ramp[2 if i > 2 else 3])
        p.box(3, 14, 5, 15, ramp[3])
        p.box(5, 3, 7, 7, GLASS[1])
        p.box(5, 1, 7, 3, '#a8703c')
        p.dot(5, 9, '#ffffff')
    return p.ink()


def loaf(kind=0):
    p = Pad(20, 12)
    if kind == 0:                                                                        # a loaf with three cuts
        p.disc(8, 6, 7.6, 4.4, CRUST[1])
        p.disc(7.6, 5.2, 7, 3.6, CRUST[2])
        p.disc(6.6, 4.2, 5, 2, CRUST[3])
        for x in (4, 8, 12):
            p.line(x - 1, 6, x + 1, 2, CRUST[4])
    elif kind == 1:                                                                      # a bun
        p.disc(4.5, 5, 4.2, 3.6, CRUST[1])
        p.disc(4.2, 4.4, 3.6, 2.8, CRUST[3])
        p.disc(3.6, 3.4, 1.8, 1.2, CRUST[4])
    else:                                                                                # a cake with a cherry
        p.box(1, 5, 13, 10, '#e8b4a4')
        p.box(1, 7, 13, 8, '#a85048')
        p.box(1, 3, 13, 6, '#fff6ea')
        for x in (2, 6, 10):
            p.box(x, 6, x + 2, 7, '#fff6ea')
        p.disc(7, 2, 1.6, 1.5, '#d8304a')
    return p.ink()


def dress(ramp, belt=GOLD, kind=0, high=24):
    """A dress (0), a coat (1) or a cloak (2) on a dummy of wood."""
    p, cx = Pad(22, high + 8), 10
    p.box(cx, high - 1, cx + 1, high + 4, WOOD[2])
    p.box(cx - 3, high + 4, cx + 4, high + 5, WOOD[3])
    p.disc(cx, 2.4, 1.8, 2, WOOD[5])
    for y in range(4, high + 1):
        t = (y - 4) / (high - 4)
        half = (4.4 if t < 0.12 else 3.6 - 6 * (t - 0.12) if t < 0.34 else 2.4 + (t - 0.34) * 9.4) if kind == 0 else (4.6 + t * 1.6) if kind == 1 else (3 + t * 6.2)
        for x in range(-round(half), round(half) + 1):
            fold = math.sin(x * 1.5 + (0.6 if kind else 0)) * min(1, t * 2)
            k = 2 + (fold > 0.45) - (fold < -0.5) + (x < -half * 0.5) - (x > half * 0.7)
            p.dot(cx + x, y, ramp[max(0, min(4, k))])
    if kind == 0:
        p.box(cx - 2, 11, cx + 3, 12, belt[3])
        p.line(cx - 7, high, cx + 7, high, ramp[4])
    elif kind == 1:
        p.line(cx, 5, cx, high, ramp[0])
        for y in (8, 12, 16):
            p.dot(cx + 1, y, belt[4])
        p.box(cx - 5, 12, cx + 6, 13, belt[1])
        p.box(cx, 12, cx + 2, 13, belt[4])
    else:
        p.disc(cx, 5, 4, 2.2, ramp[3])
        p.dot(cx, 6, belt[4])
    return p.ink()


def hat(ramp, band='#f8ecd2'):
    p = Pad(20, 12)
    p.disc(8, 7, 8, 2.6, ramp[1])
    p.disc(7.6, 6.4, 7.4, 2, ramp[3])
    p.disc(7.6, 4, 4, 3.4, ramp[2])
    p.disc(7, 3.2, 2.6, 2, ramp[3])
    p.box(4, 5, 12, 6, band)
    return p.ink()


def helmet():
    p = Pad(16, 17)
    p.disc(7, 7, 6, 6, STEEL[1])
    p.box(1, 7, 14, 14, STEEL[1])
    p.disc(6.4, 6.4, 5, 5, STEEL[3])
    p.box(2, 7, 12, 13, STEEL[2])
    p.box(2, 7, 4, 13, STEEL[4])
    p.box(3, 8, 12, 10, LINE)
    p.box(7, 7, 8, 14, STEEL[3])
    p.box(6, 0, 9, 4, RUBY[2])
    p.box(6, 0, 7, 4, RUBY[3])
    return p.ink()


def armour(field=RED):
    """A breastplate."""
    p = Pad(20, 20)
    for y in range(16):
        half = 7 if y < 3 else 6.4 - (y - 3) * 0.12 if y < 11 else 5.4 + (y - 11) * 0.5
        for x in range(-int(half), int(half) + 1):
            if y < 2 and abs(x) < 3:
                continue
            k = 4 if -4 < x < -1 and y < 11 else 3 if x < 1 else 2 if x < 5 else 1
            p.dot(8 + x, 1 + y, STEEL[k - (y > 11)])
    p.line(8, 4, 8, 12, STEEL[1])
    p.box(3, 11, 14, 12, GOLD[2])
    return p.ink()


def axe():
    p = Pad(16, 26)
    p.box(5, 2, 7, 24, WOOD[3])
    p.box(5, 2, 6, 24, WOOD[5])
    for i in range(7):                                                                   # its head grows towards the edge
        half = 1.6 + i * 0.62
        for y in range(-round(half), round(half) + 1):
            if i < 6 or abs(y) < half - 1:
                p.dot(7 + i, 7 + y, STEEL[4 if i > 4 else 2 if y > half * 0.4 else 3])
    p.box(3, 6, 5, 9, STEEL[2])
    return p.ink()


def blade(high=26, grip='#7a2a30'):
    """A sword that hangs there, its tip down."""
    p = Pad(13, high + 4)
    sword(p, 5, 2, 5, high, 2.8, GOLD, grip)
    return p.ink()


def posy(ramp, pot='#b0603a', n=5, rim='#d08858'):
    """Flowers in a pot."""
    p, r = Pad(18, 22), np.random.default_rng(n)
    p.box(4, 13, 13, 20, pot)
    p.box(4, 13, 6, 20, rim)
    p.box(3, 12, 14, 14, rim)
    for x, y in ((3, 9), (8, 10), (13, 9), (5, 11), (11, 11)):
        p.disc(x, y, 2.6, 2.2, LEAFY[2])
        p.dot(x - 1, y - 1, LEAFY[3])
    for x, y in ((3, 5), (8, 3), (13, 5), (6, 8), (11, 8))[:n]:
        p.disc(x, y, 2.4, 2.3, ramp[2])
        p.disc(x - 0.4, y - 0.5, 1.5, 1.3, ramp[3])
        p.dot(x, y, GOLD[4])
    return p.ink(LEAFY[0])


def herbs(n=2):
    """Bunches of herbs that hang under the eaves to dry."""
    p = Pad(n * 9 + 2, 20)
    for i in range(n):
        x, ramp = 5 + i * 9, (LEAFY, ['#5c5a2a', '#86843a', '#aaa64e', '#cfc870', '#ece8a0'])[i % 2]
        p.line(x, 0, x, 5, WOOD[3])
        for y in range(5, 17):
            half = 0.6 + (y - 5) * 0.28 if y < 15 else 1.6
            for u in range(-round(half), round(half) + 1):
                p.dot(x + u, y, ramp[max(1, min(4, 2 + (hash_(u, y, i) > 0.6) - (hash_(u, y, i) < 0.3) + (u < 0)))])
        p.box(x - 1, 5, x + 2, 7, '#c8503c')
    return p.ink()


def vitrine(w, h, wares, wood=CRATE, shelf=None, arch=0):
    """A shop window: a wide pane, its frame in the shop's colour, and what there is to buy before the light of the room. `wares`: (picture, x of its middle, 0 on the sill or 1 on the `shelf`, so high over the sill).
    (The pane has the colours of every window, so at night it is lit, and the wares stand before the light.)"""
    a = np.zeros((h, w, 4), np.uint8)
    y, x = np.mgrid[0:h, 0:w]

    def lay(m, c):
        a[m] = (*rgb(c), 255)
    u = (x + 0.5 - w / 2) / (w / 2)
    shape = (y >= arch * u * u * u * u) & (y < h - 4)
    inner = (x >= 3) & (x < w - 3) & (y >= 3 + arch * u * u * u * u) & (y < h - 4)
    lay(shape, wood[3])
    lay(shape & (x < 1), wood[4])
    lay(shape & (x >= w - 1), wood[1])
    lay(shape & ~np.pad(shape, ((1, 0), (0, 0)))[:h], wood[5] if len(wood) > 5 else wood[4])
    lay(inner, P.PANE[1])
    lay(inner & (y < 7), P.PANE[0])
    for q0 in range(6, w + h, 30):                                                       # the sky in it
        q = x + y - q0
        lay(inner & (q >= 0) & (q < 7), P.PANE[2])
        lay(inner & (q >= 2) & (q < 4), P.PANE[3])
    im = Image.fromarray(a, 'RGBA').copy()
    d = Pad(w, h)
    d.im = im
    for pic, cx, on in sorted(wares, key=lambda q: -q[2]):
        foot = h - 4 - (shelf if on and shelf else 0)
        d.im.alpha_composite(pic, (max(3, int(cx - pic.width / 2)), max(0, foot - pic.height + 1)))
        if on and shelf:
            d.box(3, foot, w - 3, foot + 2, wood[4])
            d.box(3, foot + 2, w - 3, foot + 3, LINE)
    d.box(0, h - 4, w, h, wood[3])                                                        # its sill stands out
    d.box(0, h - 4, w, h - 3, wood[5] if len(wood) > 5 else wood[4])
    d.box(0, h - 1, w, h, wood[1])
    return d.im


def on_posts(im, mid=None, high=5, off=8, ramp=WOOD):
    """An emblem that stands on a roof, on two posts, `mid`: its middle."""
    p, mid = Pad(im.width, im.height + high), im.width // 2 if mid is None else mid
    for x in (mid - off, mid + off - 2):
        p.box(x - 1, im.height - 6, x + 4, im.height + high, LINE)
        p.box(x, im.height - 6, x + 3, im.height + high, ramp[2])
        p.box(x, im.height - 6, x + 1, im.height + high, ramp[4])
    p.im.alpha_composite(im, (0, 0))
    return p.im


# ---- the houses themselves (each as maps/houses.py gives them: its picture, its doors, its fires)

ANTHRACITE = ['#231f33', '#37344c', '#4e4d66', '#6a6b84', '#9496ac']
ROSE_TILES = ['#5a1c3a', '#8a3050', '#b44c66', '#d87484', '#f6b0aa']
GREEN_TILES = ['#143a34', '#1f5a48', '#33805c', '#57a672', '#9cd49a']


def emblem(h, im, x, y, up):
    """It stands or hangs `y` px behind the front wall, its foot `up` over the ground."""
    return h.at(y).pic(im, x - im.width // 2, up, 'emblem').at(0)


def anvil():
    """On its block of oak, its horn to the left."""
    p = Pad(32, 24)
    p.box(11, 14, 22, 22, WOOD[1])
    p.box(11, 14, 14, 22, WOOD[3])
    p.seal()
    a = Pad(32, 24)
    for x in range(1, 9):                                                                # the horn
        a.box(x, 7 - x * 0.35, x + 1, 7 + x * 0.45, STEEL[3 if x < 7 else 2])
        a.dot(x, 7 - x * 0.35, STEEL[4])
    a.box(8, 3, 27, 7, STEEL[3])                                                         # its face, from above
    a.box(8, 3, 27, 4, STEEL[4])
    a.box(8, 7, 27, 10, STEEL[1])
    a.box(8, 7, 12, 10, STEEL[2])
    a.box(12, 10, 21, 12, STEEL[1])
    a.box(12, 10, 14, 12, STEEL[2])
    a.box(9, 12, 24, 15, STEEL[1])
    a.box(9, 12, 13, 15, STEEL[2])
    p.im.alpha_composite(a.seal().im)
    return trim(p.im)


def smithy(s=0):
    """Hob's: weapons and armour, and the forge. A roof the colour of iron, a great chimney of brick over the hearth, and on the gable two swords behind a shield."""
    h = House(s).at(10).shed(36, 122, 50, 46, 20, BROWN, glow=True)
    h.at(17).pic(anvil(), 83, 0, 'anvil', 0.5).at(0)
    h.at(14).chimney(58, 26, 128, 'brick', wide=26, deep=20).at(0)
    h.wall(-92, 38, 0, LOW, 'stone').gable(-92, 38, LOW, 48, 78, ANTHRACITE, 'stone', beams=True)
    racks = vitrine(42, 34, [(blade(24), 9, 0), (axe(), 21, 0), (blade(24, '#2c4a78'), 33, 0)], WOOD), vitrine(34, 34, [(armour(), 11, 0), (helmet(), 25, 0)], WOOD)
    h.pic(racks[0], -89, 9, 'window').pic(racks[1], 0, 9, 'window').door(-27, 'gate')
    emblem(h, swords(), -27, -8, LOW + 3)
    return h.done()


def tailor(s=4):
    """Lina's: clothes. Rose all over, a red dress and a blue coat in the window, and on the roof a spool with its needle."""
    a, b, eave = -46, 46, LOW + TOP
    h = House(s).wall(a, b, 0, LOW, 'white').wall(a - 2, b + 2, LOW, TOP, 'rose', True)
    h.long_roof(a - 2, b + 2, eave, 60, 34, ROSE_TILES, hip=26)
    h.windows(bays(a - 2, b + 2), LOW + 7, 'win2', flowers=True)
    h.pic(vitrine(52, 30, [(dress(RUBY, high=20), 13, 0), (hat(AMBER), 27, 0), (dress(SKY, kind=1, high=20), 41, 0)], ROSY), a + 4, 6, 'window').door(b - 17, c=3)
    h.awning(a + 2, 12, 51, ROSY, 14)
    emblem(h, on_posts(spool(), 15), 6, 8, eave + 9)
    return h.done()


def apothecary(s=2):
    """Potions. A round tower under a pointed green hat, and beside it the shop, its window full of bottles; over the door a flask that bubbles."""
    r, yc = 37, 30
    h = House(s).at(8).wall(-16, 92, 0, 65, 'cream', True)
    shop = h.now
    h.long_roof(-10, 92, 65, 58, 32, GREEN_TILES, hip=26)
    shelf = [(bottle(c, k), 8 + 10 * i, 1) for i, (c, k) in enumerate(((RUBY, 0), (AMBER, 1), (EMERALD, 0), (SKY, 2), (ROSY, 1)))] + [(bottle(c, k), 9 + 12 * i, 0) for i, (c, k) in enumerate(((SKY, 0), (RUBY, 2), (EMERALD, 1), (AMBER, 0)))]
    h.pic(vitrine(58, 44, shelf, EMERALD, shelf=19), 18, 6, 'window').chimney(72, 24, 65 + 32 + 12, 'pot')
    h.at(0).round_wall(-40, r + 2, yc, 0, 12, 'stone').round_wall(-40, r, yc, 12, 88, 'white')
    tower = h.now
    h.now, by = shop, h.U - round(math.sqrt(r * r - (yc - 8) ** 2)) + 40         # the corner where the shop runs into the tower
    h._paint((by > 0) & (by < 1), '#5c4450')
    h._dim((by > 1) & (by < 5) & (h.part == shop), 0.78)
    h.now = tower
    h.at(yc - r).windows([-62, -18], 26, 'small', tower=(-40, r))
    h.cone(-40, r, yc, 98, 58, GREEN_TILES, over=7)
    h.at(yc - r - 2).door(-40, c=1)
    emblem(h, flask(r=12, neck=8), -40, yc - r - 8, 52)
    return h.done()


def bakery(s=1):
    """Tom's: bread and buns. A pretzel on the roof, and loaves, buns and a cake in the window."""
    a, b, eave = -73, 41, LOW + TOP
    h = House(s).wall(a, b, 0, LOW, 'cobble').wall(a - 2, b + 2, LOW, TOP, 'ochre', True)
    h.long_roof(a - 2, b + 2, eave, 62, 34, RED, hip=28).chimney(a + 26, 26, eave + 34 + 10)
    h.windows(bays(a - 2, b + 2), LOW + 8, 'win2')
    breads = [(loaf(), 12, 0), (loaf(1), 24, 0), (loaf(2), 36, 0), (loaf(), 50, 0), (loaf(1), 11, 1), (loaf(), 24, 1), (loaf(1), 36, 1), (loaf(1), 46, 1), (loaf(1), 55, 1)]
    h.pic(vitrine(64, 30, breads, CRATE, shelf=13), a + 4, 6, 'window').door(b - 20, c=1)
    h.awning(a + 2, a + 70, 51, RED, 14)
    emblem(h, on_posts(pretzel(0.9)), 2, 10, eave + 11)
    return h.done()


def florist(s=6):
    """Dora's: flowers. Grass and flowers grow on the roof, and before the house stands another of glass, full of plants: at night it is the brightest window of the town."""
    a, b, eave = -44, 44, LOW + TOP
    h = House(s).wall(a, b, 0, LOW, 'white').wall(a - 1, b + 1, LOW, TOP, 'sage', True)
    h.long_roof(a - 1, b + 1, eave, 60, 34, GREEN_TILES, hip=24)
    living(h, s)
    h.windows([a + 20, b - 20], LOW + 7, 'win2', flowers=True)
    h.door(b - 18, c=1)
    glass(h, a - 2, b - 35, 16)
    emblem(h, on_posts(daisy(r=15)), 0, 7, eave + 10)
    return h.done()


def living(h, seed, hip=30):
    """Turns all tiles into grass that hangs over the eaves, with flowers in drifts, each of one colour. `hip`: how far in its ends reach (with what hangs over)."""
    on, r = h.tiled.copy(), np.random.default_rng(seed)
    ys, xs = np.nonzero(on)
    top, low, left, right = ys.min(), ys.max(), xs.min(), xs.max()
    ramp = ['#24402e', '#35593a', '#4a7540', '#66904a', '#8cb05c']
    for y, x in zip(ys, xs):
        t = (y - top) / (low - top)
        blade = hash_(x, (y + int(hash_(x, 7, seed) * 7)) // 5, seed)                      # strands that hang down
        side = (min(x - left, right - x) + 0.5) / hip - (1 - t)                           # under 0: one of its two ends; the left one has more light, the right one less
        k = 2 + (t < 0.08) - (t > 0.84) + (blade > 0.76) - (blade < 0.24) + (side < 0) * (1 if x < (left + right) / 2 else -1)
        if abs(side) < 0.045:
            k = 4 if x < (left + right) / 2 else 3
        h.a[y, x, :3] = rgb(ramp[max(0, min(4, k))])
    for x in range(left, right + 1):                                                     # a fringe over the eaves
        col = np.nonzero(on[:, x])[0]
        if len(col):
            n = int(hash_(x // 2, 3, seed) * 5)
            for i in range(n):
                y = col.max() + 1 + i
                if h.a[y, x, 3] and not on[y, x]:
                    h.a[y, x, :3] = rgb(ramp[1 if i < n - 1 else 0])
    full = []
    for i, (u, v) in enumerate(((0.16, 0.76), (0.34, 0.50), (0.50, 0.84), (0.68, 0.64), (0.88, 0.80), (0.30, 0.18), (0.74, 0.20))):
        c = (RUBY, CREAM, AMBER, ROSY, SKY, AMBER, CREAM)[i]
        for _ in range(22):
            x, y = int(left + u * (right - left) + r.normal(0, 7)), int(top + v * (low - top) + r.normal(0, 4))
            if not on[max(0, y - 2):y + 3, max(0, x - 2):x + 3].all() or any(abs(x - p) < 4 and abs(y - q) < 4 for p, q in full):
                continue
            full.append((x, y))
            for dy, dx, q in ((-1, 0, 4), (0, -1, 3), (0, 1, 3), (1, 0, 2)):
                h.a[y + dy, x + dx, :3] = rgb(c[q])
            h.a[y, x, :3] = rgb(GOLD[3] if c is not AMBER else '#8a4a1c')
            h.a[y + 2, x, :3] = h.a[y + 1, x + 1, :3] = rgb(ramp[0])


def glass(h, x0, x1, deep):
    """A house of glass before the wall: panes in white bars, plants behind them, and a slanting roof of glass that one looks down on."""
    wide, high = x1 - x0, 32
    d = Pad(wide, high)
    d.box(0, 0, wide, high, P.PANE[1])
    for x in range(wide):                                                                # what grows in there
        top = 12 + 5 * math.sin(x * 0.45) + 4 * math.sin(x * 0.19 + 1)
        for y in range(int(top), high - 5):
            d.dot(x, y, LEAFY[max(1, min(4, 2 + (hash_(x // 2, y // 2, 3) > 0.62) + (y < top + 3) - (hash_(x // 2, y // 2, 3) < 0.25)))])
    r = np.random.default_rng(8)
    for i in range(wide // 5):
        x, y, c = 3 + i * 5 + int(r.integers(0, 2)), int(r.integers(9, 23)), (ROSY, AMBER, RUBY, CREAM)[i % 4]
        d.disc(x, y, 2.2, 2, c[2])
        d.disc(x - 0.4, y - 0.4, 1.3, 1.1, c[3])
        d.dot(x, y, GOLD[4])
    for q0 in range(4, wide + high, 24):
        for y in range(high):
            for w in (0, 1):
                if 0 <= q0 - y + w < wide:
                    d.dot(q0 - y + w, y, P.PANE[3] if y < 14 else P.PANE[2])
    bars = CREAM
    for x in [round(i * (wide - 2) / 4) for i in range(5)]:
        d.box(x, 0, x + 2, high, bars[2])
        d.box(x, 0, x + 1, high, bars[4])
    d.box(0, 0, wide, 2, bars[4])
    d.box(0, high - 6, wide, high, GREY[4])
    d.box(0, high - 6, wide, high - 5, GREY[5])
    d.box(0, high - 1, wide, high, GREY[2])
    h.at(-deep).pic(d.im, x0, 0, 'glass')
    h.now = len(h.kinds) - 1
    U, V = h.U, h.V
    low, top = high, high + 15                                                           # its roof leans on the wall
    k = (top - low) / (deep + 2)
    y = (V - low - k * (deep + 2)) / (k + S)
    m = (U > x0 - 2) & (U < x1 + 2) & (y > -deep - 2) & (y < 0)
    pane = np.array([rgb(c) for c in P.PANE], float)
    q = (np.floor(U - V * 1.0) % 26).astype(int)
    col = pane[np.where((q > 2) & (q < 9), 3, np.where((q == 11) | (q == 12), 4, 2))]
    h._put(m, col, y, 'r')
    at = np.floor(U - x0).astype(int)
    for x in [round(i * (wide - 2) / 4) for i in range(5)]:
        h._paint(m & ((at == x) | (at == x + 1)), bars[3])
        h._paint(m & (at == x), bars[4])
    h._paint(m & (y < -deep), bars[2])
    h._paint(m & (y > -1.6), bars[2])
    h._paint(m & ((U < x0) | (U > x1)), bars[2])
    h.at(0)


def pet_shop(s=1):
    """June's: pets, and all that they need. A roof of straw with a nest on it, and in it an egg as big as a child; a flap in the door for whoever is small; on the wall a row of boxes where hens sit."""
    a, b = -66, 66
    eave = 66
    h = House(s).wall(a, b, 0, eave, 'cream', True).long_roof(a, b, eave, 64, 34, STRAW, hip=30, over=6, thatch=True)
    h.chimney(-34, 26, eave + 34 + 10)
    d = b - 22
    h.pic(boxes(3), a + 5, 20, 'boxes').windows([14], 15, 'win2').door(d, c=4)
    emblem(h, egg(), 14, 12, eave + 14)
    return h.done()


def boxes(n=3):
    """A row of nest boxes: straw in them, and in two of them a hen."""
    p = Pad(n * 19 + 2, 24)
    p.boards(0, 0, n * 19 + 2, 24, WOOD, 3, 6, 2)
    p.box(0, 0, n * 19 + 2, 2, WOOD[5])
    for i in range(n):
        x = 2 + i * 19
        p.box(x, 4, x + 17, 21, WOOD[0])
        for u in range(17):
            p.box(x + u, 17 + int(hash_(u, 1, i) * 3), x + u + 1, 21, ('#c0913e', '#dcb45a', '#9a6c2c')[int(hash_(u, 2, i) * 3)])
        if i != 1:
            c = (CREAM, ['#5a3024', '#8a4c30', '#b06a3e', '#cc8c58', '#e8b484'])[i // 2 % 2]
            p.disc(x + 8, 15, 6, 4.4, c[2])
            p.disc(x + 7, 14, 4.6, 3, c[3])
            p.disc(x + 11.5, 9.5, 2.8, 3, c[3])
            p.dot(x + 12, 9, LINE)
            p.box(x + 14, 9, x + 16, 11, GOLD[2])
            p.box(x + 10, 5, x + 13, 7, '#d8384a')
        else:
            p.disc(x + 6, 16, 3, 3.4, CREAM[3])
            p.disc(x + 11.5, 16.4, 3, 3.2, CREAM[2])
            p.disc(x + 5.4, 15, 1.6, 1.8, CREAM[4])
    p.box(0, 21, n * 19 + 2, 24, WOOD[3])
    p.box(0, 21, n * 19 + 2, 22, WOOD[5])
    return p.ink()


makers(globals())
