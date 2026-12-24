"""Ember, who was in it: a small red lizard with a fire in its belly (docs/characters/villains-and-bosses.md). It is drawn with the Drake's own skeleton and code, a quarter the size,
and only its wings are as they were: on the mountain they were far too small, on Ember they fit. It wakes curled up as the Drake lay down, yawns a puff of smoke, looks at its wings,
tries them, and flies: once round, and it can't believe it. Then it lies down again, and purrs. Kara keeps it. From art/src:

    python3 -m handdrawn.drake.freed [--force]         writes art/handdrawn/ember.pxo (to its right) and ember-side-left, ember-down, ember-up; then scripts/art cast

    idle 8, walk 8, talk 6     to all four sides
    shake 26, wag 12           what is told above, once, and how it purrs: one scene, the same in all four
"""
import copy
import math
import os
import sys

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build
from lib.pen import Canvas, Part, compose, flat

from . import drawing, views
from .palette import DARK
from .palette import PAL as FORMER
from .poses import TROT_SPEED, gait, light, wave
from .skeleton import TAIL, Pose

W, H, CX, GY = 88, 72, 44, 56
SIZE, HEAD = .25, .47                               # px for a unit of it, and of its head
PAL = {**FORMER, 'p': (104, 24, 46), 'q': (150, 32, 50), 'r': (200, 50, 54), 's': (236, 84, 62), 't': (255, 130, 86), 'u': (255, 180, 124), 'h': (84, 26, 62), 'i': (112, 34, 70), 'j': (146, 50, 82),
       'v': (136, 14, 38), 'w': (204, 32, 46), 'x': (246, 66, 60), 'y': (255, 128, 92), 'z': (255, 206, 160)}
VIEW = {'down': 'down', 'right': 'side', 'left': 'side-left', 'up': 'up'}
FOLDED = dict(flap=30, sweep=74, tilt=40, fold=1)   # laid back along it; from the front and from behind they stand up beside its head, or one would see two sticks
UPRIGHT = dict(flap=60, sweep=36, tilt=60, fold=.7)
SPREAD = dict(sweep=12, tilt=62, fold=0)
BLANKET = dict(flap=-12, sweep=56, tilt=20, fold=.2)
LOW = dict(at=(0, 0, -5), pitch=1, feet={(1, 1): (24, 20, 0, 0), (1, -1): (24, -20, 0, 0), (-1, 1): (-16, 23, 0, 0), (-1, -1): (-16, -23, 0, 0)})
CURL = [(-26, 8, 6), (-30, 20, 5), (-25, 31, 4), (-13, 37, 4), (0, 37, 4)]
HEART = ['.x.x.', 'xzxxw', 'xxxxw', '.xxw.', '..w..']


def ember(view='down', dx=0, dz=0, heart=None, puff=None, **kw):
    """A pose of it, seen from one side, so far across and up the picture. heart: how high one rises; puff: a little smoke before its nose, how old."""
    p = Pose(**light(size=SIZE, **{**(UPRIGHT if view in ('down', 'up') else FOLDED), **kw}))
    p.view, p.dx, p.dz, p.heart, p.puff = view, dx, dz, heart, puff
    return p


def idle(view, i):
    s = wave(i, 8)
    return ember(view, at=(0, 0, 0), swell=.4 + .5 * s, nod=(0, 0, -3, -3, 0, 0, 0, 0)[i], look=(0, 0, 0, 14, 14, 0, 0, 0)[i], eye='shut' if i == 6 else 'lit', heat=1 + .2 * s,
                 tail=[(f, r + 7 * wave(i, 8, 1.5) * ((k + 1) / 5) ** 1.5, z + 3) for k, (f, r, z) in enumerate(TAIL)])


def walk(view, i):
    u = i / 8
    c = math.cos(math.tau * u)
    return ember(view, feet=gait(u, 15, 9, .55), at=(0, 0, (0, 3, 0, 3)[i % 4]), bend=13 * c, look=-13 * c, flap=(60 if view in ('down', 'up') else 34) + 7 * (-1) ** i,
                 tail=[(-29, 0, 14), (-39, -9 * math.sin(math.tau * (u + .05)), 12), (-49, -12 * math.sin(math.tau * (u - .1)), 12), (-58, -12 * math.sin(math.tau * (u - .24)), 13), (-66, -14 * math.sin(math.tau * (u - .38)), 15)])


