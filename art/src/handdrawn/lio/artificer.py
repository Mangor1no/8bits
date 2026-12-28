"""How the Artificer moves: everything he shoots kicks. He plants himself, it throws him back, and by the time he stands again his left hand has drawn the string and laid the next bolt on. The first bolt comes with
both hands at the stock, the second at arm's length out of a lunge, the third is a charge as big as his fist, and it lifts him off his feet. Poses as in poses.py; where the crossbow is, is set for each view in its
picture (see), or from half of them it would be a stump, or a bar across his face."""
import math

from .mage import see
from .skeleton import VIEWS, Pose

SIDES = 'down', 'down_side', 'side', 'up_side', 'up', 'up_side_left', 'side_left', 'down_side_left'
# (x, y, degrees, how far from us, how far its front is turned away): his right fist, from his hips
# at ease: its butt on his hip, its bow out beside him
HIP = (-8.8, 9.4, 140, -3.0), (-8.4, 8.6, 146, -5.0), (4.6, 8.4, 12, -5.6), (8.8, 9.2, 32, -3.6), (8.6, 10.2, 40, -.5), (8.8, 12.0, 44, 4.2), (-4.4, 10.0, 168, 4.4), (-8.8, 10.4, 142, .8)
# before him, both hands on it: he looks along it
AIM = (-2.4, 12.6, -90, -6.4, -.975), (2.0, 12.0, -38, -6.8, -.5), (4.4, 12.4, 0, -5.2), (8.0, 12.6, 39, -2.0), (11.0, 13.4, 66, 2.5), (-5.0, 14.4, 147, 6.0), (-4.2, 13.4, 180, 2.8), (-4.6, 12.2, 218, -3.6, -.55)
# let down to be drawn again
LOW = (-4.2, 11.4, -108, -6.2, -.9), (1.0, 10.8, -52, -6.8, -.6), (3.6, 11.0, -24, -5.2), (8.4, 11.0, 20, -2.6), (9.8, 11.6, 48, 1.5), (-5.6, 12.6, 168, 5.6), (-3.4, 12.2, 206, 2.8), (-4.4, 11.0, 234, -3.8, -.6)
# where a shot has thrown it
KICK = (-5.6, 13.0, -132, -5.4, -.6), (3.6, 12.4, -8, -6.6, -.2), (5.2, 13.0, 20, -5.2), (7.6, 13.6, 58, -2.0), (9.8, 14.6, 62, 2.0), (-5.6, 15.2, 128, 5.8), (-5.0, 14.0, 162, 2.8), (-4.0, 13.4, 198, -3.4, -.4)
# and a great one: up over his shoulder
FLUNG = (-10.2, 13.4, 138, -3.0), (-9.8, 12.6, 136, -4.8), (8.4, 13.0, 42, -5.2), (9.8, 14.0, 52, -2.4), (10.0, 15.4, 58, 1.0), (10.8, 15.2, 50, 4.2), (-8.4, 14.0, 138, 3.2), (-8.8, 15.0, 128, 1.4)
# drawn back at his right hip like a fist
COILED = (-8.6, 11.4, -106, -4.0, -.8), (-8.0, 10.2, -30, -8.2, -.4), (-2.4, 10.6, 3, -8.6), (6.2, 9.4, 40, -5.0), (8.8, 9.8, 74, -1.0), (10.4, 10.8, 96, 3.0), (-1.4, 12.6, 178, 3.4), (-7.0, 12.8, 216, 1.0, -.4)
# at arm's length
ARM = (-4.4, 11.0, -90, -8.2, -.97), (5.6, 9.6, -38, -7.2, -.5), (8.6, 12.6, 0, -4.4), (9.6, 15.4, 41, .5), (9.0, 17.0, 78, 5.0), (-7.4, 17.0, 142, 6.4), (-8.4, 13.8, 180, 2.0), (-7.4, 10.6, 219, -5.0, -.6)


