"""How Lio fights before he has a class: nobody has shown him yet. He stands with the wrong foot ahead ("Your stance is wrong. Left foot forward."), the sword up beside him as the knights in picture
books have it, his other arm out against its weight, and he runs with it like that, too. Whatever he strikes, all of him goes along: the first swing leaves him on one leg, the second takes him once round himself, and for the third he jumps, and the
sword stays in the ground. Poses as in poses.py; where the sword is, is set for each view in its picture (see), or it would stand in his face."""
import math

from .mage import see
from .skeleton import Pose

SIDES = 'down', 'down_side', 'side', 'up_side', 'up', 'up_side_left', 'side_left', 'down_side_left'
# (x, y, degrees, how far from us, how far its point is turned away): his right fist, from his hips
# as the knights in the pictures hold it
UP = (-9.4, 11.6, 105), (-9.0, 10.4, 108, -5.0), (7.6, 11.4, 62, -4.4), (9.0, 11.2, 68, -3.6), (9.4, 12.4, 74), (9.6, 13.2, 70), (-7.6, 13.2, 117, 3.2), (-9.0, 11.8, 108, .5)
# up over his right shoulder and behind it
BACK = (-10.2, 15.4, 140), (-9.6, 13.6, 158), (-9.0, 14.8, 160, -7.4), (10.6, 10.4, 6), (10.8, 13.4, 34), (9.8, 16.0, 42), (9.6, 16.4, 26), (-9.2, 17.0, 112)
# as high as he gets it, for a blow from above
HIGH = (-10.0, 19.4, 112), (-9.8, 18.2, 122), (-8.8, 18.4, 136, -6.6), (10.0, 18.0, 62), (10.0, 19.0, 72), (11.0, 19.0, 58), (9.2, 19.0, 44), (-9.8, 19.0, 100)
# before him, its point in the ground
STUCK = (-5.2, 7.6, -97, -8.0, -.45), (6.4, 7.0, -50, -8.0, -.3), (9.6, 8.6, -48, -4.4), (9.0, 11.0, -8, -.4, .3), (7.6, 10.8, 8, 4.0, .45), (-6.6, 11.6, 176, 6.0, .3), (-9.4, 9.8, 226, 2.6), (-7.2, 8.4, 236, -3.2, -.3)


def moved(spots, dx=0.0, dy=0.0, deg=0.0):
    """The same holds, all of them moved: dx: the way it stands out from him; deg: its point goes out and down."""
    out = []
    for x, y, a, *more in spots:
        o = 1 if x > 0 else -1
        out.append((x + dx * o, y + dy, a - deg * (1 if math.cos(math.radians(a)) > 0 else -1), *more))
    return out


WRONG = dict(rf=(1.9, 2.5, 0, 0, 4), lf=(-1.7, -2.5, 0, 0, -6))                                # the wrong foot ahead, and his knees together


SINKS = 0, 0, 1, 2, 4, 5, 7, 8, 9, -4                 # degrees: idle, drawing by drawing


def stand(up=0, i=0):
    """Chin up, his other arm out against its weight. The sword is heavier than it looks in the pictures: its point sinks, and he hitches it up."""
    return dict(rh=(3.4, 7.8, 11.6), way=(70, 62), lh=(1.6, -8.2, 10.6 + .6 * up + .06 * SINKS[i]), nod=0, seen=see((0, 0, .6 * up - .08 * SINKS[i]), *moved(UP, 0, 0, SINKS[i])), **WRONG)


def carried(s, bob):
    """He runs with it up before him, like a torch, and his left arm does what his legs do."""
    return dict(rh=(4.0 - 2.4 * s, 7.4, 11.0 + bob), way=(40, 56 - 6 * s), lh=(3.0 + 4.6 * s, -5.8, 11.4 + bob + abs(s)),
                seen=see((.6, 0, bob), (-9.0, 11.0, 116 + 6 * s), (-8.8 + .8 * s, 10.0, 122 + 7 * s, -5.0), (8.4 - .8 * s, 10.6, 54 - 5 * s, -5.0), (9.0 - .8 * s, 10.8, 58 - 7 * s, -3.6),
                         (9.0, 11.8, 64 - 6 * s), (9.0 - .6 * s, 13.0, 58 - 7 * s, 4.2), (-8.4 + .8 * s, 12.4, 126 + 5 * s, 3.4), (-8.8 + .6 * s, 11.4, 118 + 7 * s, .5)))


