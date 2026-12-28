"""How the Mage moves: the head of his staff goes first, and it always goes round in a bow, for what is in it has to be flung. He is light, and never still: he skips into a blow, his left hand points at whom he
means, and he lets the staff's own swing bring him back. Poses as in poses.py; how he holds the staff is set for each view in its picture (see), or from half of them it would be a stump, or a bar across his face."""
import math

from .skeleton import DEPTH, VIEWS, Pose, shown

TAU = math.tau
FAR = {'down': -1.0, 'down-side': -4.8, 'side': -5.2, 'up-side': -3.4, 'up': .5, 'up-side-left': 4.2, 'side-left': 4.0, 'down-side-left': 1.6}             # how far from us his right hand is, where nothing else is said
SIDES = 'down', 'down_side', 'side', 'up_side', 'up', 'up_side_left', 'side_left', 'down_side_left'


def see(at, *spots, **other):
    """How he holds the staff in each view's picture, in the order of SIDES: (x, y, degrees[, how far from us[, how far its head is turned away]]), his fist, from where his hips have come to (at)."""
    out = {}
    for n, v in {**dict(zip(SIDES, spots)), **other}.items():
        name = n.replace('_', '-')
        x, y, deg, d, away = (*v, *(FAR[name], 0.0)[len(v) - 3:])
        c, s = math.cos(math.radians(VIEWS[name])), math.sin(math.radians(VIEWS[name]))
        far = at[0] * s - at[1] * c
        out[name] = shown(name, x + at[0] * c + at[1] * s, y + at[2] + DEPTH * far, d + far, deg, away)
    return out


def turned(spots, deg):
    """The same holds, the staff swung on: + the way of the first blow, - back. (From his right side he throws it over; from behind his head is in the way, and towards us there is the ground.)"""
    k = {'side': -1, 'up': .35, 'down_side_left': .55, 'down': .8}
    return [(x, y, a + k.get(n, 1) * deg, *more) for n, (x, y, a, *more) in zip(SIDES, spots)]


# at his side, its foot on the ground beside his: he leans on it
PLANTED = (-8.8, 11.8, 110), (-8.6, 10.6, 112, -5.0), (7.4, 11.2, 65, -4.4), (8.6, 11.4, 68, -3.6), (8.8, 12.4, 70), (9.0, 13.4, 70), (-6.8, 13.4, 115, 3.2), (-8.4, 12.0, 112, .5)
# the same as he bends down over it: its head further from his
LEANT = (-9.9, 11.0, 118), (-9.6, 9.8, 120, -5.0), (11.6, 10.4, 57, -4.4), (10.4, 10.8, 57, -3.4), (9.9, 11.6, 62), (10.1, 12.6, 62), (-11.0, 12.6, 125, 3.2), (-10.4, 11.4, 122, .5)
# drawn back on his right, its head behind him: from there he flings
BACK = (-10.2, 14.4, 142), (-9.6, 12.6, 164), (-9.2, 13.4, 146), (10.6, 9.4, -26), (10.8, 11.4, 12), (9.6, 15.0, 32), (9.4, 15.4, 36), (-9.2, 16.4, 108)
# flung out at whom he means
OUT = (-5.0, 11.6, -88, -6.5, -.94), (4.4, 10.2, -40, -6.8, -.5), (7.4, 12.2, 3, -4.6), (9.0, 13.4, 41, -1.0), (9.8, 15.0, 77, 3.5), (-7.6, 15.0, 147, 6.0), (-7.6, 13.6, 177, 2.0), (-7.6, 11.8, 219, -3.6, -.62)
# drawn back on his left, round him
LEFT = (5.4, 9.6, 14, -5.0), (6.2, 11.4, 34, -5.2), (2.8, 11.4, 194, 4.4, .1), (-3.0, 14.6, 152, 5.4), (-4.4, 13.6, 162, 5.0), (-7.2, 12.6, 202, -.6, -.3), (-2.8, 10.0, -12, -4.6), (4.2, 9.6, -10, -5.4)


def feet(k):
    """A skip into it with his right foot, k: how far it has come."""
    return dict(rf=(-2.6 + 10.0 * k, 3.0, 2.6 * math.sin(math.pi * min(1, k)), 16 * math.sin(math.pi * min(1, k)), 14), lf=(1.6 - 4.4 * k, -3.0, 0, -36 * k, -12))


