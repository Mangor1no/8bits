"""How the Assassin moves: a dagger in each hand, low on bent knees, and never where one looks for him. One hand cuts and the other one is already drawn back for the next; between two blows his chest turns over from
one side to the other, so each cut is wound up by the one before. Poses as in poses.py; `off` is the way of the dagger in his left hand."""
import copy
import math

from .skeleton import VIEWS, Pose, shown

TAU = math.tau
MIRROR = {'down': 'down', 'up': 'up', 'side': 'side-left', 'side-left': 'side', 'down-side': 'down-side-left', 'down-side-left': 'down-side', 'up-side': 'up-side-left', 'up-side-left': 'up-side'}
DEEP = {'down': 0, 'down-side': -4.0, 'side': -5.4, 'up-side': -4.8, 'up': -.6, 'up-side-left': 4.8, 'side-left': 5.2, 'down-side-left': 4.6}                 # how far away his right hand is from us, unless one says so


def see(at=(0, 0, 0), **views):
    """What a view shows otherwise: name=(right, left), each hand as (x, y, deg[, d, away]) in the picture, from the middle of his hips on the ground: x to the right, y up, the blade at deg (0: to the right, 90: up);
    None: as the pose says."""
    out = {}
    for n, hands in views.items():
        name = n.replace('_', '-')
        a = math.radians(VIEWS[name])
        c, s = math.cos(a), math.sin(a)
        got = {}
        for h, left in zip(hands, (False, True)):
            if h is not None:
                x, y, deg, d, away = (*h, DEEP[MIRROR[name] if left else name], 0.0)[:5] if len(h) == 3 else (*h, 0.0)[:5]
                got.update(shown(name, x + at[0] * c + at[1] * s, y + at[2] + .5 * (at[0] * s - at[1] * c), d + at[0] * s - at[1] * c, deg, away, left=left))
        out[name] = got
    return out


def both(at=(0, 0, 0), **views):
    """The same for a pose that is alike on both his sides: each view and the one across from it."""
    over = lambda h: h and (-h[0], h[1], 180 - h[2], *h[3:])
    views = {n.replace('_', '-'): v for n, v in views.items()}
    return see(at, **{MIRROR[n]: (over(l), over(r)) for n, (r, l) in views.items()}, **{n: v for n, v in views.items() if MIRROR[n] != n})


def mirrored(p):
    """The same with his other hand."""
    q = copy.copy(p)
    over = lambda v: v and (v[0], -v[1], *v[2:])
    foot = lambda v: v and (v[0], -v[1], v[2], v[3], -v[4])
    way = lambda v: v and (-v[0], v[1])

    def turn(d):
        got = {k: v for k, v in d.items() if k not in ('rh', 'lh', 'way', 'off', 'rf', 'lf')}
        for a, b, f in (('rh', 'lh', over), ('way', 'off', way), ('rf', 'lf', foot)):
            for x, y in ((a, b), (b, a)):
                if x in d:
                    got[y] = f(d[x])
        for k in ('twist', 'look', 'tilt', 'cock', 'turn'):
            if k in d:
                got[k] = -d[k]
        for k in ('at', 'wind'):
            if k in d:
                got[k] = over(d[k])
        return got
    vars(q).update(turn({k: v for k, v in vars(p).items() if k not in ('seen', 'before', 'name')}))
    q.seen = {MIRROR[v]: turn(d) for v, d in p.seen.items()}
    return q


def stand(up=0):
    """On the balls of his feet: his right hand ahead, his left one drawn back."""
    u = .7 * up
    return dict(at=(0, 0, -1.4), lean=10, twist=-14, look=12, rh=(6.4, 4.4, 10.0 + u), way=(16, 20 + 4 * up), lh=(-3.4, -7.0, 8.8 + .5 * u), off=(-148, -4 - 3 * up), rf=(-2.4, 3.8, 0, 0, 30), lf=(3.4, -3.2, 0, 0, -10),
                seen=see((0, 0, -1.4 + u), down_side=((-6.4, 9.0, 200 - 3 * up), (8.6, 11.6, 16 + 3 * up)), up=((8.4, 11.0, 26 + 3 * up), None), up_side_left=((8.8, 12.2, 20 + 3 * up), (-7.2, 9.0, 198 - 3 * up))))


