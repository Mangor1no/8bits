"""The Book, as it comes to Aldric when everybody has gone (docs/characters/villains-and-bosses.md): large and old, pale grey-violet leather, corners of tarnished silver, no title and no lock. It floats, its
pages turn by themselves, and what it wants to say writes itself in dark ink, that then goes up from the page like smoke. It is polite. It never threatens. From art/src:

    python3 -m handdrawn.despair.freed [--force]         writes art/handdrawn/the-book.pxo; then scripts/art cast

    shake 18     it is there, shut; it opens, lets its pages run through, finds an empty one, and begins to write
    idle 16      it floats there and waits; a page lifts, and thinks better of it; the ink goes up in smoke, and there it stands again
"""
import math
import os
import sys

from builders.common import ROOT
from handdrawn.thornmother import project
from lib.pen import Canvas, Part, compose, curve, flat

from .skeleton import clamp, near
from .views import VIEWS

W, H, CX, GY = 72, 80, 36, 72
HOVER = 34.0                                        # how high its middle is over the ground
WIDE, TALL = 19.0, 13.0                             # one half of it: to its edge, and from its middle up and down
PAL = {'o': (10, 8, 18),
       'a': (44, 34, 64), 'b': (66, 54, 90), 'c': (90, 74, 120), 'd': (114, 98, 146), 'e': (138, 122, 168), 'f': (170, 156, 196),                       # leather
       'p': (112, 104, 138), 'q': (158, 150, 178), 'r': (196, 188, 208), 's': (222, 215, 230), 't': (240, 235, 246),                                    # paper
       'm': (110, 114, 128), 'n': (154, 160, 174), 'x': (194, 200, 209), 'y': (232, 238, 244),                                                          # silver
       '1': (18, 14, 28), '2': (40, 32, 58), '3': (74, 62, 100),                                                                                        # ink, and its smoke
       '4': (24, 18, 38), '5': (124, 110, 172), '6': (188, 176, 224)}                                                                                   # its shadow on the floor; motes
DARK = {'f': 'd', 'e': 'c', 'd': 'b', 'c': 'a', 'b': 'a', 'a': 'o', 't': 'r', 's': 'q', 'r': 'q', 'q': 'p', 'p': 'b', 'y': 'n', 'x': 'm', 'n': 'm', 'm': 'a', '3': '2', '2': '1', '1': 'o', '4': 'o', '5': '3', '6': '5'}
IDLE, SHAKE = 16, 18
TAU = math.tau
# the writing: strokes in a page's own measures, u 0 to 1 from the spine out, v 0 to 1 from its head down; one after the other, as they are written
LINES = [(.2, .2, .8), (.2, .38, .86), (.2, .56, .66), (.2, .74, .8)]
HAND = 'nln npl nnl pn lnn '


def half(side, open_, bow=1.0):
    """(u, v) on one half of the open book -> (x, z) from its middle. side: 1 the right, -1 the left. open_: how far that half has swung out, 0 to 180 from where it lies on the right."""
    c, s = math.cos(math.radians(open_)), math.sin(math.radians(open_))

    def at(u, v, up=0.0):
        x = WIDE * u * c
        z = TALL * (1 - 2 * v) + 7.0 * u * s - 1.6 * u * abs(c) + bow * 3.4 * math.sin(math.pi * min(1, u * 1.25) ** .7) * abs(c) + up
        return x, z
    return at


def outline(at, u0=0.0, u1=1.0, grow=0.0, n=6):
    us = [u0 + (u1 - u0) * i / n for i in range(n + 1)]
    v = grow / (2 * TALL)
    return curve([(*at(u, -v), i in (0, n)) for i, u in enumerate(us)] + [(*at(u, 1 + v), i in (0, n)) for i, u in list(enumerate(us))[::-1]], True, 3)


def spot(p, x, z, ch):
    """One pixel, wherever it is."""
    p.stamp([ch], near(x), near(z) + 1)


def ribbon_(p, at, u, v0, v1, ch):
    p.line([at(u, v0 + (v1 - v0) * i / 6) for i in range(7)], ch)


