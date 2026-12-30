"""The thorn archers: the watch on the wall round Sylvanreach. For seventy years they let nobody in; then the gate was shut behind them, too, and nobody told them. The hoods are still as green as the forest that they looked after."""
from .drawing import IRON, LEAF, LINEN, SMOKE, WINE, WOOD, Frame, across, arm, ball, cross, eyes, fallen, grip_of, hose, jag, leg, loft, math, near, ring, rod, skirt, skull, torso, unit, worn
from .poses import _with, chain, hurt, idle, standing, walk
from .skeleton import Build

BUILD = Build(hip=6.2, thigh=3.0, shin=2.9, wide=1.6, neck=5.0, skull=3.6, shoulder=(-.1, 2.8, 4.0), upper=3.2, lower=3.2, feet=((-1.2, 2.1, 0, 0, 24), (1.5, -2.0, 0, 0, -10)), hands=((1.4, 4.6, .0), (3.2, -4.6, .8)))
JERKIN = [ring(t, a, b, c, n=18) for t, a, b, c in ((-1.3, 2.2, 2.1, 2.4), (.6, 2.1, 2.0, 2.4), (2.6, 2.5, 2.3, 3.0), (4.1, 2.0, 2.0, 2.6), (5.0, 1.3, 1.3, 1.8))]
HEM = [ring(t, a, b, c, n=24) for t, a, b, c in ((-3.0, 3.1, 3.2, 3.5), (-1.4, 2.6, 2.7, 3.0), (.2, 2.3, 2.2, 2.6))]
MANTLE = [ring(t, a, b, c, n=26) for t, a, b, c in ((-2.4, 3.5, 3.6, 4.5), (-.6, 3.1, 3.3, 3.9), (.9, 2.3, 2.5, 2.7), (1.6, 1.7, 1.7, 1.9))]
HOOD = [ring(t, a, b, c, n=26, at=(o, 0)) for t, a, b, c, o in ((-3.8, 2.4, 2.9, 2.8, -.2), (-2.2, 3.7, 4.0, 3.9, -.1), (.2, 4.1, 4.4, 4.2, -.1), (2.2, 3.8, 4.4, 3.7, -.3), (3.6, 2.5, 3.8, 2.5, -.8), (4.6, .9, 2.4, 1.1, -1.9))]
THINGS = 'hat', 'left held', 'quiver', 'string'

SPEED = 46
STAND = standing(BUILD, off=(-62, 6), lean=5.0, nod=-2.0)
FIGHT = dict(name='Thorn archer', role='Shoots from afar', hp=1150, game_hp=38, speed=SPEED, r=6, top=27, keep=[84, 128], rest=[800, 1400], moves=[
    dict(id='rain', name='Thorn Rain', far=200, near=0, every=[4400, 6400], beats=[
        dict(tell=620, wind='rain_windup', play='rain', does='walks', shape='rain', at='lio', n=7, r=22, round=46, after=320, late=105, falls='mob-arrowfall', dmg=20, push=6, fx='mob-thorns', shake=1, ms=900)],
        says=['it leans far back and aims at the sky; seven red circles round Lio', 'the arrows come down one after the other, the first where he stands, and thorns shoot up where they stick: 20 each', 'out of the circles, and go for it: it is still looking up']),
    dict(id='volley', name='Three Arrows', far=135, near=0, every=[0, 0], beats=[
        dict(tell=560, wind='volley_windup', play='volley', does='shoots', shape='lanes', n=3, spread=19, len=190, w=16, bolt=1, v=340, high=13, dmg=17, push=6, fx='mob-stuck', ms=520)],
        says=['it draws the bow; three red lanes', 'three arrows at once: 17 each; they fly on to the end of their lanes', 'between two of the lanes, or sideways out of all of them; close by it can only step back'])],
    card=dict(where='The wall round Sylvanreach, Ch 19', group=2, look='One of the watch on the wall. For seventy years it let nobody in; then the gate was shut behind it, too, and nobody told it. The bow is of the wall\'s own thorns, and the hood is still as green as the forest behind it.'))


def seen_(front, quarter, side=None):
    """The same moment as the front, the quarters and the sides show it best: the bow never crosses its face."""
    out = {'down': front}
    out.update(dict.fromkeys(('down-side', 'down-side-left'), quarter))
    if side:
        out.update(dict.fromkeys(('side', 'side-left'), side))
    return out


