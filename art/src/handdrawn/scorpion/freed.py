"""Who was in all that glass: a scorpion, of the size that scorpions have, the colour of straw. It is not at all sorry. It looks to the left, it looks to the right, it snips at
Lio twice, to make things clear, and scuttles off under a rock. From there two eyes look out. (docs/script/arc-5-two-pairs-of-hands.md: "A normal-sized scorpion scuttles
away under a rock.") From the front alone, as the others who don't walk about; each part placed by hand (lib/pen.py). From art/src:

    python3 -m handdrawn.scorpion.freed [--force]        writes art/handdrawn/small-scorpion.pxo; then scripts/art cast

    shake 26    what is told above, once
    wag 12      the rock, and two eyes under it
    idle 8      it sits before its rock, and its tail sways
"""
import math
import os
import sys

from handdrawn.siren import project
from lib.pen import Canvas, Part, compose, curve, flat, ribbon

W, H, CX, GY = 112, 64, 44, 48
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
PAL = {'o': (58, 32, 40), 'k': (36, 18, 30),
       '1': (136, 84, 50), '2': (186, 128, 66), '3': (226, 178, 98), '4': (252, 226, 152),                                      # it: straw
       'w': (255, 253, 240),
       'a': (58, 34, 48), 'b': (94, 54, 62), 'c': (134, 82, 78), 'd': (174, 116, 98), 'e': (212, 160, 128),                      # its rock
       'S': (161, 119, 117), 'V': (205, 167, 146), 'X': (227, 196, 167), 'Y': (247, 227, 198)}                                   # dust
DARK = {'4': '2', '3': '1', '2': 'o', '1': 'o', 'e': 'c', 'd': 'b', 'c': 'a', 'b': 'a', 'a': 'o', 'o': 'k', 'w': '1', 'X': 'V', 'Y': 'X', 'V': 'S', 'S': 'S'}
ROCK = 34                                           # across the picture: there its middle is


class Pose:
    """view: 'front', 'side' or 'under' (then only its tail is out); x, z: where it is; step: which of its legs are ahead, 0 or 1; claws: how far the two are open, and up, 0 to 1;
    look: -1, 0, 1; eyes: 'open', 'shut'; tail: how far it swings to a side, or streams back; lift: how far its end lifts the rock; slit: the eyes under the rock, None if one sees none."""

    def __init__(self, view='front', x=-16, z=0, step=0, open_=0.0, up=0.0, look=0, eyes='open', tail=0.0, lift=0.0, hop=0, slit=None, dust=(), name=''):
        self.view, self.x, self.z, self.step, self.open, self.up, self.look, self.eyes, self.tail, self.lift, self.hop, self.slit, self.dust, self.name = \
            view, x, z, step, open_, up, look, eyes, tail, lift, hop, slit, dust, name


def oval(x, z, r, d, n=20, turn=0.0):
    c, s = math.cos(turn), math.sin(turn)
    return [(x + r * math.cos(a) * c - d * math.sin(a) * s, z + r * math.cos(a) * s + d * math.sin(a) * c) for a in (math.tau * i / n for i in range(n))]


def leg(p, pts):
    """Thin: a line, no more."""
    p.fill(ribbon(curve([(x, z, False) for x, z in pts], False, 5), [1.05] * 11), 'o')


PINCERS = {'shut': ['..42..', '.3o22.', '.3o22.', '.3o22.', '333222', '333222', '.3322.'], 'half': ['.3..2.', '43..22', '33..22', '.3..2.', '333222', '333222', '.3322.'],
           'open': ['4....2', '43..22', '33..22', '.33222', '333222', '333222', '.3322.']}                              # seen from before, its fingers up


def pincer(cv, name, x, z, open_, side, up):
    p = Part(cv, name, edge='o')
    rows = PINCERS['open' if open_ > .7 else 'half' if open_ > .3 else 'shut']
    p.stamp(rows, round(x) - 3, round(z) + 4)
    return p