def swing(kit):
    """The first: from as far behind his shoulder as it goes. It takes his arm along, and his arm takes him: he ends on one leg."""
    g = dict(kit=kit)
    a, b, c, d, e, f, h, i = (-.4, .2, -.4), (-1.8, .6, -1.2), (-2.6, .8, -1.8), (3.4, .2, -.8), (5.6, -.6, -1.4), (6.4, -1.0, -1.0), (5.6, -.8, -1.0), (2.6, -.2, -.6)
    one = lambda x, z, up: dict(rf=(6.4, 1.2, 0, 0, 10), lf=(x, -2.6, z, up, -20))             # his right foot has it all, the left one is up behind him
    late = {'side': dict(way=(-26, -14)), 'down-side': dict(way=(-76, -12))}
    back = lambda at, *spot: {'up-side': dict(see(at, up_side=spot)['up-side'], lh=(5.4, -6.0, 13.0), wind=(-.2, .5, -.2))}   # from there he hides most of it: out to the left with it, and his left arm out of its way
    return [
        Pose(**g, at=a, twist=20, look=-14, lean=1, rh=(-1.6, 8.8, 14.0), way=(120, 40), lh=(4.6, -5.6, 12.0), face='firm', seen=see(a, *moved(UP, .4, 1.6, 18)), **WRONG),
        Pose(**g, at=b, twist=46, look=-36, lean=-6, tilt=6, rh=(-4.6, 9.4, 16.2), way=(150, 34), lh=(7.6, -4.2, 14.6), face='grit', wind=(.3, 0, -.2), seen=see(b, *BACK), rf=(3.0, 2.6, 2.2, 16, 6), lf=(-3.0, -2.8, 0, 0, -16)),
        Pose(**g, at=c, twist=58, look=-46, lean=-10, tilt=8, rh=(-5.8, 9.4, 16.6), way=(162, 28), lh=(8.2, -3.4, 15.6), face='grit', wind=(.3, 0, -.2), seen=see(c, *moved(BACK, .2, .4, 8)), rf=(4.4, 2.4, 3.4, 24, 6), lf=(-3.2, -2.8, 0, 0, -16)),
        Pose(**g, at=d, twist=4, look=-2, lean=16, rh=(9.8, 5.0, 14.6), way=(28, 2), lh=(-1.0, -8.4, 15.0), face='shout', wind=(-.8, 0, .4), flap=1.5, sweep=((172, 26), 17.6), seen={**see(d, down_side=(2.8, 9.0, -76, -8.0, -.25)), 'up-side-left': dict(rh=(11.2, 1.0, 13.4), way=(-30, -4)), 'up': dict(rh=(10.0, 8.2, 13.0), way=(32, -4))}, rf=(5.4, 2.0, .6, 8, 10), lf=(-3.6, -2.8, 0, -36, -14)),
        Pose(**g, at=e, twist=-52, look=40, lean=24, tilt=-6, rh=(9.6, -6.0, 11.4), way=(-64, -14), lh=(-3.6, -8.2, 17.0), face='shout', wind=(-.7, .5, .4), flap=1.3, sweep=((96, 14), 15.0), seen={**late, **back(e, -7.6, 12.0, 180, 2.4, .1)}, **one(-4.4, 3.4, -58)),
        Pose(**g, at=f, twist=-68, look=54, lean=28, tilt=-9, rh=(6.0, -8.6, 11.0), way=(-112, -12), lh=(-5.4, -6.6, 18.0), face='shout', wind=(-.3, .9, .2), flap=.8, sweep=((-34, -6), 11.4), seen={**late, **back(f, -7.4, 12.4, 190, 1.4), 'side': dict(way=(-34, -22), rh=(9.6, -6.6, 11.0))}, **one(-6.0, 5.8, -72)),
        Pose(**g, at=h, twist=-58, look=46, lean=22, tilt=6, rh=(6.0, -8.0, 11.4), way=(-104, -6), lh=(-4.0, -8.4, 16.4), face='oh', wind=(-.1, .4, -.3), flap=.4, seen={**late, **back(h, -7.2, 12.0, 186, 1.8), 'side': dict(way=(-32, -20), rh=(9.0, -6.2, 11.4))}, **one(-4.8, 4.6, -60)),
        Pose(**g, at=i, twist=-24, look=18, lean=8, rh=(7.0, -2.0, 11.4), way=(-40, -8), lh=(1.0, -7.6, 12.0), face='firm', seen={**see(i, up_side=(6.6, 11.2, 4, 1.0), up=(-6.0, 11.6, 186, 3.0)), 'side': dict(way=(-20, -20))}, rf=(4.6, 2.2, 0, 0, 8), lf=(-2.4, -2.8, 0, -10, -10)),
    ]