def carried(s, bob):
    """He runs bent forward, both arms behind him."""
    return dict(lean=30, nod=12, twist=-6 * s, look=5 * s, rh=(-3.4, 7.6, 11.4 + bob + .5 * s), way=(156, 6), lh=(-3.4, -7.6, 11.4 + bob - .5 * s), off=(-156, 6),
                seen={**see((.6, .5 * s, bob), down_side=(None, (8.8, 13.0, 12)), up_side=((7.8, 9.0, -14), None), up_side_left=(None, (-7.8, 9.0, 194)), down_side_left=((-8.8, 13.0, 168), None)),
                      'down': dict(way=(126, 2), off=(-126, 2)), 'up': dict(way=(122, -2), off=(-122, -2))})


def feet(k):
    """A long low step with his left foot, k: how far it has come."""
    return dict(lf=(-1.0 + 10.4 * k, -3.0, 2.0 * math.sin(math.pi * min(1, k)), 12 * math.sin(math.pi * min(1, k)), -10), rf=(2.6 - 8.6 * k, 3.4, 0, -36 * k, 22))


# his right hand drawn back for the cut, where he himself would hide it
BACK = dict(down=((-8.6, 14.6, 154), None), up_side=((8.4, 11.6, -18), (-7.0, 12.4, 168)), up_side_left=(None, (-8.4, 12.4, 158)), down_side_left=((8.0, 16.4, 24), None), side_left=((8.0, 12.8, 14), None))

# and past him on his other side, the left one drawn back already
PAST = dict(down=((6.0, 8.4, -26), (9.6, 16.2, 16)), down_side=(None, (-7.4, 13.0, 170)), side=((5.6, 11.6, -8), None), up_side_left=(None, (6.4, 12.4, -16)), side_left=((-5.2, 10.6, 190), None), up=((-6.0, 7.4, 224), (-8.2, 13.2, 176)))


def cut(kit):
    """His right hand: from far behind him across to his left, and his chest goes with it, till his left hand is drawn back."""
    g = dict(kit=kit)
    return [
        Pose(**g, at=(-.4, .2, -2.0), twist=18, look=-12, lean=10, rh=(1.4, 8.0, 12.2), way=(104, 14), lh=(5.4, -4.6, 10.4), off=(-20, 24), face='firm', seen=see((-.4, .2, -2.0), side=(None, (8.4, 12.2, 10)), up=(None, (-8.2, 12.8, 152)), down_side_left=((-8.8, 14.8, 184), (-7.8, 8.8, 206))), **feet(.1)),
        Pose(**g, at=(-1.4, .5, -2.8), twist=42, look=-32, lean=8, tilt=3, rh=(-3.6, 9.2, 14.0), way=(146, 24), lh=(6.0, -2.6, 11.4), off=(24, 26), face='firm', wind=(.2, 0, -.2), seen=see((-1.4, .5, -2.8), **BACK), **feet(.05)),
        Pose(**g, at=(-2.0, .6, -3.4), twist=54, look=-42, lean=8, tilt=5, rh=(-5.0, 9.0, 13.2), way=(158, 16), lh=(5.8, -1.8, 11.2), off=(34, 26), face='grit', wind=(.2, 0, -.2), seen=see((-2.0, .6, -3.4), **BACK), **feet(.1)),
        Pose(**g, at=(3.6, .2, -2.8), twist=0, look=0, lean=20, rh=(10.6, 4.4, 11.6), way=(24, -4), lh=(1.6, -7.6, 10.8), off=(-90, 0), face='shout', wind=(-.8, 0, .2), flap=1.4, seen=see((3.6, .2, -2.8), down_side=((7.6, 10.4, -10), (-6.6, 11.4, 190)), up_side_left=((-7.6, 14.6, 166), (-4.4, 9.4, 214)), up=((8.6, 14.6, 20), None)), **feet(.8)),
        Pose(**g, at=(5.4, -.4, -3.4), twist=-48, look=38, lean=20, tilt=-4, rh=(9.6, -5.4, 10.0), way=(-64, -10), lh=(-1.8, -8.0, 10.4), off=(-150, 4), face='shout', wind=(-.6, .5, .2), flap=1.0, seen=see((5.4, -.4, -3.4), **PAST), **feet(1.08)),
        Pose(**g, at=(5.6, -.6, -3.4), twist=-60, look=48, lean=20, tilt=-6, rh=(6.2, -7.8, 9.6), way=(-104, -8), lh=(-3.4, -7.4, 10.6), off=(-166, 6), face='shout', wind=(-.3, .8, .1), flap=.6, seen=see((5.6, -.6, -3.4), **PAST), **feet(1.06)),
        Pose(**g, at=(5.0, -.5, -3.0), twist=-54, look=43, lean=17, tilt=-4, rh=(6.4, -7.2, 9.6), way=(-98, -10), lh=(-3.2, -7.4, 10.4), off=(-162, 4), face='grit', wind=(-.1, .3, -.3), seen=see((5.0, -.5, -3.0), **PAST), **feet(1.02)),
        Pose(**g, at=(2.6, -.2, -2.2), twist=-34, look=27, lean=13, rh=(7.2, -2.4, 9.8), way=(-46, 2), lh=(-3.2, -7.2, 9.6), off=(-154, 0), face='firm', **feet(.6)),
    ]