def moved(spots, dx=0.0, dy=0.0, deg=0.0, along=0.0):
    """The same holds, all of them moved: along: the way the crossbow points; deg: its front goes up."""
    out = []
    for (x, y, a, *more), n in zip(spots, SIDES):
        t, up = math.radians(a), 1 if math.cos(math.radians(a)) > .2 else -1 if math.cos(math.radians(a)) < -.2 else 0
        out.append((x + dx * (1 if up >= 0 else -1) + along * math.cos(t), y + dy + along * math.sin(t), a + deg * up, *more))
    return out


def feet(k, wide=0.0):
    """His left foot ahead, his right one behind him and turned out: against the kick."""
    return dict(lf=(2.8 + 2.6 * k + wide, -2.8, 0, 0, -6), rf=(-3.2 - 2.0 * k - wide, 3.0, 0, 0, 44))


def lunge(k):
    """The other way round: his right foot goes with his right arm."""
    return dict(rf=(-2.6 + 10.0 * k, 3.0, 2.2 * math.sin(math.pi * min(1, k)), 14 * math.sin(math.pi * min(1, k)), 12), lf=(1.8 - 4.8 * k, -3.0, 0, -36 * k, -14))


def also(seen, view, **kw):
    """And in this view something else of him, too."""
    return {**seen, view: {**seen[view], **kw}}


def stand(up=0):
    """At ease: the butt on his hip, his left hand by his belt."""
    return dict(rh=(1.6, 7.6, 9.6), way=(30, 40), lh=(2.8, -5.8, 10.0 + .5 * up), rf=(-1.6, 3.4, 0, 0, 28), lf=(2.0, -3.2, 0, 0, -14), arrow='string', seen=see((0, 0, .5 * up), *HIP))


def carried(s, bob):
    """He runs with it at his side, and it swings against his stride."""
    return dict(rh=(2.0 - 2.6 * s, 7.2, 10.0 + bob), way=(24, 10 - 8 * s), lh=(3.0 + 4.4 * s, -5.8, 11.2 + bob), arrow='string',
                seen=see((.4, 0, bob), (-9.2, 9.6, 146 + 8 * s, -3.0), (-8.0 + 1.0 * s, 9.6, 150 + 8 * s, -5.0), (4.4 - 2.4 * s, 9.6, 4 - 9 * s, -5.6), (8.4 - .8 * s, 10.2, 26 - 8 * s, -3.6),
                         (8.4, 11.2, 40 - 8 * s, -.5), (8.4 - .8 * s, 13.0, 38 - 8 * s, 4.4), (-4.2 + 2.2 * s, 11.4, 176 + 9 * s, 4.6), (-9.4 + .8 * s, 9.8, 158 + 8 * s, .8)))


def bolt(kit):
    """The first: he plants himself behind it and looks along it (2); it kicks (3, 4); his left hand draws the string (5, 6), and there lies the next (7)."""
    g = dict(kit=kit)
    a, b, c, d, e, f, h, i = (-.2, 0, -1.0), (.4, 0, -1.6), (.8, 0, -2.2), (-.6, 0, -1.8), (-3.4, 0, -1.4), (-2.8, 0, -1.4), (-1.6, 0, -1.8), (-.6, 0, -1.2)
    return [
        Pose(**g, at=a, twist=22, look=-17, lean=7, rh=(6.0, 3.0, 10.6), way=(0, -14), grip=5.2, arrow='string', face='firm', seen=see(a, *moved(AIM, 0, -1.6, -12)), **feet(.2)),
        Pose(**g, at=b, twist=28, look=-22, lean=11, nod=5, rh=(6.4, 3.0, 12.4), way=(0, 0), grip=5.4, arrow='string', face='firm', wind=(.1, 0, -.2), seen=see(b, *AIM), **feet(.7)),
        Pose(**g, at=c, twist=30, look=-24, lean=15, nod=7, rh=(6.4, 3.0, 12.4), way=(0, 0), grip=5.4, arrow='string', face='grit', wind=(.2, 0, -.2), seen=see(c, *moved(AIM, along=.8)), **feet(1)),
        Pose(**g, at=d, twist=26, look=-20, lean=2, nod=0, rh=(5.4, 3.0, 12.6), way=(0, 2), grip=5.4, span=0, face='shout', wind=(-.8, .1, .2), flap=1.1, seen=see(d, *moved(AIM, along=-.6)), **feet(1)),
        Pose(**g, at=e, twist=14, look=-11, lean=-15, tilt=3, nod=-6, rh=(3.6, 3.6, 13.6), way=(0, 24), grip=5.2, span=0, face='shout', wind=(-.35, 0, .75), flap=-.6, seen=see(e, *KICK), lf=(5.2, -2.8, .8, 22, -6), rf=(-5.4, 3.0, 0, 0, 44)),
        Pose(**g, at=f, twist=18, look=-14, lean=1, nod=6, rh=(3.6, 3.6, 11.0), way=(0, -22), grip=7.2, span=.05, face='grit', wind=(.4, .1, .1), seen=see(f, *moved(LOW, along=.6)), lf=(4.8, -2.8, 0, 0, -6), rf=(-5.4, 3.0, 0, 0, 44)),
        Pose(**g, at=h, twist=10, look=-8, lean=9, nod=9, rh=(4.0, 3.4, 10.6), way=(0, -24), grip=2.7, span=1, face='firm', wind=(.1, 0, -.2), seen=see(h, *LOW), **feet(.8)),
        Pose(**g, at=i, twist=18, look=-14, lean=6, nod=5, rh=(5.0, 3.2, 10.8), way=(0, -16), grip=4.6, arrow='string', face='firm', seen=see(i, *moved(AIM, 0, -1.8, -14)), **feet(.4)),
    ]


