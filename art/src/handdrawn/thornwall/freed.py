"""What it was: the Gate of Sylvanreach. "The rot burns away. The thorns relax and part. A path opens into the forest." (docs/script/arc-7-you-didnt-ask.md) Its legs were the two posts, and there they
stand; the halves of the arch on its shoulders have met; the wings that it carried on its arms hang on the posts again, and stand open, half a silver leaf on each. It is blackthorn, and it flowers before it has
a leaf. In the fork of the arch is the nest, and who slept in there for seventy years sits up and sings. The same solids as in the fight (drawing.py), from the front alone. From art/src:

    python3 -m handdrawn.thornwall.freed [--force]        writes art/handdrawn/gate-of-sylvanreach.pxo; then scripts/art cast

    shake 20    the wings swing open, too far, and back; the bird wakes, stretches, and tries its voice
    idle 16     petals come down; now and then it sings
"""
import math
import os
import sys

from builders.common import ROOT
from handdrawn.siren import project
from lib.pen import Canvas, Part, compose, flat
from lib.plate import Frame, unit

from . import drawing, things
from .drawing import TAU, Eye, cord, flowers, hose, loft, rod, thorn, tone, turned
from .palette import PAL
from .skeleton import clamp, mix, near
from .views import VIEWS

W, H, CX, GY = 176, 136, 88, 116
PAL = {**PAL, **things.MORE}
DARK = things.DIM
VIEW = VIEWS['down']
POST = 33.0                                         # so far from its middle stands a post
ARCH = ((0, POST, 36), (0, 36.6, 45), (0, 37, 54), (0, 33, 63), (0, 24.4, 71), (0, 12.6, 78), (0, -.6, 83))          # the right half of the arch,
STOUT = (6.6, 6.2, 5.6, 5.0, 4.4, 3.9, 3.4)                                                                            # and how thick it is there
SNAP = (0, 0)
NEST = 2.0, 0.0, 62.0
PARTS = ['right arch', 'left arch', 'nest', 'right post', 'left post', 'right wing', 'left wing']


class Gate:
    """swing: how far its wings stand open, 0 (shut) to 1 (laid back against the wall); bird: which of its drawings (things.SINGS), None: it sleeps; up: how far it has lifted itself; petals: where they are in their fall, 0 to 1."""

    def __init__(self, name='', swing=1.0, bird=0, up=0, petals=0.0, breath=0.0):
        self.name, self.swing, self.bird, self.up, self.petals, self.breath = name, swing, bird, up, petals, breath

    def wing(self, side):
        """A wing on its post: up goes on along it, its own right is its upper edge (the left one's lower)."""
        a = math.radians(6 + 142 * self.swing)      # from across the way, past us, and round to the wall
        d = math.sin(a), -side * math.cos(a), 0
        f = (-side * d[1], side * d[0], 0)
        o = 4.4 * d[0], side * (POST - 1) + 4.4 * d[1], 19.0
        return Frame(tuple(p + 6 * q - 6 * r for p, q, r in zip(o, d, f)), f, (0, 0, side), d)


def post(e, side):
    name, g = f'{drawing.SIDE[side]} post', Frame()
    a, b = (0, side * POST, 40), (0, side * POST, 1)
    ax = e.way((0, 0, 1))
    e.lay(name, rod(e, a, b, ((-.06, 6.4), (.4, 6.6), (.8, 7.4), (1, 9.4)), SNAP), lambda s: cord(e, s, ax, 7, 4, 10.0, .2 * side))
    for d, long, big in ((-72, 7, 2.6), (-30, 10, 3.0), (10, 11.4, 3.2), (50, 9.6, 3.0), (96, 6.6, 2.6), (180, 5, 2.8)):
        c, s = math.cos(math.radians(d)), side * math.sin(math.radians(d))
        pts = [(b[0] + 3.4 * c, b[1] + 3.4 * s, 3), (b[0] + (5 + long * .5) * c, b[1] + (5 + long * .5) * s, 3.4), (b[0] + (5 + long) * c, b[1] + (5 + long) * s, .8)]
        e.lay(name, hose(e, pts, [big, big * .8, .5], (0, 0, 1), SNAP, n=10), lambda t: tone(t.light))
    for z, s, long in ((29, -1, 6.4), (15, 1, 6)):
        thorn(e, name, g, (2, side * (POST + 5 * s), z), (.4, side * s, .35), long, 1.7, SNAP)


def arch(e, side):
    name = f'{drawing.SIDE[side]} arch'
    pts = [(x, side * y, z) for x, y, z in ARCH]

    def bark(s):
        p = s.a / 360 * 3 + s.t * 6.4 * side
        y = p - math.floor(p)
        return 'a' if y < .17 else tone(s.light - .55 * (2 * y - 1.1) * (1 if s.light > .2 else .6))
    e.lay(name, hose(e, pts, STOUT, (1, 0, 0), SNAP, n=14), bark)
    for i, way, long in ((1, (.35, side, .1), 7), (3, (.3, side, .7), 7.6), (5, (.2, side * .4, 1), 6)):
        d = unit(way)
        thorn(e, name, Frame(tuple(p + STOUT[i] * .6 * w for p, w in zip(pts[i], d))), (0, 0, 0), way, long, 1.6, SNAP, .3)


