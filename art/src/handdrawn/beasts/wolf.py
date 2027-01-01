"""What both wolves are made of: high withers and a back that falls away from them, a deep chest over a tucked belly, a head carried low before a ruff, a brush of a tail. Each has its own file for its coat, what the Night has
done to it, and how it hunts."""
from .drawing import COAT, DARKS, PALE, Build, dabs, ear, embers, fur, jaws, limb, mass, math, nape, skull, trunk, tuft
from .poses import _with, breath, gallop

BUILD = Build(high=10.0, half=7.8, fore=(4.6, 2.6, -2.6, 3.7, 3.8), hind=(-5.0, 2.6, -1.4, 4.2, 4.1), neck=(5.4, 2.2, 22, 4.6), stand=((4.8, 2.6), (-5.6, 2.7)), ankle=.9)
TRUNK = ((-8.2, .7, .7, .7, .2), (-7.3, 2.9, 2.9, 2.9, .1), (-4.9, 3.8, 3.5, 3.7), (-1.6, 3.9, 3.1, 3.5), (1.4, 4.6, 4.1, 4.0), (4.0, 5.1, 4.8, 4.3), (6.2, 3.9, 4.0, 3.5), (7.2, .8, .8, .8))
HEAD = ((-3.2, 2.0, 1.7, 2.2), (-2.2, 3.5, 2.7, 3.6), (0, 3.7, 2.8, 4.1), (1.9, 3.0, 2.4, 3.3), (3.3, 1.8, 2.0, 2.2), (5.6, 1.4, 1.5, 1.7), (7.3, 1.2, 1.3, 1.5), (7.9, .6, .7, .8))
JAW = ((0, .9, 1.4, 2.4), (2.4, .7, 1.1, 1.6), (4.6, .5, .8, 1.1), (5.4, .2, .3, .4))


def hide(s):
    """A dark saddle down its back, its flank in the light, its belly pale."""
    if s.p[0] < -2.5 and -5.5 < s.t:
        return PALE(s, .0)
    return COAT(s, fur(s) - (.5 if s.p[0] > 2.7 + .5 * math.sin(1.1 * s.t) else .0))


RUFF = (40, 3.6), (75, 3.9), (110, 3.8), (150, 3.4), (180, 3.6), (-150, 3.4), (-110, 3.8), (-75, 3.9), (-40, 3.6)


def ruff(e, pose, paint=lambda s: PALE(s, .0), long=1.0, rise=0.0):
    """The thick fur round its neck: locks that lie back over its shoulders; rise: when it bristles."""
    a, b = pose.nape()
    f = pose.body()
    w = tuple(q - p for p, q in zip(a, b))
    d = math.hypot(*w)
    w = tuple(v / d for v in w)
    up = tuple(p - sum(q * r for q, r in zip(f.u, w)) * v for p, v in zip(f.u, w))
    d = math.hypot(*up)
    up = tuple(v / d for v in up)
    for i, (deg, r) in enumerate(RUFF):
        c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        out = tuple(c * p + s_ * q for p, q in zip(up, f.r))
        q = tuple(p + .5 * d_ + (r + .5) * o for p, d_, o in zip(a, (4.6 * v for v in w), out))
        way = tuple(-(.9 - .6 * rise) * v + (.45 + .6 * rise) * o + (-.35 * (1 - rise) if k == 2 else 0) for k, (v, o) in enumerate(zip(w, out)))
        tuft(e, q, way, 4.2 * long * (1 + .12 * math.sin(6.28 * pose.flow + 1.7 * i)), 1.7, paint, 'body')


def front(e, pose):
    """Body, neck, legs."""
    trunk(e, pose, TRUNK, hide)
    nape(e, pose, ((4.6, 3.9), (4.2, 3.7), (3.2, 3.2)), lambda s: PALE(s, .05 + fur(s)) if s.p[0] > -.2 else COAT(s, -.1 + fur(s)), back=2.2)
    for side in (1, -1):
        mass(e, pose, (-4.6, side * 2.2, .0), (3.3, 2.2, 3.8), lambda s: COAT(s, .02 + .6 * fur(s)))
        mass(e, pose, (4.0, side * 2.6, -.2), (2.7, 2.1, 4.2), lambda s: COAT(s, .02 + .6 * fur(s)))
    for n in range(4):
        limb(e, pose, n, (2.3, 1.55, 1.2) if n < 2 else (2.8, 1.6, 1.2), lambda s: COAT(s, -.04 + .5 * fur(s)), lambda s: DARKS(s, .2), shoe=(2.1, 1.45, 1.25), sock=(.2, lambda s: DARKS(s, .1)))


def mask(s, brow=.0):
    """A dark brow and a dark line down its nose; cheeks, muzzle and chin pale."""
    side = abs(s.p[1])
    if s.t > 3.0 and (side > .75 or s.p[0] < -.2) or -1.8 < s.t <= 3.0 and s.p[0] < .5 and side > 2.5 - .25 * max(0, s.t) or s.p[0] < -1.3 and s.t > -1.6:
        return 'pnm'[(s.light < .35) + (s.light < -.35)]                            # (never darker than this, or half its face is gone from the front)
    return COAT(s, brow - (.3 if s.t > 2.6 else 0))