def thrust(kit):
    """The second, at arm's length: drawn back at his hip (1, 2), out with it like a fist (3), and the kick takes his arm up (4) and round to the hand that draws it (5, 6)."""
    g = dict(kit=kit)
    a, b, c, d, e, f, h, i = (-.4, 0, -1.2), (-1.4, .3, -2.0), (-2.2, .4, -2.6), (3.8, 0, -1.6), (3.0, 0, -1.2), (2.4, 0, -1.4), (1.4, 0, -1.6), (.4, 0, -1.2)
    return [
        Pose(**g, at=a, twist=26, look=-20, lean=6, rh=(1.0, 6.4, 10.4), way=(0, 0), lh=(6.6, -4.0, 12.4), arrow='string', face='firm', seen=also(see(a, *moved(COILED, 0, .4)), 'side-left', lh=(0, -6.4, 10.6)), **lunge(0)),
        Pose(**g, at=b, twist=44, look=-34, lean=4, tilt=4, rh=(-3.0, 8.0, 10.8), way=(0, 2), lh=(8.0, -2.8, 13.4), arrow='string', face='firm', wind=(.2, 0, -.2), seen=also(see(b, *COILED), 'side-left', lh=(-2.4, -6.8, 11.4)), **lunge(0)),
        Pose(**g, at=c, twist=54, look=-42, lean=4, tilt=6, rh=(-4.2, 8.4, 11.0), way=(0, 3), lh=(8.6, -2.2, 13.8), arrow='string', face='grit', wind=(.2, 0, -.2), seen=also(see(c, *moved(COILED, along=-.8)), 'side-left', lh=(-3.4, -6.6, 11.8)), **lunge(.08)),
        Pose(**g, at=d, twist=-34, look=28, lean=17, tilt=-3, rh=(12.6, 1.0, 12.6), way=(0, 0), lh=(-1.6, -8.0, 12.0), span=0, face='shout', wind=(-.9, .1, .3), flap=1.4, seen=see(d, *ARM), **lunge(.85)),
        Pose(**g, at=e, twist=8, look=-6, lean=-6, tilt=2, rh=(6.6, 6.0, 17.6), way=(20, 52), lh=(3.6, -7.6, 13.4), span=0, face='shout', wind=(.4, -.3, .5), flap=.6, seen=see(e, *FLUNG), **lunge(.9)),
        Pose(**g, at=f, twist=14, look=-11, lean=5, nod=6, rh=(4.2, 3.8, 11.4), way=(0, -18), grip=7.2, span=.05, face='grit', wind=(.1, -.1, -.1), seen=see(f, *moved(LOW, along=.6)), **lunge(.8)),
        Pose(**g, at=h, twist=8, look=-6, lean=10, nod=9, rh=(4.2, 3.6, 10.8), way=(0, -24), grip=2.7, span=1, face='firm', wind=(0, 0, -.3), seen=see(h, *LOW), **lunge(.6)),
        Pose(**g, at=i, twist=14, look=-11, lean=6, nod=5, rh=(5.0, 3.4, 10.8), way=(0, -16), grip=4.6, arrow='string', face='firm', seen=see(i, *moved(AIM, 0, -1.8, -14)), **lunge(.35)),
    ]