def cover(cv, name, open_, mid):
    """A half of its cover, a little larger than the pages; seen from outside it is leather with silver corners."""
    p = Part(cv, name)
    base = half(1, open_, .5)

    def at(u, v, up=0.0):
        x, z = base(u, v, up)
        return x + mid[0], z + mid[1] - 1.4
    outside = open_ < 88
    p.fill(outline(at, 0, 1.08, 1.6), 'c' if outside else 'b')
    if outside:
        p.tone(outline(at, .08, .98, -1.4), 'd')
        p.tone([at(.12, .06), at(.6, .05), at(.34, .5), at(.14, .8)], 'e')
        p.line([at(.1 + .82 * i / 7, .1) for i in range(8)], 'b')
        p.line([at(.1 + .82 * i / 7, .9) for i in range(8)], 'b')
        ribbon_(p, at, .92, .1, .9, 'b')
        ribbon_(p, at, .1, .1, .9, 'b')
        ribbon_(p, at, .02, 0, 1, 'f')
    if abs(math.cos(math.radians(open_))) > .3:
        for u, v, a, b in ((1.08, -.06, -.2, .14), (1.08, 1.06, -.2, -.14)):                    # its corners
            p.tone([at(u, v), at(u + a, v), at(u, v + b)], 'x' if v < .5 else 'n')
            x, z = at(u - .03, v + (.02 if v < .5 else -.02))
            p.dot(x, z, 'y' if v < .5 else 'x')
    return p


def pages(cv, name, open_, mid, thick):
    """The pages on one side: their edges show at the foot and at the side."""
    out = []
    base = half(1, open_)
    for k in range(thick, -1, -1):
        p = Part(cv, name, edge='o', crease=False)

        def at(u, v, k=k):
            x, z = base(u, v)
            return x + mid[0], z + mid[1] - k * 1.0
        left = math.cos(math.radians(open_)) < 0
        if k:
            p.fill(outline(at, 0, .97 - .01 * k), 'q' if k % 2 else 'r')
        else:
            p.fill(outline(at, 0, .97), 's')
            p.tone(outline(at, 0, .14), 'q' if left else 'r')
            p.tone(outline(at, .3, .62) if left else outline(at, .22, .5), 't')
            p.tone(outline(at, .86, .97), 'r')
        out.append(p)
    return out


def scribble(cv, open_, mid, much, smoke, seed=0):
    """The writing on it, as far as it has got: 0 to 4 lines. smoke: 0 to 1, it goes up from the page."""
    p = Part(cv, 'ink', edge=None, crease=False)
    base = half(1, open_)

    def at(u, v):
        x, z = base(u, v, .4)
        return near(x + mid[0] - .5), near(z + mid[1] - .5)
    left = math.cos(math.radians(open_)) < 0
    for j, (u0, v, u1) in enumerate(LINES):
        done = clamp(much - j, 0, 1)
        if not done:
            break
        xs = sorted((at(u0, v)[0], at(u1, v)[0]))   # the lines run from left to right on both sides
        for x in range(xs[0], xs[0] + near((xs[1] - xs[0]) * done) + 1):
            u = (x - mid[0]) / WIDE * (-1 if left else 1)
            z = at(u, v)[1]
            k = HAND[(x * 5 + 11 * j + 3 * seed) % len(HAND)]
            if k != ' ':
                spot(p, x, z, '1')
            if k in 'lp':                           # a letter that goes up, or down
                spot(p, x, z + (1 if k == 'l' else -1), '1')
        if smoke and done > .5:                     # and it goes up
            for q in range(3):
                t = (smoke + q * .31 + j * .17) % 1
                u = u0 + (u1 - u0) * (.2 + .3 * q)
                x, z = at(u, v)
                spot(p, x + 1.8 * math.sin(TAU * t + q + j), z + 2 + 11 * t, '2' if t < .5 else '3')
    return p


