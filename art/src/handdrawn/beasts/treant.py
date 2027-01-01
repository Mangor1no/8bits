"""The rot treant: what was left standing when they felled the old wood. The Night moved into the hollow of it: a stump on its own roots, two boughs that reach down to the ground, and a light in the knotholes. One twig on
its crown is still green."""
import math

from handdrawn.shades.skeleton import Pose as Base
from handdrawn.shades.skeleton import joint

from . import drawing as D
from .drawing import COAT, LEAF, LEGS, TAU, Frame, ball, dabs, head_frame, hose, loft, near, ramp, ring, rod, sprout, unit
from .poses import MS, _with, chain

PAL = {**ramp('abcdef', '#211724', '#3A2A38', '#5A4248', '#7E5E56', '#A68268', '#CFAE88'), **ramp('klmnp', '#6A4438', '#A06C48', '#D09C64', '#F0CF94', '#FFF0C8'), **ramp('qrstu', '#5E1E34', '#96303C', '#CC5544', '#EC8E62', '#FFD8AC'),
       **ramp('1234', '#1E3430', '#33583A', '#5F8A40', '#A3C258')}
HIGH = 4.2                                          # so high over the ground its trunk begins
SPEED = 20
THINGS = ('sprout',)
FEET = (3.6, 4.4), (3.6, -4.4), (-3.6, 4.0), (-3.6, -4.0)                       # front right, front left, hind right, hind left
TRUNK = ((-1.4, 3.8, 3.8, 5.0), (0, 4.8, 4.8, 6.2), (2.2, 4.9, 4.9, 6.4), (6, 4.5, 4.5, 6.0), (10, 4.5, 4.5, 6.0), (13, 4.9, 4.9, 6.4), (14.6, 4.8, 4.8, 6.2))
REST = (5.6, 11.4, 5.0), (4.6, -11.8, 4.8)


class Pose(Base):
    """at, turn, lean, tilt: its trunk; look, nod: where its face is turned. rh, lh: its hands (ahead, to its right, up), or None: they hang; feet: how far each root is from where it stands (ahead, aside, up). roar: how wide
    its mouth is open, 0 to 2. more: twig: how far its twig bends."""

    def body(self):
        f, r, z = self.at
        return Frame((f, r, HIGH + z)).turned(yaw=self.turn, pitch=self.lean, roll=self.tilt)

    hips = body

    def head(self):
        b = self.body()
        return Frame(b(0, 0, 8.0)).turned(yaw=self.turn + self.look, pitch=self.lean + self.nod, roll=self.tilt + self.cock)

    def shoulder(self, side):
        return self.body()(.4 - 1.8 * self.across(), side * 5.4, 10.6)

    def hand(self, side):
        q = self.rh if side > 0 else self.lh
        return self.ground()(*q) if q else self.body()(*(a + b for a, b in zip(REST[side < 0], (0, 0, self.hang - HIGH))))

    def arm(self, side):
        a = self.shoulder(side)
        k = self.across()
        return (a, *joint(a, self.hand(side), 6.4, 7.2, unit(self.ground().way(-.7 - 1.3 * k, side * (1 - .4 * k), .7 - .6 * k))))

    def across(self):
        """1 where one sees it from the side: there its elbow goes further back, or its arm would hang before its face."""
        return abs(math.cos(math.radians(self.yaw - self.turn))) ** 3


STAND = Pose(lean=2, nod=4)


def bark(s, more=0.0):
    """Upright furrows that wander a little."""
    return COAT(s, more - (.5 if math.sin(math.radians(6 * s.a) + .35 * s.t) < -.8 else 0))


SPIKES = (24, 2.4, 1.7), (84, 1.6, 1.6), (150, 3.4, 1.9), (205, 1.6, 1.6), (262, 4.0, 2.0), (318, 2.2, 1.6)


