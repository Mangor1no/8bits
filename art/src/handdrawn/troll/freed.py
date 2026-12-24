"""Who was under all that snow: Old Grumbles, a huge fluffy troll who naps by the pass every winter. The same body, posed by the same skeleton, so one sees at once
that it is him; but his pelt is white, his brows don't scowl, and his eyes are never more than half open. He has kept his nightcap on. From the front alone, as the
others who were rooted. From art/src:

    python3 -m handdrawn.troll.freed [--force]          writes art/handdrawn/old-grumbles.pxo; then scripts/art cast

    idle 8, talk 6      he sits there and tries to stay awake
    shake 8             the last snow flies off, he yawns as wide as he can, and topples over
    wag 8               asleep across the path, like a giant pillow
"""
import copy
import math
import os
import sys

from handdrawn.sentinel.drawing import spot
from handdrawn.siren import project
from lib.pen import Canvas, Part, compose, flat
from lib.plate import Frame, look, turned

from .drawing import DEPTH, EYE, Eye, ball, cap, ear, head, jaw_frame, paw, shag, tube
from .palette import DARK
from .palette import PAL as NIGHT
from .poses import KNUCKLES, REST, SITS, between
from .skeleton import Pose as Bones
from .skeleton import BIG, near, staged
from .views import VIEWS
from .views import draw as draw_troll

TAU = math.tau
W, H, CX, GY = 176, 128, 88, 104
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
WHITE = {'1': (98, 104, 152), '2': (142, 152, 194), '3': (186, 198, 226), '4': (224, 232, 246), '5': (255, 254, 246)}
PAL = {**NIGHT, **WHITE, 'o': (44, 42, 80), **dict(zip('abcde', WHITE.values())), 'O': (92, 102, 156),                                   # his pelt; its line
       'p': (52, 58, 96), 'q': (82, 94, 134), 'r': (114, 132, 168), 's': (146, 168, 196), 't': (188, 206, 220),                          # his skin
       'y': (222, 150, 168), 'z': (246, 190, 196), 'K': (38, 26, 48), 'g': (98, 62, 66), 'V': (255, 255, 255)}                             # his cheeks; his eyes


class Pose(Bones):
    """eye: 'half', 'open', 'shut' or 'tight'. lies: he lies there, and has breathed in so far. zs: how far his snores have risen, 0 to 1. puffs: the snow flies up under him."""

    def __init__(self, lies=None, zs=None, puffs=False, name='', **kw):
        super().__init__(**{'snow': 0.0, 'brow': 14.0, 'eye': 'half', **kw})
        self.lies, self.zs, self.puffs, self.name, self.view = lies, zs, puffs, name, 'down'

    def skull(self):
        if self.lies is None:
            return super().skull()
        f = Frame((27, 36, 20.4 + .9 * self.lies)).turned(pitch=2 - 3 * self.lies, roll=12, yaw=6)                        # his chin on his hands
        return Frame(f.o, *(tuple(BIG * q for q in w) for w in (f.f, f.r, f.u)))


# his eyes, the right one: under a heavy lid
EYES = {'half': ['.qqqq.', 'qssssr', 'KKKKKK', '.KVgK.', '..KK..'], 'open': ['.qqqq.', 'KKKKKK', 'KVVgKK', 'KVggKK', '.KKKK.'], 'shut': ['......', '.ssss.', 'K....K', '.KKKK.', '......'],
        'tight': ['......', 'KK....', '..KKK.', 'KK....', '......']}


def eyes(cv, v, pose, snap=(0, 0)):
    p, f = Part(cv, 'eyes', edge=None, crease=False), pose.skull()
    for side in (1, -1):
        x, z = v.at(*f(EYE[0], side * (EYE[1] + .5), EYE[2] - .2))
        rows = EYES[pose.eye] if side > 0 else [r[::-1] for r in EYES[pose.eye]]
        p.stamp(rows, near(x + snap[0]) - 3, near(z + snap[1]) + 3)
        x, z = v.at(*f(8.6, side * 8.8, -3.4))
        p.stamp(['.yy.', 'yzzy', '.yy.'], near(x + snap[0]) - 2, near(z + snap[1]) + 1)
    return p


def teeth(cv, v, pose, snap=(0, 0)):
    """Two little ones, up over his lip."""
    p, j = Part(cv, 'teeth', edge=None, crease=False), jaw_frame(pose)
    for side in (1, -1):
        x, z = v.at(*j(12, side * 5.6, -.6))
        rows = ['.I.', 'KIIK', 'KITK', '.SS.'] if side > 0 else ['..I.', 'KIIK', 'KTIK', '.SS.']
        p.stamp([r.replace('K', '.') for r in rows], near(x + snap[0]) - 2, near(z + snap[1]) + 3)
    return p