def layers(p):
    """p: (action, drawing)"""
    action, i = p
    cv = Canvas(W, H, CX, GY)
    if action == 'idle':
        bob = 1.6 * math.sin(TAU * i / IDLE)
        opened, ink, smoke = 180, 4, i / IDLE
        lift = (0, 0, 0, 0, 0, 0, 12, 34, 52, 58, 50, 30, 10, 0, 0, 0)[i]
        turns = [lift] if lift else []
    else:
        bob = (-9, -4, 0, 2.2, 1.6, 1, .4, 0, 0, .3, .6, .8, .6, .3, 0, 0, 0, 0)[i]
        opened = (0, 0, 0, 0, 22, 70, 124, 164, 180, 180, 180, 180, 180, 180, 180, 180, 180, 180)[i]
        turns = {8: [36], 9: [22, 96], 10: [14, 70, 142], 11: [48, 118], 12: [92, 160], 13: [140]}.get(i, [])
        ink, smoke = max(0, (i - 13) * 1.05), 0
    mid = (-.5 * WIDE * (1 - opened / 180), HOVER + bob)
    parts = []
    ground = Part(cv, 'shadow', edge=None, crease=False)                                      # it floats: its shadow stays on the floor
    r = 10 + 6 * opened / 180 - .8 * bob * .3
    ground.fill([(r * math.cos(TAU * k / 16), .3 * r * math.sin(TAU * k / 16)) for k in range(16)], '4')
    parts.append(ground)
    parts.append(cover(cv, 'back', 0.0 if opened > 90 else 1.0, mid))
    parts += pages(cv, 'right', 0.0, mid, 3)
    if opened >= 178:
        parts.append(cover(cv, 'front', 180.0, mid))
        parts += pages(cv, 'left', 180.0, mid, 3)
        parts.append(scribble(cv, 0.0, mid, ink, smoke, 1))
        if action == 'idle':
            parts.append(scribble(cv, 180.0, mid, 4, 0, 4))
    else:
        parts.append(cover(cv, 'front', float(opened), mid))
    for a in turns:                                 # pages on their way
        q = Part(cv, 'page')
        base = half(1, float(a), 1.6 if a < 90 else 1.2)

        def at(u, v, up=0.0):
            x, z = base(u, v, up)
            return x + mid[0], z + mid[1] + .5
        q.fill(outline(at, 0, .95), 's' if a > 90 else 'r')
        q.tone(outline(at, .3, .7), 't' if a > 90 else 's')
        q.tone(outline(at, 0, .16), 'q')
        parts.append(q)
    motes = Part(cv, 'motes', edge=None, crease=False)                                        # what it gives off: a little pale light
    for k in range(6):
        n = IDLE if action == 'idle' else SHAKE
        t = (i / n + k * .173) % 1
        if action == 'shake' and i < 2:
            continue
        x = (-23, 19, -12, 24, 6, -27)[k] + 2.4 * math.sin(TAU * t + k)
        z = HOVER - 16 + 38 * t
        spot(motes, x, z, '6' if .2 < t < .7 else '5')
    parts.append(motes)
    out = compose([q for q in parts if q.mask.getbbox()], DARK, least=((4, 'fedcba'), (3, 'tsrqp')))
    return out


class Book(project.Figure):
    name, view, size, pal, loose = 'down', VIEWS['down'], (W, H), PAL, ('motes', 'ink')
    actions, root, rest, part_of = {'idle': (IDLE, 2), 'shake': (SHAKE, 2)}, 'shadow', staticmethod(lambda: ('idle', 0)), staticmethod(lambda layer: layer)

    def __init__(self):
        self.order = ['shadow', 'back', 'right', 'front', 'left', 'ink', 'page', 'motes']

    def poses(self, action):
        return [(action, i) for i in range(self.actions[action][0])]

    def drawn(self, p):
        return layers(p)

    def flat(self, p):
        return flat(layers(p), PAL)

    def canvas(self):
        return Canvas(W, H, CX, GY)

    def ends(self, part, p):
        return {'shadow': ((0, 0, 0), (0, 0, 4)), 'left': ((0, 0, HOVER), (0, -16, HOVER)), 'front': ((0, 0, HOVER), (0, -17, HOVER))}.get(part, ((0, 0, HOVER), (0, 16, HOVER)))


PATH = os.path.join(ROOT, 'handdrawn', 'the-book.pxo')

if __name__ == '__main__':
    if os.path.exists(PATH) and '--force' not in sys.argv:
        raise SystemExit(f'{PATH} exists: it is the master now (edit it in Pixelorama); pass --force to redo it')
    print('wrote', PATH, len(project.build(Book(), PATH)), 'frames')
