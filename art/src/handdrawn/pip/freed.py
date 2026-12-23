"""Pip: who was under the blanket, and is there still when the dark has burned off. Wren's little brother, eight years old: her uneven
haircut, a patched tunic, bare feet, a gap between his teeth, and under his arm the toy guard that is painted to look like her.

    python3 -m handdrawn.pip.freed      writes art/handdrawn/pip-boy.pxo (from the side, facing right), pip-boy-down.pxo, pip-boy-up.pxo
                                        and pip-boy-side-left.pxo, the masters from then on: he is in the cast (cast/beasts.py reads the
                                        projects). It refuses to overwrite them unless given --force.
"""
import math
import os
import sys

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.sentinel.drawing import spot
from handdrawn.thornmother.project import build
from lib.pen import Canvas, Part, compose, flat, lick, ribbon
from lib.plate import Frame, look, step, turned

from .drawing import EAR, HAIR, SIDE, SKULL, TOY, _lay, _put, beside, hairline, skin, tipped
from .palette import DARK, PAL
from .skeleton import DEPTH, View, mix, near

W, H, CX, GY = 64, 56, 32, 46                       # the cast's cell, his middle and the ground row under him
TAU = 2 * math.pi
TUNIC, CHIN = turned((2.6, 4.8, 4.8, 5.8), (4.8, 4.3, 4.3, 5.3), (7.8, 3.8, 3.8, 4.8), (10.2, 3, 3, 3.6)), 10.8      # he is a head smaller than she is
VIEWS = {'down': View(-90), 'side': View(0), 'up': View(90), 'side-left': View(180)}

# his face, from the front (0) and the side (2), as in drawing.py: the eyes and the brows over them, the mouth. From the side the white of
# his eye lies behind the pupil, there is skin between the eye and the edge of his face, and the mouth runs out to that edge
EYES = {'open': {0: (['.kk....kk.', '..........', '..........', '.kk....kk.', 'WWi....iWW', 'WWk....kWW'], -5, 11), 2: (['.kk', '...', '...', 'kk.', 'Wi.', 'Wk.'], 3, 11)},
        'wide': {0: (['.kk....kk.', '..........', 'kkk....kkk', 'WiW....WiW', 'WkW....WkW', 'WWW....WWW'], -5, 12), 2: (['kk', 'Wi', 'Wk', 'WW'], 3, 9)},
        'shut': {0: (['.kk....kk.', '..........', '..........', '..........', 'k..k..k..k', '.kk....kk.'], -5, 11), 2: (['..kk', '....', '....', '....', 'k..k', '.kk.'], 2, 11)},
        'glad': {0: (['.kk....kk.', '..........', '..........', '.kk....kk.', 'k..k..k..k', 'p........p'], -5, 11), 2: (['..kk', '....', '....', '.kk.', 'k..k', 'p...'], 2, 11)}}
SAYS = {'grin': {0: (['xWkWWx', '.xxxx.'], -3, 3), 2: (['xWW', '.xx'], 4, 3)}, 'small': {0: (['.xx.'], -2, 3), 2: (['xx'], 5, 3)},
        'oh': {0: (['.xx.', 'xkkx', '.xx.'], -2, 4), 2: (['.x', 'xk', '.x'], 5, 4)}, 'talk': {0: (['xWkWWx', 'xkkkkx', '.xxxx.'], -3, 4), 2: (['xWW', 'xkk', '.xx'], 4, 4)}}
BEHIND = ['..JKKJ..', '.JKKJJJ.', '.JKJJJJ.', '.JJKJJJ.', '..JKJJ..', '...KJ...', '..FKJF..', 'KFFKJFF.', 'KFFJJFF.', 'Kr.FFFr.', 'K..F.F..', '..II.II.', '..IJ.IJ.']      # the toy, from behind


