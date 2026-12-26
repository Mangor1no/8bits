"""Bare trees for the arenas' pictures, limb by limb: the square of chapter 18 and the dead field of chapter 21."""
import math


def near(v):
    return math.floor(v + .5)


def mess(*n):
    """A number from 0 to 1 that belongs to these."""
    q = 0
    for v in n:
        q = (q * 73 + int(v) * 179 + 41) % 10007
    return (q * q % 9973) / 9973


def bare(p, cx, foot, high=78, seed=1):
    """It has no leaves, or almost none. `p(x, y, tone)` puts a pixel: 0 the edge, 1 to 4 the wood from its shade to its light, 5 a leaf's light."""
    wood = {}

    def limb(x, y, turn, long, wide, n, key):
        bend = (mess(key, 3, seed) - .5) * .9
        steps = max(2, int(long * 1.6))
        for i in range(steps + 1):
            k = i / steps
            way = turn + bend * (k - .5)
            half = max(.5, wide * (1 - .42 * k))
            ux, uy = math.sin(way), -math.cos(way)
            x, y = x + ux * long / steps, y + uy * long / steps
            for j in range(-math.ceil(half * 2), math.ceil(half * 2) + 1):
                off = j / 2
                if abs(off) <= half:
                    px, py = near(x - uy * off - .5), near(y + ux * off - .5)
                    lit = (-uy * off * -.7 + ux * off * -.7) / half
                    t = 4 if lit > .42 and half > .9 else 2 if lit > -.35 else 1
                    if (px, py) not in wood or half > 1.4:
                        wood[px, py] = t
        if n:
            many = 3 if n > 2 and mess(key, 9, seed) > .55 else 2
            for m in range(many):
                side = (m - (many - 1) / 2) * 2 / max(1, many - 1)
                limb(x, y, turn * .8 + bend * .4 + side * (.42 + .3 * mess(key, m, 5, seed)) + .1 * (mess(key, m, 8, seed) - .5), long * (.62 + .2 * mess(key, m, 6, seed)), wide * .6, n - 1, key * 4 + m + 1)
    for h in range(7):                          # its roots
        for a in range(-(9 - h), 10 - h):
            if h > 1 or abs(a) % 4 != 3:
                wood[cx + a, foot + 1 - h] = 3 if a < -3 else 2 if a < 3 else 1
    limb(cx, foot - 4, (mess(seed, 1) - .5) * .16, high * .36, 5.4, 4, 1)
    for (x, y) in list(wood):                   # a dark edge round it
        for a, b in ((1, 0), (-1, 0), (0, 1)):
            if (x + a, y + b) not in wood and (y > foot - high * .55 or a > 0):
                p(x + a, y + b, 0)
    for (x, y), t in wood.items():
        p(x, y, t)
    for i, (x, y) in enumerate(sorted(wood)):   # the last of its leaves
        if y < foot - high * .5 and mess(i, seed, 4) > .986:
            p(x, y + 1, 5)
            p(x + 1, y + 1, 4)
