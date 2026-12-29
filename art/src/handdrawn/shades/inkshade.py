"""The ink shade: a scribe who wrote for the Book until there was nothing left of him but his ink. A dripping hood with two pale lights in it, a robe that ends in a pool, and his quill, as long as a sabre. He melts, and comes
up where one doesn't expect him."""
from .drawing import EYES, PALE, TAU, arm, eyes, feather, hat, math, near, pool, ring, skirt, skull, tones, torso
from .poses import _with, chain, hurt, standing
from .skeleton import Build

INK = tones('vJbPQ', -.2, .4, .82, .97)
BUILD = Build(hip=5.6, thigh=2.6, shin=2.5, neck=5.4, skull=3.7, shoulder=(-.1, 2.9, 4.2), upper=3.3, lower=3.2, hands=((2.6, 4.6, -.4), (2.8, -4.2, 1.2)))
ROBE = [ring(t, a, b, c, n=18) for t, a, b, c in ((-1.4, 2.6, 2.6, 2.8), (1.0, 2.5, 2.5, 2.8), (3.2, 2.7, 2.8, 3.5), (4.6, 2.4, 2.4, 3.1), (5.8, 1.6, 1.6, 2.0))]
HEM = [ring(t, a, b, c, n=26) for t, a, b, c in ((-6.0, 5.0, 5.6, 5.0), (-4.4, 3.9, 4.4, 4.1), (-2.4, 3.1, 3.4, 3.4), (.2, 2.6, 2.7, 2.9))]
HOOD = [ring(t, a, b, c, n=22, at=(o, 0)) for t, a, b, c, o in ((-4.2, 3.2, 3.4, 4.0, 0), (-2.0, 3.9, 4.0, 4.4, 0), (.6, 3.9, 4.2, 4.2, -.1), (2.8, 2.9, 3.6, 3.2, -.7), (4.6, 1.5, 2.2, 1.7, -2.0), (6.2, .5, .8, .5, -3.8))]

HELD = dict(long=13.6, head=5.6, tall=5.8)
SPEED = 50
STAND = standing(BUILD, way=(34, 34), off=(-30, 0), pool=5.4, lean=6.0)
CUT = dict(tell=430, wind='attack_windup', play='attack', does='strike', shape='fan', r=36, half=80, go=18, dmg=26, push=8, fx='mob-quill', ms=330)
FIGHT = dict(name='Ink shade', role='Rusher', hp=1500, game_hp=50, speed=SPEED, r=6, top=27, rest=[600, 1200], moves=[
    dict(id='inkstep', name='Ink Step', far=170, near=34, every=[3600, 5200], beats=[
        dict(tell=260, wind='melt', play='puddle', loop=1, does='dive', speed=172, ms=1100),
        dict(tell=430, wind='puddle', winds=1, play='burst', does='strike', shape='disc', at=0, r=30, dmg=32, push=16, fx='mob-inkburst', shake=2, ms=470, hidden=1, stays=dict(r=26, ms=2400, dmg=8, fx='mob-inkpool'))],
        says=['it runs down into a pool, and the pool comes after Lio with the quill sticking out of it; it stops under him and turns red (0.4 s)', 'it shoots up out of the ink: 32; the ink stays there for 2.4 s: 8 at each step in it', 'keep running, and be on it as it comes up: then it is right beside you']),
    dict(id='quill', name='Quill Cut', far=36, near=0, every=[0, 0], beats=[CUT], says=['its quill goes far back; a red fan', 'a cut as with a sabre, and the ink flies off it: 26', 'any blow breaks it off'])],
    card=dict(where='The Heart of Night', group=3, look='A scribe who wrote for the Book until nothing was left of him but his ink. A dripping hood with two pale lights in it, a robe that ends in a pool, and his quill, which is as long as a sabre by now.'))


def idle_():
    return chain([_with(STAND, at=(0, 0, .5 * math.sin(TAU * i / 6)), lift=.6 * math.sin(TAU * i / 6), hang=-.4 * math.cos(TAU * i / 6), flow=i / 6, drop=i) for i in range(6)], loop=True)


def glide():
    """It has no feet: it flows, and its robe comes after it."""
    out = []
    for i in range(6):
        a = TAU * i / 6
        out.append(_with(STAND, at=(.6, .5 * math.sin(a), .3 * math.cos(2 * a)), lean=15, nod=6, twist=6 * math.sin(a), look=-6 * math.sin(a), flow=i / 6, wind=(-1.1, .15 * math.sin(a), .1), drop=i, rh=(.6, 5.2, 7.0), lh=(3.6, -4.2, 8.2), way=(70, 22)))
    return chain(out, loop=True)


