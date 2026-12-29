"""The slag imps: what the forges of the Ember Mines tip out at night, and nobody looks at it again. It lay there and glowed for so long that it got up. Black crust, fire in every crack, big ears; and the ladle, which somebody
threw out with it."""
from .drawing import IRON, SIDE, Frame, arm, cross, eyes, jag, leg, loft, math, ring, skirt, skull, staff, tones, torso, turned, unit, wisps
from .poses import TAU, _with, chain, hurt, standing, walk
from .skeleton import Build

SLAG = tones('JKLMN', -.3, .2, .66, .95)
BUILD = Build(hip=3.9, thigh=1.9, shin=1.8, ankle=.7, wide=1.7, neck=2.0, skull=3.7, shoulder=(-.1, 2.6, 2.3), upper=2.8, lower=2.7, feet=((-.8, 2.1, 0, 0, 26), (.9, -2.1, 0, 0, -22)), hands=((2.0, 4.9, .4), (1.6, -4.9, -.4)))
LUMP = [ring(t, a, b, c, n=18) for t, a, b, c in ((-1.8, 2.5, 2.5, 2.9), (.0, 3.5, 3.1, 3.8), (1.6, 3.2, 3.0, 3.6), (3.2, 2.0, 2.0, 2.4))]
HEM = [ring(t, a, b, c, n=22) for t, a, b, c in ((-2.0, 2.9, 3.1, 3.3), (-.8, 2.8, 2.9, 3.2), (.4, 2.5, 2.4, 2.8))]
HELD = dict(long=10.4, back=3.6, head=7.4, tall=9.4)
SPEED = 52
STAND = standing(BUILD, way=(62, 40), lean=9.0, nod=3.0)
SWING = dict(tell=380, wind='swing_windup', play='swing', does='strike', shape='fan', r=30, half=68, go=8, dmg=22, push=9, fx='mob-ladle', ms=430)
GLOB = dict(tell=560, wind='dip', play='fling', does='throws', what='mob-slagfly', shape='disc', at='lio', r=25, air=520, up=46, high=20, shade=4, dmg=20, push=6, fx='mob-slag', shake=1, stays=dict(r=23, ms=2400, dmg=10, fx='mob-slagpool'), ms=340)
FIGHT = dict(name='Slag imp', role='Thrower', hp=950, game_hp=32, speed=SPEED, r=5, top=22, keep=[62, 90], rest=[700, 1300], moves=[
    dict(id='swing', name='Hot Ladle', far=36, near=0, every=[1400, 2200], beats=[SWING], says=['it draws the ladle back over its shoulder', 'one wide swing with the red-hot ladle: 22', 'any blow stops it; then stay on it, it would rather keep its distance']),
    dict(id='glob', name='Slag Glob', far=400, near=0, every=[0, 0], beats=[GLOB, dict(GLOB, tell=375, at='lead')],
         says=['it scoops slag out of the ground, till the ladle glows; a red circle under Lio, and another where he is running to', 'two globs, one after the other: 20 each, and where they land the ground burns on for 2.4 s (10)', 'turn about after the first one; and it throws badly with a sword in front of it'])],
    card=dict(where='The Ember Mines and the slag heaps of the Cinder Desert', group=3, look='What the forges tipped out at night, and nobody looked at it again. It lay there and glowed for so long that it got up. Black crust with fire in the cracks, ears like a bat; the ladle was thrown out with it.'))


def idle_():
    """It can't keep still: from one foot to the other, and its ears go up and down."""
    s = lambda i, d=0: math.sin(TAU * (i + d) / 6)
    return chain([_with(STAND, at=(0, .5 * s(i), .3 * abs(s(i))), lift=.4 * s(i, -1), cock=5 * s(i), look=(0, 0, 14, 14, 0, -10)[i], ears=(0, 0, 14, 4, 0, -6)[i], hang=.5 * s(i, -1), flow=i / 6) for i in range(6)], loop=True)


def swing():
    """The ladle goes back over its shoulder (2), round (1), as far as it goes (2), and back (1)."""
    s = STAND
    on = dict(rf=(2.4, 1.9, 0, 0, 14), lf=(-1.8, -1.9, 0, -20, -24), seen={})
    return [
        _with(s, at=(-.6, .2, -.2), twist=34, lean=0, nod=2, look=-22, rh=(-1.6, 5.6, 7.4), way=(132, 26), full=1, ears=-14, flow=.1, seen={}),
        _with(s, at=(-1.0, .4, -.5), twist=48, lean=-4, nod=2, look=-30, rh=(-2.8, 5.0, 8.4), way=(150, 30), full=1, ears=-20, eyes='wide', flow=.3, wind=(.2, 0, 0), seen={}),
        _with(s, at=(1.6, -.2, -.6), twist=-20, lean=22, nod=8, look=14, rh=(5.2, 2.6, 5.6), way=(14, -4), full=1, ears=18, eyes='wide', flow=.5, wind=(-.6, .8, .2), **on),
        _with(s, at=(1.9, -.4, -.8), twist=-46, lean=24, nod=8, look=26, rh=(3.6, -3.0, 6.2), way=(-72, 4), full=1, ears=24, eyes='wide', flow=.7, wind=(-.1, .7, .2), **on),
        _with(s, at=(1.6, -.4, -.6), twist=-40, lean=20, nod=6, look=20, rh=(3.0, -3.4, 6.4), way=(-84, 10), full=1, ears=8, flow=.9, **on),
        _with(s, at=(.6, 0, -.2), twist=-10, lean=12, look=6, full=1, flow=.0, seen={}),
    ]