def volley():
    """Its hand goes over the shoulder for an arrow (1); it lays it on and draws, up to its cheek (2); lets go: the hand flies on back, and the bow jumps (3)."""
    s = STAND
    side = dict(rf=(-2.4, 2.4, 0, 0, 50), lf=(2.4, -1.8, 0, 0, -4))
    aim = dict(lh=(8.4, -1.4, 10.8), off=(0, 0), **side)
    show = lambda z=9.4: seen_(dict(cant=-52, lh=(7.6, -3.4, z), off=(8, -4)), dict(cant=-24, lh=(8.2, -2.4, 10.0)), dict(cant=8))
    return [
        _with(s, at=(-.3, 0, -.2), twist=14, look=-12, lean=2, rh=(-2.2, 3.4, 15.0), lh=(5.4, -3.2, 9.6), off=(-14, -8), flow=.1, cant=-10, seen=seen_(dict(cant=-46, lh=(4.8, -4.6, 8.8)), dict(cant=-24)), **side),
        _with(s, at=(-.6, 0, -.6), twist=24, look=-22, lean=4, rh=(3.8, .6, 11.4), pull=.45, nocked=1, cant=14, flow=.3, seen=show(), **aim),
        _with(s, at=(-1.0, 0, -.9), twist=36, look=-34, lean=1, rh=(-.2, 2.2, 12.2), pull=1, nocked=1, cant=14, eyes='wide', flow=.5, wind=(.2, 0, 0), seen=show(), **aim),
        _with(s, at=(-.2, 0, -.6), twist=40, look=-38, lean=6, rh=(-3.4, 5.4, 12.6), pull=-.35, cant=8, eyes='wide', flow=.7, wind=(-.9, 0, .3), seen=show(9.0), **aim),
        _with(s, at=(-.1, 0, -.5), twist=36, look=-34, lean=5, rh=(-3.0, 5.6, 11.8), pull=.1, cant=10, flow=.9, wind=(-.3, 0, .1), seen=show(9.2), **aim),
        _with(s, at=(0, 0, -.2), twist=20, look=-18, lean=4, rh=(.2, 5.2, 8.6), lh=(6.0, -3.0, 9.0), off=(-20, 2), cant=0, flow=.0, seen=seen_(dict(cant=-40, lh=(5.0, -4.4, 8.2)), dict(cant=-24)), **side),
    ]


def rain():
    """Down on its back leg, and the bow goes up (2); it draws until it lies back in the air (1); lets go (1), and looks after them (2)."""
    s = STAND
    side = dict(rf=(-3.0, 2.6, 0, 0, 44), lf=(2.6, -2.0, 0, 6, -4))
    up = dict(lh=(4.2, -2.4, 17.2), off=(0, 60), seen=seen_(dict(cant=-66, lh=(1.6, -5.4, 16.6), off=(-14, 66)), dict(cant=-40, lh=(3.0, -4.2, 17.0))), **side)
    return [
        _with(s, at=(-.6, 0, -.6), twist=20, look=-16, lean=-4, nod=-10, rh=(1.8, 1.6, 12.4), lh=(6.4, -2.4, 13.4), off=(0, 30), pull=.3, nocked=1, cant=8, flow=.1, seen=seen_(dict(cant=-60, lh=(4.6, -5.0, 12.0)), dict(cant=-34, lh=(5.6, -4.0, 13.2))), **side),
        _with(s, at=(-1.6, 0, -1.4), twist=30, look=-26, lean=-16, nod=-24, rh=(-1.6, 2.4, 10.8), pull=1, nocked=1, cant=8, eyes='wide', flow=.3, wind=(.3, 0, -.2), **up),
        _with(s, at=(-1.2, 0, -1.0), twist=34, look=-30, lean=-12, nod=-22, rh=(-4.0, 5.2, 9.4), pull=-.35, cant=6, eyes='wide', flow=.5, wind=(-.2, 0, -.9), **up),
        _with(s, at=(-1.0, 0, -.8), twist=30, look=-28, lean=-10, nod=-24, rh=(-2.8, 5.6, 8.4), pull=.1, cant=8, flow=.7, **up),
        _with(s, at=(-.8, 0, -.6), twist=24, look=-22, lean=-7, nod=-22, rh=(-1.4, 5.4, 7.8), lh=(5.0, -3.2, 14.8), off=(-6, 46), cant=8, flow=.9, seen=seen_(dict(cant=-60, lh=(3.0, -5.4, 14.4)), dict(cant=-36, lh=(4.2, -4.4, 14.8))), **side),
    ]