def nest(e):
    f = Frame(NEST)
    bowl = turned((-5.4, 3.0), (-4.4, 5.4), (-2, 7.6), (0, 8.0), (0, 6.2), (-2, 4.8), n=18)
    e.lay('nest', loft(e, f, bowl, SNAP, caps=False, inside=True), lambda s: 'ghi'[clamp(int((s.light + .45 * math.sin(math.radians(s.a) * 7 + s.t * 1.7)) * 1.9), 0, 2)])
    for s, z in ((1, -4), (-1, -4)):                # the canes that carry it
        e.lay('nest', hose(e, [(0, 25 * s, 69), (2, 14 * s, 60), (4, 0, NEST[2] + z)], [2.4, 2.0, 1.6], (1, 0, 0), SNAP, n=8), lambda t: tone(t.light))


def twigs():
    """Where it flowers: [(the place, the parts it may lie on, when)]"""
    out = []
    for side in (1, -1):
        name = drawing.SIDE[side]
        pts = [(x, side * y, z) for x, y, z in ARCH]
        for n in range(38):
            i, a = 6 * (n * .7549 % 1), TAU * (n * .5698 % 1)
            j = min(int(i), 5)
            q, thick = mix(pts[j], pts[j + 1], i - j), STOUT[j] * .85
            out.append(((q[0] + thick * abs(math.cos(a)), q[1] + thick * math.sin(a), q[2] + thick * math.sin(a) * .6), (f'{name} arch',), .02 + .5 * (n * .618 % 1)))
        for n in range(16):
            z, a = 36 * (n * .7549 % 1) + 4, math.pi * (n * .5698 % 1) - math.pi / 2
            out.append(((6.4 * math.cos(a), side * POST + 6.4 * math.sin(a), z), (f'{name} post',), .1 + .7 * (n * .382 % 1)))
    return out


def oval(p, rx, ry, x, z, ch):
    p.fill([(x + rx * math.cos(TAU * k / 14), z + ry * math.sin(TAU * k / 14)) for k in range(14)], ch)


def layers(q):
    cv = Canvas(W, H, CX, GY)
    e = Eye(cv, VIEW)
    e.body_snap = SNAP
    for side in (1, -1):
        arch(e, side)
        post(e, side)
        drawing.wing(e, q, side, SNAP)
    nest(e)
    flowers(e, twigs(), 1.0)
    out = e.parts(PARTS)
    b = Part(cv, 'bird', crease=False)
    x, z = near(VIEW.at(*NEST)[0]), near(VIEW.at(*NEST)[1])
    if q.bird is None:                              # asleep: a round back, its beak in its feathers
        b.stamp(['..hhh...', '.hhihh..', 'ghhhihh.', 'gghhhihg'], x - 4, z + 5)
    else:
        b.stamp(things.SINGS[q.bird], x - 5, z + 7 + q.up)
    fall = Part(cv, 'petals', edge=None)
    for k in range(9):
        t = (q.petals + k * .387) % 1
        side = 1 if k % 2 else -1
        px, pz = side * (8 + 30 * things.mess(k, 91)) + 5 * math.sin(TAU * (t * 1.5 + k * .3)), 76 - 74 * t - 6 * things.mess(k, 92)
        if pz > 1:
            fall.stamp(things.PETALS[(k + int(t * 12)) % 4], near(px), near(pz))
    return compose([p for p in (*[out[n] for n in PARTS if n in out], b, fall) if p.mask.getbbox()], DARK, least=drawing.LEAST)


def ease(k):
    return k * k * (3 - 2 * k)


SWING = (.08, .08, .14, .3, .55, .82, 1.04, 1.14, 1.1, 1.0, .95, .98, 1, 1, 1, 1, 1, 1, 1, 1)
WAKES = (None, None, None, None, None, None, None, None, None, 0, 0, 0, 3, 3, 1, 2, 1, 3, 1, 0)
SHAKE = [Gate(swing=SWING[i], bird=WAKES[i], up=(0, 1)[i in (10, 15)], petals=i / 20) for i in range(20)]
IDLE = [Gate(bird=(0, 0, 0, 0, 0, 3, 1, 2, 1, 3, 1, 2, 1, 0, 0, 0)[i], up=(0, 1)[i in (7, 11)], petals=i / 16) for i in range(16)]
ACTIONS = {'idle': IDLE, 'shake': SHAKE}
for _a, _ps in ACTIONS.items():
    for _i, _p in enumerate(_ps):
        _p.name = f'{_a} {_i}'


class Flat:
    """The drawings are laid out on the picture itself: across, and up."""
    at = staticmethod(lambda x, z: (x, z))


class Figure(project.Figure):
    size, pal, root = (W, H), PAL, 'right post'
    loose = ('petals', 'bird', *(p for p in reversed(PARTS) if p != 'right post'))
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


PATH = os.path.join(ROOT, 'handdrawn', 'gate-of-sylvanreach.pxo')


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
        im = Image.new('RGBA', (n * W, -(-len(ims) // n) * H), (44, 78, 68, 255))
        for i, q in enumerate(ims):
            im.alpha_composite(q, (i % n * W, i // n * H))
        im.resize((im.width * z, im.height * z), 0).convert('RGB').save(sys.argv[-1])
        raise SystemExit(f'{len(ims)} drawings, extent {[max(b) if k > 1 else min(b) for k, b in enumerate(zip(*(q.getbbox() for q in ims)))]} in {W, H}')
    if os.path.exists(PATH) and '--force' not in sys.argv:
        raise SystemExit(f'{PATH} exists: it is the master now (edit it in Pixelorama); pass --force to redo it')
    print('wrote', PATH, len(project.build(Figure(), PATH)), 'frames')
