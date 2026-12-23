"""The caravan that the shadow was: the same wagon by day, and the crew that was inside it. The driver sits where its two lanterns
hung for eyes, a hand of theirs on one of the crates it threw, and one of the merfolk in the water-barrel cart. "Every one of them wears the
same patched blue jacket": the sleeves that reached for Lio were theirs.

    python3 -m handdrawn.caravan.freed      writes art/handdrawn/caravan-crew.pxo, the master from then on: it is in the cast (cast/beasts.py
                                            reads the project), seen from the front alone, as Old Mother Oak is. It refuses to overwrite it
                                            unless given --force.
"""
import math
import os
import sys

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build
from lib.pen import Canvas, Part, compose, flat, ribbon

from . import drawing
from .palette import DARK as NIGHT_DARK, PAL as NIGHT
from .skeleton import Pose as Wagon, near
from .views import draw

W, H, CX, GY = 144, 108, 72, 88
TAU = math.tau
PAL = {**NIGHT, 'o': (43, 34, 48), 'O': (46, 32, 40),
       'a': (122, 98, 88), 'b': (156, 132, 110), 'c': (190, 166, 134), 'd': (216, 197, 160), 'e': (237, 223, 190), 'f': (250, 243, 222),        # canvas, washed
       'g': (62, 42, 38), 'h': (94, 63, 46), 'i': (130, 90, 60), 'j': (170, 124, 82), 'k': (50, 44, 56), 'l': (84, 78, 94), 'm': (138, 134, 150),      # wood, iron
       '1': (60, 42, 46), '2': (82, 58, 54), '3': (104, 76, 64), 'P': (176, 112, 60), 'Q': (212, 152, 88), 'r': (150, 122, 84), 's': (202, 178, 130),
       't': (104, 62, 44), 'T': (150, 94, 60), 'y': (190, 124, 52), 'Y': (244, 200, 106),
       'F': (214, 156, 118), 'G': (172, 116, 86), 'I': (206, 122, 98), 'M': (118, 56, 56), 'W': (255, 255, 255), 'L': (92, 66, 50),               # skin, a mouth, an eye
       'J': (138, 100, 66), 'K': (92, 64, 44), 'R': (58, 42, 34), 'S': (84, 62, 50), 'U': (222, 168, 66), 'V': (178, 124, 46), 'H': (244, 204, 112),   # cap, hair and boots, scarf
       '&': (156, 82, 48), '*': (112, 54, 38), '7': (118, 180, 184), '8': (80, 138, 148), '9': (158, 210, 226), '0': (84, 190, 202), '5': (78, 142, 176),    # her braid; the merfolk; water
       '!': (56, 126, 82), '@': (86, 164, 110), '#': (38, 92, 62), '$': (222, 82, 72), '%': (168, 48, 52)}
DARK = {**NIGHT_DARK, 'F': 'G', 'G': 'K', 'I': 'G', 'J': 'K', 'K': 'R', 'R': 'o', 'S': 'R', 'U': 'V', 'V': 'K', 'H': 'U', '&': '*', '*': 'R', '7': '8', '8': 'A', '9': '5', '0': '8', '5': 'A', '!': '#',
        '#': 'o', '@': '!', '$': '%', '%': 'R', 'Q': 'P', 'P': 't', 'W': 'D', 'L': 'R', 'M': 'R', 'j': 'i', 'i': 'h', 'a': 't', 'f': 'e', 'e': 'd', 'd': 'c', 'c': 'b', 'b': 'a'}

# their heads, each 20 px wide, the middle of it between the tenth and the eleventh; no eyes yet, no mouth
HEADS = {
    'driver': ['......jJJJJJJJ......', '....jjJJJJJJJJKK....', '...jJJJJJJJJJJJKK...', '..KKKKKKKKKKKKKKKK..', 'jJJJRRRRFFFFRRRRJJKK', '..RRFFFFFFFFFFFFRR..', '...RFFFFFFFFFFFFR...',
               '...RFFFFFFFFFFFFR...', '..GRFFFFFFFFFFFFRG..', '..GFFFFFFFFFFFFFGG..', '...GFFFFFFFFFFFFG...', '...GGFFFFFFFFFFGG...', '....GGGGGGGGGGGG....'],
    'hand': ['......HUUUUUUU......', '....HUUUUUUUUUVV....', '...HUUUUUUUUUUUVV...', '..UUUUUUUUUUUUUVVV..', '..VVVVVVVVVVVVVVVV..', '..&&&&&FFFF&&&&&&*..', '..&&&FFFFFFFFFF&&*..',
             '..&&FFFFFFFFFFFF&*..', '..&&FFFFFFFFFFFF&*..', '..&GFFFFFFFFFFFFG*..', '..&GFFFFFFFFFFFFG*..', '..&GGFFFFFFFFFFGG*..', '..&*GGGGGGGGGGGG**..'],
    'merfolk': ['......$$$$$$$$......', '....$$$$%$$$$$%%....', '...$$%$$$$%$$$$%%...', '...%%%%%%%%%%%%%%...', '..!!@@!!!!!!!!!!!#..', '..!!!7777777777!!#..', '..!!777777777777!#..',
                '0.!7777777777777!#.0', '00!7777777777777!#00', '.0!7777777777777!#0.', '..!877777777777788..', '...8877777777778....', '....888888888888....']}