def death():
    """The bow springs out of its hand and falls; the quiver after it; and the hood comes down over the two of them."""
    s = STAND
    top = BUILD.hip + 1 + BUILD.neck + BUILD.skull
    away = dict(at=(-2.8, 0, .6), lean=-24, nod=-22, cock=12, twist=10, rf=(.8, 2.2, 1.0, 26, 20), lf=(-1.8, -2.2, .3, 0, -20), rh=(-.4, 5.6, 10.4), lh=(-.2, -5.6, 10.0), eyes='shut', wind=(.7, 0, .6), seen={})
    return [
        _with(s, at=(-1.8, 0, .2), lean=-24, nod=-22, cock=10, rf=(.9, 2.2, .8, 24, 20), lf=(-1.2, -2.2, 0, 0, -16), rh=(1.4, 5.6, 11.4), lh=(2.4, -5.2, 11.4), off=(-50, 40), eyes='hurt', wind=(.9, 0, .4), seen={}),
        _with(s, **away, melt=.16, loose={'left held': (1.0, -7.4, 1, 12.6, 62, 0), 'quiver': (-2.6, 5.4, 0, 9.6, 0, 0, 30), 'hat': (-1.8, 0, 0, top + 2.4, 0, -16, 12)}),
        _with(s, **away, melt=.36, loose={'left held': (1.4, -8.6, 1.4, 9.0, 38, 0), 'quiver': (-1.6, 6.8, .6, 6.0, 0, 0, 62), 'hat': (-.4, .4, 0, top + 1.2, 0, 8, -14)}),
        _with(s, **away, melt=.6, loose={'left held': (1.8, -9.4, 2, 4.6, 66, 0), 'quiver': (-.8, 7.6, 1, 2.6, 0, 0, 84), 'hat': (1.0, .4, 1, 10.4, 0, 10, 12)}),
        _with(s, **away, melt=.84, loose={'left held': (2.0, -9.6, 2, 1.2, 98, 1), 'quiver': (-.6, 7.8, 1, 1.4, 0, 0, 90), 'hat': (2.0, 0, 1, 5.0, 0, 6, -10)}),
        _with(s, **away, melt=1.1, loose={'left held': (2.0, -9.8, 2, 1.6, 84, 1), 'quiver': (-.6, 7.8, 1, 1.5, 0, 0, 86), 'hat': (2.4, .2, 1, 3.4, 0, 2, 6)}),
        _with(s, **away, melt=1.1, loose={'left held': (2.0, -9.8, 2, .8, 90, 1), 'quiver': (-.6, 7.8, 1, 1.4, 0, 0, 90), 'hat': (2.4, .2, 1, 3.0, 0, 0, -3)}),
    ]


def actions():
    one, two = volley(), rain()
    return {
        'idle': (idle(STAND), 208), 'walk': (walk(STAND, SPEED, lean=8, arms=.9, high=2.8), 83),
        'volley_windup': (chain(one[:3], STAND), 125), 'volley': (chain(one[3:], one[2]), 83),
        'rain_windup': (chain(two[:2], STAND), 208), 'rain': (chain(two[2:], two[1]), 83),
        'hurt': (hurt(STAND), 83), 'death': (chain(death(), STAND), 83)}


def string(e, points):
    """One pixel thick, and no line round it."""
    for a, b in zip(points, points[1:]):
        (x0, y0), (x1, y1) = e.px(a), e.px(b)
        n = max(1, near(max(abs(x1 - x0), abs(y1 - y0))))
        for i in range(n + 1):
            q = tuple(p + (r - p) * i / n for p, r in zip(a, b))
            x, y = (near(v) for v in e.px(q))
            d = e.far(q)
            if q[2] > -.3 and ((x, y) not in e.at or e.at[x, y][0] < d):
                e.at[x, y] = d, 'H', 'string', True


