"""Who was in all that iron: the Forge Warden. The lava in it cools to a warm orange. It sits down by its anvil like a big, patient dog, shakes the soot off as a dog shakes off water,
and then it sees what lies there: a sword, and it is finished. It taps it with one finger, to be sure. The chain at its back wags. (docs/script/arc-5-two-pairs-of-hands.md:
"The golem sits down by the anvil like a big, patient dog.") The same solids as in the fight (drawing.py), from the front alone, as the others who don't walk about. From art/src:

    python3 -m handdrawn.golem.freed [--force]        writes art/handdrawn/forge-warden.pxo; then scripts/art cast

    shake 26    what is told above, once
    wag 12      it sits there and is glad: its chain wags, its head goes from one side to the other
    idle 8      it sits, and breathes
    talk 6      it has little to say, and that is a rumble
"""
import math
import os
import sys

from handdrawn.siren import project
from lib.pen import Canvas, Part, compose, curve, flat
from lib.plate import Frame, unit

from . import drawing, things
from .drawing import DARK, PAL, Eye, arm, ball, body, eyes, head, leg, loft
from .skeleton import Pose
from .views import VIEWS

W, H, CX, GY = 176, 136, 80, 116
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
PAL = {**PAL, **things.BRIGHT}
DARK = {**things.SHADE, **DARK}
VIEW = VIEWS['down']
OVER, TO = things.OVER, things.TO
SOOTY = {'g': 'e', 'f': 'd', 'e': 'c', 'd': 'b', 'c': 'b', 'b': 'a', '5': '3', '4': '2', '3': '1', '2': '1', 's': 'r', 'r': 'q', 'q': 'p'}
ANVIL = 13.0, -57.0                                 # there it stands, before it and to its left
SITS = dict(rf=(9, 21, 0, 0, 44), lf=(9, -21, 0, 0, -44), rh=(17, 18, 15), lh=(20, -13, 11), strikes=(0, -90), palm=62, grip=.12, elbows={1: (-.6, 1, .1), -1: (-.6, 1, .1)})   # its hammer and its hand are its forepaws


class Sit:
    """pose: how it sits (skeleton.Pose); tail: how far its chain swings, -1 to 1; soot: how much of it is still on it, 0 to 1; flies: what of it is in the air [(x, z, r)];
    lit: a glint, so far along the sword; ting: which drawing of that glint."""

    def __init__(self, name='', tail=0.0, soot=0, flies=(), lit=0, glint=None, **kw):
        self.name, self.tail, self.soot, self.flies, self.lit, self.glint = name, tail, soot, flies, lit, glint
        kw = {**dict(eye='soft', heat=.92, fire=1.05, lean=5, nod=2), **SITS, **kw}
        at = kw.pop('at', (0, 0, 0))
        self.pose = Pose(at=(at[0] - 3, at[1], at[2] - 9), **kw)


def chain(e, tail):
    """Links, from under its back out to its right side: one faces us, one shows its edge."""
    sway = 9 * tail
    pts = [(24, 5), (31, 2.6), (39, 2.6), (47 + .3 * sway, 5 + .2 * abs(sway)), (53 + .7 * sway, 11), (54 + 1.2 * sway, 18), (50 + 1.7 * sway, 25)]
    line = curve([(x, z, False) for x, z in pts], False, 6)
    way, last, n = 0.0, line[0], 0
    for q in line[1:]:
        way += math.dist(q, last)
        if way >= 5.4:
            u = unit((q[0] - back[0], q[1] - back[1], 0))
            up = tuple(-u[0] * OVER[k] + u[1] * (0, 0, 1)[k] for k in range(3))
            aside = tuple(u[1] * OVER[k] + u[0] * (0, 0, 1)[k] for k in range(3))
            o = tuple(-back[0] * OVER[k] + back[1] * (0, 0, 1)[k] - 12 * TO[k] for k in range(3))
            f = Frame(o, *((aside, TO) if n % 2 else (TO, aside)), up)
            seen = loft(e, f, [[(a, b, t) for a, b in ((1.1, 2.7), (1.1, -2.7), (-1.1, -2.7), (-1.1, 2.7))] for t in (-1, 6.6)], (0, 0))
            e.lay('chain', seen, lambda s, n=n: 'o' if not n % 2 and abs(s.p[1]) < 1.0 and 1.2 < s.t < 4.6 else 'e' if s.p[1] < -1 else 'd')
            way, n, back = 0.0, n + 1, q
        elif n == 0 and way == math.dist(q, last):
            back = last
        last = q


PARTS = ['chain', 'chimney', 'hips', 'right leg', 'left leg', 'belly', 'grate', 'yoke', 'right arm', 'left arm', 'head', 'right dome', 'left dome', 'hammer', 'left hand', 'anvil', 'sword']