def recut(kit):
    """And his left hand after it, the other way."""
    return [mirrored(p) for p in cut(kit)]


# crossed before him: from behind, one on each side of him
CROSSED = dict(down_side=((-7.2, 10.2, 200), (8.4, 13.2, 14)), side=((5.4, 9.2, -14), (7.8, 14.6, 16)), up_side=((8.6, 11.6, 22), None), up=((8.4, 12.4, 52), (-8.4, 12.4, 128)))

# in full flight, his arms thrown back to both sides
THROWN = dict(down=((-9.6, 13.0, 190), (9.6, 13.0, -10)), down_side=((-8.4, 12.0, 184), (10.4, 13.6, 10)))


def dash(kit):
    """The Fang Dash: both daggers crossed before him (0, 1), then he is through, his arms thrown open (2 to 5); he brakes low, his back to them (6), and is ready (7)."""
    g = dict(kit=kit)
    fly = dict(face='shout', wind=(-1, 0, .1), flap=2.2, look=0)
    open_ = dict(rf=(-9.0, 2.8, 1.8, -72, 8), lf=(9.4, -2.8, 1.6, 10, -8))
    return [
        Pose(**g, at=(.6, 0, -3.0), lean=22, nod=6, rh=(7.0, -2.6, 11.6), way=(-52, 34), lh=(7.6, 2.6, 10.8), off=(52, 34), face='firm', seen=both((.6, 0, -3.0), **CROSSED), **feet(.2)),
        Pose(**g, at=(-1.8, 0, -4.2), lean=28, nod=8, rh=(4.8, -3.2, 10.4), way=(-60, 30), lh=(5.4, 3.2, 9.6), off=(60, 30), face='grit', wind=(.2, 0, -.2), seen=both((-1.8, 0, -4.2), **CROSSED), **feet(0)),
        Pose(**g, at=(4.6, 0, -2.6), lean=44, nod=10, rh=(8.6, 7.6, 12.4), way=(66, 6), lh=(8.6, -7.6, 12.4), off=(-66, 6), seen=both((4.6, 0, -2.6), down=((-9.4, 12.2, 202), (9.4, 12.2, -22)), down_side=((-6.0, 11.4, 200), (11.0, 13.4, 6)), side=((5.6, 10.2, -14), None), up_side=((8.4, 9.0, -12), (-8.0, 14.0, 170)), up=((9.0, 12.6, 14), (-9.0, 12.6, 166))), **fly, **open_),
        Pose(**g, at=(6.4, 0, -2.4), lean=46, nod=10, rh=(3.0, 9.4, 13.0), way=(110, 8), lh=(3.0, -9.4, 13.0), off=(-110, 8), seen=both((6.4, 0, -2.4), **THROWN), **fly, **open_),
        Pose(**g, at=(6.6, 0, -2.2), lean=44, nod=10, rh=(-.4, 9.0, 13.2), way=(134, 10), lh=(-.4, -9.0, 13.2), off=(-134, 10), flow=.3, seen=both((6.6, 0, -2.2), **THROWN), **fly, **open_),
        Pose(**g, at=(6.4, 0, -2.4), lean=42, nod=9, rh=(-1.4, 8.8, 13.2), way=(140, 12), lh=(-1.4, -8.8, 13.2), off=(-140, 12), flow=.6, seen=both((6.4, 0, -2.4), **THROWN), **fly, **open_),
        Pose(**g, at=(2.6, 0, -4.6), lean=8, nod=6, rh=(1.6, 9.4, 8.8), way=(76, -12), lh=(1.6, -9.4, 8.8), off=(-76, -12), face='firm', wind=(.7, 0, .3), flap=-.6, seen=both((2.6, 0, -4.6), down_side=((-7.6, 10.4, 212), (9.2, 13.0, -8)), side=((-5.4, 11.4, 202), (8.0, 14.0, -12))), rf=(-4.4, 3.8, 0, -20, 26), lf=(8.2, -3.4, 0, 14, -12)),
        Pose(**g, at=(1.2, 0, -2.6), lean=9, twist=-8, look=7, nod=4, rh=(4.8, 6.4, 9.2), way=(40, 6), lh=(-1.6, -8.0, 8.8), off=(-116, -6), face='firm', wind=(.2, 0, -.3), rf=(-3.0, 3.8, 0, 0, 28), lf=(5.0, -3.2, 0, 0, -10)),
    ]