def fling():
    """The ladle goes into the ground before it (1), stirs there and comes up glowing (1), and over its shoulder (1); then it throws: over its head (1), all the way down (2), and it hops back onto its feet (1)."""
    s = STAND
    return [
        _with(s, at=(.6, 0, -1.2), lean=34, nod=26, rh=(4.8, 2.4, 4.6), way=(-4, -44), lh=(2.8, -3.4, 5.4), ears=8, flow=.1, seen={}),
        _with(s, at=(.5, 0, -1.4), lean=36, nod=20, rh=(4.6, 1.8, 4.2), way=(-16, -40), lh=(3.0, -3.2, 4.8), full=1, ears=14, eyes='wide', flow=.4, seen={}),
        _with(s, at=(-1.2, .2, -.4), lean=-14, nod=-6, twist=26, rh=(-2.6, 3.8, 9.4), way=(164, 34), lh=(2.2, -4.6, 8.8), full=1, ears=-16, eyes='wide', wind=(.4, 0, .4), flow=.7, seen={}),
        _with(s, at=(1.6, 0, .8), lean=20, nod=4, twist=-12, rh=(4.8, 2.4, 10.6), way=(4, 38), mouth=(1, 0, .1), lh=(-1.4, -4.4, 6.6), rf=(-1.6, 1.9, .4, -34, 18), lf=(2.4, -1.9, 0, 0, -14), ears=20, eyes='wide', wind=(-.7, 0, .3), flow=.9, seen={}),
        _with(s, at=(2.0, -.2, -.8), lean=36, nod=10, twist=-26, rh=(4.8, -.6, 4.6), way=(-22, -34), mouth=(.7, 0, -.7), lh=(-1.8, -4.4, 6.0), rf=(-1.8, 1.9, 0, -30, 18), lf=(2.4, -1.9, 0, 0, -14), ears=26, eyes='wide', wind=(-.3, 0, .6), flow=.1, seen={}),
        _with(s, at=(1.8, -.2, -.7), lean=30, nod=10, twist=-22, rh=(4.6, -.4, 4.8), way=(-26, -28), mouth=(.5, 0, .8), lh=(-1.4, -4.4, 6.0), rf=(-1.8, 1.9, 0, -30, 18), lf=(2.4, -1.9, 0, 0, -14), ears=8, flow=.3, seen={}),
        _with(s, at=(.4, 0, .4), lean=12, nod=4, ears=-8, flow=.6, seen={}),
    ]


def death():
    """The fire goes out of its cracks, and it's only slag again; the ladle rolls away."""
    s = STAND
    away = dict(at=(-2.6, 0, .8), lean=-22, nod=-18, cock=16, rf=(.6, 2.2, .8, 30, 24), lf=(-1.8, -2.2, .4, 10, -24), rh=(-.4, 5.0, 8.4), lh=(-.2, -5.0, 8.0), eyes='shut', wind=(.6, 0, .6), out=1, ears=-24, seen={})
    return [
        _with(s, at=(-1.8, 0, .6), lean=-22, nod=-18, cock=12, rf=(.8, 2.0, .8, 24, 20), lf=(-1.4, -2.0, .2, 0, -20), rh=(.6, 5.0, 8.4), lh=(.8, -5.0, 8.0), eyes='hurt', wind=(.8, 0, .3), ears=-20, seen={}),
        _with(s, **away, melt=.16, loose={'held': (-1, 7.4, 1, 11.6, 60, 0)}),
        _with(s, **away, melt=.38, loose={'held': (-1, 8.6, 1.5, 9.8, -10, 0)}),
        _with(s, **away, melt=.62, loose={'held': (-1, 9.4, 2, 10.2, -70, 0)}),
        _with(s, **away, melt=.86, loose={'held': (-1, 10.4, 2, 1.0, -6, 1)}),
        _with(s, **away, melt=1.1, loose={'held': (-1, 10.6, 2, 2.2, 6, 1)}),
        _with(s, **away, melt=1.1, loose={'held': (-1, 11.0, 2, .9, -2, 1)}),
    ]


def actions():
    one, two = swing(), fling()
    return {
        'idle': (idle_(), 125), 'walk': (walk(STAND, SPEED, lean=15, arms=.8, high=2.2, wide=1.8, full=0), 83),
        'swing_windup': (chain(one[:2], STAND), 125), 'swing': (chain(one[2:], one[1]), 83),
        'dip': (chain(two[:3], STAND), 125), 'fling': (chain(two[3:], two[2]), 83),
        'hurt': (hurt(STAND, far=1.8, rf=(1.2, 1.8, .4, 16, 20), lf=(-1.4, -1.8, 0, 0, -18), ears=-22), 83), 'death': (chain(death(), STAND), 83)}