def talk(view, i):
    return ember(view, jaw=(0, 24, 6, 28, 10, 0)[i], nod=(0, -10, -2, -12, -4, 0)[i], at=(0, 0, (0, 2, 0, 2, 0, 0)[i]), puff={2: 0, 3: 1, 4: 2}.get(i), **({} if i in (0, 5) else dict(flap=(0, 62, 44, 66, 50)[i], sweep=30, tilt=60, fold=(0, .2, .6, 0, .5)[i])))


def lying(eye, look=44, nod=6, lift=0, **kw):
    return ember('down', **{**LOW, **BLANKET, **dict(bend=26 - lift, look=look, nod=nod, eye=eye, neck=(0, 8 - lift * .3, -14 + lift), tail=CURL), **kw})


def flying(view, dx, dz, i, **kw):
    s = wave(i, 4)
    feet = {(1, 1): (15, 15, -11 + 2 * s, -40), (1, -1): (15, -15, -11 - 2 * s, -40), (-1, 1): (-19, 17, -12 - 2 * s, -50), (-1, -1): (-19, -17, -12 + 2 * s, -50)}
    return ember(view, dx, dz, **{**SPREAD, **dict(fly=1, pitch=-8, feet=feet, flap=(66, 20, -24, 12)[i % 4], tail=[(-17, 0, -2), (-27, 4 * s, -5), (-37, 8 * s, -7), (-46, 6 * s, -5), (-54, -6 * s, -1)], eye='wide', jaw=8), **kw})


ROUND = [('down-side', 7, 12), ('side', 14, 14), ('up-side', 16, 18), ('up', 8, 21), ('up-side-left', -5, 22), ('side-left', -13, 20), ('down-side-left', -14, 17), ('down', -6, 13)]
SHAKE = [
    lying('shut'), lying('shut', heat=.4), lying('lit', heat=.6), lying('lit', heat=.8, lift=3), lying('shut', look=20, nod=-6, lift=10, heat=1),                                          # it wakes,
    ember(at=(0, 0, 1), nod=-20, jaw=36, eye='shut', heat=1.2, flap=66, fold=.2), ember(at=(0, 0, 0), nod=-12, jaw=14, eye='shut', puff=0), ember(at=(0, 0, 0), nod=-4, eye='lit', puff=1),    # yawns,
    ember(look=52, nod=10, eye='wide', puff=2, **{**SPREAD, 'flap': 30}), ember(look=52, nod=6, eye='wide', **{**SPREAD, 'flap': 58}), ember(look=-52, nod=8, eye='wide', **{**SPREAD, 'flap': 24}), ember(look=-52, nod=6, eye='wide', **{**SPREAD, 'flap': 58}),     # looks at its wings,
    ember(at=(0, 0, -5), nod=-14, eye='mad', feet=LOW['feet'], **{**SPREAD, 'flap': 72}), flying('down', 0, 5, 2, eye='mad'), flying('down', 2, 9, 0),                                     # tries them,
    *(flying(v, x, z, i, eye='wide' if i < 5 else 'glad') for i, (v, x, z) in enumerate(ROUND)),                                                                                            # and flies
    flying('down', -2, 7, 1, eye='glad'), ember(at=(0, 0, -5), feet=LOW['feet'], nod=4, eye='glad', **{**SPREAD, 'flap': 60}), ember(at=(0, 0, 0), nod=-6, eye='glad', jaw=20)]


def purr(i):
    """It lies there, warm, and the end of its tail beats time."""
    s = wave(i, 6)
    return lying('glad', heat=.9 + .4 * s, swell=.5 + .6 * s, lift=1 + (i % 6 in (1, 2)), tail=[(f, r + 5 * wave(i, 6, 1) * ((k + 1) / 5) ** 2, z + 2 * (k == 4)) for k, (f, r, z) in enumerate(CURL)], heart=i - 2 if 2 <= i < 10 else None)


ACTIONS = {'idle': (idle, 8, 2), 'walk': (walk, 8, 1), 'talk': (talk, 6, 2), 'shake': (lambda v, i: SHAKE[i], len(SHAKE), 1), 'wag': (lambda v, i: purr(i), 12, 1)}
_made = {}


def poses(view, action):
    if (view, action) not in _made:
        make, n, _ = ACTIONS[action]
        _made[view, action] = [make(VIEW[view], i) for i in range(n)]
    return _made[view, action]