def mild(p):
    """No shade lies on his eyes any more."""
    if p.name == 'head':
        p.ink = p.ink.point([ord({'o': 'r', 'p': 'q', 'k': 'k'}.get(chr(k), chr(k))) if k else 0 for k in range(256)])
    return p


def sits(cv, q):
    bare = copy.copy(q)
    bare.eye = 'none'
    parts = [mild(p) for p in draw_troll('down', bare, cv)]
    v, was, out = VIEWS['down'], staged('down', q), []
    snap = spot(v, was.skull().o)
    for p in parts:
        if p.name in ('right arm', 'left arm') and q.snow < .1:
            out.append(tufts(cv, p, p.name))
        if p.name == 'tusks':
            out += [teeth(cv, v, was, snap), eyes(cv, v, was, snap)]
        else:
            out.append(p)
    return out


# ---- asleep across the path: his head to our left, his feet to our right
def lying(cv, q):
    v, e, b = VIEWS['down'], Eye(cv, VIEWS['down']), q.lies

    def coat(s):
        return shag(s.light, s.p[2] + 30, s.p[1] / 5.2 + 40, 80)
    up = 1 + .055 * b
    body = turned(*((u * up, f - b * .4, k - b * .4, r - .8 * b) for u, f, k, r in ((0, 17, 17, 38), (3, 21, 20, 43), (9, 23, 22, 45), (16, 22, 21, 42), (23, 18.5, 18, 35), (29, 13.5, 14, 26), (34, 8, 9, 15), (37, 3, 4, 5))), n=40)
    e.lay('bulk', look(v, Frame((-4, -10, 0)), body, DEPTH, (0, 0), caps=False), coat)
    e.lay('bulk', ball(v, Frame((0, 14, 13)), (0, 0, 0), (21, 23, 19 * up), (0, 0), 30, 14), coat)                       # his shoulders
    e.lay('left leg', ball(v, Frame((6, -40, 11)), (0, 0, 0), (17, 18, 14), (0, 0), 26, 12), lambda s: shag(s.light - .04, s.p[2] + 30, s.p[1] / 5 + 40, 80))        # his haunch
    paw(e, v, 'left leg', Frame((17, -57, 4)).turned(yaw=-64, pitch=-8, roll=20), (0, 0))
    paw(e, v, 'right leg', Frame((4, -58, 8)).turned(yaw=-66, pitch=-26, roll=20), (0, 0))
    for side, el, w in ((-1, (19, 0, 9), (35, 23, 6)), (1, (6, 60, 9), (34, 50, 6))):                                    # his arms, under his chin
        n = 'right' if side > 0 else 'left'
        e.lay(f'{n} arm', tube(v, el, w, ((-.3, 7), (0, 9), (.5, 9), (.9, 8), (1.05, 6.4)), (0, 0)), lambda s: shag(s.light, 40 - s.t, s.a / 360 * 12, 12))
        way = Frame(w).turned(yaw=-60 if side > 0 else 60)
        e.lay(f'{n} hand', ball(v, way, (3, 0, -.6), (6, 5.6, 4.6), (0, 0)), lambda s: 'pqrst'[2 + (s.light > .5) - (s.light < .1)])
        for i in range(4):
            r = (i - 1.5) * 2.9
            e.lay(f'{n} hand', ball(v, way, (8.4 - .5 * abs(i - 1.5), r, -1.6), (3.4, 1.8, 2.8), (0, 0), 12, 7), lambda s, r=r: 'q' if abs(s.p[1] - r) > 1.5 and s.p[2] > -2 else 'pqrst'[2 + (s.light > .4) + (s.light > .8)])
    head(e, v, q)
    f, s = q.skull(), math.sin(TAU * q.flow)
    line = [f(-1, 0, 8.6), f(-2, 2, 15.6), f(-3, 8, 22 + .5 * b), f(-3, 17, 23.6 + .8 * b), f(-1, 25.6, 18.4 + .8 * b), f(1, 30.6 + .8 * s, 9 + .5 * b)]
    pts = []
    for i in range(16):
        u = i / 15 * 5
        j = min(4, int(u))
        a, c, d, g = (line[max(0, min(5, j + k))] for k in (-1, 0, 1, 2))
        w = u - j
        pts.append(tuple(.5 * (2 * c[m] + (d[m] - a[m]) * w + (2 * a[m] - 5 * c[m] + 4 * d[m] - g[m]) * w * w + (3 * c[m] - a[m] - 3 * d[m] + g[m]) * w ** 3) for m in range(3)))
    cap(e, v, q, (0, 0), pts, f.f)
    on = e.parts(('right leg', 'left leg', 'bulk', 'left arm', 'right arm', 'left hand', 'right hand', 'head', 'cap'))
    back = on['bulk']
    parts = [on['right leg'], tufts(cv, back, 'bulk'), back, tufts(cv, on['left leg'], 'left leg'), on['left leg'], on['left arm'], on['right arm'], on['left hand'], on['right hand'], ear(cv, v, q, e, -1, (0, 0)),
             mild(on['head']), ear(cv, v, q, e, 1, (0, 0)), on['cap'], teeth(cv, v, q), eyes(cv, v, q)]
    return parts