def front(cv, q):
    x, z = q.x, q.z
    legs = Part(cv, 'legs', edge=None, crease=False)
    for s in (-1, 1):
        for i, (far, low) in enumerate(((12.6, 1.6), (10.4, .4), (7.4, -.5), (4.4, -.8))):
            leg(legs, [(x + s * 3, 4 + z), (x + s * (far * .62), 4.6 - i * .9 + z), (x + s * far, low)])
    sway = q.tail
    pts = curve([(x + .4, 6 + z, False), (x + 1.4 + sway, 10.5 + z, False), (x + 1.2 + 2.4 * sway, 15.4 + z, False), (x - 1.4 + 3 * sway, 17.6 + z, False), (x - 3.6 + 3 * sway, 15.8 + z, False)], False, 4)
    tail = Part(cv, 'tail', edge='o')
    tail.fill(ribbon(pts, [3.6 - 1.5 * i / len(pts) for i in range(len(pts))]), '2')
    tail.tone(ribbon([(a - .5, b + .3) for a, b in pts], [1.7 - .8 * i / len(pts) for i in range(len(pts))]), '3')
    for i in (4, 8, 12):
        tail.stamp(['1'], round(pts[i][0]), round(pts[i][1]))
    hook = Part(cv, 'sting', edge='o')
    a, b = pts[-1]
    hook.fill(oval(a - .3, b - .6, 1.9, 1.8), '3')
    hook.fill(ribbon([(a - .6, b - 1.4), (a - .9, b - 3.2), (a - .1, b - 4.6)], [1.8, 1.3, .9]), 'o')
    body = Part(cv, 'body', edge='o')
    body.fill(oval(x, 4.6 + z, 5.2, 3.6), '2')
    body.tone(oval(x - .6, 5.4 + z, 4, 2.3), '3')
    body.tone(oval(x - 1.4, 6.2 + z, 2, .9), '4')
    X, Z = round(x), round(5 + z)
    if q.eyes == 'open':
        for s in (-1, 1):
            body.stamp(['ww', 'ww'], X - 3 if s < 0 else X + 1, Z)
            body.stamp(['k'], (X - 3 if s < 0 else X + 1) + (0 if q.look < 0 else 1 if q.look > 0 else (1 if s < 0 else 0)), Z - 1)
            body.stamp(['k'], (X - 3 if s < 0 else X + 1) + (0 if q.look < 0 else 1 if q.look > 0 else (1 if s < 0 else 0)), Z)
    else:
        body.stamp(['oo'], X - 3, Z - 1)
        body.stamp(['oo'], X + 1, Z - 1)
    body.stamp(['o.o'], X - 1, Z - 3)               # its little jaws
    out = [tail, hook, legs, body]
    for s, name in ((-1, 'right claw'), (1, 'left claw')):
        cx, cz = x + s * (8.6 - 1.2 * q.up), 2.6 + 6.4 * q.up + z
        arm = Part(cv, name.replace('claw', 'arm'), edge='o')
        arm.fill(ribbon([(x + s * 4, 4.4 + z), (x + s * 7, 3.6 + 2 * q.up + z), (cx, cz)], [1.9, 1.7, 1.7]), '2')
        out += [arm, pincer(cv, name, cx, cz, q.open, s, q.up)]
    return out


def side(cv, q):
    x, z = q.x, q.z
    k = 1 if q.step else -1
    out = []
    for name, far in (('far legs', True), ('legs', False)):
        legs = Part(cv, name, edge=None, crease=False)
        for i, a in enumerate((-4.6, -1.8, 1.2, 4)):
            d = k * (1 if i % 2 else -1) * (-1 if far else 1)
            leg(legs, [(x + a * .7, 4 + z), (x + a * 1.35 + d * .6, (5 if far else 3.6) + z), (x + a * 1.6 + d * 1.9, .9 if far else -.6)])
        out.append(legs)
    pts = curve([(x - 5, 5 + z, False), (x - 9.4 - q.tail, 8 + z, False), (x - 9.4 - 1.6 * q.tail, 13 + z, False), (x - 5.2 - 1.8 * q.tail, 15.4 + z, False), (x - 1.6 - 1.8 * q.tail, 13.4 + z, False)], False, 4)
    tail = Part(cv, 'tail', edge='o')
    tail.fill(ribbon(pts, [3.4 - 1.4 * i / len(pts) for i in range(len(pts))]), '2')
    tail.tone(ribbon([(a - .5, b + .4) for a, b in pts], [1.6 - .7 * i / len(pts) for i in range(len(pts))]), '3')
    for i in (4, 8, 12):
        tail.stamp(['1'], round(pts[i][0]), round(pts[i][1]))
    a, b = pts[-1]
    hook = Part(cv, 'sting', edge='o')
    hook.fill(oval(a + .2, b - .2, 1.9, 1.7), '3')
    hook.fill(ribbon([(a + 1, b - .8), (a + 2.4, b - 2), (a + 2.4, b - 3.6)], [1.8, 1.2, .9]), 'o')
    body = Part(cv, 'body', edge='o')
    body.fill(oval(x, 4.8 + z, 6.4, 2.9), '2')
    body.tone(oval(x - .6, 5.6 + z, 5.2, 1.8), '3')
    body.tone(oval(x + .6, 6.4 + z, 2.8, .8), '4')
    X, Z = round(x), round(5 + z)
    for a in (-4, -2, 0):
        body.stamp(['1', '1'], X + a, Z + 1)
    body.stamp(['wk', 'wk'] if q.eyes == 'open' else ['..', 'oo'], X + 3, Z + 1)
    arm = Part(cv, 'right arm', edge='o')
    arm.fill(ribbon([(x + 4, 3.6 + z), (x + 7, 3.4 + z), (x + 9, 3.8 + q.up * 2 + z)], [1.9, 1.7, 1.7]), '2')
    cx, cz = x + 11, 4 + q.up * 2 + z
    claw = Part(cv, 'right claw', edge='o')
    claw.fill(oval(cx, cz, 2.6, 2.1), '2')
    claw.tone(oval(cx - .5, cz + .5, 1.6, 1.1), '3')
    for s in (-1, 1):
        a = math.radians(s * (12 + 26 * q.open))
        claw.fill(ribbon([(cx + 1, cz + s * .9), (cx + 1.4 + 2.4 * math.cos(a), cz + s * .9 + 2.4 * math.sin(a)), (cx + 1.2 + 4 * math.cos(a), cz + s * .5 + 4 * math.sin(a))], [2, 1.6, 1]), '3' if s > 0 else '2')
    return [*out[:1], tail, hook, out[1], body, arm, claw]