def other_feet(k):
    """The same with his left foot."""
    return dict(lf=(-3.0 + 10.2 * k, -3.0, 2.6 * math.sin(math.pi * min(1, k)), 16 * math.sin(math.pi * min(1, k)), -10), rf=(5.2 - 8.8 * k, 3.2, 0, -34 * k, 18))


def stand(up=0):
    """At ease: he leans on it a little, and it stands where it stands, however he breathes."""
    return dict(rh=(2.0, 8.6, 12.0), way=(70, 66), lh=(2.6, -6.2, 10.6 + .6 * up), rf=(-1.4, 3.2, 0, 0, 24), lf=(2.0, -3.0, 0, 0, -12), seen=see((0, 0, 0), *PLANTED))


def carried(s, bob):
    """On the run he has it by its middle: its head goes before him, and it swings against his stride."""
    y = lambda v: v + bob
    return dict(rh=(3.2 - 2.4 * s, 7.4, 10.4 + bob), way=(20, 24 - 6 * s), slide=3.0, lh=(3.0 + 4.2 * s, -5.8, 11.4 + bob),
                seen=see((0, 0, 0), (-8.6, y(10.8), 113 + 6 * s), (-8.4 + .8 * s, y(9.8), 122 + 7 * s), (4.8 - 2.2 * s, y(10.0), 20 - 6 * s, -5.6), (8.6 - .8 * s, y(10.6), 57 - 7 * s),
                         (8.6, y(11.6), 67 - 6 * s), (8.6 - .6 * s, y(13.2), 57 - 7 * s), (-4.8 + 2.2 * s, y(12.2), 160 + 6 * s, 4.8), (-8.0 + .6 * s, y(11.4), 119 + 7 * s)))


def fling(kit):
    """The first: from behind his right shoulder, round, and out; the bolt flies on from where the staff's head stops."""
    g = dict(kit=kit)
    a, b, c, d, e, f = (-.6, .2, -.8), (-1.8, .5, -1.6), (-2.4, .7, -2.2), (3.2, 0, -1.2), (4.4, -.3, -2.4), (4.0, -.3, -2.0)
    return [
        Pose(**g, at=a, twist=20, look=-14, lean=1, rh=(-2.0, 8.6, 12.6), way=(120, 34), lh=(5.0, -5.0, 12.4), face='firm', seen=see(a, (-9.4, 12.8, 120), (-9.2, 11.8, 138), (-7.6, 12.6, 124, -5.6), (9.8, 10.4, 18), (10.0, 11.8, 40), (9.4, 14.2, 50), (7.8, 14.6, 56), (-9.0, 14.4, 110)), **feet(0)),
        Pose(**g, at=b, twist=42, look=-32, lean=-4, tilt=4, rh=(-4.4, 9.4, 15.6), way=(150, 34), lh=(7.6, -4.0, 14.0), face='firm', wind=(.2, 0, -.2), seen=see(b, *BACK), **feet(0)),
        Pose(**g, at=c, twist=52, look=-40, lean=-7, tilt=6, rh=(-5.4, 9.4, 15.8), way=(160, 28), lh=(8.2, -3.4, 14.4), face='grit', glow=.6, wind=(.2, 0, -.2), seen=see(c, *turned(BACK, 9)), **feet(.08)),
        Pose(**g, at=d, twist=-14, look=12, lean=15, rh=(9.0, 3.8, 13.6), way=(0, 2), lh=(1.4, -7.4, 12.4), face='shout', glow=1.0, wind=(-.7, 0, .3), flap=1.3, sweep=((160, 28), 17.0, 'over'), seen=see(d, *OUT), **feet(.72)),
        Pose(**g, at=e, twist=-36, look=30, lean=20, tilt=-3, rh=(11.6, .4, 11.0), way=(-14, -10), lh=(-1.8, -8.0, 12.6), face='shout', glow=.5, wind=(-.5, .3, .4), flap=1.1, slide=2.0, sweep=((0, 2), 15.0), seen=see(e, *turned(OUT, 17)), **feet(1)),
        Pose(**g, at=e, twist=-42, look=35, lean=20, tilt=-4, rh=(11.0, -.6, 10.6), way=(-22, -14), lh=(-2.4, -8.0, 12.2), face='shout', wind=(-.2, .5, .2), flap=.6, slide=1.2, seen=see(e, *turned(OUT, 25)), **feet(1)),
        Pose(**g, at=f, twist=-34, look=28, lean=15, tilt=-3, rh=(10.6, .4, 10.8), way=(-16, -6), lh=(-1.0, -7.8, 11.4), face='grit', wind=(-.1, .3, -.3), slide=1.0, seen=see(f, *turned(OUT, 18)), **feet(1)),
        Pose(**g, at=(2.4, 0, -1.2), twist=-16, look=13, lean=8, rh=(7.0, 3.0, 11.0), way=(0, 14), lh=(1.4, -6.8, 11.0), face='firm', seen=see((2.4, 0, -1.2), *turned(OUT, 8)), **feet(.6)),
    ]


