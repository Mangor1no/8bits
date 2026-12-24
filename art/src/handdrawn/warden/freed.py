"""Who stood in all that ice: the old runner of the Frostpeak, seventy winters older than on the day he came back. The same skull, the same long ears and tusks, on the
same skeleton, so one sees at once that it is him; what was rime is his own white hair now, and the cloak that froze as it blew is a red wool blanket with a gold stripe,
and falls softly. He kneels, as he fell, and holds on to his spear. The message tube has dropped open, and he reads what was in it. From the front alone, as the others
who were rooted. From art/src:

    python3 -m handdrawn.warden.freed [--force]          writes art/handdrawn/old-runner.pxo; then scripts/art cast

    shake 8             he shivers, the last of the ice falls off him; the tube drops open; a scrap of paper
    idle 8, talk 6      "Concord says: tomorrow."
"""
import math
import os
import sys

from handdrawn.sentinel.drawing import spot
from handdrawn.siren import project
from lib.pen import Canvas, Part, compose, curve, flat, ribbon
from lib.plate import Frame, dot, step, turned, unit

from .drawing import DEPTH, SKULL, Eye, ear, hose, loft
from .palette import DARK as NIGHT_DARK
from .skeleton import Pose as Bones
from .skeleton import near
from .views import VIEWS

TAU = math.tau
W, H, CX, GY = 112, 104, 58, 86
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
PAL = {'o': (44, 34, 52), 'O': (96, 108, 140),
       'p': (84, 92, 112), 'q': (122, 134, 146), 'r': (158, 172, 174), 's': (192, 204, 198), 't': (222, 230, 220),                        # his skin, pale with frost
       '1': (124, 136, 170), '2': (168, 182, 208), '3': (208, 220, 236), '4': (238, 244, 250), '5': (255, 255, 255),                      # his brows and his beard
       'a': (74, 24, 48), 'b': (112, 32, 52), 'c': (154, 44, 56), 'd': (192, 64, 62), 'e': (220, 98, 78), 'y': (176, 108, 54), 'z': (236, 180, 88), 'Z': (255, 224, 144),   # his blanket
       'f': (58, 48, 66), 'g': (84, 70, 84), 'h': (116, 98, 104),                                                                         # his old tunic
       'B': (96, 54, 46), 'C': (164, 102, 54), 'G': (226, 164, 78), 'H': (255, 230, 152),                                                 # the tube
       'L': (66, 42, 44), 'M': (108, 72, 58), 'N': (152, 108, 78), 'u': (98, 108, 134), 'v': (160, 174, 192), 'w': (226, 234, 240),       # his spear
       'P': (255, 248, 226), 'Q': (232, 214, 178), 'R': (186, 158, 128), 'k': (58, 38, 50), 'A': (150, 86, 40), 'V': (255, 254, 248), 'T': (250, 238, 210), 'U': (206, 186, 160),
       'l': (184, 126, 122), 'm': (92, 44, 58), 'X': (206, 240, 255), 'Y': (120, 196, 240), 'i': (244, 252, 255)}                          # his mouth; what is left of the ice
DARK = {**NIGHT_DARK, '5': '3', '4': '2', '3': '1', '2': '1', '1': 'O', 't': 'r', 's': 'q', 'r': 'p', 'q': 'p', 'p': 'o', 'e': 'c', 'd': 'b', 'c': 'a', 'b': 'a', 'a': 'o', 'Z': 'y', 'z': 'y', 'y': 'a',
        'h': 'f', 'g': 'f', 'f': 'o', 'w': 'u', 'v': 'u', 'u': 'o', 'P': 'R', 'Q': 'R', 'R': 'B', 'k': 'k', 'T': 'U', 'U': 'q', 'V': 'V', 'A': 'k', 'l': 'm', 'm': 'k', 'i': 'Y'}
