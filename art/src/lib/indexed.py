"""An indexed palette for a sprite: so few colours, and every pixel one of them ("Quantize your sprite to an indexed color palette and clean up leftover stray shades at 100% zoom").

    table = choose({rgb: how many pixels}, n)       {rgb: rgb}: every colour and the one of the n that it becomes
    a = tidy(a, colours)                            an array of indexes without its stray pixels

The n are colours that the sprite has already, never new ones in between, so that a ramp keeps its hue and an outline stays as dark as it was drawn. Two shades that an eye can hardly tell apart become one before any two
that it can; and a colour that there is little of, but that stands out (an eye, a tooth, a spark), is as safe as the coat. All the sheets of one creature get one palette together, or it would flicker from action to action.
"""
import math


def oklab(c):
    """Where that colour lies for an eye: (lightness, green to red, blue to yellow), 0 to 1."""
    r, g, b = (x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in (v / 255 for v in c[:3]))
    l, m, s = (x ** (1 / 3) for x in (.4122214708 * r + .5363325363 * g + .0514459929 * b, .2119034982 * r + .6806995451 * g + .1073969566 * b, .0883024619 * r + .2817188376 * g + .6299787005 * b))
    return .2104542553 * l + .793617785 * m - .0040720468 * s, 1.9779984951 * l - 2.428592205 * m + .4505937099 * s, .0259040371 * l + .7827717662 * m - .808675766 * s


def apart(a, b):
    """How far two of them are from each other: a difference in hue counts far more than one in light, for a shade may go, but not a material (the light on brown hair is no gold)."""
    return math.sqrt((a[0] - b[0]) ** 2 + 6 * ((a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2))


def choose(counts, n, keep=()):
    """Joins the two groups that lose the least by it, until n are left (Ward's way, on the square root of how much there is of each); then every colour goes to the nearest of the n, and each group to the one of its own
    that stands best for it, until nothing changes. keep: colours that stay as they are."""
    cols = sorted(counts, key=lambda c: (-counts[c], c))
    if len(cols) <= n:
        return {c: c for c in cols}
    total = sum(counts.values())
    lab, weight = {c: oklab(c) for c in cols}, {c: (counts[c] / total) ** .5 + .004 for c in cols}
    groups = {i: dict(at=lab[c], w=weight[c], all=[c], keep=c in keep) for i, c in enumerate(cols)}

    def cost(a, b):
        if a['keep'] and b['keep']:
            return 1e9
        d = apart(a['at'], b['at'])
        return a['w'] * b['w'] / (a['w'] + b['w']) * d * d * (4 if a['keep'] or b['keep'] else 1)
    near = {}

    def look(i):
        near[i] = min(((cost(groups[i], g), j) for j, g in groups.items() if j != i), default=(1e9, -1))
    for i in groups:
        look(i)
    while len(groups) > n:
        i = min(near, key=lambda k: near[k][0])
        j = near[i][1]
        a, b = groups.pop(i), groups.pop(j)
        near.pop(i), near.pop(j)
        w = a['w'] + b['w']
        k = min(i, j)
        groups[k] = dict(at=tuple((p * a['w'] + q * b['w']) / w for p, q in zip(a['at'], b['at'])), w=w, all=a['all'] + b['all'], keep=a['keep'] or b['keep'])
        for m in list(near):
            if near[m][1] in (i, j):
                look(m)
            else:
                c = cost(groups[m], groups[k])
                if c < near[m][0]:
                    near[m] = c, k
        look(k)

    def stands(g):
        kept = [c for c in g if c in keep]
        return kept[0] if kept else min(g, key=lambda m: sum(weight[c] * apart(lab[c], lab[m]) ** 2 for c in g))
    chosen = [stands(g['all']) for g in groups.values()]
    for _ in range(12):
        of = {c: min(chosen, key=lambda m: apart(lab[c], lab[m])) for c in cols}
        new = [stands([c for c in cols if of[c] == m]) for m in chosen]
        if new == chosen:
            break
        chosen = new
    return {c: min(chosen, key=lambda m: apart(lab[c], lab[m])) for c in cols}


def tidy(a, colours, near=.16, rounds=4):
    """Once, and again as long as that leaves new ones alone (so that whoever does it twice changes nothing)."""
    for _ in range(rounds):
        b = tidied(a, colours, near)
        if (a == b).all():
            break
        a = b
    return a


def tidied(a, colours, near):
    """A pixel that stands alone in the midst of others, in a shade that is nearly theirs, is a stray one: it becomes what most of them round it are. What stands out from them was put there. a: indexes (0: nothing), colours: what
    each of them from 1 on is."""
    import numpy as np
    n, lab = len(colours), [oklab(c) for c in colours]
    gap = np.zeros((n + 1, n + 1), float)
    for i in range(n):
        for j in range(n):
            gap[i + 1, j + 1] = apart(lab[i], lab[j])
    gap[0, :] = gap[:, 0] = 9
    p = np.pad(a, 1)
    ring = np.stack([p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx] for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1))])
    alone = (a > 0) & (ring != a).all(0)
    out, ys, xs = a.copy(), *np.nonzero(alone)
    for y, x in zip(ys, xs):
        votes = {}
        for k, v in enumerate(ring[:, y, x]):
            if v:
                votes[v] = votes.get(v, 0) + (2 if k < 4 else 1)
        if not votes:
            continue
        best = min(votes, key=lambda v: (-votes[v], gap[a[y, x], v]))
        if gap[a[y, x], best] < near:
            out[y, x] = best
    return out