STONE = [(-15, 0), (-15.4, 4), (-12, 8.4), (-6.6, 10.4), (-2, 13.2), (4.6, 12.6), (9.4, 9.2), (13.6, 6.8), (15.6, 2.4), (15, 0)]


def rock(cv, q):
    """Flat below. It lifts at the end where somebody goes in."""
    def at(x, z):
        return ROCK + x, z + q.hop + q.lift * (15 - x) / 30
    p = Part(cv, 'rock', edge='o')
    p.fill([at(*s) for s in STONE], 'c')
    p.tone([at(*s) for s in ((-14, 5), (-11.6, 8), (-6.6, 9.8), (-2, 12.6), (4.6, 12), (7, 10), (1, 9.6), (-4, 7.4), (-9, 6.4))], 'd')
    p.tone([at(*s) for s in ((-11, 8), (-6.6, 9.9), (-2, 12.8), (3, 12.4), (-1.6, 11.2), (-6.4, 8.6))], 'e')
    p.tone([at(*s) for s in ((15, 0), (15.4, 2.6), (13.4, 6.4), (9.6, 8.6), (7.4, 5), (8.6, 2), (6, 0))], 'b')
    p.tone([at(*s) for s in ((-13.6, 3.4), (-6, 4.4), (0, 3.2), (7, 4.2), (7, 3.2), (0, 2), (-6, 3.2), (-13.6, 2.4))], 'b')
    x, z = at(-9.6, 0)
    X, Z = round(x), round(z)
    if q.slit is not None:                          # it is dark in there
        p.stamp(['.kkkkkkk.', 'kkkkkkkkk'], X - 4, Z + 1)
        if q.slit in (-1, 0, 1):
            for a in (-2, 1):
                p.stamp(['ww', 'ww'], X + a, Z + 1)
                p.stamp(['k', 'k'], X + a + (0 if q.slit < 0 else 1 if q.slit > 0 or a < 0 else 0), Z + 1)
    return p


def only_tail(cv, q):
    """It is in, all but its tail."""
    x = ROCK - 15
    pts = curve([(x + 2, 2, False), (x - 3, 2.6, False), (x - 6.6, 5.4 + q.tail, False), (x - 7, 9.6 + q.tail, False), (x - 4.4, 11.6 + 1.6 * q.tail, False)], False, 4)
    tail = Part(cv, 'tail', edge='o')
    tail.fill(ribbon(pts, [3.2 - 1.2 * i / len(pts) for i in range(len(pts))]), '2')
    tail.tone(ribbon([(a - .4, b + .4) for a, b in pts], [1.5 - .6 * i / len(pts) for i in range(len(pts))]), '3')
    for i in (5, 9, 13):
        tail.stamp(['1'], round(pts[i][0]), round(pts[i][1]))
    a, b = pts[-1]
    hook = Part(cv, 'sting', edge='o')
    hook.fill(oval(a, b, 1.9, 1.7), '3')
    hook.fill(ribbon([(a + .8, b - .4), (a + 2.2, b - 1.4), (a + 2.2, b - 3)], [1.8, 1.2, .9]), 'o')
    return [tail, hook]


def dust(cv, q):
    p = Part(cv, 'dust', edge=None, crease=False)
    for x, z, r in q.dust:
        p.fill(oval(x, z, r, r, 14), 'V')
        if r > 1.2:
            p.tone(oval(x - r * .2, z + r * .25, r * .66, r * .6, 12), 'X')
        if r > 2.2:
            p.tone(oval(x - r * .3, z + r * .4, r * .36, r * .3, 10), 'Y')
    return p