class Pose:
    """hop: how high he is off the ground; step: how far his right and left foot are ahead; bow, gaze, cock: his head down, to his
    right, tilted, in degrees; eyes, says: his face; toy: where he holds it (f, r, z); arm: where his left hand is."""

    def __init__(self, hop=0.0, step=(0.0, 0.0), bow=0.0, gaze=0.0, cock=0.0, eyes='open', says='grin', toy=(3.4, 7, 2.6), arm=(1, -6.8, 4.2), breath=0):
        self.hop, self.step, self.bow, self.gaze, self.cock, self.eyes, self.says, self.toy, self.arm = hop, step, bow, gaze, cock, eyes, says, toy, arm
        self.body = Frame((0, 0, hop))
        self.head = self.body.turned((.8, 0, CHIN + breath), gaze, bow, cock)
        self.beside = self.body.turned((.8, 0, CHIN + breath), 0, bow, 0)         # from the side he only nods: turned to us or away, it is another face


def idle(i):
    """He can't stand still: he rocks on his heels, looks up at whoever is there, and grins."""
    return Pose(hop=(0, 0, 0, 0, 1, 0, 0, 0)[i], breath=(0, 0, 1, 1, 0, 0, 1, 1)[i], cock=(0, 0, 0, 4, 4, 0, 0, 0)[i], eyes='shut' if i == 6 else 'open', arm=((1, -6.8, 4.2), (2, -7, 4.4), (3, -7, 4.8))[(0, 1, 2, 1, 0, 0, 0, 0)[i]])


def walk(i):
    t = TAU * i / 8
    s = math.sin(t)
    return Pose(hop=1.6 * abs(math.cos(t)), step=(3 * s, -3 * s), cock=3 * s, toy=(3.4 + .8 * s, 7, 2.6 + abs(math.cos(t))), arm=(1 + 4 * s, -6.6, 4.6 + abs(s)))


def talk(i):
    """He tells all of it at once, and shows his guard."""
    up = (0, 3, 5, 5, 3, 0)[i]
    return Pose(says=('talk', 'grin', 'talk', 'talk', 'grin', 'talk')[i], eyes='glad' if i in (3, 4) else 'open', hop=(0, 0, 1, 0, 0, 0)[i], toy=(4.4, 7 + .4 * up, 2.6 + .9 * up), arm=(5, -6.6, 6 + up * .5), cock=(0, 2, 5, 5, 2, 0)[i])


def shake(i):
    """He rubs the sleep out of his eyes, looks about him; his guard is still there; and he holds her tight."""
    rub = (7.6, -4.6, 15.4 + i % 2)
    return [Pose(eyes='shut', says='small', arm=rub, bow=8, cock=-6), Pose(eyes='shut', says='small', arm=rub, bow=10, cock=-9), Pose(eyes='shut', says='oh', arm=rub, bow=4, cock=-6),
            Pose(eyes='wide', says='small', gaze=-20, arm=(3, -7, 5)), Pose(eyes='wide', says='small', gaze=20, arm=(3, -7, 4.6)), Pose(eyes='open', says='small', gaze=16, bow=12, cock=8),
            Pose(eyes='glad', says='grin', toy=(5, 6.2, 2.2), arm=(8, 1.6, 6), cock=9), Pose(eyes='glad', says='grin', toy=(5, 6, 2.8), arm=(8, 2, 6.6), cock=11, hop=1)][i]


ACTIONS = {'idle': (idle, 8), 'walk': (walk, 8), 'talk': (talk, 6), 'shake': (shake, 8)}
BEATS = {'idle': 2, 'shake': 2}
_made = {a: [make(i) for i in range(n)] for a, (make, n) in ACTIONS.items()}