# crouched, both points ahead
AHEAD = dict(down=((-8.2, 12.2, 214), (8.2, 12.2, -34)), down_side=((-7.6, 11.6, 208), (8.8, 14.4, -10)), side=((4.4, 9.8, -14), (7.4, 14.6, 12)), up_side=((7.6, 12.0, 24), (-6.4, 14.4, 160)), up=((8.6, 13.0, 56), (-8.6, 13.0, 124)))


def pounce(kit):
    """He crouches like a cat, both points ahead (0 to 3; while the attack is held he stays in 2 and 3); then he springs (4), lands with both of them (5) and draws them apart (6, 7)."""
    g = dict(kit=kit)
    low = dict(face='grit', lean=32, nod=2, rf=(-5.0, 3.6, 0, -24, 20), lf=(4.6, -3.4, 0, 0, -12))
    return [
        Pose(**g, at=(-.6, 0, -3.0), rh=(1.0, 7.8, 9.0), way=(20, 0), lh=(.6, -7.8, 8.8), off=(-20, 0), wind=(.1, 0, -.3), seen=both((-.6, 0, -3.0), **AHEAD), **{**low, 'lean': 20, 'face': 'firm'}),
        Pose(**g, at=(-1.6, 0, -4.6), rh=(-1.6, 7.8, 8.4), way=(14, 8), lh=(-1.8, -7.8, 8.2), off=(-14, 8), wind=(.1, 0, -.2), seen=both((-1.6, 0, -4.6), **AHEAD), **low),
        Pose(**g, at=(-2.0, 0, -5.0), rh=(-2.4, 7.8, 8.4), way=(12, 10), lh=(-2.6, -7.8, 8.2), off=(-12, 10), flow=.1, wind=(-.3, .2, .3), flap=.4, seen=both((-2.0, 0, -5.0), **AHEAD), **low),
        Pose(**g, at=(-2.2, 0, -5.2), rh=(-2.6, 7.8, 8.0), way=(12, 8), lh=(-2.8, -7.8, 7.8), off=(-12, 8), flow=.6, wind=(-.3, .2, .3), flap=.7, seen=both((-2.2, 0, -5.4), **AHEAD), **low),
        Pose(**g, at=(5.0, 0, 3.0), lean=50, nod=8, rh=(14.6, 3.6, 14.4), way=(-4, 4), lh=(13.4, -3.8, 12.4), off=(4, 0), face='shout', wind=(-1, 0, .1), flap=2.2, seen=both((5.0, 0, 3.0), down=((-6.0, 11.0, 238), (6.0, 11.0, -58)), up=((9.0, 12.4, 48), (-9.0, 12.4, 132)), side=(None, (9.4, 12.4, 10)), up_side=((9.4, 12.6, 26), (-7.6, 13.4, 140))), rf=(-7.4, 2.6, 6.4, -80, 8), lf=(-3.0, -2.8, 8.0, -60, -8)),
        Pose(**g, at=(6.4, 0, -4.8), lean=38, nod=10, rh=(11.6, -3.4, 8.2), way=(-58, -12), lh=(12.2, 3.4, 7.4), off=(58, -12), face='shout', wind=(-.4, 0, .9), flap=1.6, seen=both((6.4, 0, -4.8), side=((5.6, 9.4, -30), (6.4, 12.4, -8)), down_side=((-3.4, 9.6, -104), (7.8, 12.0, -10))), rf=(-2.0, 3.6, 0, -40, 18), lf=(9.4, -3.2, 0, 0, -10)),
        Pose(**g, at=(6.0, 0, -4.4), lean=28, nod=8, rh=(8.4, 8.4, 8.6), way=(66, -4), lh=(8.4, -8.4, 8.6), off=(-66, -4), face='grit', wind=(-.1, 0, .3), flap=.6, seen=both((6.0, 0, -4.4), down_side=((-6.2, 9.6, 214), (9.0, 12.4, -10)), side=((3.4, 9.2, -30), None), up_side=((9.0, 10.6, -14), (-8.0, 14.0, 176))), rf=(-1.6, 3.6, 0, -34, 18), lf=(9.4, -3.2, 0, 0, -10)),
        Pose(**g, at=(2.8, 0, -2.4), lean=13, twist=-8, look=7, rh=(7.0, 6.2, 9.4), way=(34, 8), lh=(0, -8.0, 8.8), off=(-120, -4), face='firm', rf=(-2.4, 3.8, 0, 0, 24), lf=(5.6, -3.2, 0, 0, -10)),
    ]


