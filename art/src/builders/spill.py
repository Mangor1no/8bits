"""The end of what is made of ink (docs/script/arc-7-you-didnt-ask.md, chapter 20: "The ink rains down."). The Book's own things have no fire in them that could turn to gold, and nobody is inside. The ink has
only ever held on to what was written; now it lets go: it soaks up into what it holds till that is ink, too, sags, shoots up in one tall jet, and comes down as rain. Twelve drawings a second.

    drawings(cell, anchor)   the last drawing of its fall -> the drawings of its end, in cells of the same size
    REVEAL                   the drawing from which one sees what is left of it, behind the rain
    WAS                      what that is, by name in npc/cast.json
    INK                      who ends like this
"""
import math

from PIL import Image

from lib.pen import Canvas, Part, compose, curve, flat, ribbon

WAS = {'codex': 'The Empty Pedestal'}
INK = set(WAS)
MS = 83
N, REVEAL = 10, 6
RIM = 8                                                 # px of canvas round the cell, so that the pen has room at its edges
PAL = {'o': (8, 6, 14), 'a': (18, 14, 28), 'b': (30, 25, 48), 'c': (47, 40, 74), 'd': (72, 62, 110), 'e': (112, 99, 158), 'f': (166, 154, 206), 'g': (224, 217, 244)}
DARK = {'g': 'e', 'f': 'd', 'e': 'c', 'd': 'b', 'c': 'a', 'b': 'o', 'a': 'o'}


def _rnd(*k):
    """The same number, 0 to 1, for the same place."""
    n = 0
    for v in k:
        n = n * 157 + int(v) + 71
    return (math.sin(n * 12.9898) * 43758.5453) % 1.0


def _soaked(cell, k, sag=0):
    """The picture, ink up to k of its height; it runs up in tongues. sag: so many px it has sunk."""
    x0, y0, x1, y1 = cell.getbbox()
    out, px, q = Image.new('RGBA', cell.size), cell.load(), None
    new = out.load()
    for y in range(y0, y1):
        for x in range(x0, x1):
            if not px[x, y][3]:
                continue
            line = y1 - (y1 - y0) * k - 5 * math.sin(x * .5) - 3 * math.sin(x * 1.3 + 2)
            q = px[x, y][:3]
            v = sum(q) / 3
            if y > line:
                ch = 'o' if v < 14 else 'a' if v < 60 else 'b' if v < 150 else 'c' if v < 214 else 'd'
                if y < line + 2 and v > 60:
                    ch = 'e'
                q = PAL[ch]
            if y + sag < y1:
                new[x, y + sag] = (*q, 255)
    return out


def _drops(cv, parts, items):
    """[(x, z, how big, how long it is drawn out)]"""
    for n, (x, z, r, long) in enumerate(items):
        if z < -10:
            continue
        p = Part(cv, f'drop {n}', edge='o' if r > 1.2 else None)
        if r > 1.2:
            p.fill(curve([(x, z + r + long, True), (x + r, z, False), (x, z - r, False), (x - r, z, False)]), 'a')
            p.stamp(['e'] if r < 2.2 else ['f', 'e'], round(x - r * .5), round(z + r * .5))
        else:
            p.stamp(['b'] * max(1, round(long)), round(x), round(z + long))
        parts.append(p)


def _pool(cv, rx, ry, glint=True):
    p = Part(cv, 'pool', edge='o')
    p.fill([(rx * (1 + .06 * math.sin(3 * a) + .05 * math.sin(5 * a + 1)) * math.cos(a), ry * (1 + .06 * math.sin(3 * a)) * math.sin(a)) for a in (math.tau * k / 28 for k in range(28))], 'a')
    if glint:
        p.tone([(-rx * .7, ry * .2), (-rx * .3, ry * .66), (rx * .2, ry * .7), (-rx * .2, ry * .42)], 'c')
        p.stamp(['ee'], -rx * .4, ry * .5)
    return p