BROW = {'driver': 'R', 'hand': '*', 'merfolk': '#'}
# their eyes, 10 px wide from the sixth pixel on, from the seventh row on; their mouths, 6 px wide from the eighth, from the tenth row on
EYES = {'open': ['.bb....bb.', 'ooo....ooo', 'WLo....oLW', 'WLo....oLW'], 'wide': ['bbb....bbb', '..........', 'WWW....WWW', 'WoW....WoW', 'WWW....WWW'], 'shut': ['..........', '.bb....bb.', '..........', 'ooo....ooo'],
        'glad': ['bbb....bbb', '..........', '.o......o.', 'o.o....o.o'], 'left': ['.bb....bb.', 'ooo....ooo', 'LoW....LoW', 'LoW....LoW'], 'right': ['.bb....bb.', 'ooo....ooo', 'WoL....WoL', 'WoL....WoL']}
SAYS = {'shut': ['......', '.MMMM.'], 'smile': ['M....M', '.MMMM.'], 'oh': ['..MM..', '.MOOM.', '..MM..'], 'laugh': ['MMMMMM', '.M$$M.', '..MM..'], 'talk': ['.MMMM.', '.M$$M.']}
JACKET = ['..CCCCCCCC..', '.DCCCCCCCCB.', 'DCCCCBCCCCBB', 'DCQQCCCCCCBB', 'CCQPCCCCCCBB', 'CCCCCCCPQCBA', 'AAAAAAAPPAAA', 'CCCCCCCCCCBB', 'CCCCBCCCCCBB']
SCARF = {'driver': ['.UUVUUVUUV.', 'UVUUUUVUUVV', '...UVV.....', '...UV......'], 'hand': [], 'merfolk': ['.ss.......', '..rss.....', '....rss...', '......rss.']}
STARS = {'driver': 'II', 'hand': 'II', 'merfolk': '88'}


class Pose:
    """How the wagon stands (rise), and each of them: (up or down, to the side, their eyes, their mouth, their left and right hands: None at rest,
    or where it is from the shoulder). kick: where her feet swing to; splash: water in the air, 0 to 3; lit: the lanterns; ring_: the bells."""

    def __init__(self, driver, hand, merfolk, rise=0, kick=0, splash=0, slosh=0, lit=1, ring_=0, flow=0.0):
        self.driver, self.hand, self.merfolk = driver, hand, merfolk
        self.rise, self.kick, self.splash, self.slosh, self.lit, self.ring_, self.flow = rise, kick, splash, slosh, lit, ring_, flow


def who(up=0, side=0, eyes='open', says='smile', left=None, right=None):
    return dict(up=up, side=side, eyes=eyes, says=says, left=left, right=right)


UP, HIGH = (5, 13), (3, 16)                             # a hand in the air, waving to and fro


def idle(i):
    """They breathe in and out, one after the other; her feet swing; he blinks, she looks about, and the water laps."""
    b = (0, 1, 1, 1, 0, 0, 0, 0)
    return Pose(who(b[i], eyes='shut' if i == 5 else 'open'), who(b[i - 2], eyes=('open', 'open', 'left', 'left', 'open', 'open', 'glad', 'glad')[i]), who(b[i - 4], eyes='shut' if i == 2 else 'open'),
                kick=(0, 1, 2, 1, 0, -1, -2, -1)[i], slosh=i, splash=(0, 0, 0, 0, 1, 2, 3, 0)[i], flow=i / 8)