def vanish(kit):
    """The Shadow Step: he folds up (0), there is only his shadow (1, 2), and he is somewhere else, one knee on the ground (3), and up (4)."""
    g = dict(kit=kit)
    fly = dict(face='grit', wind=(-1, 0, .08), flap=2.2, rh=(-1.0, 8.6, 11.4), way=(146, 8), lh=(-1.0, -8.6, 11.4), off=(-146, 8))
    return [
        Pose(**g, at=(1.2, 0, -4.0), lean=32, nod=12, face='grit', rh=(7.4, -2.6, 9.6), way=(-62, 16), lh=(8.0, 2.6, 8.6), off=(62, 16), wind=(-.5, 0, 0), rf=(-4.8, 3.0, 0, -40, 10), lf=(4.6, -3.0, 1.4, 4, -8)),
        Pose(**g, at=(3.4, 0, -2.6), lean=46, nod=10, seen=both((3.4, 0, -2.6), down=((-8.6, 10.4, 200), (8.6, 10.4, -20))), rf=(-8.2, 2.8, 2.2, -70, 6), lf=(8.6, -2.8, 1.8, 12, -6), **fly),
        Pose(**g, at=(3.4, 0, -2.4), lean=46, nod=10, flow=.35, seen=both((3.4, 0, -2.4), down=((-8.6, 10.6, 198), (8.6, 10.6, -18))), rf=(-8.6, 2.8, 2.6, -74, 6), lf=(8.0, -2.8, 2.4, 16, -6), **fly),
        Pose(**g, at=(-.6, 0, -4.8), lean=10, nod=8, face='firm', rh=(-1.6, 9.2, 9.4), way=(116, -4), lh=(4.6, -7.4, 8.2), off=(-52, 2), wind=(.6, 0, .4), flap=-.6, seen=see((-.6, 0, -4.8), side=((-5.4, 13.0, 184), (7.8, 13.4, -10)), up_side=((7.8, 11.6, -20), (-7.0, 13.6, 176)), side_left=((-6.8, 14.0, 186), (4.6, 12.0, -18)), down_side_left=((-8.8, 14.2, 188), (7.0, 12.0, -24))), rf=(-5.0, 3.6, .4, -60, 22), lf=(5.2, -3.4, 0, 0, -12)),
        Pose(**g, at=(-.2, 0, -2.6), lean=10, twist=-8, look=7, nod=4, face='firm', rh=(4.4, 6.6, 9.4), way=(36, 8), lh=(-2.0, -7.8, 8.6), off=(-130, -4), wind=(.2, 0, -.4), rf=(-3.0, 3.8, 0, 0, 28), lf=(3.8, -3.2, 0, 0, -10)),
    ]


def struck(got):
    """As he is hit, and as he falls: his left hand has a dagger too. It stays out of his face, and it slips from him as the other one does."""
    ways = {'hurt': ((-70, 30), (-84, 14), (-66, -14), None, None), 'death': ((-70, 30), (-66, -20), (-60, -8), (-50, 0))}
    aside = {'hurt': ((8.0, 14.0, 24), (7.6, 13.6, 8), (7.0, 12.0, -22)), 'death': ((8.0, 14.0, 24), (7.0, 12.4, -24), (7.8, 11.6, -14), (8.6, 8.0, -8))}
    for name, all_ in ways.items():
        for p, way in zip(got[name], all_):
            p.off = way
        for p, (x, y, deg) in zip(got[name], aside[name]):
            more = see(p.at, side=(None, (x, y, deg)), side_left=((-x, y, 180 - deg), None), up_side=(None, (-x, y - .8, 180 - deg)))
            p.seen = {**p.seen, **{v: {**p.seen.get(v, {}), **d} for v, d in more.items()}}
    for i, (t, hop, deg) in {4: (.7, 2.0, -26), 5: (.95, .8, -4), 6: (1, 0, -9)}.items():
        p = got['death'][i]
        for v, d in p.seen.items():                 # each lies apart from the other one, and both point the same way
            x, _, _, a = d['dropped']
            ahead = -1 if x > 0 else 1
            p.seen = {**p.seen, v: {**d, 'let_go': (8.4 * ahead * t, -5.4 - 2.0 * t, hop, a + ahead * deg)}}