def _jet(cv, high, foot, neck, head, lean=0.0):
    """It shoots up: broad where it leaves the floor, thin on its way, and it opens at the top."""
    p = Part(cv, 'jet', edge='o')
    line = [(lean * math.sin(3 * t) * 4, high * t) for t in (k / 12 for k in range(13))]
    wide = [2 * (foot * max(0, 1 - 4 * t) ** 1.6 + neck * (1 + .18 * math.sin(t * 17)) + head * max(0, (t - .7) / .3) ** 1.5) for t in (k / 12 for k in range(13))]
    p.fill(ribbon(line, wide), 'a')
    p.tone(ribbon([(x - w * .2, z) for (x, z), w in zip(line, wide)], [w * .3 for w in wide]), 'c')
    p.tone(ribbon([(x - w * .24, z) for (x, z), w in zip(line, wide)][3:-2], [w * .1 for w in wide][3:-2]), 'e')
    for s in (-1, 0, 1):                                # its crown
        x = s * (neck + head) * .8
        p.fill(ribbon([(x * .5, high - 4), (x, high + 3), (x + s * 5, high + 8 - 3 * abs(s))], [6, 4, .8]), 'a')
    return p


def drawings(cell, anchor, big=1):
    ax, ay = anchor
    w, h = cell.size
    cv = Canvas(w + 2 * RIM, h + 2 * RIM, ax + RIM, ay + RIM)
    top = ay - 4                                        # so much room there is over it
    flying = [(_rnd(k, 1) * 2 - 1, .55 + .45 * _rnd(k, 2), 1 + 2.4 * _rnd(k, 3) ** 2, _rnd(k, 4)) for k in range(34)]                                       # (how far to its side, how high, how big, when)
    out = []
    for i in range(N):
        im = Image.new('RGBA', (w, h))
        parts = []
        if i < 3:
            im = _soaked(cell, (.45, .85, 1.3)[i], (0, 1, 9)[i])
            if i == 2:
                _drops(cv, parts, [(s * (12 + 5 * k), 24 + 9 * k, 2 - .4 * k, 2) for s in (-1, 1) for k in range(3)])
        elif i == 3:
            parts = [_pool(cv, 27, 11), _jet(cv, top * .5, 15, 6, 4)]
            _drops(cv, parts, [(20 * a, 10 + 22 * b, r, 1) for a, b, r, t in flying[:12]])
        elif i == 4:
            parts = [_pool(cv, 25, 10), _jet(cv, top * .84, 11, 4.4, 9, .5)]
            _drops(cv, parts, [(26 * a, top * (.3 + .6 * b), r, 2) for a, b, r, t in flying[:20]])
        elif i == 5:                                    # it breaks: beads, one over the other
            parts = [_pool(cv, 21, 8)]
            _drops(cv, parts, [(2.4 * math.sin(k * 2.1), 6 + (top - 14) * k / 7, 5 - .5 * abs(k - 3), 3) for k in range(8)] + [(42 * a, top * (.42 + .5 * b), r, 1.5) for a, b, r, t in flying])
        else:                                           # and it rains
            k = i - 5
            parts = [_pool(cv, 21 - 4 * k, 8 - 1.6 * k, k < 3)] if k < 4 else []
            fall = []
            for a, b, r, t in flying:
                z = top * (.42 + .5 * b) + 20 * t - 13 * k * k * (.7 + .5 * t)
                if z > 0:
                    fall.append(((42 + 9 * k) * a, z, r * .8, 3 + 2 * k))
                elif z > -26 * k:                       # each of them bursts where it comes down
                    x, y = (42 + 9 * k) * a, -9 * _rnd(a * 99, 7) + 4
                    p = Part(cv, 'ring', edge=None)
                    p.stamp([['.a.a.', 'a.b.a'], ['a...a', '.bbb.']][int(t * 2)], round(x) - 2, round(y))
                    parts.append(p)
            _drops(cv, parts, fall)
        parts = [p for p in parts if p.mask.getbbox()]
        if parts:
            im.alpha_composite(flat(compose(parts, DARK), PAL).crop((RIM, RIM, RIM + w, RIM + h)))
        out.append(im)
    return out
