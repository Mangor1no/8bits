"""The six on their chairs, beside the road: three on its left look down to the right, three on its right look down to the left. The same figures (drawing.py), sitting. A chair can be empty; he can sit there, dark or lit; and he can hurl a
word at the one on the road."""
import copy
import math

from lib.plate import ring

from .drawing import CX, FUR, GY, Eye, arm, canvas, chair, feet, head, layers, loft, mantle, robe, staff
from .palette import PALS
from .skeleton import BUILDS, YAWS, Pose, View

SEATS = {'dwarf': 'down-side-left', 'orc': 'down-side', 'chief': 'down-side-left', 'queen': 'down-side', 'elf': 'down-side-left', 'king': 'down-side'}
PARTS = ['back', 'chair', 'left leg', 'right leg', 'robe', 'mantle', 'chair arm', 'ruff', 'left arm', 'right arm', 'head', 'ears', 'hair', 'beard', 'jaw', 'muzzle', 'nose', 'fins', 'horns', 'crown', 'feather', 'staff', 'beacon', 'fire', 'left hand', 'right hand']
WIDE, HIGH, FOOT = 72, 104, (30, 92)                # a cell, and where the middle of the chair stands in it


def sat(who):
    """His measures as he sits."""
    b = copy.copy(BUILDS[who])
    b.waist = 17.0
    up = b.waist + b.tall
    b.fist = (13.5, 4.6 if b.wide < 10 else -.6, (up - 7) / b.long) if SEATS[who] == 'down-side-left' else (3.0, 19.0 - b.wide, (up - 5) / b.long)       # (never before his face: there it stands outside, beside the arm of the chair)
    b.stand = min(b.stand, 6.0)
    b.rest = .42, .16, -.4
    b.bow = min(b.bow, 4)
    return b


def feet_of(who):
    f = 12.5 if who == 'dwarf' else 15.5
    return dict(rf=(f, 5, 0, 0), lf=(f + 1, -5, 0, 0))


# he breathes (2); he hurls it (3): back, out, and after
SIT = [dict(nod=2), dict(nod=0, lift=1, rise=1, flow=.4)]
HURL = [dict(at=(-1.5, 0, 0), lean=-9, twist=-16, look=12, nod=-6, lh=(.1, -.2, .1), palm=(-.2, 0, 1), eye='wide', mouth='small', broad=1.15),
        dict(at=(2, 0, 0), lean=17, twist=24, look=-20, nod=6, lh=(.93, .0, .16), palm=(.2, -.1, 1), eye='wide', mouth='no', broad=1.35, flow=.3),
        dict(at=(1, 0, 0), lean=9, twist=13, look=-11, nod=3, lh=(.84, -.02, .0), palm=(.7, -.1, .6), mouth='open', broad=1.1, flow=.6)]
LOW = {1: dict(lean=9, look=-14, lh=(1.0, -.34, -.16)), 2: dict(lean=6, lh=(.84, -.3, -.24))}                 # on the right chairs that arm is on our side of him: lower, or it hides his face
LIT = dict(lit=True, glow=1.1, eye='open')


def collar(e, pose):
    """What one sees of the king's cloak as he sits: ermine round his shoulders."""
    c, t = pose.chest(), pose.b.tall
    e.lay('mantle', loft(e, c, [ring(t + z, a, b, w, n=28) for z, a, b, w in ((-6.5, 7.4, 8.6, 11.0), (-3, 7.4, 8.0, 10.6), (.5, 5.8, 6.2, 8.4), (3, 4.2, 4.6, 5.6))], e.chest_snap, caps=False, inside=True),
          lambda s: None if -70 < s.a < 24 else 'o' if s.a % 26 < 4.4 and s.t % 5 < 2 else FUR(s, .22))


def seated(who, i, lit):
    """i: 0 and 1 he sits, 2 to 4 he hurls it; None: nobody there."""
    view = View(YAWS[SEATS[who]])
    e = Eye(canvas(), view)
    chair(e)
    kw = {} if i is None else {**(SIT + HURL)[i], **(LOW.get(i - 2, {}) if SEATS[who] == 'down-side-left' else {}), **feet_of(who), **(LIT if lit else {})}
    pose = Pose(sat(who), lap=1.0, **kw)
    if i is not None:
        robe(e, pose)
        feet(e, pose)
        if who != 'king':                           # (he sits on his)
            mantle(e, pose)
        else:
            collar(e, pose)
        head(e, pose)
        for side in (1, -1):
            arm(e, pose, side)
        staff(e, pose)
        e.trim('mantle')
    e.close()
    parts = [p for p in e.parts(PARTS, {'left leg' if view.c > 0 else 'right leg'}).values() if p.mask.getbbox()]
    for p in parts:
        p.view = view
    return parts, pose


def picture(who, i, lit=False):
    from lib.pen import flat
    parts, pose = seated(who, i, lit)
    im = flat(layers(lambda _: parts, pose), PALS[who])
    box = CX - FOOT[0], GY - FOOT[1], CX - FOOT[0] + WIDE, GY - FOOT[1] + HIGH
    b = im.getbbox()
    if not (box[0] <= b[0] and box[1] <= b[1] and b[2] <= box[2] and b[3] <= box[3]):
        raise SystemExit(f'{who} {i} is cut off: {b} in {box}')
    return im.crop(box)