def fan(kit):
    """The second, back again: round his left side, and level across; what is in it goes off to three sides."""
    g = dict(kit=kit)
    a, b, c, d, e, f = (1.6, -.2, -1.0), (.2, -.6, -2.2), (-.4, -.8, -2.8), (4.0, 0, -1.0), (5.4, .4, -.6), (4.8, .4, -.8)
    half = (1.0, 9.4, -40, -6.8, -.5), (6.4, 10.4, -4, -6.6), (5.6, 11.4, -34, -3.0, -.2), (-2.4, 14.8, 140, 5.4), (-3.4, 14.0, 150, 5.2), (-8.0, 13.0, 180, 3.0), (-6.6, 9.4, -40, -4.4, -.4), (.6, 9.0, -44, -6.0, -.5)
    return [
        Pose(**g, at=a, twist=-34, look=26, lean=10, rh=(7.0, -2.6, 10.4), way=(-70, -10), lh=(-1.0, -7.6, 11.0), face='firm', seen=see(a, *half), **other_feet(0)),
        Pose(**g, at=b, twist=-50, look=40, lean=12, tilt=-5, rh=(3.6, -5.6, 10.6), way=(-120, -10), lh=(-3.0, -7.2, 10.4), face='firm', wind=(.1, -.3, -.3), seen=see(b, *LEFT), **other_feet(0)),
        Pose(**g, at=c, twist=-60, look=49, lean=14, tilt=-6, rh=(2.4, -6.2, 10.4), way=(-134, -12), lh=(-3.8, -7.0, 10.2), face='grit', glow=.6, wind=(.1, -.3, -.3), seen=see(c, *turned(LEFT, 8)), **other_feet(.08)),
        Pose(**g, at=d, twist=-8, look=6, lean=12, rh=(9.6, 1.6, 12.6), way=(0, 4), lh=(1.0, -7.6, 12.4), face='shout', glow=1.0, wind=(-.7, 0, .3), flap=1.3, sweep=((-134, -12), 16.0), seen=see(d, *OUT), **other_feet(.72)),
        Pose(**g, at=e, twist=34, look=-26, lean=4, tilt=5, rh=(8.0, 7.4, 14.6), way=(48, 12), lh=(4.6, -6.6, 13.0), face='shout', glow=.5, wind=(-.6, -.5, .3), flap=1.1, sweep=((0, 4), 16.0), seen=see(e, (-8.4, 10.4, 218, -4.6, -.3), (-3.4, 11.0, -94, -6.6, -.94), (8.6, 13.6, 40, -4.8), (6.0, 11.0, -2, -2.4), (10.6, 12.8, 34, 2.0), (8.6, 16.2, 64, 5.4), (-8.4, 15.0, 141, 3.2), (-8.6, 12.8, 176, 2.6, -.35)), **other_feet(1)),
        Pose(**g, at=e, twist=44, look=-35, lean=1, tilt=6, rh=(6.4, 8.4, 15.4), way=(64, 18), lh=(5.6, -6.0, 13.6), face='shout', wind=(-.2, -.8, .2), flap=.6, seen=see(e, (-9.4, 11.0, 206, -3.6), (-6.0, 10.6, -118, -6.4, -.85), (8.6, 14.6, 48, -4.8), (6.4, 10.2, -16, -2.8), (10.8, 12.2, 20, 1.4), (9.2, 15.6, 54, 5.0), (-8.6, 15.4, 134, 3.2), (-9.0, 14.4, 160, 3.0, -.35)), **other_feet(1)),
        Pose(**g, at=f, twist=36, look=-28, lean=3, tilt=5, rh=(6.8, 8.2, 14.2), way=(58, 14), lh=(4.8, -6.4, 12.4), face='grit', wind=(0, -.4, -.3), seen=see(f, (-9.2, 10.8, 211, -3.6), (-5.4, 10.8, -110, -6.4, -.85), (8.6, 14.0, 45, -4.8), (6.2, 10.4, -8, -2.8), (10.8, 12.4, 28, 1.4), (9.0, 15.4, 58, 5.0), (-8.6, 15.0, 137, 3.2), (-9.0, 13.8, 166, 3.0, -.35)), **other_feet(1)),
        Pose(**g, at=(2.4, .2, -.8), twist=18, look=-14, lean=4, rh=(4.6, 7.8, 11.6), way=(40, 24), lh=(3.6, -6.4, 11.4), face='firm', seen=see((2.4, .2, -.8), (-9.0, 11.2, 164, -2.6), (-7.8, 10.4, 200, -5.8), (8.4, 12.0, 54, -4.6), (9.6, 11.0, 32, -3.0), (10.0, 12.4, 48, 1.0), (8.8, 14.6, 64, 4.8), (-7.4, 14.0, 126, 3.2), (-9.0, 12.8, 134, .8)), **other_feet(.6)),
    ]