ZS = ['##', '.#', '#.', '##'], ['###', '..#', '.#.', '#..', '###'], ['#####', '...##', '..##.', '.##..', '##...', '#####']


def snores(cv, k):
    """One after the other they rise, bigger and bigger."""
    p = Part(cv, 'snores', edge='O')
    for i in range(3):
        t = (k + i / 3) % 1
        rows = ZS[min(2, int(t * 3))]
        if t < .96:
            p.stamp([q.replace('#', 'V') for q in rows], near(-22 + 4 * math.sin(TAU * t * .9) + 10 * t), near(55 + 38 * t))
    return p


def puffs(cv):
    """What flies up as he drops."""
    p = Part(cv, 'puffs', edge='O')
    for x, z, a, b in ((-75, 2, 7, 4), (-80, 7, 4, 3), (76, 2, 7, 4), (81, 7, 3.6, 3), (70, 6, 4, 3)):
        p.fill([(x + a * math.cos(TAU * i / 18), z + b * math.sin(TAU * i / 18)) for i in range(18)], 'c')
        p.tone([(x - 1 + a * .7 * math.cos(TAU * i / 18), z + 1.4 + b * .6 * math.sin(TAU * i / 18)) for i in range(18)], 'e')
    for x, z, big in ((-74, 24, 1), (-60, 58, 0), (-34, 66, 1), (4, 60, 0), (26, 64, 1), (52, 50, 0), (74, 32, 1), (80, 20, 0)):
        p.stamp([['de', 'cd'], ['.de.', 'ddec', 'cddb', '.cb.']][big], x, z)
    return p


def tufts(cv, part, name):
    """The locks that stand out from him: they hang."""
    p, m = Part(cv, name), part.mask
    box = m.getbbox()
    if not box:
        return p
    px, x0, x1 = m.load(), box[0], box[2]
    for k, x in enumerate(range(x0 + 2, x1 - 2, 5)):
        ys = [y for y in range(box[1], box[3]) if px[x, y]]
        if ys:
            X, low, lean = x - cv.cx, cv.gy - max(ys), 1.6 * math.sin(2.3 * k)
            p.fill([(X - 3, low + 2.4), (X + lean, low - 1.6 - 1.2 * (k % 2)), (X + 3, low + 2.4)], '2')
    for left in (True, False):
        for k, y in enumerate(range(box[1] + 12, box[3] - 3, 6)):
            xs = [x for x in range(x0, x1) if px[x, y]]
            if xs:
                X, z, s = (min(xs) if left else max(xs) + 1) - cv.cx, cv.gy - y, -1 if left else 1
                p.fill([(X - s * 2.4, z + 3), (X + s * (2.2 + k % 2), z - 2.6), (X - s * 2.4, z - 2.4)], '3' if left else '2')
    return p


def draw(q):
    cv = Canvas(W, H, CX, GY)
    parts = lying(cv, q) if q.lies is not None else sits(cv, q)
    if q.zs is not None:
        parts.append(snores(cv, q.zs))
    if q.puffs:
        parts.append(puffs(cv))
    return [p for p in parts if p.mask.getbbox()]


def layers(q):
    return compose(draw(q), DARK, least=((5, '54321'), (5, 'edcba'), (3, 'tsrqp')))


def ink(q):
    return flat(layers(q), PAL)


BREATH = 0, .5, 1, 1.2, 1, .6, .3, .1
SIT = {**SITS, 'lean': 22, 'nod': 12, 'rh': (13, 28, KNUCKLES), 'lh': (13, -28, KNUCKLES)}
YAWN = dict(at=(-3, 0, -6), lean=8, nod=-14, rh=(4, 46, 74), lh=(4, -50, 66), elbow=(-.4, .8, -.4), rp='fist', lp='fist')


def sitting(**kw):
    return Pose(**{**SIT, **kw})