def cut():
    """The quill goes far back to his left (3), cuts across and up to his right (2), and the ink flies off it (2)."""
    s = STAND
    return [
        _with(s, at=(-.6, -.2, -.5), twist=-28, look=22, lean=10, rh=(3.0, -2.2, 9.0), lh=(1.2, -5.2, 7.6), way=(-100, 14), seen={}, flow=.2),
        _with(s, at=(-1.6, -.4, -1.1), twist=-46, look=38, lean=8, tilt=-6, rh=(1.4, -4.6, 9.6), lh=(-.6, -5.8, 8.0), way=(-140, 18), eyes='wide', wind=(.4, -.2, -.1), seen={}, flow=.4),
        _with(s, at=(-1.9, -.5, -1.3), twist=-52, look=42, lean=8, tilt=-7, rh=(.8, -5.0, 9.6), lh=(-1.0, -5.8, 8.0), way=(-148, 16), eyes='wide', wind=(.2, -.2, -.1), seen={}, flow=.6),
        _with(s, at=(3.4, .2, -.8), twist=22, look=-16, lean=16, tilt=2, rh=(7.0, 3.6, 10.0), lh=(-1.2, -5.0, 8.8), way=(34, 14), eyes='wide', wind=(-1.1, -.3, .4), seen={}, flow=.8),
        _with(s, at=(4.0, .4, -.6), twist=46, look=-36, lean=10, tilt=6, rh=(3.4, 7.0, 12.4), lh=(-.4, -5.0, 8.2), way=(100, 34), eyes='wide', wind=(-.4, -.7, .2), seen={}, flow=.0),
        _with(s, at=(3.2, .3, -.6), twist=36, look=-28, lean=9, rh=(3.2, 6.6, 11.6), lh=(.6, -4.8, 8.0), way=(92, 30), wind=(.2, .1, -.2), seen={}, flow=.2),
        _with(s, at=(1.4, .1, -.3), twist=14, look=-10, lean=8, rh=(3.0, 5.6, 8.4), lh=(2.0, -4.4, 7.8), way=(60, 32), seen={}, flow=.4),
    ]


def melt():
    """It runs down into its own pool."""
    s = STAND
    low = lambda z, big, **kw: _with(s, at=(0, 0, z), pool=big, eyes='low', seen={}, **kw)
    return [low(-2.6, 6.4, lean=14, nod=20, rh=(3.0, 4.4, 5.6), lh=(3.2, -4.0, 5.4), way=(40, 50)), low(-8.0, 8.2, lean=10, nod=14, rh=(2.8, 3.8, 2.6), lh=(3.0, -3.6, 2.4), way=(40, 66)),
            low(-14.0, 9.4, lean=4, rh=(2.4, 3.2, -2.0), lh=(2.4, -3.2, -3.0), way=(40, 78))]


def puddle():
    """Only the pool is left, and the end of the quill, like a fin."""
    turned = lambda v: -1 if v.s < -.3 or v.s < .3 and v.c < 0 else 1       # (as drawing.aside has it)
    fin = lambda v, i: {'sure': 1, 'loose': {'held': (0, 0, -2.0, -3.4 + .8 * (i % 2), 90 + 26 * EYES[v].c * turned(EYES[v]) + 5 * (-1) ** i, 0)}}
    return chain([_with(STAND, at=(0, 0, -30), pool=9.4 + .5 * math.sin(TAU * i / 4), flow=i / 4, fin=1, eyes='open' if i else 'low', seen={v: fin(v, i) for v in EYES}) for i in range(4)], loop=True)


def burst():
    """It shoots up out of the ground, longer than it is, with the quill over its head; and comes down to itself."""
    s = STAND
    return [
        _with(s, at=(0, 0, 3.0), lift=1.4, rise=1.6, lean=-4, nod=-10, twist=10, rh=(1.4, 4.2, 20.0), lh=(1.2, -4.4, 18.6), way=(60, 78), eyes='wide', wind=(0, 0, -1.2), pool=9.0, seen={}, flow=.1),
        _with(s, at=(0, 0, 4.2), lift=1.0, rise=1.0, lean=-6, nod=-12, twist=20, rh=(.6, 6.4, 19.0), lh=(.4, -6.4, 17.6), way=(96, 48), eyes='wide', wind=(0, 0, -.6), pool=8.0, seen={}, flow=.3),
        _with(s, at=(0, 0, 1.4), lean=2, twist=16, rh=(2.0, 6.8, 14.0), lh=(1.6, -6.4, 12.4), way=(84, 26), wind=(0, 0, .7), pool=7.0, seen={}, flow=.5),
        _with(s, at=(0, 0, -1.2), lean=12, nod=10, twist=6, rh=(3.0, 5.4, 7.0), lh=(3.0, -5.0, 6.6), way=(50, 20), wind=(0, 0, .3), pool=6.4, seen={}, flow=.7),
        _with(s, at=(0, 0, -.2), lean=7, seen={}, flow=.9),
    ]