def whirl(kit):
    """The second, back again: he only wanted to come round to where he was, and the sword goes on. Once round himself, on one heel."""
    g = dict(kit=kit)
    out = dict(rh=(5.0, 8.2, 13.6), way=(62, 2), lh=(-1.6, -8.4, 13.8))                        # both arms out: so it stays up
    spin = dict(rf=(.4, .8, 0, 0, 10), lf=(-2.6, -3.8, 2.6, -30, -30), nod=2)
    return [
        Pose(**g, at=(1.6, -.4, -1.0), twist=-34, look=26, lean=10, rh=(5.4, -5.6, 10.6), way=(-96, -10), lh=(-1.4, -7.4, 11.0), face='firm', seen={'up-side': dict(way=(-134, -6), rh=(1.6, -7.4, 11.0), sure=True), 'side': dict(way=(-156, -16))}, rf=(4.6, 2.2, 0, 0, 8), lf=(-1.6, -2.8, 0, 0, -10)),
        Pose(**g, at=(.4, -.8, -2.4), twist=-54, look=43, lean=14, tilt=-6, rh=(2.4, -7.8, 10.2), way=(-136, -16), lh=(-4.0, -7.0, 10.6), face='grit', wind=(.1, -.3, -.3), seen={'down-side': dict(way=(-95, -18)), 'side': dict(way=(-160, -24), rh=(1.6, -7.6, 9.0))}, rf=(4.4, 2.2, 0, 0, 8), lf=(-2.0, -2.8, 0, 0, -10)),
        Pose(**g, at=(-.2, -1.0, -3.0), twist=-64, look=52, lean=16, tilt=-7, rh=(.8, -7.8, 10.0), way=(-152, -18), lh=(-4.6, -6.6, 10.4), face='grit', wind=(.1, -.3, -.3), seen={'down-side': dict(way=(-103, -18)), 'side': dict(way=(-164, -16))}, rf=(4.2, 2.2, 0, 0, 8), lf=(-2.2, -2.8, 0, 0, -10)),
        Pose(**g, at=(3.4, -.2, -.8), twist=10, look=-6, lean=10, turn=0, rh=(10.2, 3.4, 13.4), way=(10, 4), lh=(-2.0, -8.4, 13.8), face='shout', wind=(-.6, .4, .3), flap=1.4, sweep=((-152, -20), 11.6), seen={**see((3.4, -.2, -.8), down=(1.4, 8.8, -82, -9.0, -.3)), 'up-side-left': dict(rh=(11.2, 1.0, 13.0), way=(-30, -6)), 'up': dict(rh=(10.4, 6.4, 13.0), way=(38, 2))}, rf=(3.4, 1.6, 0, 0, 16), lf=(-2.6, -3.8, 1.2, -34, -24)),
        Pose(**g, at=(3.0, .6, 0), turn=128, tilt=6, face='shout', wind=(0, -1, .3), flap=1.7, sweep=((-60, 4), 13.4), seen={'down': dict(rh=(1.6, 9.8, 13.6), way=(100, 4)), 'up': dict(rh=(1.6, 9.8, 12.6), way=(104, -6))}, **out, **spin),
        Pose(**g, at=(2.6, .2, .4), turn=250, tilt=7, face='oh', wind=(0, -1, .3), flap=1.7, sweep=((-60, 4), 13.4), seen={'up-side': dict(rh=(-5.2, 9.0, 11.6), way=(118, -8)), 'side': dict(rh=(-1.6, 11.6, 12.0), way=(80, -8)), 'down-side-left': dict(rh=(1.6, 9.8, 12.6), way=(104, -6))}, **out, **spin),
        Pose(**g, at=(2.4, .6, -.6), turn=378, tilt=-8, face='oh', lean=-2, rh=(4.6, 8.6, 14.2), way=(66, 12), lh=(2.0, -8.6, 15.4), wind=(.4, -.6, .2), flap=.8, seen=see((2.4, .6, -.6), *moved(BACK, .4, -1.4, 26)), rf=(2.0, 2.4, 0, 0, 20), lf=(-1.0, -4.0, 2.4, 14, -26)),
        Pose(**g, at=(1.2, .2, -.8), tilt=4, look=-6, twist=10, rh=(3.6, 8.2, 12.2), way=(70, 40), lh=(2.0, -7.6, 12.4), face='blink', seen=see((1.2, .2, -.8), *moved(UP, .4, .4, 14)), rf=(2.4, 3.0, 0, 0, 14), lf=(-1.8, -3.4, 0, 0, -16)),
    ]