def scatter(kit):
    """The third: he claps a charge on its front (1), crouches behind it (2, 3), and it lifts him off his feet (4, 5); on his heels he comes to a stop (6)."""
    g = dict(kit=kit)
    a, b, c, d, e, f, h, i = (-.2, 0, -1.8), (.6, 0, -2.8), (.2, 0, -4.4), (1.8, 0, -4.4), (-4.4, 0, 1.6), (-7.0, 0, .2), (-7.2, 0, -3.8), (-3.0, 0, -1.6)
    low = moved(AIM, 0, -.4)
    return [
        Pose(**g, at=a, twist=-10, look=8, lean=12, nod=9, rh=(3.6, 5.0, 10.0), way=(0, 14), lh=(1.0, 3.4, 8.6), face='firm', seen=see(a, *moved(LOW, 0, -.6, 14)), **feet(.4)),
        Pose(**g, at=b, twist=6, look=-5, lean=15, nod=9, rh=(4.4, 4.4, 10.4), way=(0, 8), grip=8.4, arrow='charge', face='firm', wind=(0, 0, -.4), seen=see(b, *moved(LOW, 0, .4, 16)), **feet(.8)),
        Pose(**g, at=c, twist=24, look=-19, lean=19, nod=4, rh=(4.6, 4.0, 11.0), way=(0, 2), grip=5.4, arrow='charge', face='grit', glow=.6, wind=(0, 0, .5), flap=.4, seen=see(c, *low), **feet(1.2)),
        Pose(**g, at=d, twist=26, look=-21, lean=24, nod=4, rh=(6.0, 3.6, 11.0), way=(0, 2), grip=5.4, arrow='charge', face='grit', glow=1.0, wind=(-.2, 0, .3), flap=.4, seen=see(d, *moved(low, along=1.2)), **feet(1.3)),
        Pose(**g, at=e, twist=6, look=-5, lean=-27, tilt=5, nod=-9, rh=(4.6, 5.4, 17.4), way=(10, 56), lh=(5.6, -8.0, 16.6), span=0, face='shout', wind=(-.3, 0, .85), flap=-.8, seen=see(e, *FLUNG), lf=(3.6, -3.0, 6.0, 46, -10), rf=(.2, 3.0, 4.0, 34, 18)),
        Pose(**g, at=f, twist=-2, look=2, lean=-24, tilt=4, nod=-2, rh=(1.6, 6.4, 17.0), way=(14, 60), lh=(2.0, -8.6, 15.8), span=0, face='shout', wind=(-.1, 0, 1), flap=-.5, seen=see(f, *moved(FLUNG, 0, .4, 6)), lf=(-.6, -3.0, 2.6, 40, -10), rf=(-4.0, 3.2, 1.0, 30, 22)),
        Pose(**g, at=h, twist=8, look=-6, lean=15, nod=12, rh=(-1.6, 5.4, 9.6), way=(0, -14), grip=7.2, span=.05, face='grit', wind=(-.5, 0, .1), flap=.8, seen=see(h, *moved(LOW, 0, .4, along=.6)), lf=(-2.2, -3.4, 0, 14, -10), rf=(-9.6, 3.6, 0, 0, 40)),
        Pose(**g, at=i, twist=12, look=-9, lean=9, nod=8, rh=(2.4, 3.8, 10.4), way=(0, -20), grip=2.7, span=1, face='firm', wind=(0, 0, -.2), seen=see(i, *LOW), lf=(.6, -3.0, 0, 0, -8), rf=(-5.4, 3.2, 0, 0, 40)),
    ]