def stamp(kit):
    """The third: he skips up with it and comes down on its foot with all he has; his left hand says where the ground shall open."""
    g = dict(kit=kit)
    a, b, c, d, e, f = (-.4, 0, -3.0), (-.4, 0, 2.2), (0, 0, 4.4), (.8, 0, 1.6), (1.2, 0, -4.4), (1.2, 0, -5.0)
    up = (-10.0, 19.8, 101), (-9.8, 18.2, 103, -4.0), (9.6, 18.2, 74, -4.2), (10.0, 18.4, 74, -2.6), (10.0, 20.2, 78), (11.2, 19.6, 68), (-9.6, 19.6, 105, 3.0), (-9.8, 19.8, 103, .8)
    wide = dict(rf=(3.6, 4.4, 0, 0, 30), lf=(-2.6, -4.4, 0, -14, -26))
    return [
        Pose(**g, at=a, lean=13, nod=6, rh=(4.0, 7.8, 9.0), way=(50, 62), lh=(1.0, -6.8, 8.4), face='firm', seen=see((-.4, 0, -1.6), *LEANT), rf=(-1.6, 3.4, 0, 0, 26), lf=(2.4, -3.2, 0, 0, -14)),
        Pose(**g, at=b, lean=-5, nod=-2, rh=(4.0, 7.8, 19.6), way=(50, 72), lh=(6.6, -5.0, 17.4), face='grit', glow=.4, wind=(0, 0, -.7), seen=see((b[0], 0, 1.0), *up), rf=(-1.0, 3.0, 1.2, -44, 16), lf=(3.2, -2.8, 2.6, -20, -8)),
        Pose(**g, at=c, lean=-7, nod=-2, tilt=3, rh=(4.0, 7.8, 21.0), way=(50, 72), lh=(7.6, -4.4, 20.4), face='shout', glow=.8, wind=(0, 0, -.3), flap=.8, seen=see((c[0], 0, 3.4), *up), rf=(-1.8, 3.2, 5.4, -56, 16), lf=(3.8, -2.8, 6.2, -26, -8)),
        Pose(**g, at=d, lean=5, nod=4, rh=(5.0, 7.8, 14.6), way=(50, 64), lh=(9.0, -4.0, 14.0), face='shout', glow=1.0, wind=(0, 0, 1), flap=1.6, sweep=((0, 0), 0), seen=see((d[0], 0, 1.4), *PLANTED), rf=(1.4, 3.8, 1.8, -20, 24), lf=(.6, -3.6, 2.4, -18, -18)),
        Pose(**g, at=e, lean=15, nod=8, rh=(6.0, 7.8, 10.6), way=(50, 64), lh=(9.2, -4.2, 9.2), face='shout', glow=1.0, wind=(0, 0, 1), flap=1.8, seen=see((0, 0, 0), *LEANT), **wide),
        Pose(**g, at=f, lean=17, nod=10, rh=(6.0, 7.8, 10.2), way=(50, 62), lh=(9.4, -4.2, 8.4), face='shout', glow=.6, wind=(0, 0, .6), flap=.9, seen=see((0, 0, -.5), *LEANT), **wide),
        Pose(**g, at=(1.0, 0, -4.0), lean=13, nod=7, rh=(5.6, 7.8, 10.4), way=(50, 64), lh=(8.0, -5.0, 8.6), face='grit', wind=(0, 0, -.3), seen=see((0, 0, 0), *LEANT), **wide),
        Pose(**g, at=(.4, 0, -1.8), lean=7, nod=4, rh=(4.0, 8.0, 11.0), way=(56, 66), lh=(4.6, -6.0, 9.6), face='firm', seen=see((.2, 0, 0), *PLANTED), rf=(.6, 3.8, 0, 0, 26), lf=(0, -3.6, 0, 0, -18)),
    ]