class Off(Canvas):
    """The same canvas, all of it moved."""

    def __init__(self, dx, dz):
        super().__init__(W, H, CX + dx, GY - dz)


def layers(pose):
    was = views.canvas, views.HEAD
    views.canvas, views.HEAD = (lambda: Off(pose.dx, pose.dz)), {0: HEAD}
    try:
        parts = [p for p in views.DRAW[pose.view](pose) if p]
    finally:
        views.canvas, views.HEAD = was
    cv = Canvas(W, H, CX, GY)
    if pose.puff is not None:
        p = Part(cv, 'air', edge=None)
        v, m = views.VIEWS[pose.view], pose.head()
        x, z = v.at(*(SIZE * q for q in m(27 * HEAD / SIZE, 0, 3 * HEAD / SIZE)))              # from its nose, on ahead and up
        on = m.way(1, 0, 0)
        p.stamp((['nn', 'mn'], ['.nn.', 'nnnn', 'mmn.'], ['.n..n', '.....', 'n..m.'])[pose.puff], round(x + (on[0] * v.c + on[1] * v.s) * 2 * pose.puff) - (0, 1, 2)[pose.puff], round(z) + 3 + 3 * pose.puff)
        parts.append(p)
    if pose.heart is not None:
        p = Part(cv, 'air', edge=None)
        p.stamp(HEART if 0 < pose.heart < 7 else ['x.x', '.x.'], 12 + (1, 2, 2, 1, 0, 0, 1, 2)[pose.heart], 20 + 2 * pose.heart)
        parts.append(p)
    return compose(parts, DARK, least=((3, 'tsrqp'),))


class Figure(project.Figure):
    """Ember as it is drawn to one side."""
    size, pal, root = (W, H), PAL, 'body'
    loose = ('air', *views.PARTS)
    actions = {a: (n, beats) for a, (_, n, beats) in ACTIONS.items()}

    def __init__(self, view):
        self.name, self.view = view, views.VIEWS[VIEW[view]]
        self.sort({id(p): layers(p) for a in ACTIONS for p in poses(view, a)}, {'far air': 'air', 'smear': 'tail'})

    def rest(self):
        return poses(self.name, 'idle')[0]

    def poses(self, action):
        return poses(self.name, action)

    def canvas(self):
        return Canvas(W, H, CX, GY)

    def ends(self, part, pose):
        """A part's handle lies in its middle, and points up it."""
        x0, y0, x1, y1 = next((mask.getbbox() for name, _, mask in self.drawn(pose) if name == part and mask.getbbox()), (CX, GY - 8, CX, GY - 2))
        v = self.view
        return tuple((x * v.c, x * v.s, z) for x, z in (((x0 + x1) / 2 - CX, GY - (y0 + y1) / 2), ((x0 + x1) / 2 - CX, GY - y0)))


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'ember.pxo' if view == 'right' else f'ember-{VIEW[view]}.pxo')


def job(view):
    return path_of(view), len(build(Figure(view), path_of(view)))


if __name__ == '__main__':
    if '--look' in sys.argv:                        # all of its drawings in one picture
        from PIL import Image
        z, n = 3, 13
        ims = [flat(layers(p), PAL) for v, a in (('down', 'idle'), ('right', 'idle'), ('right', 'walk'), ('left', 'walk'), ('up', 'walk'), ('down', 'walk'), ('down', 'talk'), ('right', 'talk'), ('down', 'shake'), ('down', 'wag')) for p in poses(v, a)]
        im = Image.new('RGBA', (n * 58 * z, -(-len(ims) // n) * 58 * z), (66, 54, 74, 255))
        for i, q in enumerate(ims):
            q = q.crop((15, 8, 73, 66)).resize((58 * z, 58 * z), 0)
            im.alpha_composite(q, (i % n * 58 * z, i // n * 58 * z))
        im.save(sys.argv[-1])
        box = [q.getbbox() for q in ims]
        raise SystemExit(f'{len(ims)} drawings, {im.size}; they reach {min(b[0] for b in box)}..{max(b[2] for b in box)} x {min(b[1] for b in box)}..{max(b[3] for b in box)} of {W} x {H}')
    there = [path_of(v) for v in VIEW if os.path.exists(path_of(v))]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them')
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as at_once:
        for path, n in at_once.map(job, VIEW):
            print('wrote', path, n, 'frames')