def wind(kit):
    """He winds it: down on one knee, its butt on his thigh, and his left hand turns the crank round and round (0 to 3; while the attack is held he stays in 2 and 3), till the bolt glows. Then it goes off (4), and he slides away on
    his heels (5)."""
    g = dict(kit=kit)
    knee = dict(lf=(4.6, -3.2, 0, 0, -10), rf=(-4.4, 3.2, 0, -34, 24))
    a, b, c = (-.4, 0, -2.6), (-.8, 0, -3.8), (-.8, 0, -4.2)
    d, e, f, i = (-1.4, 0, -3.0), (-6.4, 0, -1.6), (-6.2, 0, -3.4), (-2.4, 0, -1.6)
    up = moved(AIM, 0, -.4, 2)
    return [
        Pose(**g, at=a, twist=20, look=-15, lean=9, nod=8, rh=(4.0, 4.6, 10.0), way=(0, 0), crank=205, arrow='brand', face='firm', seen=see(a, *moved(up, 0, -.8)), **feet(.8)),
        Pose(**g, at=b, twist=24, look=-18, lean=10, nod=9, rh=(4.0, 4.6, 10.0), way=(0, 4), crank=60, arrow='brand', glow=.3, face='grit', wind=(0, 0, -.2), seen=see(b, *up), **knee),
        Pose(**g, at=b, twist=27, look=-20, lean=8, nod=8, rh=(4.0, 4.6, 10.2), way=(0, 4), crank=120, arrow='brand', glow=.6, face='firm', flow=.1, wind=(-.2, .2, .5), flap=.5, seen=see(b, *up), **knee),
        Pose(**g, at=c, twist=20, look=-15, lean=13, nod=9, rh=(4.0, 4.6, 9.8), way=(0, 3), crank=300, arrow='brand', glow=1.0, face='grit', flow=.6, wind=(-.2, .2, .7), flap=.8, seen=see(c, *up), **knee),
        Pose(**g, at=d, twist=22, look=-17, lean=2, nod=2, rh=(4.8, 4.0, 11.4), way=(0, 6), grip=5.4, span=0, face='shout', wind=(-1, .1, .4), flap=1.6, seen=see(d, *moved(AIM, 0, 0, 3, -.6)), **feet(1.2)),
        Pose(**g, at=e, twist=2, look=-2, lean=-25, tilt=4, nod=-8, rh=(1.4, 5.0, 15.6), way=(8, 46), grip=5.0, span=0, face='shout', wind=(-.3, 0, .8), flap=-.8, seen=see(e, *moved(FLUNG, 0, -.4, -6)), lf=(1.8, -2.8, 2.2, 38, -8), rf=(-6.8, 3.0, .4, 22, 34)),
        Pose(**g, at=f, twist=8, look=-6, lean=13, nod=11, rh=(-1.0, 5.0, 9.8), way=(0, -14), grip=7.2, span=.05, face='grit', wind=(-.5, 0, .1), flap=.7, seen=see(f, *moved(LOW, 0, .4, along=.6)), lf=(-1.4, -3.2, 0, 12, -10), rf=(-8.8, 3.4, 0, 0, 40)),
        Pose(**g, at=i, twist=12, look=-9, lean=9, nod=8, rh=(3.0, 3.8, 10.4), way=(0, -20), grip=2.7, span=1, face='firm', seen=see(i, *LOW), lf=(1.2, -3.0, 0, 0, -8), rf=(-4.8, 3.2, 0, 0, 40)),
    ]