def call(kit):
    """He calls it down: the staff up as high as he can get it, and its head takes what comes (0 to 3; while the attack is held he stays in 2 and 3); then he throws all of it, and himself after it (4 to 7)."""
    g = dict(kit=kit)
    high = (-9.8, 18.6, 104), (-9.8, 16.6, 108), (-9.6, 14.6, 110, -5.4), (10.0, 15.2, 68), (9.8, 18.4, 76), (11.2, 18.0, 65), (9.4, 17.0, 70), (-9.6, 18.8, 107)
    up = dict(twist=26, look=-20, lean=-7, tilt=7, nod=-3, lh=(8.0, -4.0, 14.6), rh=(-3.4, 9.2, 19.0), way=(120, 62))
    base = dict(rf=(-4.0, 3.8, 0, 0, 28), lf=(3.6, -3.4, 0, 0, -12))
    a, b, c, d, e, f = (-.4, 0, -2.6), (-.8, 0, .2), (-1.2, .1, -.8), (4.4, 0, -1.2), (5.6, -.3, -3.0), (5.0, -.3, -2.6)
    far = [(x, y + (2.6 if n in ('down', 'down_side', 'down_side_left') else .8), deg, *m) for n, (x, y, deg, *m) in zip(SIDES, OUT)]
    c2 = (-1.2, .1, -1.3)
    return [
        Pose(**g, at=a, twist=10, look=-7, lean=12, rh=(3.0, 8.0, 9.4), way=(60, 56), lh=(5.0, -5.4, 9.8), face='grit', seen=see((-.2, 0, -1.4), *PLANTED), **base),
        Pose(**g, at=b, wind=(0, 0, -.4), face='grit', glow=.4, seen=see(b, *high), **up, **base),
        Pose(**g, at=c, flow=.1, wind=(-.3, .2, .7), flap=.9, face='firm', glow=.7, seen=see(c, *high), **up, **base),
        Pose(**g, at=c2, flow=.6, wind=(-.3, .2, .9), flap=1.2, face='firm', glow=1.0, seen=see(c2, *turned(high, 3)), **up, **base),
        Pose(**g, at=d, twist=-12, look=10, lean=18, rh=(10.4, 4.0, 13.4), way=(0, 3), lh=(-.6, -8.0, 13.4), face='shout', glow=1.0, wind=(-.8, 0, .4), flap=1.7, slide=2.0, sweep=((120, 62), 20.0, 'over'), seen=see(d, *OUT), **feet(.8)),
        Pose(**g, at=e, twist=-38, look=32, lean=27, tilt=-4, nod=6, rh=(14.4, .6, 10.2), way=(-6, 0), lh=(-3.4, -8.2, 13.8), face='shout', glow=.8, wind=(-.6, .3, .7), flap=1.6, slide=3.2, seen=see(e, *turned(far, 5)), rf=(9.6, 2.8, 0, 0, 12), lf=(-4.4, -3.0, 0, -44, -12)),
        Pose(**g, at=f, twist=-30, look=25, lean=20, tilt=-3, nod=3, rh=(12.6, .8, 11.4), way=(-4, 10), lh=(-2.6, -8.0, 12.6), face='grit', glow=.4, wind=(.4, .2, .3), flap=.4, slide=1.0, seen=see(f, *turned(far, -8)), rf=(9.4, 2.8, 0, 6, 12), lf=(-3.6, -3.0, 0, -34, -12)),
        Pose(**g, at=(3.0, 0, -1.6), twist=-14, look=11, lean=10, rh=(7.6, 3.0, 11.0), way=(0, 12), lh=(1.2, -6.8, 11.0), face='firm', seen=see((3.0, 0, -1.6), *turned(OUT, 6)), **feet(.65)),
    ]