def trunk(e, pose):
    b = pose.body()
    e.body_snap = e.hip_snap = e.chest_snap = e.spot(b.o)

    def paint(s):
        if s.cap > 0:                                # where it was felled
            return 'm' if math.hypot(s.p[0], s.p[1]) < 3.2 else 'l'
        if s.t > 11.4 + 1.6 * math.sin(math.radians(3 * s.a) + 2.2) + .7 * math.sin(math.radians(7 * s.a)):
            return LEAF(s, .0)
        return bark(s, -.3 if s.t < .6 else 0)
    e.lay('body', loft(e, b, [ring(t, f, k, w, n=22) for t, f, k, w in TRUNK], e.body_snap), paint)
    for a, high, r in SPIKES:                         # the edge that broke
        c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
        e.lay('body', rod(e, b(4.2 * c, 5.2 * n, 13), b(4.5 * c, 5.6 * n, 14.2 + high), ((0, r), (.55, r * .85), (1, .3)), e.body_snap, n=8), lambda s: LEAF(s, .1) if s.t < 2.0 else COAT(s, .25))


def leaf(e, q, rows, part='twig'):
    x, z = e.px(q)
    e.stamp((near(x + e.body_snap[0]) - len(rows[0]) // 2, near(z + e.body_snap[1]) + len(rows) // 2), rows, part, None)


def twig(e, pose):
    """The one that is still green."""
    b, bend = pose.body(), pose.twig + .5 * math.sin(TAU * pose.flow)
    lag = pose.lag(2, lambda p: p.body()(-1.6, -3.4, 15), 3)
    tip = tuple(p + .6 * l for p, l in zip(b(-1.6 + .3 * bend, -5.0 - .6 * bend, 19.6), lag))
    e.lay('twig', hose(e, [b(-1.2, -3.0, 13), b(-1.4, -3.6, 16.6), tip], [1.0, .9, .6], b.f, e.body_snap, n=8), lambda s: 'e' if s.light > 0 else 'd')
    for dy, dz, far in ((-2.2, .6, 3.4), (1.6, 1.6, 3.2)):
        w = unit(b.way(0, dy, dz + 1.2))
        end = tuple(p + far * v for p, v in zip(tip, w))
        e.lay('twig', hose(e, [tip, tuple(p + .5 * far * v for p, v in zip(tip, w)), end], [(.5, .7), (.6, 1.5), (.2, .3)], b.f, e.body_snap, n=8), lambda s: '4' if s.light > .1 else '3')


def boughs(e, pose):
    """Its arms: out to the side, then down; a stump of a side branch at the elbow, three twigs for fingers."""
    for side, part in ((1, 'right arm'), (-1, 'left arm')):
        a, el, w = pose.arm(side)
        way = unit(tuple(y - x for x, y in zip(el, w)))
        out = unit(tuple(y - x for x, y in zip(a, el)))
        e.lay(part, rod(e, a, el, ((-.1, 1.9), (.5, 1.6), (1.04, 1.45)), e.body_snap, n=10), lambda s: COAT(s, .12))
        e.lay(part, rod(e, el, tuple(p + 2.6 * (.7 * v + .8 * u) for p, v, u in zip(el, out, (0, 0, 1))), ((-.2, 1.2), (.6, .9), (1, .35)), e.body_snap, n=8), lambda s: COAT(s, .3))
        snap = e.spot(w)
        e.lay(part, rod(e, el, w, ((-.06, 1.45), (.5, 1.45), (.9, 1.85), (1.1, 1.6)), snap, n=10), lambda s: COAT(s, .12 - (.4 if 3.0 < s.t < 3.9 else 0)))
        g = pose.ground()
        for o, ahead, far in ((.95, .1, 3.0), (.1, .8, 3.3), (-.75, .3, 2.8)):
            tip = unit(tuple(v + 1.0 * x for v, x in zip(way, g.way(ahead, side * o, 0))))
            p0 = tuple(p + .9 * v for p, v in zip(w, way))
            p1 = tuple(p + far * v for p, v in zip(p0, tip))
            e.lay(part, rod(e, p0, (p1[0], p1[1], max(.3, p1[2])), ((0, 1.0), (.6, .8), (1, .3)), snap, n=7), lambda s: 'e' if s.light > .2 else 'd')


def roots(e, pose):
    for n, (f, r) in enumerate(FEET):
        df, dr, dz = pose.feet[n][:3] if pose.feet else (0, 0, 0)
        side, hind = -1 if n % 2 else 1, n > 1
        a = pose.body()(f * .5, r * .55, .6)
        q = pose.ground()(f + df, r + dr, dz)
        knee = tuple(.45 * x + .55 * y + z for x, y, z in zip(a, q, pose.ground().way(.9 if not hind else -.9, side * 1.1, 1.3)))
        snap, part = e.spot(q), LEGS[n]
        e.lay(part, hose(e, [a, knee, (q[0], q[1], q[2] + 1.1)], [2.2, 1.8, 1.4], pose.ground().r, snap, n=10), lambda s: COAT(s, -.1))
        for out, ahead in ((.9, .5), (-.1, 1.0)):
            t = pose.ground().way((-1 if hind else 1) * ahead, side * out, 0)
            e.lay(part, rod(e, (q[0], q[1], q[2] + .9), (q[0] + 2.7 * t[0], q[1] + 2.7 * t[1], q[2] + .35), ((0, 1.2), (.6, .9), (1, .35)), snap, n=7), lambda s: 'd' if s.light > .2 else 'c' if s.light > -.4 else 'b')


SHELVES = (140, 6.6, 2.7), (160, 3.0, 2.0), (-118, 4.6, 2.3)


def shelves(e, pose):
    """Fungi that grow out of its sides."""
    b = pose.body()
    for a, t, r in SHELVES:
        c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = b(4.4 * c, 5.3 * n, t)
        e.lay('shelf', loft(e, Frame(q, b.way(c, n, 0), b.way(-n, c, 0), b.u), [ring(z, r * k, r * .3 * k, r * 1.15 * k, n=12) for z, k in ((-.5, .7), (0, 1), (.7, .9), (1.15, .45))], e.body_snap), lambda s: 'u' if s.cap < 0 or s.t < -.1 else 'tsr'[(s.light < .5) + (s.light < -.1)])


MOUTHS = ('aa..aa', '.aaaa.'), ('.aaaa.', 'aggga.', '.aaaa.'), ('.aaaa.', 'agggga', 'aghhga', '.aaaa.')
SOCKET = '.aaa', 'aaaa', 'aaaa', 'aaa.'


def face(e, pose):
    """Two knotholes with something burning in them under a heavy brow, and a crack for a mouth; the light shows in it when it roars."""
    e.head, e.facing = head_frame(e, pose)
    e.head_snap = e.spot(e.head.o)
    k = abs(e.facing)
    if k > 2:
        return
    for side in (1, -1):
        if k == 2 and side * e.facing < 0:
            continue
        x, z = e.px(e.head(*((4.6, side * 2.9) if k < 2 else (2.5, side * 4.8)), 1.0))
        x, z = near(x + e.head_snap[0]), near(z + e.head_snap[1])
        inner = side < 0 if k < 2 else e.facing < 0                                               # the nose's side of it is cut off slanting: it frowns
        rows = [r if inner else r[::-1] for r in SOCKET]
        e.stamp((x - 2, z + 2), rows, 'body', ('body',))
        lit = D.LOOKS[pose.eyes]
        if lit:
            e.stamp((x - 1, z + len(lit) - 1), lit, 'body', ('body',))
    e.lay('nose', rod(e, e.head(3.6, 0, -.4), e.head(7.4, .5, .5), ((0, 1.25), (.7, 1.05), (1, .7)), e.head_snap, n=8), lambda s: 'm' if s.cap > 0 else COAT(s, .3))          # a bough that broke off
    rows = MOUTHS[int(pose.roar)]
    x, z = e.px(e.head(4.6 if k < 2 else 3.0, 0 if k < 2 else 4.0 * (1 if e.facing > 0 else -1), -3.2))
    if k == 2:
        rows = [r[2:] if e.facing > 0 else r[:-2] for r in rows]
    w = len(rows[0])
    e.stamp((near(x + e.head_snap[0]) - w // 2, near(z + e.head_snap[1]) + len(rows) // 2), rows, 'body', ('body',))


def draw(e, pose):
    if pose.melt > 1:
        if pose.grown:
            sprout(e, pose, GROWS[int(pose.grown) - 1])
        return
    trunk(e, pose)
    roots(e, pose)
    boughs(e, pose)
    shelves(e, pose)
    face(e, pose)
    twig(e, pose)


# a sapling: what the old wood had been waiting for
GROWS = (('.....', '.....', '..4..', '..3..'),
         ('.....', '.4.4.', '..43.', '..3..', '..d..'),
         ('...4...', '.4.44..', '.4434..', '..34.44', '44.344.', '.443...', '...d...', '...d...', '...c...'))


def idle_():
    """Wood that works: it leans to one side and back, creaking, and its hands come after."""
    out = []
    for i in range(8):
        a = TAU * i / 8
        out.append(_with(STAND, tilt=2.6 * math.sin(a), lean=2 + 1.2 * math.cos(a), look=6 * math.sin(a - .9), at=(0, 0, .35 * math.cos(2 * a)), hang=.5 * math.cos(2 * a - .8), flow=i / 8, eyes='low' if i == 5 else 'open'))
    return chain(out, loop=True)


def steps(n=8, ms=110):
    """It heaves itself from one pair of roots onto the other."""
    far, out = SPEED * ms / 1000 * n * .25, []
    for i in range(n):
        feet = []
        for o in (0, .5, .5, 0):
            k = (i / n + o) % 1
            feet.append((far * (1 - 4 * k), 0, 0) if k < .5 else (-far * math.cos(TAU * (k - .5)), 0, 2.6 * math.sin(TAU * (k - .5))))
        a = TAU * i / n
        s = math.sin(a)
        out.append(_with(STAND, feet=tuple(feet), at=(.4, 1.2 * math.cos(a), .9 * abs(s) - .4), lean=5 + 1.5 * math.cos(2 * a), tilt=5 * math.cos(a), look=-4 * math.cos(a), flow=i / n, wind=(-.4, .3 * math.cos(a), 0),
                         rh=(5.6 - 3.2 * s, 11.6 + .6 * math.cos(a), 5.2 + .8 * abs(s)), lh=(4.6 + 3.2 * s, -11.8 + .6 * math.cos(a), 5.0 + .8 * abs(s))))
    return chain(out, loop=True)


def slams():
    """Both boughs go up over its crown (2, and it hangs there); down (1, a smear), into the ground (1), deeper (1); it tears them out again (1)."""
    s = STAND
    hit = dict(rh=(13.0, 5.0, 1.0), lh=(13.0, -5.0, 1.0), eyes='wide', roar=2)
    return [
        _with(s, at=(-1.0, 0, -.4), lean=-4, nod=-4, rh=(2.0, 11.6, 17.0), lh=(2.0, -11.6, 17.0), eyes='wide', roar=1, flow=.1, twig=-1),
        _with(s, at=(-2.2, 0, .6), lean=-15, nod=-8, rh=(-2.4, 7.4, 29.0), lh=(-2.4, -7.4, 29.0), eyes='wide', roar=2, flow=.25, twig=-3),
        _with(s, at=(1.4, 0, .2), lean=16, nod=6, rh=(10.6, 6.0, 16.0), lh=(10.6, -6.0, 16.0), eyes='wide', roar=2, flow=.4, twig=4, wind=(-1, 0, .6)),
        _with(s, at=(2.6, 0, -1.6), lean=34, nod=4, flow=.5, twig=6, wind=(0, 0, 1), **hit),
        _with(s, at=(2.4, 0, -2.2), lean=36, nod=6, flow=.6, twig=3, **{**hit, 'roar': 1}),
        _with(s, at=(1.0, 0, -.8), lean=16, nod=4, rh=(9.6, 8.6, 5.4), lh=(9.2, -8.8, 4.8), flow=.8, twig=-1)]


def grips():
    """Its right bough goes into the ground (2), and it trembles as its roots run (2, over and over); then it pulls (2), leaning back with all its weight."""
    s = STAND
    down = dict(rh=(11.0, 6.4, .6), lh=(-1.0, -12.4, 7.6), eyes='wide')
    return [
        _with(s, at=(-.6, -.4, 0), lean=2, tilt=-8, look=8, rh=(6.0, 11.0, 17.0), lh=(1.6, -12.0, 6.0), eyes='wide', roar=1, flow=.1),
        _with(s, at=(1.6, .6, -1.2), lean=26, tilt=8, look=6, roar=0, flow=.25, twig=3, **down),
        _with(s, at=(1.6, .9, -1.4), lean=27, tilt=9, look=6, roar=1, flow=.4, twig=1, **down),
        _with(s, at=(1.6, .3, -1.4), lean=27, tilt=7, look=6, roar=1, flow=.6, twig=-1, **down),
        _with(s, at=(-2.2, 0, .2), lean=-12, tilt=-5, nod=-4, rh=(6.0, 8.4, 8.0), lh=(3.0, -10.4, 9.0), eyes='wide', roar=2, flow=.75, twig=5, wind=(-.6, 0, 0)),
        _with(s, at=(-2.6, 0, 0), lean=-14, tilt=-3, nod=-2, rh=(4.4, 8.6, 9.6), lh=(3.4, -9.6, 9.8), eyes='wide', roar=1, flow=.9, twig=1)]


def hurt_():
    out = []
    for k, eyes in ((1, 'hurt'), (.6, 'hurt'), (.2, 'low')):
        out.append(_with(STAND, at=(-2.2 * k, 0, .3 * k), lean=2 - 13 * k, tilt=5 * k, nod=-6 * k, look=10 * k, rh=(2.6 + 2 * k, 11.8, 5 + 5 * k), lh=(2.4 + 2 * k, -12, 5 + 6 * k), eyes=eyes, roar=int(k), flow=.2 * k, twig=4 * k))
    return chain(out, STAND)


def falls():
    """It goes over like any tree: slowly, then all at once; and it burns from the knotholes outward. Out of the stump comes what it had kept: a young shoot."""
    s = STAND
    away = dict(eyes='shut', roar=1)
    return chain([
        _with(s, at=(-1.6, 0, .2), lean=-14, tilt=6, rh=(1.0, 12.0, 14.0), lh=(1.0, -12.0, 13.0), eyes='hurt', roar=2, twig=4),
        _with(s, at=(-2.4, .6, 0), lean=-34, tilt=16, rh=(-3.0, 13.0, 16.0), lh=(-2.0, -11.4, 17.0), melt=.14, twig=6, **away),
        _with(s, at=(-4.4, 1.0, -1.2), lean=-64, tilt=22, rh=(-9.0, 13.0, 9.0), lh=(-10.0, -9.6, 11.0), melt=.36, twig=6, **away),
        _with(s, at=(-5.0, 1.0, -2.2), lean=-82, tilt=18, rh=(-12.0, 12.6, 2.0), lh=(-13.0, -9.0, 3.0), melt=.64, **away)]
        + [_with(s, melt=1.1, at=(-3.0, 0, 0), grown=g + 1) for g in range(len(GROWS))], s)


def actions():
    slam, grip = slams(), grips()
    return {
        'idle': (idle_(), 208), 'walk': (steps(), 110), 'slam_windup': (chain(slam[:2], STAND), 250), 'slam': (chain(slam[2:], slam[1]), 100),
        'grab_windup': (chain(grip[:2], STAND), 220), 'grab': (chain([grip[2], grip[3], grip[2], grip[3], grip[2], grip[4], grip[5]], grip[1]), 110), 'hurt': (hurt_(), MS), 'death': (falls(), 125)}


BUILD = None
FACE = 'body'                                       # (its eyes are in its trunk)
SLAM = dict(tell=620, wind='slam_windup', play='slam', does='strike', shape='disc', at=24, r=36, go=8, dmg=36, push=22, fx='mob-slam', shake=4, ms=760)
FIGHT = dict(name='Rot treant', role='Brute', hp=3200, game_hp=102, speed=SPEED, r=10, top=32, rest=[1000, 1700], shade=[10, 9], glow=.4, big=1, rises='mob-roots', moves=[
    dict(id='grab', name='Root Grab', far=170, near=44, every=[4600, 7000], beats=[
        dict(tell=620, wind='grab_windup', play='grab', does='walks', shape='row', first=34, step=27, n=6, r=20, late=85, dmg=20, push=-46, fx='mob-roots', shake=1, ms=820), dict(SLAM, tell=460)],
         says=['one of its boughs goes into the ground; red spots, one behind the other, all the way to Lio', 'roots come up in each of them, one after the other: 20, and they drag him to it; and both boughs are up already', 'sideways out of the row; whoever is caught Steps away from under the boughs']),
    dict(id='slam', name='Two Boughs', far=46, near=0, every=[0, 0], beats=[SLAM],
         says=['both its boughs go up over its crown, and hang there', 'they come down on the big red spot: 36, and the ground splits', 'behind it, and strike: it takes long to get them out again'])],
    card=dict(where='Mossback Hills: the Stag Wood; Sylvanreach', group=2, look='The stump of a great tree that somebody felled for no reason. It took its roots out of the ground to go and ask why. There are fungi on its back and embers in its knotholes; but the twig on its crown is green, and it holds it very still.'))
