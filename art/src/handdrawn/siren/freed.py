"""Teacher Maris: who the Siren was, and is again once the last note has cracked. She sits in the shallows on the same tail, a slim woman of seventy: silver
hair in one long braid with pearls in it, skin of a pale sea green, a scholar's shawl of kelp, little round spectacles of sea glass; and the white flag
of peace that she swam out with is still in her hand.

    python3 -m handdrawn.siren.freed        writes art/handdrawn/teacher-maris.pxo, the master from then on: she is in the cast (cast/regions/saltmere.py
                                            reads the project), seen from the front alone, as Old Mother Oak is. It refuses to overwrite it unless
                                            given --force.
"""
import math
import os
import sys

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.sentinel.drawing import spot
from handdrawn.thornmother.project import build
from lib.pen import Canvas, Part, compose, curve, flat, ribbon

from . import drawing, heads
from .palette import DARK as NIGHT_DARK
from .skeleton import CHEST, Pose, View, clamp, near, staff_of

W, H, CX, GY = 104, 92, 52, 70
TAU = math.tau
FRONT = View(-90)
PAL = {'o': (44, 40, 62), 'O': (62, 60, 84),
       '1': (92, 94, 118), '2': (122, 126, 148), '3': (152, 158, 178), '4': (186, 194, 206), '5': (216, 222, 228), '6': (244, 246, 243),              # hair, gone silver
       'f': (86, 126, 134), 'g': (112, 158, 158), 'h': (146, 194, 186), 'i': (180, 220, 207), 'j': (216, 241, 227),               # her skin
       'a': (122, 118, 146), 'b': (170, 166, 188), 'c': (216, 210, 218), 'A': (36, 60, 60), 'B': (50, 88, 80), 'C': (76, 124, 108),       # linen, and her bodice
       'p': (34, 62, 92), 'q': (44, 96, 118), 'r': (62, 134, 146), 's': (102, 180, 172), 't': (176, 228, 204),                    # her scales
       'u': (58, 108, 122), 'v': (92, 154, 158), 'w': (144, 202, 190), 'x': (206, 238, 222),                                      # her fins
       'W': (255, 253, 246), 'X': (243, 237, 224), 'Y': (212, 204, 208), 'Z': (160, 150, 172), 'm': (74, 50, 54), 'n': (128, 92, 78), 'N': (178, 136, 106),      # the flag
       '7': (38, 72, 62), '8': (54, 100, 82), '9': (84, 134, 112), '0': (134, 180, 146),                                          # her shawl, of kelp
       'k': (46, 38, 60), 'E': (42, 118, 122), 'e': (28, 78, 90), 'l': (208, 120, 116), 'M': (116, 54, 68), 'y': (196, 170, 160),        # eyes, mouth, cheeks
       'T': (132, 92, 62), 'V': (222, 174, 98), 'U': (240, 255, 246), 'L': (206, 240, 228), '&': (158, 210, 226), 'G': (58, 196, 138)}                      # brass, and sea glass; water
DARK = {**NIGHT_DARK, '6': '4', '5': '3', '4': '2', '3': '1', '2': '1', '1': 'O', '0': '8', '9': '7', '8': '7', '7': 'o', 'c': 'b', 'b': 'a', 'a': 'A', 'T': 'k', 'V': 'T', 'U': '&', 'L': '&', 'j': 'h', 'i': 'g', 'h': 'f', 'g': 'f',
        'f': 'p', 'y': 'g', 'l': 'M', 'M': 'k', 'E': 'e', 'e': 'k', '&': 'v'}

HEAD = heads._both(['.......23344', '.....2345562', '....23455632', '...234556421', '..2345564321', '..23456421gg', '..2346421ghh', '..234642ghhi', '..23452ghhii', '..2342ghhhii', '..234gghhhii',
                    '...23ghhhiii', '...12ghhhiii', '....ghhhhiii', '....ghhhhiii', '....gghhhhii', '.....ghhhhhi', '.....gghhhhh', '......gghhhh', '.......ggghh', '.........ggg'])      # parted in the middle, drawn back over her ears