def hop(kit):
    """The Smoke Hop: he claps something on the ground (0), it goes off under him (1, 2), and he comes down on three points, well away from it (3), and up (4)."""
    g = dict(kit=kit)
    a, b, c, d, e = (.6, 0, -4.4), (2.4, 0, 3.6), (3.2, 0, 4.8), (-.8, 0, -5.0), (-.2, 0, -2.0)
    held = (-8.8, 11.4, 158, -3.0), (-8.4, 10.8, 164, -5.0), (-3.4, 12.8, 168, -5.6), (8.6, 9.4, -6, -4.2), (9.4, 11.8, 12, -1.0), (8.6, 14.4, 16, 3.4), (4.4, 14.4, 12, 4.6), (-9.4, 11.6, 150, 1.4)
    return [
        Pose(**g, at=a, twist=16, look=-12, lean=28, nod=10, face='grit', arrow='string', rh=(-1.8, 7.6, 9.4), way=(150, 10), lh=(6.6, -3.2, 3.4), wind=(-.2, 0, .5), seen=see((a[0], 0, -2.4), *held), rf=(-4.4, 3.0, 0, -36, 14), lf=(3.4, -3.2, 0, 0, -10)),
        Pose(**g, at=b, twist=6, look=-5, lean=36, nod=7, face='shout', arrow='string', rh=(-2.4, 7.8, 17.0), way=(150, 10), lh=(8.0, -6.4, 17.6), wind=(-1, 0, -.35), flap=1.9, seen=see(b, *held), rf=(-7.4, 3.0, 6.2, -66, 8), lf=(-4.2, -3.0, 8.4, -50, -8)),
        Pose(**g, at=c, twist=2, look=-2, lean=24, nod=6, face='shout', arrow='string', flow=.35, rh=(-1.0, 8.2, 18.4), way=(140, 20), lh=(6.6, -7.6, 18.0), wind=(-.9, 0, -.1), flap=1.6, seen=see(c, *moved(held, 0, 1.0, 8)), rf=(1.8, 3.0, 6.6, -26, 8), lf=(5.6, -3.0, 8.2, -10, -8)),
        Pose(**g, at=d, twist=20, look=-15, lean=26, nod=2, face='grit', arrow='string', rh=(-3.4, 9.2, 10.6), way=(130, 24), lh=(6.4, -4.8, 1.8), wind=(-.6, 0, .4), flap=.7, seen=see((d[0], 0, -3.0), *moved(held, 0, 1.6, 12)), lf=(5.0, -3.6, 0, 0, -12), rf=(-7.6, 3.6, 0, -28, 30)),
        Pose(**g, at=e, twist=12, look=-9, lean=9, nod=5, face='firm', arrow='string', rh=(3.0, 5.4, 9.8), way=(10, 0), lh=(4.0, -6.0, 9.8), wind=(.2, 0, -.4), seen=see((e[0], 0, -1.2), *HIP), rf=(-3.0, 3.4, 0, 0, 30), lf=(3.0, -3.2, 0, 0, -12)),
    ]


BLOWS = bolt, thrust, scatter


def struck(got):
    """As he is hit, and as he falls: the crossbow flies out at his right side."""
    a = (-10.4, 14.0, 150, -3.0), (-9.6, 12.8, 158, -5.0), (-6.4, 13.4, 160, -5.6), (10.0, 12.4, 14, -3.6), (10.4, 14.0, 30, -.5), (9.8, 15.4, 30, 4.2), (7.8, 14.6, 24, 4.4), (-9.4, 15.6, 142, .8)
    b = (-10.2, 11.6, 168, -3.0), (-8.8, 10.8, 172, -5.0), (-5.0, 11.2, 172, -5.6), (9.8, 10.4, -4, -3.6), (10.2, 11.8, 12, -.5), (8.8, 13.4, 12, 4.2), (6.4, 12.6, 8, 4.4), (-9.4, 13.2, 162, .8)
    low = (-9.4, 9.2, 156, -3.0), (-8.8, 8.4, 164, -5.0), (-6.4, 9.0, 164, -5.6), (9.2, 8.4, 10, -3.6), (9.4, 9.6, 22, -.5), (9.2, 10.8, 22, 4.2), (7.6, 10.4, 16, 4.4), (-8.8, 11.0, 150, .8)
    down = (-9.4, 7.0, 170, -3.0), (-8.8, 6.4, 176, -5.0), (-6.8, 6.8, 174, -5.6), (9.2, 6.4, 0, -3.6), (9.4, 7.4, 8, -.5), (9.2, 8.6, 8, 4.2), (7.8, 8.2, 6, 4.4), (-8.8, 8.8, 168, .8)
    for name, holds in {'hurt': (a, b, low), 'death': (a, low, moved(low, 0, -.6, -8), down)}.items():
        for p, spots in zip(got[name], holds):
            mine = see(p.at, *spots)
            p.arrow, p.span = None, 0.0
            p.seen = {v: {**{k: w for k, w in p.seen.get(v, {}).items() if k == 'turn'}, **mine[v]} for v in VIEWS}
    for p, (x, hop_, deg) in zip(got['death'][4:], ((3.4, 2.6, 27), (4.8, .9, -5), (5.0, 0, 6))):
        p.arrow, p.span = None, 0.0
        p.seen = {v: {**w, 'dropped': (-x, -3.0, hop_, 180 - deg) if math.cos(math.radians(w['dropped'][3])) > 0 else (x, -3.0, hop_, deg)} if 'dropped' in w else w for v, w in p.seen.items()}
    for p in got['hurt'][3:]:
        p.arrow, p.seen = 'string', see((p.at[0] * .5, 0, p.at[2] * .5), *HIP)