def ladle(e, pose, long=7.6, back=3.6, big=2.7):
    """An iron ladle. pose.mouth: where it looks (ahead, to its right, up; up when nothing is said); pose.full: what is in it glows."""
    snap, at, way, g = staff(e, pose, long, back, lambda s: IRON(s, -.12), .6)
    if 'held' in pose.loose:
        up = unit(tuple(q if g[2] >= 0 else -q for q in g))
    else:
        up = unit(pose.ground().way(*(pose.mouth or (0, 0, 1))))
    r = cross(up, way)
    r = unit(r) if math.hypot(*r[:2]) + abs(r[2]) > .05 else (0.0, 1.0, 0.0)
    o = tuple(p - 1.5 * u for p, u in zip(at(long + big * .75), up))
    e.lay('held', loft(e, Frame(o, cross(r, up), r, up), turned((-.2, .8), (.4, 1.8), (1.5, big * .94), (2.6, big), (2.9, big * .92), n=18), snap), lambda s: ('i' if s.p[0] ** 2 + s.p[1] ** 2 < 2.4 else 'h') if s.cap > 0 and pose.full else 'k' if s.cap > 0 else 'n' if s.t > 2.3 else IRON(s, -.1))


def crack(s, pose, at, wide=10):
    """The fire shows in it, in lines that wander down."""
    d = min(abs((s.a - k - 20 * math.sin(1.3 * s.t + k) + 180) % 360 - 180) for k in at)
    if d > wide:
        return None
    return 'J' if pose.out else 'i' if d < .5 * wide and math.sin(s.t * 1.7 + TAU * pose.flow) > .2 else 'h' if d < .8 * wide else 'g'


def ear(e, pose, side):
    """Long, pointed, and it hangs out to the side: ears below 0 let it droop, above 0 it streams away behind. It never stands up like a horn."""
    f = e.head
    up = math.radians(min(4, pose.ears) + 6)
    way = unit(f.way(-.42 - max(0, pose.ears) / 13, side * math.cos(up), math.sin(up)))
    up = unit(cross(way, f.way(-.2, -side, 0)))
    up = up if up[2] > 0 else tuple(-q for q in up)
    n = unit(cross(up, way))
    front = 1 if n[0] * f.f[0] + n[1] * f.f[1] > 0 else -1
    rows = [[(.55, 0, t), (0, w, t), (-.55, 0, t), (0, -w, t)] for t, w in ((0, 1.25), (1.8, 1.75), (3.8, 1.25), (5.6, .5), (6.6, .1))]
    e.lay(f'{SIDE[side]} ear', loft(e, Frame(f(-.5, side * 3.6, .6), n, up, way), rows, e.head_snap, hard=True), lambda s: 'g' if s.p[0] * front > 0 and abs(s.p[1]) < .75 and .6 < s.t < 4.2 and not pose.out else SLAG(s, .1))


def draw(e, pose):
    torso(e, pose, LUMP, lambda s: crack(s, pose, (24, 150, -100)) or SLAG(s, .06))
    skirt(e, pose, HEM, lambda s: None if s.t < -2.0 + 1.5 * jag(s.a + 12, 48) else SLAG(s, .06), wave=.15)
    for side in (1, -1):
        leg(e, pose, side, lambda s: SLAG(s, -.1), lambda s: SLAG(s, .14), thick=(1.15, 1.1), shoe=(2.2, 1.25, 1.3), shaft=0)
        arm(e, pose, side, lambda s: SLAG(s, .08), lambda s: SLAG(s, .3), thick=(1.1, 1.05), big=1.5)
    skull(e, pose, 4.6, lambda s: (crack(s, pose, (52, 196), 8) if .4 < s.t < 3.6 else None) or SLAG(s, .1), flat_=.92)
    for side in (1, -1):
        ear(e, pose, side)
    if not pose.out:
        f = e.head
        wisps(e, pose, [(f(-.6, .2, 3.0), 84, 1.0, 0), (f(-.8, 2.1, 2.5), 52, .66, .4), (f(-.8, -1.9, 2.5), 122, .8, .7)], part='head', ink='hi', reach=6.4, wide=2.7)
    if e.facing in (0, 1, -1) and not pose.out:     # its mouth: one more crack
        x, z = e.px(e.head.o)
        x, z = round(x + e.head_snap[0]) + e.facing, round(z + e.head_snap[1]) - 4
        e.stamp((x - 2, z), ('ghhg',) if not e.facing else ('hhg',) if e.facing < 0 else ('ghh',), 'head', ('head',))
    eyes(e, pose, spots={0: ((-3, 0), (1, 0)), 1: ((-1, 0), (2, 0)), 2: ((2, 0),)}, looks={'open': ('ji', 'ih'), 'low': ('hh',), 'shut': ('gg',), 'wide': ('ji', 'ji', 'ih'), 'hurt': ('i.', '.i')}, drop=1)
    if 'held' not in pose.gone:
        ladle(e, pose)