def chop(kit):
    """The third: he jumps, both feet at once, and comes down with all he has. Then it's stuck."""
    g = dict(kit=kit)
    a, b, c, d, e, f, h, i = (-1.2, 0, -3.4), (-.6, 0, 3.2), (1.2, 0, 4.8), (4.0, 0, 2.6), (5.4, 0, -4.6), (5.2, 0, -5.0), (2.6, 0, -3.6), (.8, 0, -1.0)
    knees = lambda z: dict(rf=(1.4, 3.0, z, -48, 14), lf=(2.6, -3.0, z + 1.4, -30, -12))
    flat = dict(rf=(5.0, 4.0, 0, 0, 22), lf=(-1.4, -4.0, 0, -20, -20))
    return [
        Pose(**g, at=a, lean=16, nod=8, twist=20, look=-14, rh=(-2.6, 9.0, 11.6), way=(140, 10), lh=(5.0, -5.4, 9.8), face='grit', wind=(0, 0, .4), seen=see(a, *moved(BACK, .2, .4, 6)), rf=(2.0, 3.0, 0, 0, 14), lf=(-1.8, -3.0, 0, 0, -12)),
        Pose(**g, at=b, lean=-6, nod=-4, twist=16, look=-12, rh=(-1.0, 9.0, 20.0), way=(150, 56), lh=(7.0, -5.0, 17.0), face='shout', wind=(-.2, 0, -.9), seen=see((b[0], 0, 1.4), *HIGH), **knees(3.0)),
        Pose(**g, at=c, lean=-10, nod=-4, twist=18, look=-14, rh=(-1.6, 9.0, 21.6), way=(158, 48), lh=(7.6, -4.6, 18.6), face='shout', wind=(-.3, 0, -.2), flap=.8, seen=see((c[0], 0, 2.8), *moved(HIGH, 0, 0, 10)), **knees(5.4)),
        Pose(**g, at=d, lean=22, nod=6, rh=(12.0, 5.0, 15.6), way=(8, 12), lh=(2.0, -8.0, 17.6), face='shout', wind=(-.3, 0, 1), flap=1.8, sweep=((158, 48), 21.0, 'over'), seen={**see(d, down_side=(8.4, 12.4, -16, -8.0, -.3)), 'down': dict(rh=(9.6, 8.6, 15.0), way=(62, 20)), 'up-side-left': dict(rh=(10.4, 2.0, 15.0), way=(-30, 6)), 'up': dict(rh=(10.0, 8.0, 14.4), way=(34, 6))}, rf=(4.4, 3.2, 2.8, -8, 16), lf=(.4, -3.2, 3.6, -30, -14)),
        Pose(**g, at=e, lean=36, nod=12, rh=(13.4, 1.6, 6.0), way=(0, -44), lh=(4.0, -8.0, 9.0), face='shout', wind=(-.2, 0, 1), flap=1.8, sweep=((8, 60), 17.0, 'over'), seen=see((e[0], 0, e[2] + 1.6), *STUCK), **flat),
        Pose(**g, at=f, lean=36, nod=14, rh=(13.4, 1.6, 6.0), way=(0, -44), lh=(4.4, -7.6, 8.2), face='grit', wind=(-.3, 0, .2), flap=1.3, seen=see((e[0], 0, e[2] + 1.6), *STUCK), **flat),
        Pose(**g, at=h, lean=-8, nod=6, rh=(10.8, 1.8, 7.6), way=(0, -44), lh=(9.4, -1.4, 8.2), face='grit', wind=(.3, 0, 0), seen=see((e[0], 0, e[2] + 2.4), *STUCK), rf=(5.4, 3.6, 0, 18, 20), lf=(-.6, -3.8, 0, 0, -20)),
        Pose(**g, at=i, lean=-12, nod=-2, tilt=5, rh=(4.4, 8.4, 13.6), way=(60, 40), lh=(5.0, -7.0, 14.0), face='oh', wind=(.6, 0, .2), flap=-.4, seen=see(i, *moved(UP, .4, 1.6, 22)), rf=(3.6, 2.8, 2.4, 26, 14), lf=(-2.6, -3.0, 0, 0, -14)),
    ]