def bow(e, pose):
    """The wall's own thorn wood, bent back on itself; more.pull: how far it is drawn (below 0: the wood flies on), more.nocked: an arrow lies on it, more.cant: how far it leans."""
    snap, at, way, g = grip_of(e, pose, -1)
    down = 'left held' in pose.loose
    pull, long = pose.pull, 7.4
    if down:
        up = g
    else:
        s = unit(cross((0, 0, 1), way)) if abs(way[2]) < .98 else (0.0, 1.0, 0.0)
        u0, c = cross(way, s), math.radians(pose.cant)
        up = tuple(math.cos(c) * a + math.sin(c) * b for a, b in zip(u0, s))
    spot = lambda f, k: tuple(p + f * a + k * b for p, a, b in zip(at(0), way, up))
    ends = []
    for k in (1, -1):
        wide = k * long * (1 - .1 * max(0, pull))
        pts = [spot(f, wide * d) for f, d in ((.2, 0), (.9 - .2 * pull, .36), (.1 - 1.0 * pull, .72), (-1.7 - 1.9 * pull, .98), (-1.5 - 2.0 * pull, 1.12))]
        ends.append(pts[3])
        e.lay('left held', hose(e, pts, [.95, .95, .8, .6, .3], across(e, up), snap, n=8), lambda s: 'z' if s.light > .35 else 'y' if s.light > -.3 else 'x')
        for f, d in ((.8, .3), (-.1 - .8 * pull, .66)):
            a = spot(f, wide * d)
            e.lay('left held', hose(e, [a, tuple(p + 1.7 * q + .9 * k * r for p, q, r in zip(a, way, up))], [.55, .15], across(e, way), snap, n=6), lambda s: 'z')
    if down:
        string(e, ends)
        return
    nock = pose.palm(1) if pose.nocked else spot(-1.7 - 1.9 * pull, 0)
    string(e, [ends[0], nock, ends[1]])
    if pose.nocked:                                 # (it lies over the fist, on our side of the wood)
        near_ = tuple(1.1 * v for v in (e.v.s, -e.v.c, 0)) if abs(e.v.s) + abs(e.v.c) else (0, 0, 0)
        over = lambda q, k=1: (q[0] + near_[0], q[1] + near_[1], q[2] + .9 * k)
        tip = spot(3.0, 0)
        e.lay('arrow', rod(e, over(nock, .4), over(tip), ((0, .45), (1, .45)), snap, n=6), lambda s: 'I' if s.t < 2.2 else 'z')
        e.lay('arrow', rod(e, over(tip), over(spot(5.6, 0)), ((0, 1.0), (1, .1)), snap, n=6), lambda s: 'p' if s.light > 0 else 'n')


def quiver(e, pose):
    """On its back, and it looks over the right shoulder."""
    if 'quiver' in pose.loose:
        f, snap = fallen(e, pose, 'quiver')
    else:
        c = pose.chest()
        f, snap = Frame(c(-3.1, .9, 1.4), c.f, c.r, c.u).turned(roll=26, pitch=-6), e.spot(c.o)
    e.lay('quiver', loft(e, f, [ring(t, a, a, a, n=14) for t, a in ((-4.0, 1.2), (-3.4, 1.5), (3.0, 1.7), (3.4, 1.8))], snap), lambda s: 'v' if s.cap > 0 else 'D' if s.t > 2.2 else WOOD(s, .05))
    for k, (a, b) in enumerate(((-.6, -.7), (.5, .1), (-.2, .8))):
        e.lay('quiver', loft(e, Frame(f(a, b, 0), f.f, f.r, f.u), [ring(t, w, w, w, n=8) for t, w in ((3.2, .4), (4.2, .8), (6.0 - .5 * k, .8), (6.6 - .5 * k, .2))], snap), lambda s, k=k: ('I', 't', 'I')[k])


def draw(e, pose):
    torso(e, pose, JERKIN, lambda s: 'y' if -.4 < s.t < .6 else SMOKE(s, .1))
    skirt(e, pose, HEM, lambda s: None if s.t < -3.0 + 1.5 * jag(s.a, 45) else LEAF(s, -.45))
    for side in (1, -1):
        leg(e, pose, side, lambda s: SMOKE(s, -.2), lambda s: WOOD(s, -.15), thick=(1.35, 1.25), shoe=(2.6, 1.3, 1.6), shaft=1.6)
        arm(e, pose, side, SMOKE, lambda s: SMOKE(s, .45), cuff=lambda s: WOOD(s, .1), thick=(1.3, 1.3), big=1.25)
    c = pose.chest()
    snap = e.spot(c.o)
    e.lay('mantle', loft(e, Frame(c(0, 0, 3.4), c.f, c.r, c.u), MANTLE, snap, caps=False), lambda s: None if s.t < -2.4 + 1.6 * jag(s.a, 40) else 'E' if abs(s.a) < 15 and -.3 < s.t < 1.0 else LEAF(s, .12 - .3 * (s.t < -.9)))
    skull(e, pose, 3.7, lambda s: 'v')
    f, snap = worn(e, pose, (0, 0, 0))
    face = lambda s: 'v' if abs(s.a) < 50 - 5 * max(0, s.t - 1) and -3.4 < s.t < 3.0 else LEAF(s, .3 if abs(s.a) < 62 and s.t < 3.4 else .06)
    e.lay('hat', loft(e, f, HOOD, snap), face)
    eyes(e, pose, on=('head', 'hat'))
    quiver(e, pose)
    if 'left held' not in pose.gone:
        bow(e, pose)