def death():
    """The ink runs out of him, and the quill is left, and falls."""
    s = STAND
    top = BUILD.hip + 1 + BUILD.neck + BUILD.skull
    sink = lambda z, big, **kw: _with(s, at=(-1.6, 0, z), lean=-8, nod=-12, cock=10, eyes='shut', pool=big, wind=(.2, 0, .5), seen={}, **kw)
    return [
        _with(s, at=(-2.4, 0, .2), lean=-22, nod=-26, cock=10, twist=14, rh=(1.4, 6.4, 11.4), lh=(1.2, -6.2, 10.4), way=(60, 50), eyes='hurt', wind=(.8, 0, .3), pool=5.6, seen={}),
        sink(-1.6, 6.6, rh=(1.2, 6.2, 11.0), lh=(1.2, -6.0, 10.0), loose={'held': (-1, 8.6, 1, 14.0, 70, 0)}, melt=.10),
        sink(-4.6, 7.8, rh=(1.6, 5.6, 7.8), lh=(1.6, -5.4, 7.0), loose={'held': (-1, 9.6, 1.5, 12.0, 30, 0)}, melt=.22),
        sink(-8.6, 8.8, rh=(1.8, 4.6, 3.4), lh=(1.8, -4.4, 3.0), loose={'held': (-1, 9.0, 2, 8.4, -14, 0)}, melt=.36),
        sink(-14.0, 8.6, rh=(1.8, 3.6, -3.0), lh=(1.8, -3.4, -3.0), loose={'held': (-1, 9.8, 2, 5.0, 16, 0)}, melt=.5),
        sink(-30.0, 7.0, rh=(1.8, 3.6, -9.0), lh=(1.8, -3.4, -9.0), loose={'held': (-1, 8.8, 2, 2.2, -10, 0)}, melt=.66),
        sink(-30.0, 5.0, rh=(1.8, 3.6, -9.0), lh=(1.8, -3.4, -9.0), loose={'held': (-1, 9.2, 2, .8, 6, 1)}, melt=1.1),
    ]


def actions():
    one, down = cut(), melt()
    return {
        'idle': (idle_(), 125), 'walk': (glide(), 83),
        'attack_windup': (chain(one[:3], STAND), 100), 'attack': (chain(one[3:], one[2]), 83),
        'melt': (chain(down, STAND), 83), 'puddle': (puddle(), 83), 'burst': (chain(burst(), down[2]), 83),
        'hurt': (hurt(STAND, far=1.8, rf=None, lf=None), 83), 'death': (chain(death(), STAND), 83)}


def drips(a, wide, flow):
    """Its edges hang down in drops, some long, some short."""
    k = (a / wide) % 1
    n = int(a // wide) % 3
    return (.5 + .5 * math.cos(TAU * k)) * (.5 + .35 * n + .25 * math.sin(TAU * (flow + n / 3)))


def draw(e, pose):
    big = pose.pool or 5.0
    if pose.fin:                                    # its eyes look out of the ink, and the light of the Book runs along its edge
        pool(e, big, lambda s: 'Q' if s.t < .06 and s.a > 0 else 'P' if s.t < .1 else 'J' if s.t < .2 else 'v' if (s.p[0] * .6 + s.p[1] + 5 * pose.flow) % 5 > 1.4 else 'J', wave=.1, flow=pose.flow)
        feather(e, pose)
        a = -e.v.yaw                                # (where it looks, in the picture)
        ax, ay = math.cos(math.radians(a)), math.sin(math.radians(a))
        if ay > -.5:
            x, z = near(4.6 * ax), near(-3.0 * ay)
            for dx in ((-3, 1) if abs(ax) < .4 else (-2, 1) if abs(ax) < .9 else (0,)):
                e.stamp((x + dx, z), ('VR',) if pose.eyes == 'open' else ('QQ',), 'pool', ('pool',))
        return
    pool(e, big, lambda s: 'P' if s.t < .06 or s.light > .97 else 'J' if s.t < .2 else 'v' if (s.p[0] * .6 + s.p[1]) % 5 > 1 else 'J', wave=.08, flow=pose.flow)
    skirt(e, pose, HEM, lambda s: INK(s, .1 + .34 * math.sin(math.radians(s.a) * 5 + 2)), wave=.5)
    torso(e, pose, ROBE, INK)
    for side in (1, -1):
        arm(e, pose, side, INK, lambda s: 'P' if s.light > .2 else 'b', cuff=lambda s: None if s.t > 5.8 else INK(s, .2), thick=(1.4, 1.7), big=1.25)
    skull(e, pose, 3.6, lambda s: 'v')

    def hood(s):
        if s.cap < 0:
            return 'v'
        a = abs(s.a)
        if a < 60 - 5 * abs(s.t + .6) and -3.8 < s.t < 2.4:
            return 'v'
        if a < 74 - 5 * abs(s.t + .6) and -3.8 < s.t < 3.0:
            return 'Q' if s.light > .1 else 'P'
        if s.t < -4.2 + 2.6 * (1 - drips(s.a, 40, pose.flow)) and a > 60:
            return None
        return INK(s, .06)
    hat(e, HOOD, hood, at=(0, 0, .2), part='hood', inside=False)
    eyes(e, pose, looks=PALE, on=('hood', 'head'), part='hood')
    if 'quill' not in pose.gone:
        feather(e, pose)