EARS = [(-13, 2, ['x..x..', 'wx.xw.', '.wxwvw', '..wvvu', '...vuu', '....u.'])]
# her eyes behind their glass, and her brows: (the first row, the first column, rows), the left one; the right one is its mirror image
EYES = {'open': (7, 5, ['..4454', '......', '.VVVV.', 'VLLLLT', 'VUkkLT', 'VLkkLT', '.VTTT.']), 'shut': (7, 5, ['..4454', '......', '.VVVV.', 'VLLLLT', 'VULLLT', 'VkkkkT', '.VTTT.']), 'glad': (6, 5, ['..4454', '......', '......', '.VVVV.', 'VLkkLT', 'VkLLkT', 'VLLLLT', '.VTTT.']),
        'wide': (6, 5, ['..4454', '......', '......', '.VVVV.', 'VUkkLT', 'VUkELT', 'VLkkLT', '.VTTT.']), 'low': (7, 5, ['..4454', '......', '.VVVV.', 'VhhhhT', 'VkkkkT', 'VLkkLT', '.VTTT.'])}
MOUTHS = {'smile': (16, 8, ['M.....M', '.MlllM.']), 'calm': (17, 9, ['MlllM']), 'talk': (16, 9, ['MMMMM', 'MlllM', '.MMM.']), 'oh': (16, 10, ['.M.', 'MkM', '.M.']), 'laugh': (15, 8, ['MMMMMMM', 'MWWWWWM', '.MlllM.', '..MMM..'])}
BRAID = [['.4562.', '45652.', '.4532.', '..321.'], ['.2654.', '.25654', '.2354.', '.123..']]                      # its strands cross, now from the left, now from the right
PEARL = ['WX', 'XY']

LAP = (7.6, 8.4, 2.6)                                # where her right hand rests
HOLDS = (8.4, -16.6, 8.4)                            # and where her left one holds the flag
CURL = [(0, 0, .6), (9, 2, 1), (17, 5, -.4), (23, 11, -1.6), (22, 20, -2), (15, 27, -2)]


def at(eye='open', mouth='smile', specs=0, drip=0, glow=0, **kw):
    """She sits in the shallows. specs: her spectacles have slid, so many px; drip: how the water runs off her; glow: the flag shines."""
    base = dict(at=(0, 0, 3.6), tail=CURL, fin={'down': 164}, rh=LAP, lh=HOLDS, staff=(4, -8), droop=.62, float_=0, sway=.5, spread=.96)
    p = Pose(**{**base, **kw})
    p.look_, p.mouth_, p.specs, p.drip, p.glow = eye, mouth, specs, drip, glow
    return p


def idle(i):
    """She breathes, the braid and the flag stir a little; her fin slaps the shallows; she blinks behind her spectacles."""
    s = math.sin(TAU * i / 8)
    return at(flow=i / 8, breath=(0, 1, 1, 1, 0, 0, 0, 0)[i], lean=(1, .6 * s), cock=-2 * s, eye='shut' if i == 5 else 'open')


def talk(i):
    """'I swam out to make peace... on my own...' Her free hand opens; she looks down at the flag."""
    return at(flow=i / 6, breath=(0, 1, 0, 1, 0, 0)[i], lean=(1.4, (0, .8, 1.2, .8, 0, -.4)[i]), cock=(0, -3, -4, -2, 2, 0)[i], eye=('open', 'open', 'low', 'open', 'shut', 'open')[i], mouth=('talk', 'smile', 'talk', 'oh', 'talk', 'calm')[i],
              rh=((8, 11, 5), (9, 14, 9), (9, 15.4, 11), (9, 14.4, 9.6), (8, 11, 6), LAP)[i], rp='open' if i < 5 else 'rest', rw=(200, 150, 140, 150, 190, None)[i])