def draw(view, p):
    cv, v, f, h = Canvas(W, H, CX, GY), VIEWS[view], p.body, p.head
    turn = {'down': 0, 'side': 2, 'side-left': -2, 'up': 4}[view]
    h = p.beside if abs(turn) == 2 else h
    parts, snap, hs = [], spot(v, f.o), spot(v, h.o)

    def key(q):
        return v.near(q[0], q[1]) + DEPTH * q[2]
    for side in (1, -1):
        leg = Part(cv, f'{SIDE[side]} leg')
        go = p.step[0 if side > 0 else 1]
        a, b = f(0, side * 2.6, 4.2), (go, side * 2.8, .9 + max(0, p.hop - .6) + max(0, go) * .3)
        (x0, z0), (x1, z1) = v.at(*a), v.at(*b)
        x1, z1 = near(x1), near(z1)
        leg.fill(ribbon([(x0 + snap[0], z0 + snap[1]), (x1 + .2, z1 + .4)], [3.4, 3]), 'q')
        leg.stamp(['.r.', 'srs'] if abs(v.s) > .5 else ['.rr', 'srss'] if v.c > 0 else ['.rr.', 'ssrs'], x1 - (1 if v.c > -.5 else 2), z1 + 1)
        parts.append((-60 + key(b), leg))
    body = Part(cv, 'tunic')
    _lay(body, look(v, f, TUNIC, DEPTH, snap), lambda s: 'D' if abs(s.a + 38) < 24 and 3.8 < s.t < 6.6 or abs(s.a - 150) < 20 and 5.8 < s.t < 8.6 else 'ABC'[step(s.light, .1, .66)])
    mid = key(f(0, 0, 6))
    parts.append((mid, body.tidy(gap=0, passes=1)))
    head = Part(cv, 'head')
    _lay(head, look(v, h, SKULL, DEPTH, hs), lambda s: skin(s, turn))
    head.tidy(gap=0, passes=1)
    x, z = v.at(*h(0, 0, 0))
    x, z = near(x + hs[0]) - (turn < 0), near(z + hs[1]) - {0: 2, 2: 0}.get(abs(turn), 0)
    look_ = turn
    if abs(turn) < 3:
        for q in (EYES[p.eyes], SAYS[p.says]):
            rows, left, up = q[abs(look_)]
            dx, dz = tipped(v, h, rows, left, up, turn)
            _put(head, rows, left, up, x + dx + near(-p.gaze / 14 if turn == 0 else 0), z + dz, turn)
        if turn:
            _put(head, *EAR, x, z, turn)
    top = mid + 20
    parts.append((top, head))
    hair = Part(cv, 'hair')
    for a, b, w in (((-2, 1.4, 14.6), (-5.4, 4, 17.2), 4), ((1, -2, 14.6), (-.6, -5.6, 16.4), 3.8), ((-6, -2, 9), (-10.4, -3.4, 8.4), 4)):
        (x0, z0), (x1, z1) = v.at(*h(*a)), v.at(*h(*b))
        if math.dist((x0, z0), (x1, z1)) > 2:
            hair.fill(lick(x0 + hs[0], z0 + hs[1], math.degrees(math.atan2(z1 - z0, x1 - x0)), math.dist((x0, z0), (x1, z1)), w, .2), 'l')
    _lay(hair, look(v, h, HAIR, DEPTH, hs), lambda s: None if s.t < (beside(s.a) if abs(turn) == 2 else hairline(s.a)) else 'klmn'[step(s.light + .16 * math.sin(math.radians(s.a) * 8 + .4 * s.t), .04, .5, .88)], crease=False)
    parts.append((top + .1, hair.tidy(gap=0, passes=1)))
    toy = Part(cv, 'toy')
    lifted = max(0, p.toy[2] - 2.6)
    ahead = 4 + .95 * lifted if abs(turn) == 2 else 0       # from the side he holds her out before him, clear of his face when he lifts her,
    ours = p.toy[1] * (-1 if turn == -2 else 1)             # and always on our side
    held = f(p.toy[0] + ahead, ours, p.toy[2])
    x, z = v.at(*held)
    x, z = near(x + snap[0]), near(z + snap[1])
    if turn == 4:
        toy.stamp(BEHIND, x - 4, z + 13)
    else:
        _put(toy, *TOY[abs(turn)], x, z, turn)
    parts.append((mid + 8 if turn != 4 else mid - 5, toy))   # she is on our side of him, but for his back
    for side in (1, -1):
        if side * turn == -2:                               # from the side one arm is seen, the nearer, and it holds her
            continue
        hugs = side > 0 or turn == -2 or p.arm[0] > 7 and p.arm[2] < 8       # this hand holds her
        w = f(p.toy[0] + ahead + (1 if abs(turn) != 2 else -1.4), ours - (1 if side > 0 else -1 if turn == -2 else 2.4), p.toy[2] + 5) if hugs else f(*p.arm)
        s = f(0, side * 4.6, 8.8)
        e = mix(s, w, .5)
        e = e[0] - 1, e[1] + side * 1.6, e[2] - 2
        pts = [(a + snap[0], b + snap[1]) for a, b in (v.at(*q) for q in (s, e, w))]
        arm, fist = Part(cv, f'{SIDE[side]} arm'), Part(cv, f'{SIDE[side]} fist', edge=None if hugs else 'o', crease=False)
        arm.fill(ribbon(pts, [3.4, 3.4, 3]), 'B')
        arm.tone(ribbon([(a - .5, b + .8) for a, b in pts], [1.4, 1.4, 1.2]), 'C')
        x1, z1 = near(pts[-1][0]), near(pts[-1][1])
        if hugs and turn == 0:                              # his sleeve goes behind her, his fingers come round her
            fist.stamp(['ss', 'sr', 'rq'], near(x) + (2 if side > 0 else 3), z + 6)
        elif hugs and turn != 4:
            fist.stamp(['ss', 'rq'], near(x) - (3 if turn > 0 else -2), z + 6)
        elif not hugs:
            fist.stamp(['ss', 'rq'], x1 - 1, z1 + 1)
        n = v.near(*mix(e, w, .5)[:2]) - v.near(*f.o[:2])
        up = w[2] - f.o[2] > 12 and not hugs                # (a sleeve never covers her)
        parts.append((top + 5 if up else mid + 4 if turn != 4 or n > 0 else mid - 3, arm))
        parts.append((top + 6 if up else mid + 9 if turn != 4 or n > 0 else mid - 2, fist))
    return [q for _, q in sorted(parts, key=lambda q: q[0]) if q.mask.getbbox()]