def lift(kit):
    """There is a light in it, and he didn't know. Up with it, and he looks at it with his mouth open (0 to 3; while the attack is held he stays in 2 and 3); then down with it, and he goes after it (4 to 7)."""
    g = dict(kit=kit)
    up = dict(twist=16, look=20, lean=-6, nod=-10, tilt=4, lh=(5.6, -5.6, 15.4))
    base = dict(rf=(2.6, 2.8, 0, 0, 8), lf=(-2.8, -3.0, 0, 0, -12))
    a, b, c, c2, d, e, f, h = (-.4, 0, -2.0), (-.6, 0, .2), (-.8, 0, -.2), (-.8, 0, -.6), (4.4, 0, -1.0), (6.8, 0, -3.8), (6.4, 0, -3.4), (3.0, 0, -1.4)
    ahead = {'up': dict(way=(36, -10), rh=(11.0, 4.6, 9.6)), 'up-side-left': dict(way=(-16, -27), rh=(12.4, .6, 6.2)), 'down': dict(way=(0, -18))}
    long = lambda k: dict(rf=(-1.0 + 10.0 * k, 2.8, 0, 0, 10), lf=(-2.0 - 3.6 * k, -3.0, 0, -36 * k, -14))
    return [
        Pose(**g, at=a, lean=10, nod=8, twist=10, look=-6, rh=(4.0, 7.6, 9.6), way=(64, 50), lh=(4.6, -5.6, 9.6), face='firm', seen=see(a, *moved(UP, .2, .6, 6)), **base),
        Pose(**g, at=b, face='firm', rh=(-.4, 9.2, 18.0), way=(120, 60), wind=(0, 0, -.4), seen=see(b, *moved(HIGH, 0, -1.6, -8)), **up, **base),
        Pose(**g, at=c, face='oh', rh=(-.8, 9.4, 19.0), way=(120, 60), flow=.1, wind=(-.3, .2, .5), flap=.7, seen=see(c, *moved(HIGH, 0, 0, -10)), **up, **base),
        Pose(**g, at=c2, face='oh', rh=(-.8, 9.4, 18.8), way=(120, 60), flow=.6, wind=(-.3, .2, .7), flap=1.0, seen=see(c2, *moved(HIGH, 0, 0, -8)), **up, **base),
        Pose(**g, at=d, twist=0, look=0, lean=20, rh=(11.0, 8.0, 15.4), way=(10, 36), lh=(-1.0, -8.2, 15.0), face='shout', wind=(-.6, 0, .6), flap=1.4, sweep=((160, 58), 22.0, 'over'), seen={**see(d, side_left=(-11.4, 11.2, 162, 4.0)), 'down-side': dict(rh=(6.6, 10.6, 15.6), way=(40, 60)), 'down': dict(rh=(9.6, 9.4, 15.4), way=(62, 50)), 'up-side-left': dict(rh=(11.4, 1.0, 12.4), way=(-30, -2)), 'up': dict(rh=(9.6, 8.6, 14.0), way=(40, 26))}, **long(.7)),
        Pose(**g, at=e, twist=-14, look=10, lean=34, nod=10, rh=(12.4, .6, 8.2), way=(0, -30), lh=(-3.0, -7.8, 14.6), face='shout', wind=(-.4, 0, .9), flap=1.5, sweep=((4, 78), 18.0, 'over'), seen=ahead, **long(1.06)),
        Pose(**g, at=f, twist=-12, look=8, lean=30, nod=8, rh=(12.0, .8, 8.8), way=(0, -26), lh=(-2.0, -7.8, 13.4), face='grit', wind=(-.1, 0, .2), seen=ahead, **long(1.02)),
        Pose(**g, at=h, lean=12, rh=(7.0, 4.0, 10.4), way=(20, -26), lh=(1.6, -7.0, 11.4), face='firm', seen={'up': dict(way=(60, -20)), 'up-side-left': dict(way=(-10, -26))}, **long(.6)),
    ]