def talk(i):
    """'Ten years. Don't tell the harbormaster.' The others nod."""
    return Pose(who((0, 1, 1, 0, 1, 0)[i], (0, 0, 1, 1, 0, 0)[i], ('open', 'open', 'glad', 'open', 'left', 'open')[i], ('talk', 'smile', 'laugh', 'talk', 'smile', 'talk')[i], right=((3, 4), (4, 7), UP, (4, 9), (4, 6), (3, 4))[i]),
                who((0, 0, 1, 0, 0, 1)[i], eyes='right'), who((0, 0, 0, 1, 0, 0)[i], eyes='left'), kick=(0, 1, 1, 0, -1, -1)[i], slosh=i, flow=i / 6)


def shake(i):
    """They are asleep, all three. He wakes with a start, and the bells ring; then the merman, in a splash, and she. They look at their hands, and
    at each other. And they laugh."""
    asleep = [who(-2, 1, 'shut', 'shut'), who(-2, -1, 'shut', 'shut'), who(-7, 0, 'shut', 'shut')]
    d, h, m = asleep
    return [Pose(d, h, m, lit=0), Pose(who(-3, 1, 'shut', 'shut'), who(-3, -1, 'shut', 'shut'), who(-6, 0, 'shut', 'shut'), rise=-1, lit=0, slosh=1),
            Pose(who(2, 0, 'wide', 'oh'), h, m, rise=1, ring_=1, slosh=2), Pose(who(1, 0, 'right', 'oh'), who(1, 0, 'wide', 'oh'), who(2, 0, 'wide', 'oh', left=(4, 9), right=(4, 9)), splash=1, ring_=2, slosh=3),
            Pose(who(0, 0, 'left', 'shut', left=(2, 5)), who(0, 0, 'right', 'shut'), who(0, 0, 'left', 'shut'), splash=2, ring_=1, slosh=4), Pose(who(0, 1, 'open', 'smile', right=(2, 6)), who(1, 0, 'wide', 'smile'), who(1, 0, 'glad', 'smile'), splash=3, slosh=5, kick=1),
            Pose(who(2, 0, 'glad', 'laugh', right=HIGH), who(2, 0, 'glad', 'laugh', left=UP), who(2, 0, 'glad', 'laugh', left=UP, right=HIGH), rise=1, ring_=1, slosh=6, kick=2),
            Pose(who(1, 0, 'glad', 'laugh', right=UP), who(1, 0, 'glad', 'laugh', left=HIGH), who(1, 0, 'glad', 'laugh', left=HIGH, right=UP), ring_=2, slosh=7, kick=-1)][i]


ACTIONS = {'idle': (idle, 8), 'talk': (talk, 6), 'shake': (shake, 8)}
_made = {a: [make(i) for i in range(n)] for a, (make, n) in ACTIONS.items()}


def arm(cv, name, x, z, side, to, skin):
    """An arm from its shoulder at (x, z): at rest, or with its hand so far out and up."""
    p = Part(cv, name)
    dx, dz = to or (.5, -7.4)
    e = (x + side * (3.4 if to else 2.4), z + (dz * .3 - 2.6 if to else -4))
    w = (x + side * dx, z + dz)
    p.fill(ribbon([(x, z), e, w], [4.6, 4.4, 4]), 'C')
    p.tone(ribbon([(x - .9, z + .6), (e[0] - .9, e[1] + .5), (w[0] - .9, w[1] + .4)], [1.6, 1.4, 1.4]), 'D' if side < 0 else 'C')
    p.tone(ribbon([(x + 1.2, z - .4), (e[0] + 1.2, e[1] - .4), (w[0] + 1.2, w[1] - .4)], [1.8, 1.6, 1.6]), 'B')
    p.stamp(['QP', 'PQ'], near(e[0]) - 1, near(e[1]) + 1, clip=True)
    palm = Part(cv, name)
    a, b = skin
    up = dz > 0
    palm.stamp([f'{a}.{a}', f'{a}{a}{a}', f'{a}{a}{b}', f'.{b}.'] if up else [f'{a}{a}{b}', f'{a}{b}{b}'], near(w[0]) - 1, near(w[1]) + (4 if up else 1))
    return [p, palm]