def face(e, pose, brow=.0):
    """A dark brow, pale cheeks and jaw, a nose; ears that it can lay back."""
    skull(e, pose, HEAD, lambda s: 'w' if s.cap > 0 else mask(s, brow))
    jaws(e, pose, JAW, lambda s: 'q' if pose.jaw > 6 and s.p[0] > .1 else PALE(s, -.15), hinge=(2.0, -1.5))
    if pose.jaw > 14:                                      # its teeth
        for side in (1, -1):
            dabs(e, e.head(6.2, side * 1.1, -1.7), ('p', 'p'), 'head', on=('head', 'jaw', 'body'))
    for side in (1, -1):
        ear(e, pose, side, (-1.2, 2.4, 2.4), (-.18, .32, 1), 5.0, 2.1, lambda s: 'x' if s.t > .84 else 'zy'[s.light < .3] if s.p[0] > .15 else COAT(s, -.05), back=(-.9, .45, .15), open=.8)
        tuft(e, e.head(-.9, side * 3.4, -.9), e.head.way(-.6, side * .75, -.45), 3.0, 1.5, lambda s: PALE(s, .05), 'head', e.head_snap)
    dabs(e, e.head(7.7, 0, .4), ('w',) if abs(e.facing) > 1 else ('ww',), 'head')
    embers(e, pose, at=(2.0, 2.9, 1.0), quarter=.2)


# ---- what both of them do
WIDE = (1.6, .6, 0, 0), (-.4, -.6, 0, 0), (-1.4, .4, 0, 0), (1.2, -.4, 0, 0)


def watches(stand):
    """It never takes its eyes off him: the head sinks a little, an ear turns, the tail hangs and swings."""
    return breath(stand, 6, .7, nod=[14, 14, 17, 18, 16, 14], look=[0, 0, 8, 8, -6, 0], flick=[0, .35, 0, 0, -.35, 0], tail=[(0, 0, 0), (2, 8, 0), (4, 12, 0), (2, 2, 0), (0, -10, 0), (-2, -8, 0)])


def snarls(stand):
    """Down between its shoulders, its hackles up, teeth bared: it is about to run."""
    s = _with(stand, lean=8, at=(-1.8, 0, -1.6), neck=-26, nod=10, jaw=12, ears=.8, bristle=1, eyes='wide')
    return [_with(s, at=(-1.8 - .4 * k, .25 * k, -1.6), tilt=2.5 * k, tail=(22 + 5 * k, 5 * k, 0), flow=i / 2, wind=(.2, 0, .1), feet=((2.4, 0, 0, 0), (.8, 0, 0, 0), (-1.0, 0, 0, 0), (1.4, 0, 0, 0))) for i, k in enumerate((1, -1))]


def runs_(stand):
    return gallop(_with(stand, neck=-20, nod=12, jaw=8, eyes='wide', feet=None), far=1.2, high=1.0, nod=0, ears=1, tail=(24, 0, 0))


def bites(stand):
    """It draws its head back over its shoulders, jaws open (2); it throws itself forward (1, a smear), they snap shut where he is (1), it tears its head aside (1), and lets go (1)."""
    s = stand
    on = dict(eyes='wide', ears=1)
    return [
        _with(s, at=(-1.4, 0, -.6), lean=-3, neck=16, nod=2, jaw=16, bristle=.6, feet=WIDE, flow=.1, tail=(14, 10, 0), **on),
        _with(s, at=(-2.6, 0, -1.0), lean=-6, neck=26, nod=-6, jaw=34, bristle=1, feet=WIDE, flow=.25, tail=(26, -12, 0), wind=(.3, 0, .1), **on),
        _with(s, at=(5.0, 0, .2), lean=3, long=3.0, neck=-16, nod=10, jaw=40, feet=((5.0, .4, 1.8, 16), (3.6, -.4, 1.0, 10), (-1.0, .3, 0, -20), (.6, -.3, 0, -16)), flow=.4, tail=(4, 0, 0), wind=(-1.4, 0, 0), **on),
        _with(s, at=(5.6, 0, -.6), lean=7, long=2.0, neck=-22, nod=22, jaw=0, feet=((6.0, .6, 0, 0), (4.6, -.6, 0, 0), (-.4, .3, 0, -16), (1.4, -.3, 0, -10)), flow=.5, tail=(30, 0, 0), wind=(-.4, 0, .5), **on),
        _with(s, at=(4.0, -.4, -.4), lean=3, neck=-8, nod=16, look=-34, cock=-22, jaw=4, feet=((5.0, .6, 0, 0), (3.4, -.6, 0, 0), (-.2, .3, 0, 0), (1.4, -.3, 0, 0)), flow=.7, tail=(14, 24, 0), wind=(0, .9, .2), **on),
        _with(s, at=(1.4, -.1, -.2), neck=-2, nod=14, look=-10, cock=-6, feet=((2.2, .2, 0, 0), (.4, -.2, 0, 0), (-.8, 0, 0, 0), (1.4, 0, 0, 0)), flow=.9, tail=(4, 8, 0))]