def leap(kit):
    """His Step: out of there, with both feet at once. 0: he ducks; 1, 2: his knees up, his arms anywhere; 3: he lands, and rows with his arms; 4: he stands, and nobody has seen it."""
    g = dict(kit=kit)
    a, b, c, d, e = (1.4, 0, -3.6), (2.6, 0, 2.4), (2.8, 0, 2.0), (-1.0, 0, -3.4), (-.2, 0, -.8)
    fly = dict(rf=(5.6, 3.8, 3.2, 30, 22), lf=(3.6, -4.0, 4.4, 16, -24), wind=(-1, 0, .1), flap=2.2)
    low = lambda spots, k: [(x, y - 1.6, 188 + k, *more) if n == 'side' else (x, y, a + 14, *more) if n == 'side_left' else (x, y, a, *more) for n, (x, y, a, *more) in zip(SIDES, spots)]
    return [
        Pose(**g, at=a, lean=24, nod=8, rh=(-1.0, 8.6, 9.4), way=(130, 10), lh=(-2.0, -7.4, 9.6), face='grit', wind=(-.6, 0, 0), flap=1.2, seen=see(a, *low(moved(BACK, .4, -2.4, 14), 4)), rf=(-3.6, 2.8, 0, -44, 10), lf=(-2.4, -2.8, 0, -44, -10)),
        Pose(**g, at=b, lean=12, nod=2, rh=(-1.0, 9.6, 16.0), way=(120, 22), lh=(-2.0, -9.0, 17.0), face='hurt', seen=see(b, *low(moved(BACK, .8, 1.0, 10), 2)), **fly),
        Pose(**g, at=c, lean=8, nod=2, rh=(-1.0, 9.8, 17.4), way=(120, 28), lh=(-2.0, -9.2, 18.2), face='hurt', flow=.35, seen=see(c, *low(moved(BACK, .8, 2.0, 4), 0)), **fly),
        Pose(**g, at=d, lean=-10, nod=6, tilt=6, rh=(2.0, 9.4, 14.0), way=(80, 30), lh=(4.6, -8.8, 14.6), face='oh', wind=(.4, 0, -.2), flap=-.5, seen=see(d, *moved(UP, 1.0, 2.0, 26)), rf=(3.4, 3.2, 0, 24, 14), lf=(-3.2, -3.4, 0, 0, -20)),
        Pose(**g, at=e, lean=2, nod=1, rh=(3.4, 8.0, 12.0), way=(70, 56), lh=(1.4, -6.0, 10.4), face='firm', wind=(.2, 0, -.4), seen=see(e, *moved(UP, .2, .4, 8)), **WRONG),
    ]


BLOWS = swing, whirl, chop