def person(cv, name, x, z, p, legs=0):
    """One of the crew from the belt up, the belt at (x, z)."""
    parts, skin = [], ('7', '8') if name == 'merfolk' else ('F', 'G')
    x, z = x + (p['side'] if p['up'] < 0 else 0) * 0, z + (0 if p['up'] < 0 else p['up'] // 2)
    for side, to in ((-1, p['left']), (1, p['right'])):
        if to:
            parts += arm(cv, f'{name} arm', x + side * 5.4, z + 7.6, side, to, skin)
    body = Part(cv, f'{name} jacket')
    body.stamp(JACKET, x - 6, z + 9)
    body.stamp(SCARF[name], x - 5 if name != 'merfolk' else x - 5, z + (10 if name == 'driver' else 8), clip=False)
    parts.append(body)
    for side, to in ((-1, p['left']), (1, p['right'])):
        if not to:
            parts += arm(cv, f'{name} arm', x + side * 6, z + 7.4, side, None, skin)
    head = Part(cv, f'{name} head')
    hx, hz = x - 10 + p['side'], z + 21 + p['up'] - (p['up'] > 0) * (p['up'] // 2)
    head.stamp(HEADS[name], hx, hz)
    head.stamp([r.replace('b', BROW[name]) for r in EYES[p['eyes']]], hx + 5, hz - (6 if p['eyes'] != 'wide' else 5))
    head.stamp([STARS[name]], hx + 9, hz - 9)
    head.stamp(SAYS[p['says']], hx + 7, hz - 10)
    if name == 'hand':                                  # her braid, over her shoulder
        for k in range(5):
            head.stamp(['&&*' if k % 2 else '.&*'], hx + 16, hz - 12 - k)
        head.stamp(['UV'], hx + 17, hz - 17)
    parts.append(head)
    return parts


def cart(cv, x, z, p):
    """The merfolk's: half a barrel full of water, on two wheels, with the company's wave on it. -> what is behind who sits in it, and before."""
    back, water, front = Part(cv, 'cart'), Part(cv, 'cart'), Part(cv, 'cart')
    for s in (-1, 1):
        back.fill([(x + s * 12.6 - 1.6, z + 11), (x + s * 12.6 + 1.6, z + 11), (x + s * 12.6 + 1.6, z), (x + s * 12.6 - 1.6, z)], 'h')
        back.tone([(x + s * 12.6 - 1.6, z + 11), (x + s * 12.6 - .4, z + 11), (x + s * 12.6 - .4, z), (x + s * 12.6 - 1.6, z)], 'j')
    water.stamp(['..' + ''.join('9' if (k + p.slosh) % 5 == 0 else '5' for k in range(17)) + '..', '.' + ''.join('9' if (k * 2 + p.slosh) % 7 == 0 else '5' for k in range(19)) + '.'], x - 10, z + 18)
    rows = []
    for j in range(16):
        row = ''
        half = 11 if 3 < j < 13 else 10
        for i in range(-11, 11):
            if not -half <= i < half:
                row += '.'
            elif j in (2, 12):
                row += 'Y' if i < -6 else 'y' if i < 6 else 't'
            else:
                row += 'A' if i > 8 or j == 0 and i > -8 else 'B' if i % 4 == 0 or i > 5 else 'D' if i < -8 else 'C'
        rows.append(row)
    front.stamp(rows, x - 11, z + 16)
    front.stamp(['.EE..EE.', 'E..EE..E'], x - 4, z + 10)
    drops = Part(cv, 'cart', crease=False)
    for k, (dx, dz) in enumerate(((-9, 3), (9, 5), (-12, 7), (12, 3), (5, 8))[:(0, 5, 4, 2)[p.splash]]):
        drops.dot(x + dx * (1 + .12 * p.splash), z + 18 + dz + (0, 4, 5, -1)[p.splash], '9')
        drops.dot(x + dx * (1 + .12 * p.splash), z + 19 + dz + (0, 4, 5, -1)[p.splash], '5')
    return [back, water], [front] + ([drops] if p.splash else [])


def scene(p):
    drawing.W, drawing.H, drawing.CX, drawing.GY, kept = W, H, CX, GY, (drawing.W, drawing.H, drawing.CX, drawing.GY)
    try:
        wagon = Wagon(rise=p.rise, swell=.3 + .3 * math.sin(TAU * p.flow), flow=p.flow, brow=-.25, gape=.75, fog=0, yoke=-11.5, steer=-16,
                      gone=('right arm', 'left arm', 'right hand', 'left hand', 'right lantern', 'left lantern', 'rags', 'collar', 'bells', 'tail lamp'))
        parts = draw('down', wagon)
        cv, v, b = parts[0].cv, parts[0].view, wagon.bed()
        for q in parts:
            q.name = 'wagon'
        rail = next(k for k, q in enumerate(parts) if q.tag == 'board')
        x, z = (near(k) for k in drawing.shown(v, wagon, b(28.6, 0, 25)))
        parts[rail:rail] = person(cv, 'driver', x, z - 3, p.driver)
        bells = Part(cv, 'bells')
        for k, a in enumerate((-58, -30, 0, 30, 58)):   # they arrive with bells on
            q = drawing.shown(v, wagon, drawing.rim(wagon, a))
            bells.stamp(['.Y.', 'YYy', 'yyy', '.t.'], near(q[0]) - 1 + ((k + p.ring_) % 3 - 1 if p.ring_ else 0), near(q[1]) + 1)
        lamps = Part(cv, 'lamps')
        for s in (-1, 1):
            q = drawing.shown(v, wagon, b(27, -s * 15.4, 38))
            lamps.stamp(['.kk..', '...k.', '..klk', '..vwv', '..wxw', '..vwv', '..kkk'] if p.lit else ['.kk..', '...k.', '..klk', '..k2k', '..k2k', '..k2k', '..kkk'], near(q[0]) - (2 if s > 0 else 3), near(q[1]) + 2)
        parts += [bells, lamps]
        c = wagon.ground()
        box = drawing.crate(cv, v, c.turned((16, 41, 8.4), yaw=6), drawing.spot(v, wagon.at), 'crate', 8.4)
        parts.append(box)
        x, z = drawing.shown(v, wagon, c(22, 41, 16.8))
        x, z = near(x), near(z)
        legs = Part(cv, 'hand legs')
        for s in (-1, 1):
            k = p.kick * s
            legs.fill(ribbon([(x + s * 2.6, z + 1.5), (x + s * 2.8 + k * .3, z - 5), (x + s * 2.8 + k * .8, z - 9.6)], [4.4, 4, 3.6]), 'l')
            legs.tone(ribbon([(x + s * 2.6 + 1, z + 1), (x + s * 2.8 + 1 + k * .3, z - 5), (x + s * 2.8 + 1 + k * .8, z - 9)], [1.8, 1.6, 1.4]), 'k')
            legs.stamp(['KKKR', 'KKRR', 'RRRR'], near(x + s * 2.8 + k * .8) - 2, near(z - 8.6))
        parts += [legs] + person(cv, 'hand', x, z, p.hand)
        x, z = drawing.shown(v, wagon, c(18, -42, 0))
        x, z = near(x), near(z)
        back, front = cart(cv, x, z, p)
        parts += back + [q for q in person(cv, 'merfolk', x, z + 15, p.merfolk)] + front
    finally:
        drawing.W, drawing.H, drawing.CX, drawing.GY = kept
    return [q for q in parts if q.mask.getbbox()]


def layers(p):
    return compose(scene(p), DARK, least=((3, 'edcba'),))


def ink(p):
    return flat(layers(p), PAL)


class Figure(project.Figure):
    """All of it, from the front."""
    size, pal, loose, root, rest = (W, H), PAL, ('cart', 'crate', 'hand head', 'hand jacket', 'hand legs', 'hand arm', 'merfolk head', 'merfolk jacket', 'merfolk arm', 'bells', 'lamps'), 'wagon', lambda self=None: _made['idle'][0]
    actions = {a: (n, 2) for a, (_, n) in ACTIONS.items()}

    def __init__(self):
        self.name, self.view = 'down', drawing_view()
        self.sort({id(p): layers(p) for ps in _made.values() for p in ps}, {})

    def poses(self, action):
        return _made[action]

    def canvas(self):
        return Canvas(W, H, CX, GY)

    def ends(self, part, p):
        """A bone for each of them: from the belt to the head, on the plane of the picture."""
        name = part.split()[0]
        at = {'driver': (0, 21), 'hand': (-41, 9), 'merfolk': (42, 10), 'cart': (42, -4), 'crate': (-41, -4), 'bells': (0, 46), 'lamps': (15, 30)}.get(name, (0, 6))
        up = getattr(p, name)['up'] if name in ('driver', 'hand', 'merfolk') else 0
        lift = up if part.endswith('head') else 0
        x, z = at[0], at[1] + lift + (10 if part.endswith('head') else 0)
        return (0, -x, z), (0, -x, z + 8)


def drawing_view():
    from .views import VIEWS
    return VIEWS['down']


PATH = os.path.join(ROOT, 'handdrawn', 'caravan-crew.pxo')

if __name__ == '__main__':
    if os.path.exists(PATH) and '--force' not in sys.argv:
        raise SystemExit(f'{PATH} exists: it is the master now (edit it in Pixelorama); pass --force to redo it')
    print('wrote', PATH, len(build(Figure(), PATH)), 'frames')