def shake(i):
    """Asleep over her flag; she wakes with a start, water flying; her spectacles have slid down her nose, and she pushes them up; she sees the flag. It is still there."""
    held = dict(rh=(10, -4.6, 9.4), rp='fist')
    return [at(eye='shut', mouth='calm', specs=2, lean=(6.6, 2.4), nod=20, lift=-2.4, droop=.95, drip=1, **held), at(eye='shut', mouth='calm', specs=2, lean=(6, 2), nod=17, lift=-2, droop=.95, drip=2, breath=1, **held),
            at(eye='wide', mouth='oh', specs=2, lean=(-1.6, 0), nod=-6, lift=1.8, droop=.5, drip=3, rh=(7, 12.4, 9), rp='open', rw=150, wind=.6), at(eye='wide', mouth='oh', specs=2, lean=(0, .4), nod=0, lift=.8, droop=.6, drip=2, rh=(9, 8, 14), rp='rest', rw=110),
            at(eye='low', mouth='calm', specs=1, lean=(1, .4), nod=3, droop=.62, rh=(9.4, 4.6, 24.4), rk=(-.1, .9, -.5), rp='rest', rw=80), at(eye='open', mouth='calm', specs=0, lean=(1, .2), nod=2, rh=(9.4, 4.8, 25), rk=(-.1, .9, -.5), rp='rest', rw=80, breath=1),
            at(eye='low', mouth='smile', lean=(1.4, -1.6), nod=6, cock=5, look=-10, glow=1, lh=(9, -15.4, 11), rh=(8, 6, 6)), at(eye='glad', mouth='laugh', lean=(-.4, -.4), nod=-4, lift=1.2, glow=2, lh=(6.4, -16.4, 15), staff=(-4, -14), droop=.12, wind=.4, rh=(7, 12, 8), rp='open', rw=140)][i]


ACTIONS = {'idle': (idle, 8), 'talk': (talk, 6), 'shake': (shake, 8)}
_made = {}


def poses(action):
    if action not in _made:
        make, n = ACTIONS[action]
        ps = [make(i) for i in range(n)]
        for i, p in enumerate(ps):
            p.flow = p.flow or i / 8
            p.before = tuple(ps[max(0, i - k) if action == 'shake' else (i - k) % n] for k in range(1, 5))
        _made[action] = ps
    return _made[action]


def seen(pose):
    """Where her head's middle is, in whole pixels."""
    (x, z), (sx, sz) = FRONT.at(*pose.head().o), spot(FRONT, pose.at)
    return near(x + sx), near(z + sz)


def head(cv, pose):
    x, z = seen(pose)
    lean = clamp(-pose.cock / 5, -1, 1)
    skin = heads.SKIN
    cap, face, ears = Part(cv, 'head', edge='O'), Part(cv, 'face', crease=False), Part(cv, 'ears')
    heads._stamp(cap, [''.join('3' if c in skin and j < 10 else '.' if c in skin else c for c in r) for j, r in enumerate(HEAD)], x, z, lean, False)
    rows = [[c if c in skin else '.' for c in r] for r in HEAD]
    for (y, a, put), two in ((EYES[pose.look_], True), (MOUTHS[pose.mouth_], False)):
        for j, row in enumerate(put):
            slid = pose.specs if two and j > 0 else 0
            for i, c in enumerate(row):
                if c == '.':
                    continue
                for q in ((a + i, 22 - a - i) if two else (a + i,)):
                    if 0 <= y + j + slid < 21:
                        rows[y + j + slid][q] = c
    glass = EYES[pose.look_][0] + len(EYES[pose.look_][2]) - 4 + pose.specs                         # the bridge of her spectacles
    rows[glass][11] = 'V'
    for q in (5, 6, 16, 17):                                                    # (her cheeks)
        if rows[15][q] in 'hg':
            rows[15][q] = 'y'
    up = clamp(near(-pose.nod / 9), -2, 1)
    heads._stamp(face, [''.join(r) for r in rows], x, z + up, lean, False)
    for a, b, put in EARS:
        ears.stamp(put, x + a, z + b)
        ears.stamp([r[::-1] for r in put], x - a - len(put[0]) + 1, z + b)
    return [ears, cap, face]