def layers(q):
    cv = Canvas(W, H, CX, GY)
    it = {'front': front, 'side': side, 'under': only_tail, 'gone': lambda *_: []}[q.view](cv, q)
    return compose([p for p in (*it, rock(cv, q), dust(cv, q)) if p.mask.getbbox()], DARK)


F, S = 'front', 'side'
SHAKE = [Pose(F, eyes='shut', up=.1), Pose(F, eyes='shut', up=.1, z=-.5), Pose(F, look=0, up=.2), Pose(F, look=-1, up=.2, tail=-.4), Pose(F, look=-1, up=.2, tail=-.6), Pose(F, look=1, up=.2, tail=.4), Pose(F, look=1, up=.2, tail=.6),
         Pose(F, look=0, up=1, open_=1, z=2.4), Pose(F, look=0, up=.9, open_=0), Pose(F, look=0, up=1, open_=1, z=.6), Pose(F, look=0, up=.9, open_=0), Pose(F, look=1, up=.3, open_=.2),
         Pose(S, x=-15, z=-.8, step=0, tail=-1),    # it gathers itself; and off
         Pose(S, x=-10, z=1.4, step=1, tail=1, open_=.5, up=.4, dust=((-19, 1, 1.8),)), Pose(S, x=-4, z=1.4, step=0, tail=1.4, open_=.5, up=.6, dust=((-20, 2, 1.4), (-14, 1, 2))),
         Pose(S, x=2, z=1.4, step=1, tail=1.4, open_=.5, up=.4, dust=((-15, 2.4, 1.5), (-8, 1, 2))), Pose(S, x=8, z=1.4, step=0, tail=1.2, open_=.6, up=.2, dust=((-9, 2.4, 1.5), (-2, 1, 2))),
         Pose(S, x=14, z=-.6, step=1, tail=.6, lift=4.6, dust=((-3, 2.4, 1.5), (4, 1, 1.8))), Pose(S, x=20, z=-1.2, step=0, tail=0, lift=5.4, dust=((3, 2.6, 1.4),)),
         Pose('under', tail=0, lift=1.6), Pose('under', tail=1.6, lift=1), Pose('under', tail=-.6, lift=1), Pose('under', tail=1.6, lift=1),
         Pose('gone', hop=2, slit=9, dust=((17, 1.6, 2.4), (13, 3, 1.4), (50, 1, 1.6))), Pose('gone', slit=9, dust=((14, 2.6, 1.8), (10, 4, 1.2), (53, 2, 1.3))), Pose('gone', slit=9)]
IDLE = [Pose(F, up=.2 + .06 * math.sin(math.tau * i / 8), tail=.6 * math.sin(math.tau * i / 8), look=(0, 0, 0, -1, -1, 0, 1, 1)[i], open_=(0, 0, .6, 0, 0, 0, .6, 0)[i]) for i in range(8)]
WAG = [Pose('gone', slit=s) for s in (9, 0, 0, -1, -1, -1, 1, 1, 1, 0, 9, 0)]
ACTIONS = {'idle': IDLE, 'shake': SHAKE, 'wag': WAG}
for _a, _ps in ACTIONS.items():
    for _i, _p in enumerate(_ps):
        _p.name = f'{_a} {_i}'


class Flat:
    """The drawings are laid out on the picture itself: across, and up."""
    at = staticmethod(lambda x, z: (x, z))


class Figure(project.Figure):
    size, pal, root = (W, H), PAL, 'rock'
    loose = ('dust', 'right claw', 'left claw', 'right arm', 'left arm', 'body', 'legs', 'sting', 'tail', 'far legs')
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


PATH = os.path.join(ROOT, 'handdrawn', 'small-scorpion.pxo')

if __name__ == '__main__':
    if '--look' in sys.argv:                        # all of its drawings in one picture
        from PIL import Image
        ims = [flat(layers(p), PAL) for a in ('idle', 'shake', 'wag') for p in ACTIONS[a]]
        z, n = 3, 8
        im = Image.new('RGBA', (n * W * z, -(-len(ims) // n) * 44 * z), (186, 144, 130, 255))
        for i, q in enumerate(ims):
            q = q.crop((0, 14, W, 58)).resize((W * z, 44 * z), 0)
            im.alpha_composite(q, (i % n * W * z, i // n * 44 * z))
        im.save(sys.argv[-1])
        raise SystemExit(f'{len(ims)} drawings, {im.size}')
    if os.path.exists(PATH) and '--force' not in sys.argv:
        raise SystemExit(f'{PATH} exists: it is the master now (edit it in Pixelorama); pass --force to redo it')
    print('wrote', PATH, len(project.build(Figure(), PATH)), 'frames')