def layers(q):
    cv = Canvas(W, H, CX, GY)
    e = Eye(cv, VIEW)
    pose = q.pose
    body(e, pose)
    for side in (1, -1):
        leg(e, pose, side)
        arm(e, pose, side)
    head(e, pose)
    eyes(e, pose)
    if q.soot:
        e.at = {k: (d, SOOTY.get(ch, ch) if n != 'grate' else ch, n, kept) for k, (d, ch, n, kept) in e.at.items()}
    chain(e, q.tail)
    f, r = ANVIL
    g = Frame((f, r, 0))
    drawing.anvil(e, things.COLD, g, 'anvil')
    way = tuple(-c for c in OVER)
    s = Frame(tuple(a + 17 * b for a, b in zip((f, r, things.FACE + 1.6), OVER)), way, TO, (0, 0, 1))
    things.done(e, s, 'sword', drawing.spot(VIEW, g.o), q.lit)
    out = e.parts(PARTS)
    air = Part(cv, 'air', edge=None)
    if pose.plume:
        c = pose.chest()(*drawing.STACK[1])
        for u, big in pose.plume:
            rows = drawing.PUFFS[big]
            air.stamp(rows, round(VIEW.at(*c)[0] - 6 * u) - len(rows[0]) // 2, round(VIEW.at(*c)[1] + 2 + 14 * u) + len(rows) // 2)
    for x, z, big in q.flies:
        air.fill(things.oval(big, big, x, z, 12), 'u')
        if big > 1.4:
            air.tone(things.oval(big * .7, big * .6, x - big * .2, z + big * .25, 10), 'v')
        if big > 2.4:
            air.tone(things.oval(big * .4, big * .34, x - big * .3, z + big * .4, 10), 'w')
    glint = Part(cv, 'glint', edge=None)
    if q.glint is not None:
        x, z = VIEW.at(*s(12 + q.lit, 0, 1))
        glint.stamp(things.GLINTS[q.glint], round(x) - 2, round(z) + 2)
    return compose([p for p in (*out.values(), air, glint) if p.mask.getbbox()], DARK, least=((4, 'edcba'), (3, 'rqp')))


def sin(i, n, late=0.0):
    return math.sin(math.tau * (i / n - late))


def flying(k, n=9):
    """The soot that it shakes off, k of the way (0 to 1)."""
    out = []
    for q in range(n):
        side = 1 if q % 2 else -1
        u = min(1, k * (1 + .13 * (q % 4)))
        x = side * (30 + 26 * u + 3 * (q % 3))
        z = 44 + 6 * (q % 5) + 34 * u * (1 - u) * 1.6 - 50 * u * u
        if z > 1:
            out.append((x, z, (3.4 - 2.4 * u) * (.7 + .1 * (q % 4))))
    return tuple(out)


REACH = dict(lh=(20, -36, 27), grip=.3, palm=0, elbows={1: (-.6, 1, .1), -1: (-.3, 1, .2)})
SHAKE = [
    Sit(eye='out', heat=.4, fire=.4, nod=24, soot=1), Sit(eye='shut', heat=.5, fire=.5, nod=24, soot=1), Sit(eye='shut', heat=.6, fire=.6, nod=20, soot=1), Sit(heat=.75, fire=.8, nod=12, soot=1),
    Sit(nod=2, soot=1), Sit(look=26, cock=5, nod=4, soot=1), Sit(look=26, cock=5, nod=4, soot=1),
    Sit(eye='shut', look=-6, twist=-10, tilt=-3, cock=-8, soot=1, nod=12),            # and it shakes itself: its head first, then all of it
    Sit(eye='shut', look=30, twist=16, tilt=5, cock=18, soot=1, flies=flying(.1), tail=-.6),
    Sit(eye='shut', look=-32, twist=-18, tilt=-6, cock=-20, soot=1, flies=flying(.28), tail=.8),
    Sit(eye='shut', look=32, twist=18, tilt=6, cock=20, flies=flying(.45), tail=-.9),
    Sit(eye='shut', look=-28, twist=-15, tilt=-5, cock=-17, flies=flying(.62), tail=.8),
    Sit(eye='shut', look=18, twist=9, tilt=3, cock=10, flies=flying(.8), tail=-.5),
    Sit(eye='shut', look=-6, twist=-3, cock=-4, flies=flying(.94), tail=.2), Sit(eye='wide', nod=0, plume=[(.1, 1)]),
    Sit(eye='wide', look=-34, nod=10, twist=-8, plume=[(.45, 2)]), Sit(eye='wide', look=-38, nod=14, twist=-10, tilt=-3, plume=[(.8, 1)]), Sit(eye='wide', look=-38, nod=14, twist=-10, tilt=-3),
    Sit(look=-38, nod=16, twist=-12, tilt=-5, lean=8, **{**REACH, 'lh': (22, -34, 36)}),
    Sit(look=-38, nod=18, twist=-13, tilt=-6, lean=9, lit=8, glint=2, **{**REACH, 'lh': (23, -37, 28)}), Sit(eye='wide', look=-38, nod=14, twist=-11, tilt=-4, lean=7, lit=18, glint=3, **{**REACH, 'lh': (21, -33, 38)}),
    Sit(eye='wide', look=-36, nod=10, twist=-9, tilt=-2, lit=28, glint=1, **{**REACH, 'lh': (20, -28, 34)}),
    Sit(look=-16, nod=4, twist=-4, tail=.3), Sit(nod=-2, tail=-.5, plume=[(.12, 1)]), Sit(eye='glad', nod=-3, cock=7, tail=.8, plume=[(.42, 2)]), Sit(eye='glad', nod=-3, cock=9, tail=-.8, plume=[(.75, 1)])]
WAG = [Sit(eye='glad' if i in (2, 3, 4, 8, 9, 10) else 'soft', nod=-2 + 1.4 * sin(i, 6), cock=9 * max(-1, min(1, 1.6 * sin(i, 12, .06))), tail=[0, .9, .9, 0, -.9, -.9][i % 6], breath=.3 * sin(i, 12), twist=2 * sin(i, 6),
           plume=[((i / 12 + .1) % 1, 1 if i in (0, 1, 9, 10, 11) else 2)], lit=(0, 0, 0, 0, 10, 20, 30, 0, 0, 0, 0, 0)[i], glint=(None, None, None, None, None, 2, None, None, None, None, None, None)[i]) for i in range(12)]
IDLE = [Sit(nod=1 + 1.6 * sin(i, 8, .1), at=(0, 0, .8 * sin(i, 8)), breath=.35 * sin(i, 8, .05), tail=.35 * sin(i, 8), plume=[((i / 8 + .1) % 1, 1 if i in (0, 6, 7) else 2)]) for i in range(8)]
TALK = [Sit(nod=1 + 2 * sin(i, 6), jaw=(0, .5, .9, .3, .8, .4)[i], cock=4 * sin(i, 6, .2), tail=.3 * sin(i, 6), breath=.3 * (i % 2)) for i in range(6)]
ACTIONS = {'idle': IDLE, 'talk': TALK, 'shake': SHAKE, 'wag': WAG}
for _a, _ps in ACTIONS.items():
    for _i, _p in enumerate(_ps):
        _p.name = f'{_a} {_i}'


class Flat:
    """The drawings are laid out on the picture itself: across, and up."""
    at = staticmethod(lambda x, z: (x, z))


class Figure(project.Figure):
    size, pal, root = (W, H), PAL, 'hips'
    loose = ('glint', 'air', *(p for p in reversed(PARTS) if p != 'hips'))
    actions = {a: (len(ps), 1) for a, ps in ACTIONS.items()}

    def __init__(self):
        self.name, self.view = 'down', Flat
        self.sort({id(p): layers(p) for ps in ACTIONS.values() for p in ps}, {})

    def rest(self):
        return ACTIONS['idle'][0]

    def poses(self, action):
        return ACTIONS[action]

    def canvas(self):
        return Canvas(W, H, CX, GY)

    def ends(self, part, pose):
        """A part's handle lies in its middle, and points up it."""
        x0, y0, x1, y1 = next((mask.getbbox() for name, _, mask in self.drawn(pose) if name == part and mask.getbbox()), (CX, GY - 8, CX, GY - 2))
        return ((x0 + x1) / 2 - CX, GY - (y0 + y1) / 2), ((x0 + x1) / 2 - CX, GY - y0)


PATH = os.path.join(ROOT, 'handdrawn', 'forge-warden.pxo')


def one(a):
    return flat(layers(ACTIONS[a[0]][a[1]]), PAL)


if __name__ == '__main__':
    if '--look' in sys.argv:                        # all of its drawings in one picture: --look ZOOM [action ...] PATH
        from concurrent.futures import ProcessPoolExecutor

        from PIL import Image
        z, acts = int(sys.argv[2]), sys.argv[3:-1] or list(ACTIONS)
        with ProcessPoolExecutor(8) as ex:
            ims = list(ex.map(one, [(a, i) for a in acts for i in range(len(ACTIONS[a]))]))
        n = 7
        im = Image.new('RGBA', (n * W, -(-len(ims) // n) * H), (109, 93, 108, 255))
        for i, q in enumerate(ims):
            im.alpha_composite(q, (i % n * W, i // n * H))
        im.resize((im.width * z, im.height * z), 0).convert('RGB').save(sys.argv[-1])
        raise SystemExit(f'{len(ims)} drawings, extent {[max(b) if k > 1 else min(b) for k, b in enumerate(zip(*(q.getbbox() for q in ims)))]} in {W, H}')
    if os.path.exists(PATH) and '--force' not in sys.argv:
        raise SystemExit(f'{PATH} exists: it is the master now (edit it in Pixelorama); pass --force to redo it')
    print('wrote', PATH, len(project.build(Figure(), PATH)), 'frames')