def _idle(i):
    b, s = BREATH[i], math.sin(TAU * i / 8)
    return sitting(breath=1.3 * b, nod=12 + (0, 1, 3, 5, 7, 8, 2, 0)[i], lean=22 - 1.6 * b, eye=('half', 'half', 'half', 'shut', 'shut', 'shut', 'open', 'half')[i], cock=(0, 1, 2, 3, 4, 4, -1, 0)[i], flow=i / 8, flop=2 * s)


def _talk(i):
    return sitting(nod=(9, 5, 7, 4, 7, 9)[i], jaw=(4, 22, 10, 26, 12, 4)[i], eye=('half', 'open', 'half', 'half', 'half', 'half')[i], breath=(.2, .8, .6, 1, .5, .2)[i], cock=(0, 2, 1, -2, -1, 0)[i], flow=i / 6, flop=2 * math.sin(TAU * i / 6))


def _shake(i):
    fly = {1: ((14, 46, 40, 2), (6, -44, 52, 1), (16, 30, 66, 2), (4, 54, 22, 1), (10, -52, 26, 2)), 2: ((12, -50, 44, 2), (8, 50, 30, 1), (14, -34, 66, 1), (6, 40, 58, 0), (10, -58, 16, 2)), 3: ((10, 56, 12, 1), (8, -60, 10, 1), (12, -46, 34, 0))}
    if i < 4:
        s = (0, 1, -1, .5)[i]
        return sitting(snow=(.62, .36, .16, 0)[i], squat=(1, .4, .4, .5)[i], lean=(30, 20, 20, 21)[i], nod=(24, 10, 10, 12)[i], twist=20 * s, tilt=7 * s, cock=10 * s, eye='tight', flop=26 * s, crown=(0, .4, .4, .2)[i], bits=fly.get(i, ()), flow=.2 * i, late=1)
    if i == 4:                                      # he breathes in
        return Pose(**between(SIT, YAWN, .55, jaw=24, eye='half', breath=1.4, flow=.7))
    if i == 5:
        return Pose(**between(SIT, YAWN, 1.04, jaw=52, eye='shut', breath=2, cock=5, flow=.85, crown=.2))
    if i == 6:                                      # and over he goes
        return Pose(at=(0, 6, -3), lean=20, tilt=44, nod=4, cock=24, eye='shut', jaw=20, rh=(16, 47, 12), lh=(6, -34, 70), rf=(5, 2, 1, 50, 30), lf=(6, -26, 15, 40, -30), rp='open', lp='open', elbow=(-.4, .8, -.2), crown=.8, flop=-14, late=.6)
    return Pose(lies=-1.8, eye='shut', flow=.1, puffs=True)


def _wag(i):
    return Pose(lies=(.2, .9, 1.4, 1.5, 1.1, .5, 0, -.1)[i], eye='shut', flow=i / 8, zs=i / 8)


ACTIONS = {'idle': [_idle(i) for i in range(8)], 'talk': [_talk(i) for i in range(6)], 'shake': [_shake(i) for i in range(8)], 'wag': [_wag(i) for i in range(8)]}
for _a, _ps in ACTIONS.items():
    for _i, _p in enumerate(_ps):
        _p.name = f'{_a} {_i}'
        _n = len(_ps)
        _p.before = tuple(_ps[(_i - k) % _n] if _a != 'shake' else _ps[max(0, _i - k)] for k in range(1, 5)) if _p.lies is None else ()


class Flat:
    """His drawings are laid out on the picture itself: across, and up."""
    at = staticmethod(lambda x, z: (x, z))


class Figure(project.Figure):
    size, pal, root = (W, H), PAL, 'bulk'
    loose = 'snores', 'puffs', 'far bits', 'bits', 'eyes', 'teeth', 'cap', 'head', 'right ear', 'left ear', 'right hand', 'left hand', 'right arm', 'left arm', 'right leg', 'left leg'
    actions = {a: (len(ps), 2) for a, ps in ACTIONS.items()}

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
        x0, y0, x1, y1 = next((mask.getbbox() for name, _, mask in self.drawn(pose) if name == part and mask.getbbox()), (CX, GY - 20, CX, GY - 10))
        return ((x0 + x1) / 2 - CX, GY - (y0 + y1) / 2), ((x0 + x1) / 2 - CX, GY - y0)


PATH = os.path.join(ROOT, 'handdrawn', 'old-grumbles.pxo')

if __name__ == '__main__':
    if os.path.exists(PATH) and '--force' not in sys.argv:
        raise SystemExit(f'{PATH} exists: it is the master now (edit it in Pixelorama); pass --force to redo it')
    print('wrote', PATH, len(project.build(Figure(), PATH)), 'frames')