def braid(cv, pose):
    """Over her left shoulder, down to her lap, a pearl between every two knots: it swings a little late."""
    back, p = Part(cv, 'hair', edge='O'), Part(cv, 'braid', edge='O')
    x, z = seen(pose)
    back.fill([(x - 9, z + 4), (x + 9, z + 4), (x + 9.4, z - 9), (x + 5, z - 14), (x - 5, z - 14), (x - 9.4, z - 9)], '2')
    n = 8
    for i in range(n):
        q = seen(pose.past(.35 * i))
        t = i / (n - 1)
        a = q[0] * (1 - t) + near(FRONT.at(*pose.body(0, -3.6, 6))[0]) * t
        kx, kz = near(a + 8.6 - 2.6 * t + .8 * math.sin(TAU * pose.flow - 2 * t)), q[1] - 9 - 3 * i
        if i < n - 1:
            p.stamp(BRAID[i % 2], kx - 3, kz)
        else:
            p.stamp(['.09.', '3453', '.342', '..3.'], kx - 2, kz)
    for i in (1, 4):
        q = seen(pose.past(.35 * i))
        t = i / (n - 1)
        a = q[0] * (1 - t) + near(FRONT.at(*pose.body(0, -3.6, 6))[0]) * t
        p.stamp(PEARL, near(a + 8.6 - 2.6 * t + .8 * math.sin(TAU * pose.flow - 2 * t)) - 1, q[1] - 10 - 3 * i)
    return back, p


def shawl(cv, pose):
    """Kelp, blade by blade, over both her shoulders, a pearl where it closes."""
    p = Part(cv, 'shawl')
    sx, sz = spot(FRONT, pose.at)

    def on(f, r, z):
        x, u = FRONT.at(*pose.body(f, r, z))
        return x + sx, u + sz
    rows = [(0, 14.8), (2.6, 17.4), (6, 18.6), (9.2, 17), (11.4, 12.6)]         # its upper edge, from her throat out over her shoulder: (how far to the side, how high)
    for side in (1, -1):
        top = [on(3.6 if k else 5, side * r, z) for k, (r, z) in enumerate(rows)]
        low = [on(4.6, side * r, z) for r, z in ((13, 6), (11, 5), (9.6, 7), (7.8, 5.2), (6, 7.4), (4, 6.4), (2.2, 9.4), (0, 9))]
        p.fill(curve([(*q, False) for q in top] + [(*q, True) for q in low]), '8')
        for k, (r, z) in enumerate(((11, 5.6), (7.8, 6), (4, 7.2))):            # its blades: a light edge, a dark one
            a, b = on(4, side * (r * .62 + .4), 16.6 - .4 * k), on(4.6, side * r, z + 1)
            p.tone(ribbon([a, ((a[0] + b[0]) / 2 - side * .8, (a[1] + b[1]) / 2), b], [1.4, 1.8, 1.2]), '9')
            a, b = on(4, side * (r * .62 + 1.8), 16 - .4 * k), on(4.6, side * (r + 1.6), z + 2)
            p.tone(ribbon([a, b], [1, 1.2]), '7')
        p.tone(ribbon(top, [2] * len(top)), '0' if side > 0 else '9')
    x, z = on(6, 0, 12.6)
    p.stamp(['.X.', 'WWY', '.Y.'], near(x) - 1, near(z) + 1)
    return p