FRONT = VIEWS['down']
DROOPS = [(-1.6, 8, 5.4), (-2.4, 8, 10), (-5, 14, 10.4), (-8, 19.4, 5.6), (-5.4, 13, 5)]                 # his ears: they hang a little now
SPEAR = -23                                         # across the picture: there it stands
LONG = 78


class Pose(Bones):
    """How he kneels. bow: his head hangs, 0 to 1; look: 'down', 'up', 'shut', 'tight'; mouth: 'shut', 'open', 'oh'; shiver: px to one side; breath; ice: how much of it is still on him;
    lid: where the lid of the tube is: on it, or (across, up) as it falls; note: None, or how far the paper is out of it (0 to 1), or 'held'."""

    def __init__(self, bow=.5, look='down', mouth='shut', shiver=0, breath=0.0, ice=0, lid=(24, -7), note='held', bits=(), name='', cock=0.0, turn=0.0):
        super().__init__(at=(-2, 0, -16.6 + .5 * breath), lean=8 + 16 * bow - 2 * breath, nod=4 + 20 * bow, cock=cock, look=turn, rf=(-16, 7.4, 1, -52, 10), lf=(-15, -7.4, 1, -52, -10))
        self.bow, self.eyes, self.mouth, self.shiver, self.breath, self.ice, self.lid, self.note, self.bits, self.name = bow, look, mouth, shiver, breath, ice, lid, note, bits, name


# ---- his head
EYES = {'down': ['....', 'kkkk', 'rVkr', '.qq.'], 'up': ['.kk.', 'kVkk', 'rAkV', '.qq.'], 'shut': ['....', '....', 'kttk', '.kk.'], 'tight': ['....', 'k...', '.kkk', 'k...']}
MOUTHS = {'shut': ['mmmmm'], 'open': ['.mmm.', 'mkkkm', '.lll.'], 'oh': ['.mm.', 'mkkm', '.ll.']}


def where(q, *p):
    """That place of his head in the picture."""
    f, snap = q.head(), spot(FRONT, q.head().o)
    x, z = FRONT.at(*f(*p))
    return x + snap[0] + q.shiver, z + snap[1]