# ---- in the Forge Titan (handdrawn/titan.py), where he stands at two levers and is seen from the waist up
# where his fists are in each drawing, from between his feet (ahead, to his right, up); None: not at a lever
LEVERS = {0: ((6.8, 6.4, 13.4), (6.8, -6.4, 13.4)), 1: ((6.8, 6.4, 13.4), (6.8, -6.4, 13.4)), 2: ((9.4, 6.0, 12.6), (4.0, -6.4, 13.6)), 3: ((4.0, 6.4, 13.6), (9.4, -6.0, 12.6)), 4: ((3.6, 6.6, 13.8), (3.6, -6.6, 13.8)),
          5: ((9.6, 5.8, 11.6), (9.6, -5.8, 11.6)), 6: ((6.4, 6.2, 14.4), (6.4, -6.2, 14.4)), 7: ((7.2, 6.4, 13.2), None), 8: ((6.6, 6.4, 13.6), None), 9: ((6.0, 6.4, 13.2), None)}


def drives():
    """0, 1: he breathes; 2: his right lever forward, his left one back; 3: the other way round; 4: both back, and up he looks; 5: both down, all of him on them; 6: thrown back; 7: he pulls the cord of its
    whistle; 8: he shoots up out of the hole, a fist in the air; 9: what is it doing now?"""
    back = {'side-left': {'lh': (-7.0, -7.6, 21.6)}}          # (from that side his fist would be over his cheek)
    how = [dict(lean=6, nod=2), dict(lean=6, nod=2, lift=1), dict(lean=14, twist=-16, look=5, nod=4, face='firm'), dict(lean=14, twist=16, look=-5, nod=4, face='firm'), dict(lean=-9, nod=-9, at=(-.6, 0, .4), face='grit', wind=(-2.0, 0, 0)),
           dict(lean=27, nod=5, at=(1.6, 0, -.8), face='shout', wind=(-3.2, 0, .7)), dict(lean=-7, nod=-5, at=(-.8, 0, .6), face='grit', wind=(-3.4, 0, 1.6)), dict(lean=4, tilt=-3, nod=-3, lh=(1.6, -11.6, 22.4), stretch=1.25, face='shout', seen=back),
           dict(lean=-3, nod=-6, at=(0, 0, 2.4), rf=(-1.4, 3, 2.4, -20, 14), lf=(1.4, -3, 2.4, -20, -14), lh=(1.6, -11.0, 25.4), stretch=1.3, face='shout', wind=(-1.0, 0, 3.0), seen=back), dict(lean=-2, tilt=-8, cock=-7, nod=2, look=-14, lh=(-.4, -12.6, 15.6), stretch=1.15, face='oh')]
    return [Pose(kit='crossbow', gone=('blade', 'lantern'), **{'rh': LEVERS[i][0], 'lh': LEVERS[i][1], 'rf': (-1.4, 3.0, 0, 0, 14), 'lf': (1.4, -3.0, 0, 0, -14), 'flow': i / 10, **kw}) for i, kw in enumerate(how)]