def draw(pose):
    cv = Canvas(W, H, CX, GY)
    v = FRONT
    ears, cap, face = head(cv, pose)
    back, plait = braid(cv, pose)
    cloth, staff = drawing.flag(cv, v, pose, 'down')
    parts = [back, drawing.arm(cv, v, pose, -1), drawing.arm(cv, v, pose, 1), drawing.body(cv, v, pose), drawing.tail(cv, v, pose), drawing.fin(cv, v, pose, 'down'), shawl(cv, pose), ears, cap, face, plait]
    raised = pose.rh[2] > 20
    right = drawing.hand(cv, v, pose, 1)
    if raised:                                                                  # (her hand is at her spectacles: her arm lies before her)
        parts.append(parts.pop(2))
    parts += [cloth, staff, drawing.hand(cv, v, pose, -1), right]
    wet = Part(cv, 'water', edge=None, crease=False)
    if pose.drip:
        x, z = seen(pose)
        for k in range(3 + 3 * pose.drip):
            a = TAU * (k * .37 + .1 * pose.drip)
            far = 12 + 6 * pose.drip * (pose.drip > 1) + k % 3 * 2
            dx, dz = far * math.cos(a), far * .8 * math.sin(a) + (4 if pose.drip > 1 else -8)
            wet.stamp(['&'] if k % 2 else ['U', '&'], near(x + dx), near(z + dz))
    if pose.glow:
        (_, _, _), (f, r, z), _ = staff_of(pose)
        x, z = v.at(f, r, z)
        for k, (dx, dz) in enumerate(((-6, 5), (9, 7), (18, 2), (4, -18), (16, -14))[:2 + 2 * pose.glow]):
            wet.stamp(['.U.', 'UWU', '.U.'] if (k + pose.glow) % 2 else ['U'], near(x + dx), near(z + dz))
    parts.append(wet)
    return [p for p in parts if p.mask.getbbox()]


def layers(pose):
    return compose(draw(pose), DARK, least=((3, '654321'), (3, 'tsrqp'), (3, 'xwvu'), (2, 'cba')))


def ink(pose):
    return flat(layers(pose), PAL)


class Figure(project.Figure):
    size, pal, loose, root, rest = (W, H), PAL, ('water', 'cloth', 'staff', 'fin', 'braid', 'ears', 'hair', 'right hand', 'left hand'), 'body', lambda self=None: poses('idle')[0]
    actions = {a: (n, 2) for a, (_, n) in ACTIONS.items()}

    def __init__(self):
        self.name, self.view = 'down', FRONT
        self.sort({id(p): layers(p) for a in ACTIONS for p in poses(a)}, {'face': 'head', 'ears': 'head'})

    def poses(self, action):
        return poses(action)

    def canvas(self):
        return Canvas(W, H, CX, GY)

    def ends(self, part, pose):
        side = -1 if part.startswith('left') else 1
        h, tail = pose.head(), pose.tail_at(8)
        if part.endswith('arm'):
            return pose.arm(side)[:2]
        if part.endswith('hand'):
            _, e, w = pose.arm(side)
            return w, tuple(b + (b - a) * .5 for a, b in zip(e, w))
        if part in ('cloth', 'staff', 'flag'):
            return staff_of(pose)[:2]
        if part == 'fin':
            return tail[-1], tuple(b + (b - a) * 2 for a, b in zip(tail[-2], tail[-1]))
        if part == 'braid':
            return h(0, -8, -8), pose.body(6, -9, 4)
        return {'body': (pose.body(0, 0, 0), pose.body(0, 0, CHEST)), 'shawl': (pose.body(5, 0, 14), pose.body(5, 0, 6)), 'tail': (tail[0], tail[4])}.get(part, (h.o, h(0, 0, 12)))


PATH = os.path.join(ROOT, 'handdrawn', 'teacher-maris.pxo')

if __name__ == '__main__':
    if os.path.exists(PATH) and '--force' not in sys.argv:
        raise SystemExit(f'{PATH} exists: it is the master now (edit it in Pixelorama); pass --force to redo it')
    print('wrote', PATH, len(build(Figure(), PATH)), 'frames')