def head(cv, q):
    e, f = Eye(cv, FRONT), q.head()
    f = Frame((f.o[0], f.o[1] - q.shiver, f.o[2]), f.f, f.r, f.u)
    snap = spot(FRONT, f.o)

    def face(s):
        k = step(s.light, -.12, .3, .62, .88)
        before = s.p[0] > 0
        if before and abs(s.p[1]) < 5.6 and (abs(s.t - 14.9 + .05 * s.p[1] ** 2) < .4 or abs(s.t - 12.7 + .05 * s.p[1] ** 2) < .4):
            k -= 1                                  # what seventy years have written there
        if before and 5 < s.t < 8.6 and 2 < abs(s.p[1]) < 7:
            k = min(k, 1)
        return 'pqrst'[max(0, k)]
    e.lay('head', loft(e, f, SKULL, snap, hard=False), face)
    nose = f.turned((9.6, 0, 4.8))
    e.lay('head', loft(e, nose, turned((-2, 2.2), (-.8, 3.6), (.8, 2.8), (3.6, .9), n=8), snap, hard=False), lambda s: 'q' if s.n[1] < -.3 else 'rst'[step(s.light, .3, .66)])
    for side in (1, -1):
        ear(e, f, side, snap, DROOPS)
    skull = e.parts(('head',))['head']
    parts = [skull]
    # his beard: it hangs down on his chest, and there is ice at its ends
    x, z = where(q, 9, 0, 1.6)
    x, z = near(x), near(z)
    sway = near(1.4 * q.bow)
    beard = Part(cv, 'beard', edge='O')
    beard.fill(curve([(x - 9, z + 4, True), (x - 9, z - 4, False), (x - 6, z - 12, False), (x - 1 + sway, z - 20, True), (x + 4, z - 13, False), (x + 8, z - 6, False), (x + 9, z + 4, True), (x + 5, z - .4, False), (x, z + 1, False), (x - 5, z - .4, False)]), '3')
    beard.tone([(x - 9, z + 4), (x - 9, z - 5), (x - 6, z - 12), (x - 3, z - 10), (x - 4, z - 2), (x - 5, z)], '4')
    beard.tone(ribbon([(x - 6.4, z), (x - 6, z - 6), (x - 3.6, z - 12)], [1.6, 1.6, .9]), '5')
    beard.tone(ribbon([(x - 1, z - 2), (x - 1.4, z - 9), (x - .6 + sway, z - 17)], [2.2, 2, 1]), '5')
    beard.tone([(x + 9.6, z + 4), (x + 8, z - 6), (x + 4, z - 13), (x + sway, z - 20), (x + 1, z - 15), (x + 4, z - 7), (x + 6, z - 1)], '2')
    beard.tone(ribbon([(x + 3, z - 3), (x + 2.6, z - 9), (x + 1, z - 14)], [1.2, 1.1, .8]), '1')
    parts.append(beard)
    m = Part(cv, 'mouth', edge=None, crease=False)
    rows = MOUTHS[q.mouth]
    if q.mouth != 'shut':
        m.stamp(rows, x - len(rows[0]) // 2, z - 1)
    lip = Part(cv, 'lip', edge=None, crease=False)  # his moustache, parted under his nose
    lip.stamp(['..44.44..', '.4543343.', '454.2.343', '44.....32'], x - 4, z + 4)
    tusks = Part(cv, 'tusks', edge=None, crease=False)
    for side in (-1, 1):                            # and his old tusks, up out of his beard
        rows = ['.T..', 'qTU.', 'qTUq', '.TTU']
        tusks.stamp(rows if side < 0 else [r[::-1] for r in rows], x + (-7 if side < 0 else 4), z + 2)
    parts += [m, lip, tusks]
    p = Part(cv, 'eyes', edge=None, crease=False)
    b = Part(cv, 'brows', edge=None, crease=False)
    for side in (1, -1):                            # (side 1: his right, our left)
        X, Z = where(q, 9.4, side * 4.7, 7)
        rows = EYES[q.eyes] if side > 0 else [r[::-1] for r in EYES[q.eyes]]
        p.stamp(rows, near(X) - 2, near(Z) + 2)
        rows = ['.3444.', '455443', '53.342', '3....2'] if side > 0 else ['.4443.', '344543', '243.34', '2....2']
        b.stamp(rows, near(X) - 3, near(Z) + 5 + (q.eyes == 'up'))
    parts += [p, b]
    if q.ice:
        parts.append(frost(cv, q, skull, x, z))
    return parts


def frost(cv, q, skull, x, z):
    """What is left of the ice on him: a cap of rime, and icicles in his beard."""
    p = Part(cv, 'rime', edge=None, crease=False)
    px, top = skull.mask.load(), {}
    for X in range(cv.w):
        for Y in range(cv.h):
            if px[X, Y]:
                top[X] = Y
                break
    for X, Y in top.items():
        a = X - cv.cx - q.shiver
        if abs(X - cv.cx - x) < 11 and Y < cv.gy - z - 8:
            for j in range(near((1.4 + 1.2 * math.sin(a * .9)) * q.ice)):
                if px[X, Y + j]:
                    p.stamp(['i' if j == 0 else 'X'], a + q.shiver, cv.gy - 1 - Y - j)
    for a, b, long in ((-5, -11, 4), (-1, -18, 6), (4, -11, 4))[:1 + q.ice]:
        p.fill([(x + a - 1.3, z + b + 1), (x + a, z + b - long), (x + a + 1.3, z + b + 1)], 'Y')
        p.tone([(x + a - 1.3, z + b + 1), (x + a, z + b - long), (x + a, z + b + 1)], 'i')
    return p


# ---- his blanket: the back of it behind him, and its two sides, which he has pulled round him
def blanket(cv, q):
    s, b = q.shiver, q.breath
    top = 37 - 5 * q.bow + b
    back = Part(cv, 'blanket behind')
    back.fill(curve([(-9 + s, top + 3, True), (-18 + s, top - 6, False), (-25, 14, False), (-33, 1, True), (-20, -3, False), (0, -1, False), (20, -3, False), (34, 1, True), (25, 14, False), (18 + s, top - 6, False), (9 + s, top + 3, True)]), 'b')
    back.tone([(-14 + s, top), (14 + s, top), (12, 0), (-12, 0)], 'a')
    left = Part(cv, 'blanket right')                # (his right side is on our left)
    left.fill(curve([(-6 + s, top + 2, True), (-15 + s, top - 1.6, False), (-20.6 + s * .6, top - 11, False), (-25, 14, False), (-30, 5, False), (-36, -1, True), (-25, -4, False), (-13, -4, False), (-7, -1, True), (-9, 9, False), (-9 + s * .6, 20, False), (-5 + s, top - 9, False), (-2 + s, top - 3, True)]), 'c')
    left.tone(curve([(-7 + s, top + 1, True), (-15 + s, top - 2, False), (-20.6 + s * .6, top - 11, False), (-26, 12, False), (-36, -1, True), (-30, 0, True), (-22, 13, False), (-15 + s * .6, top - 11, False), (-9 + s, top - 4, False)]), 'd')
    left.tone(ribbon([(-12 + s, top - 1), (-17 + s, top - 7), (-20, top - 15)], [1, 2.4, .8]), 'e')
    right = Part(cv, 'blanket left')
    right.fill(curve([(6 + s, top + 2, True), (15 + s, top - 1.6, False), (20.6 + s * .6, top - 11, False), (25, 14, False), (30, 5, False), (37, -1, True), (25, -4, False), (13, -4, False), (7, -1, True), (10, 9, False), (10 + s * .6, 20, False), (6 + s, top - 9, False), (2 + s, top - 3, True)]), 'c')
    right.tone(curve([(16 + s, top - 2, True), (20.6 + s * .6, top - 11, False), (25, 14, False), (37, -1, True), (24, -4, True), (21, 10, False), (15 + s * .6, top - 10, False)]), 'b')
    right.tone(ribbon([(7 + s, top), (11 + s, top - 5), (12, top - 14)], [1, 2.6, .8]), 'd')
    for p, side in ((left, -1), (right, 1)):        # its folds, from his shoulder to the ground
        for x0, x1, w in ((9, 14, 1.5), (13.6, 21, 1.6), (17, 28, 1.3)):
            line = [(side * x0 + s, top - 5), (side * (x0 + 1.4) + s * .5, 20), (side * (x0 + x1) * .52, 10), (side * x1, -3)]
            p.tone(ribbon(line, [.4, w, w * 1.1, w]), 'b' if side < 0 else 'a')
        # the gold stripe, along its hem, over the folds
        way = [(side * 7.4, 5.4), (side * 13, 3), (side * 17, 4.4), (side * 21.4, 3), (side * 26, 5), (side * 30.6, 3.4)]
        p.tone(ribbon(way, [3.4] * 6), 'y' if side > 0 else 'z')
        p.tone(ribbon([(x + (0 if side < 0 else -.4), z + .9) for x, z in way[:-1]], [1.4] * 5), 'Z' if side < 0 else 'z')
    if q.ice:
        for p, side in ((left, -1), (right, 1)):
            for a, c, w in ((8, 1, 3), (12, -.4, 3.4), (16, -4, 2.6)):
                p.tone([(side * a + s + w * math.cos(TAU * i / 8), top + c + 1.2 * math.sin(TAU * i / 8)) for i in range(8)], 'X' if q.ice < 2 else 'i')
    return back, left, right


def body(cv, q):
    """His old tunic, and his knees, side by side."""
    s, top = q.shiver, 34 - 5 * q.bow + q.breath
    p = Part(cv, 'tunic')
    p.fill([(-11 + s, top), (11 + s, top), (12, 4), (-12, 4)], 'g')
    p.tone([(-11 + s, top), (-3 + s, top), (-4, 4), (-12, 4)], 'h')
    p.tone([(5 + s, top), (12 + s, top), (12, 4), (5, 4)], 'f')
    k = Part(cv, 'knees')
    for side in (-1, 1):
        k.fill([(side * 5.4 + 5.2 * math.cos(TAU * i / 16), 3.4 + 6.4 * math.sin(TAU * i / 16)) for i in range(16)], 'g')
        k.tone([(side * 5.4 - 1.4 + 3 * math.cos(TAU * i / 12), 5.4 + 3.4 * math.sin(TAU * i / 12)) for i in range(12)], 'h')
    return p, k


FIST = ['.qrrs.', 'qrsstt', 'qrppst', 'rssstt', 'qrppss', 'qrsstt', '.qrrs.']


def spear(cv, q):
    """He holds on to it. It is his own again: ash and iron, and a tuft of a hare's fur."""
    lean = q.shiver * .4
    p = Part(cv, 'spear')
    x0, x1 = SPEAR, SPEAR + lean
    p.fill([(x0 - 1.5, 0), (x1 - 1.5, LONG - 14), (x1 + 1.5, LONG - 14), (x0 + 1.5, 0)], 'M')
    p.tone([(x0 - 1.6, 0), (x1 - 1.6, LONG - 14), (x1 - .5, LONG - 14), (x0 - .5, 0)], 'N')
    p.tone([(x0 + .6, 0), (x1 + .6, LONG - 14), (x1 + 1.7, LONG - 14), (x0 + 1.7, 0)], 'L')
    p.fill([(x0 - 1.8, 0), (x0 - 1.8, 4), (x0 + 1.8, 4), (x0 + 1.8, 0)], 'u')
    a, b = LONG - 16, LONG
    leaf = Part(cv, 'spear')
    leaf.fill([(x1 - 1.2, a), (x1 - 3.6, a + 5), (x1 - 2.4, a + 11), (x1, b), (x1 + 2.4, a + 11), (x1 + 3.6, a + 5), (x1 + 1.2, a)], 'v')
    leaf.tone([(x1 - 4, a), (x1 - 4, b), (x1 - .4, b), (x1 - .4, a)], 'w')
    leaf.tone([(x1 + 1.6, a), (x1 + 4, a), (x1 + 4, b), (x1 + .4, b)], 'u')
    tuft = Part(cv, 'spear')
    tuft.fill([(x1 - 2, a + 1), (x1 - 4, a - 3), (x1 - 2.6, a - 7), (x1 - .6, a - 4), (x1 + .6, a - 8), (x1 + 2, a - 4), (x1 + 4, a - 6), (x1 + 3.6, a - 1), (x1 + 2, a + 1)], '3')
    tuft.tone([(x1 - 4, a + 1), (x1 - 4, a - 7), (x1 - 1, a - 5), (x1 - 1, a + 1)], '5')
    hand = Part(cv, 'right hand')
    z = 27 - 3 * q.bow + q.breath * .5
    arm = Part(cv, 'right arm')
    arm.fill(ribbon([(-15 + q.shiver * .6, z - 7), (SPEAR + 3, z - 1.4)], [6.4, 5.4]), 'q')
    arm.tone(ribbon([(-15 + q.shiver * .6, z - 5.6), (SPEAR + 3, z)], [2.4, 2]), 's')
    hand.stamp([r[::-1] for r in FIST][:0] or FIST, near(x0 + lean * .35) - 3, near(z) + 3)
    return p, leaf, tuft, arm, hand


def tube(cv, q):
    """The message tube: at first shut, in his left hand, then open; the lid has rolled away."""
    out = []
    x, z = 11 + q.shiver * .6, 12 + q.breath * .4
    p = Part(cv, 'tube')
    if q.note == 'held':                            # it lies on the ground before his knee
        x, z, c, s_ = 11, -9, .985, .17
        long = 17
    else:
        c, s_, long = .5, .866, 21                  # it stands askew in his hand, its mouth up
        if q.note is not None:
            c, s_ = .94, -.34                       # and tips over

    def on(t, w):
        return x + c * t - s_ * w, z + s_ * t + c * w
    a, b = -long / 2, long / 2
    p.fill([on(a, 2.6), on(b, 2.6), on(b, -2.6), on(a, -2.6)], 'G')
    up = 1 if c > 0 or s_ > .5 and c > -.5 else -1
    p.tone([on(a, 3), on(b, 3), on(b, 1.2), on(a, 1.2)], 'H' if up > 0 else 'C')
    p.tone([on(a, -3), on(b, -3), on(b, -1.2), on(a, -1.2)], 'C' if up > 0 else 'H')
    for t in (a + 1.5, 0, b - 1.4):
        p.tone([on(t - .7, 3), on(t + .7, 3), on(t + .7, -3), on(t - .7, -3)], 'B')
    if q.lid is not None:                           # its mouth is dark
        p.tone([on(b - 1, 1.8), on(b + 1, 1.8), on(b + 1, -1.8), on(b - 1, -1.8)], 'k')
    out.append(p)
    if q.lid is not None:
        lid = Part(cv, 'lid')
        X, Z = q.lid
        lid.stamp(['.HHG.', 'HGGCC', 'GGCCB', '.CCB.'], X, Z)
        out.append(lid)
    if q.note not in (None, 'held'):                # the scrap of paper slides out
        n = Part(cv, 'note', edge='B')
        t = b + 7 * q.note
        n.fill([on(t - 5, 2), on(t + 3, 2.4), on(t + 3, -2.2), on(t - 5, -2)], 'P')
        n.tone([on(t - 5, -.4), on(t + 3, -.4), on(t + 3, -3), on(t - 5, -3)], 'Q')
        out.insert(0, n)
    hand = Part(cv, 'left hand')
    if q.note != 'held':
        hand.stamp(['.ssrq.', 'ttssrq', 'tspprq', 'ttssrq', 'ssppqp', '.rrqq.'], near(x) - 3, near(z) + 2)
        out.append(hand)
    return out


def note(cv, q):
    """He holds it up before him: a torn scrap, two lines and a word."""
    if q.note != 'held':
        return []
    x, z = 14 + near(q.shiver * .8), 15 + near(q.breath * .6)
    p = Part(cv, 'note', edge='B')
    p.fill([(x - 6, z - 4), (x - 6.4, z + 5), (x - 2, z + 6), (x + 2, z + 5.2), (x + 7, z + 6.4), (x + 6.4, z - 3), (x + 3, z - 4.4), (x - 2, z - 3.4)], 'P')
    p.tone([(x + 3, z + 6.6), (x + 7.6, z + 6.6), (x + 7, z - 5), (x + 4, z - 5)], 'Q')
    p.stamp(['RR.RRR', '......', 'RRRR.R', '......', '.kkkkk'], x - 3, z + 4)
    arm = Part(cv, 'left arm')
    arm.fill(ribbon([(21 + q.shiver * .6, z - 1), (x + 7, z - 5)], [6.6, 5.2]), 'q')
    hand = Part(cv, 'left hand')
    hand.stamp(['.tss..', 'tsssr.', 'tprsrq', 'ssprrq', '.srrq.'], x + 3, z - 2)
    return [arm, p, hand]


def draw(q):
    cv = Canvas(W, H, CX, GY)
    back, left, right = blanket(cv, q)
    tunic, knees = body(cv, q)
    shaft, leaf, tuft, arm, hand = spear(cv, q)
    parts = [back, tunic, knees, left, right, arm, shaft, tuft, leaf, hand, *head(cv, q), *note(cv, q), *tube(cv, q)]
    if q.bits:
        p = Part(cv, 'bits', edge='O')
        for x, z, n in q.bits:
            p.stamp([['X'], ['iX', 'XY'], ['.i.', 'iXY', '.Y.']][n], x, z)
        parts.append(p)
    return [p for p in parts if p.mask.getbbox()]


def layers(q):
    return compose(draw(q), DARK, least=((4, 'edcba'), (3, '54321'), (3, 'tsrqp')))


def ink(q):
    return flat(layers(q), PAL)


BREATH = 0, .5, 1, 1.1, .9, .5, .2, 0


def _idle(i):
    return Pose(bow=.52 - .06 * BREATH[i], breath=1.4 * BREATH[i], look='shut' if i == 6 else 'down', shiver=(0, 0, 0, 1, 0, 0, 0, 0)[i], cock=(0, 0, 1, 2, 3, 3, 1, 0)[i])


def _talk(i):
    """'Is it... over? Did anyone come?' He looks up from it."""
    return Pose(bow=(.4, .12, .06, .1, .06, .2)[i], breath=(.2, .9, .6, 1, .5, .2)[i], look=('down', 'up', 'up', 'shut', 'up', 'up')[i], mouth=('shut', 'open', 'oh', 'open', 'oh', 'shut')[i], cock=(0, -3, -4, -2, 2, 0)[i])


def _shake(i):
    if i < 3:                                       # he shivers under it, and it comes off
        fly = ((), ((-14, 44, 1), (15, 47, 2), (22, 34, 1), (-9, 60, 0)), ((-20, 33, 1), (21, 38, 1), (28, 22, 2), (-30, 18, 1), (4, 62, 0)))[i]
        return Pose(bow=(1, .92, .8)[i], look=('shut', 'tight', 'tight')[i], shiver=(0, 2, -2)[i], ice=(2, 1, 1)[i], lid=None, note=None, bits=fly)
    if i == 3:
        return Pose(bow=.7, look='down', shiver=1, lid=None, note=None, bits=((-32, 3, 1), (30, 6, 1), (34, 1, 0)))
    if i == 4:                                      # the lid drops off the tube
        return Pose(bow=.64, look='down', lid=(20, 18), note=.05)
    if i == 5:
        return Pose(bow=.6, look='down', shiver=-1, lid=(27, 6), note=.6)
    if i == 6:
        return Pose(bow=.6, look='down', lid=(28, -4), note=1)
    return Pose(bow=.56, look='down', shiver=1)


ACTIONS = {'idle': [_idle(i) for i in range(8)], 'talk': [_talk(i) for i in range(6)], 'shake': [_shake(i) for i in range(8)]}
for _a, _ps in ACTIONS.items():
    for _i, _p in enumerate(_ps):
        _p.name = f'{_a} {_i}'


class Flat:
    """His drawings are laid out on the picture itself: across, and up."""
    at = staticmethod(lambda x, z: (x, z))


class Figure(project.Figure):
    size, pal, root = (W, H), PAL, 'tunic'
    loose = ('bits', 'rime', 'note', 'lid', 'tube', 'tusks', 'eyes', 'brows', 'lip', 'mouth', 'beard', 'head', 'left hand', 'right hand', 'left arm', 'right arm', 'spear', 'blanket right', 'blanket left', 'knees',
             'blanket behind')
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


PATH = os.path.join(ROOT, 'handdrawn', 'old-runner.pxo')

if __name__ == '__main__':
    if os.path.exists(PATH) and '--force' not in sys.argv:
        raise SystemExit(f'{PATH} exists: it is the master now (edit it in Pixelorama); pass --force to redo it')
    print('wrote', PATH, len(project.build(Figure(), PATH)), 'frames')