def layers(view, p):
    return compose(draw(view, p), DARK, least=((3, 'edcba'),))


def ink(view, p):
    return flat(layers(view, p), PAL)


class Figure(project.Figure):
    """Him in one view."""
    size, pal, loose, root, rest = (W, H), PAL, ('toy',), 'tunic', Pose
    actions = {a: (n, BEATS.get(a, 1)) for a, (_, n) in ACTIONS.items()}

    def __init__(self, view):
        self.name, self.view = view, VIEWS[view]
        self.sort({id(p): layers(view, p) for ps in _made.values() for p in ps}, {'hair': 'head', 'left fist': 'left arm', 'right fist': 'toy'})

    def poses(self, action):
        return _made[action]

    def canvas(self):
        return Canvas(W, H, CX, GY)

    def ends(self, part, p):
        side = -1 if part.startswith('left') else 1
        if part.endswith('leg'):
            return p.body(0, side * 2.6, 4.2), (p.step[0 if side > 0 else 1], side * 2.8, 1)
        if part.endswith('arm'):
            return p.body(0, side * 4.6, 8.8), p.body(*(p.arm if side < 0 else (p.toy[0] + 2, p.toy[1], p.toy[2] + 3)))
        return {'tunic': (p.body(0, 0, 2.6), p.body(0, 0, 10)), 'toy': (p.body(*p.toy), p.body(p.toy[0], p.toy[1], p.toy[2] + 12))}.get(part, (p.head.o, p.head(0, 0, 14)))


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'pip-boy.pxo' if view == 'side' else f'pip-boy-{view}.pxo')


if __name__ == '__main__':
    if os.path.exists(path_of('side')) and '--force' not in sys.argv:
        raise SystemExit(f'{path_of("side")} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    for name in VIEWS:
        print('wrote', path_of(name), len(build(Figure(name), path_of(name))), 'frames')