def blink(kit):
    """The Blink: he pulls himself in round his staff (0), is a streak of lightning (1, 2), and comes out of it elsewhere, down low with the staff flung wide (3), and up (4)."""
    g = dict(kit=kit)
    a, b, c = (.8, 0, -4.2), (3.0, 0, -1.8), (-.6, 0, -4.6)
    fly = dict(face='grit', wind=(-1, 0, .08), flap=2.2, rh=(-3.0, 7.6, 11.6), way=(160, 6), lh=(-1.6, -8.2, 11.4), glow=1.0)
    trail = (-9.2, 11.6, 124), (-9.4, 11.2, 156), (-6.8, 11.4, 172), (8.8, 9.6, -20), (9.6, 11.6, -22, -1.0), (9.0, 13.8, 12), (7.6, 10.6, -7), (-8.4, 14.6, 98)
    return [
        Pose(**g, at=a, lean=24, nod=14, twist=8, face='grit', glow=.7, rh=(4.8, 6.4, 8.4), way=(40, 60), lh=(5.8, -2.6, 8.0), wind=(-.3, 0, .6), seen=see((.8, 0, -1.8), *LEANT), rf=(-3.8, 2.8, 0, -36, 10), lf=(3.6, -2.8, 0, 0, -8)),
        Pose(**g, at=b, lean=40, nod=9, rf=(-7.8, 2.8, 2.4, -68, 6), lf=(8.4, -2.8, 2.0, 12, -6), seen=see(b, *trail), **fly),
        Pose(**g, at=b, lean=38, nod=9, flow=.35, rf=(-8.2, 2.8, 2.8, -72, 6), lf=(7.8, -2.8, 2.6, 16, -6), seen=see(b, *trail), **fly),
        Pose(**g, at=c, lean=6, twist=26, look=-20, tilt=4, nod=4, face='firm', glow=.6, rh=(-3.2, 9.0, 10.0), way=(130, 10), lh=(6.2, -5.0, 7.4), wind=(.7, 0, .5), flap=-.7, seen=see(c, *turned(BACK, 6)), rf=(-4.8, 3.8, 0, 0, 24), lf=(4.8, -3.4, 0, 0, -12)),
        Pose(**g, at=(-.2, 0, -2.0), lean=6, twist=10, look=-8, nod=4, face='firm', rh=(2.0, 8.2, 10.6), way=(80, 50), lh=(4.2, -6.0, 10.0), wind=(.2, 0, -.4), seen=see((-.2, 0, -1.0), *PLANTED), rf=(-2.6, 3.4, 0, 0, 26), lf=(2.8, -3.2, 0, 0, -12)),
    ]


BLOWS = fling, fan, stamp


def struck(got):
    """As he is hit, and as he falls: the staff flies out at his right side."""
    a = (-10.8, 14.6, 146), (-9.8, 13.2, 160), (-8.6, 12.4, 154), (10.2, 13.0, 18), (10.8, 14.6, 32), (10.0, 15.8, 34), (9.0, 15.0, 26), (-9.6, 16.4, 140)
    b = (-10.6, 12.0, 166), (-8.4, 11.0, 178), (-6.4, 10.8, 170), (10.2, 10.6, -4), (10.8, 12.2, 12), (8.6, 13.6, 12), (7.2, 13.0, 8), (-9.8, 13.8, 162)
    low = (-9.8, 9.6, 150), (-9.2, 8.8, 160), (-8.4, 9.0, 160), (9.6, 8.6, 14), (9.8, 9.8, 26), (9.6, 11.0, 26), (8.6, 10.8, 20), (-9.2, 11.4, 148)
    knees = (-9.6, 9.4, 158), (-9.0, 8.6, 168), (-8.4, 8.8, 166), (9.4, 8.4, 8), (9.6, 9.6, 18), (9.4, 10.6, 18), (8.6, 10.4, 14), (-9.0, 11.0, 156)
    down = (-9.8, 7.2, 172), (-9.2, 6.6, 178), (-8.6, 6.8, 174), (9.6, 6.4, 0), (9.8, 7.4, 8), (9.6, 8.6, 8), (8.8, 8.2, 6), (-9.2, 8.8, 170)
    for name, holds in {'hurt': (a, b, low), 'death': (a, low, knees, down)}.items():
        for p, spots in zip(got[name], holds):
            mine = see(p.at, *spots)
            p.seen = {v: {**{k: w for k, w in p.seen.get(v, {}).items() if k == 'turn'}, **mine[v]} for v in VIEWS}
    for p, (x, hop, deg) in zip(got['death'][4:], ((3.0, 2.6, 27), (4.4, .9, -5), (4.6, 0, 6))):                       # and lies at his feet, its head out beside him
        p.seen = {v: {**w, 'dropped': (-x, -3.4, hop, 180 - deg) if math.cos(math.radians(w['dropped'][3])) > 0 else (x, -3.4, hop, deg)} if 'dropped' in w else w for v, w in p.seen.items()}
    for p in got['hurt'][3:]:
        p.seen = see((p.at[0] * .5, 0, p.at[2] * .5), *PLANTED)
