"""Lio's animations: 12 drawings a second for what he does by himself, quicker in a blow (its times are in moves.py). Each pose is set once, in his own frame, for all eight views. Each blow is drawn back first
(two drawings), smears once, goes past where it wanted to, and settles; the scarf, the capelet, his hair and the lantern come after him (Pose.before)."""
import copy
import json
import math
from pathlib import Path

from . import archer, artificer, assassin, breaker, mage, novice
from .skeleton import VIEWS, Pose, View, staged

TUCKED_FILE = Path(__file__).with_name('tucked.json')
HOLDS_FILE = Path(__file__).with_name('holds.json')                                           # how a view holds the sword where it would go through him, or seem to: {kit: {action: {view: {drawing: (f, r, z, to his right, up)}}}} (order.py)

TAU = math.tau
RUN_SPEED = 64                                      # px/s that the run is drawn for: a planted foot goes back as fast as he goes on


def ease(t):
    return t * t * (3 - 2 * t)


# how he stands, seen from where the sword would be hidden, or lie over his legs
REST = {'down-side': dict(way=(84, -36)), 'up': dict(way=(72, -34)), 'up-side-left': dict(way=(116, -34)), 'up-side': dict(way=(40, -34)), 'side-left': dict(way=(16, -34))}


OTHERS = {'sword': novice, 'heavy': breaker, 'daggers': assassin, 'bow': archer, 'staff': mage, 'crossbow': artificer}                         # the classes that move their own way: stand, carried, and their blows (BLOWS)


def idle(i, kit):
    up = (0, 0, 1, 1, 1, 1, 0, 0, 0, 0)
    head = up[i - 1]                                # his head comes after his chest
    hold = novice.stand(up[i - 2], i) if kit == 'sword' else OTHERS[kit].stand(up[i - 2]) if kit in OTHERS else dict(way=(24, -38 + 2 * up[i - 2]), shield=(-34, 4 + 2 * up[i], 0), seen=REST)
    return Pose(kit=kit, lift=up[i], rise=head - up[i], flow=i / 10, face='blink' if i == 8 else 'calm', rests=True, swing=3 * math.sin(TAU * i / 10), **hold)


STRIDE = 83 * RUN_SPEED / 1000                      # how far the ground goes by in one drawing
# a foot's way through the air, drawing by drawing, after it was planted for three: (f, z, toes up)
SWING = (-8.0, 3.6, -58), (-5.4, 5.4, -46), (.4, 5.2, -16), (5.4, 3.8, 8), (6.8, 1.5, 22)


def foot(i, side):
    k = (i - (0 if side > 0 else 4)) % 8
    r = side * 2.0
    if k < 3:
        return (STRIDE * (1 - k), r, 0.0 if k < 2 else .4, (10, 0, -34)[k], side * 6)
    f, z, up = SWING[k - 3]
    return (f, r, z, up, side * 6)


def run(i, kit):
    s = math.cos(TAU * i / 8)                       # 1: his right foot is ahead, and his left arm
    bob = (-.9, -1.4, -.2, 1.4)[i % 4]
    pose = dict(kit=kit, rf=foot(i, 1), lf=foot(i, -1), at=(.6, .5 * s, bob), lean=17, twist=-9 * s, look=7 * s, nod=7, flow=i / 4 % 1, wind=(-.93, .06 * s, .16), flap=1.5, swing=14 * s,
                rh=(.2 - 4.6 * s, 6.4, 10.4 + 1.0 * abs(s) + bob), way=(158 + 8 * s, -4 - 12 * s), lh=(3.2 + 3.4 * s, -5.6, 11.6 + bob), shield=(-30 + 14 * s, 6, -6))
    # behind him the blade would be hidden, or point at us: he holds it out to his side there
    pose['seen'] = {'down': dict(way=(118, 6 - 8 * s)), 'up': dict(way=(112, -14 - 8 * s)), 'up-side': dict(way=(74, -10 - 6 * s)), 'down-side-left': dict(way=(70, 2 - 6 * s))}
    if kit in OTHERS:
        pose.update(OTHERS[kit].carried(s, bob))
    return Pose(**pose)


# ---- the blows. His feet: planted, in the ground's measures
def lunge(k, r=0.0):
    """His feet for a step into a blow, k: how far it has come, 0 to 1. His right foot goes, his left one pushes."""
    return dict(rf=(-2.6 + 10.2 * k, 3.0 + r, 2.2 * math.sin(math.pi * k), 14 * math.sin(math.pi * k), 14), lf=(1.6 - 4.2 * k, -3.0, .0, -34 * k, -12))


def back_lunge(k):
    """The same with his left foot."""
    return dict(lf=(-3.4 + 10.6 * k, -3.0, 2.2 * math.sin(math.pi * k), 14 * math.sin(math.pi * k), -10), rf=(5.6 - 9.0 * k, 3.2, .0, -32 * k, 18))


def slash(kit):
    """From his right shoulder across to his left hip."""
    guard = dict(kit=kit, lh=None)
    # where the blade would end behind him, or point at us, it ends beside him
    drawn = {'side': dict(rh=(-9.0, 8.6, 15.6), way=(170, 25), sure=True), 'up-side': dict(way=(78, 40)), 'down-side-left': dict(rh=(-.4, 9.4, 17.2), way=(92, 34))}
    late = {'side': dict(way=(-26, -14)), 'up-side': dict(way=(-116, -4)), 'down-side': dict(way=(-76, -12))}
    out = [
        Pose(**guard, at=(-.4, .2, -.6), twist=18, look=-12, rh=(1.0, 8.0, 13.0), way=(110, 20), face='firm', seen={'side-left': dict(rh=(-4.2, 7.4, 14.8), way=(146, 36)), 'side': dict(way=(158, 6), rh=(-3.4, 8.0, 12.4))}, **lunge(0)),
        Pose(**guard, at=(-1.6, .6, -1.4), twist=44, look=-34, lean=0, tilt=4, rh=(-4.4, 9.4, 16.2), way=(150, 34), face='firm', shield=(-14, 6, 0), wind=(.2, 0, -.2), seen=drawn, **lunge(0)),
        Pose(**guard, at=(-2.2, .8, -2.0), twist=54, look=-42, lean=-2, tilt=6, rh=(-5.8, 9.4, 16.4), way=(162, 28), face='firm', shield=(-10, 6, 0), wind=(.2, 0, -.2), seen=drawn, **lunge(.08)),
        Pose(**guard, at=(2.8, .2, -1.6), twist=6, look=-4, lean=14, rh=(9.0, 5.0, 14.6), way=(30, 4), face='shout', shield=(-50, 6, 0), wind=(-.7, 0, .3), flap=1.2, sweep=((172, 26), 17.6), seen={'up-side-left': dict(rh=(10.6, 1.0, 12.6), way=(-30, -4)), 'up': dict(rh=(9.4, 8.2, 12.2), way=(32, -4))}, **lunge(.7)),
        Pose(**guard, at=(4.6, -.4, -2.4), twist=-46, look=36, lean=18, tilt=-4, rh=(8.4, -5.6, 10.6), way=(-64, -14), face='shout', shield=(-84, 4, 0), wind=(-.6, .5, .3), flap=1.0, sweep=((96, 14), 15.0), seen={**late, 'up-side': dict(way=(-116, -4), rh=(6.8, -6.8, 11.6))}, **lunge(1)),
        Pose(**guard, at=(5.0, -.8, -2.6), twist=-58, look=46, lean=20, tilt=-6, rh=(4.6, -8.2, 10.0), way=(-112, -12), face='shout', shield=(-94, 4, 0), wind=(-.3, .8, .1), flap=.6, sweep=((-34, -6), 11.4), seen={**late, 'side': dict(way=(-34, -22), rh=(8.4, -6.2, 9.8))}, **lunge(1)),
        Pose(**guard, at=(4.4, -.6, -2.0), twist=-50, look=40, lean=15, tilt=-4, rh=(4.8, -7.8, 10.2), way=(-106, -16), face='grit', shield=(-88, 4, 0), wind=(-.1, .4, -.3), seen={**late, 'side': dict(way=(-32, -26), rh=(8.0, -6.0, 9.8))}, **lunge(1)),
        Pose(**guard, at=(2.2, -.2, -1.0), twist=-26, look=20, lean=8, rh=(6.0, -3.4, 10.2), way=(-60, -26), face='firm', shield=(-60, 4, 0), seen={'side': dict(way=(-20, -32))}, **lunge(.6)),
    ]
    return out


def backslash(kit):
    """And back again, rising, from his left hip to over his right shoulder."""
    guard = dict(kit=kit, lh=None)
    up, left = (lambda el: dict(rh=(10.4, 5.4, 14.8), way=(12, el), sure=True)), (lambda el: dict(rh=(13.4, 1.8, 13.2), way=(6, el), sure=True, twist=6, look=-2))      # before his face, not over it
    high = {'side': up(42), 'side-left': left(38), 'down-side': dict(rh=(2.6, 10.6, 18.0), way=(114, 40)), 'up-side': dict(way=(78, 42))}
    return [
        Pose(**guard, at=(1.6, -.4, -1.0), twist=-30, look=22, rh=(4.6, -5.6, 10.0), way=(-100, -14), face='firm', shield=(-66, 4, 0), seen={'up-side': dict(way=(-134, -6), rh=(1.6, -7.4, 11.0), sure=True), 'side': dict(way=(-156, -16))}, **back_lunge(0)),
        Pose(**guard, at=(.4, -.8, -2.0), twist=-48, look=38, lean=10, tilt=-5, rh=(1.8, -7.8, 9.6), way=(-136, -18), face='firm', shield=(-88, 4, 0), wind=(.1, -.3, -.3), seen={'down-side': dict(way=(-95, -18)), 'side': dict(way=(-160, -16))}, **back_lunge(0)),
        Pose(**guard, at=(-.2, -1.0, -2.6), twist=-58, look=46, lean=12, tilt=-6, rh=(.2, -7.8, 9.4), way=(-152, -20), face='firm', shield=(-92, 4, 0), wind=(.1, -.3, -.3), seen={'down-side': dict(way=(-103, -18)), 'side': dict(way=(-164, -16))}, **back_lunge(.08)),
        Pose(**guard, at=(4.2, -.2, -1.2), twist=-4, look=2, lean=12, rh=(10.4, -1.0, 12.4), way=(-16, 6), face='shout', shield=(-50, 4, 0), wind=(-.7, 0, .3), flap=1.2, sweep=((-152, -20), 9.6), seen={'up': dict(rh=(10.4, 6.4, 12.4), way=(38, 2))}, **back_lunge(.7)),
        Pose(**guard, at=(5.6, .4, -.4), twist=44, look=-34, lean=4, tilt=5, rh=(6.4, 8.6, 17.4), way=(66, 30), face='shout', shield=(-18, 6, 0), wind=(-.6, -.6, .3), flap=1.0, sweep=((-76, -10), 11.0), seen=high, **back_lunge(1)),
        Pose(**guard, at=(5.8, .6, .2), twist=56, look=-44, lean=0, tilt=7, rh=(2.4, 9.6, 19.0), way=(112, 42), face='shout', shield=(-8, 6, 0), wind=(-.2, -.8, .2), flap=.6, sweep=((38, 20), 16.6), seen={**high, 'side': up(54), 'side-left': left(48)}, **back_lunge(1)),
        Pose(**guard, at=(5.0, .4, -.4), twist=48, look=-38, lean=2, tilt=5, rh=(2.8, 9.2, 18.0), way=(106, 36), face='grit', shield=(-14, 6, 0), wind=(0, -.4, -.3), seen={**high, 'side': up(48), 'side-left': left(43)}, **back_lunge(1)),
        Pose(**guard, at=(2.6, .2, -.6), twist=24, look=-18, lean=4, rh=(3.6, 7.8, 13.4), way=(80, 6), face='firm', shield=(-26, 6, 0), seen={**dict.fromkeys(('side', 'side-left', 'down-side'), dict(way=(28, 24))), 'up-side-left': dict(rh=(1.6, 9.4, 13.0), way=(84, 8))}, **back_lunge(.6)),
    ]


def bash(kit):
    """The third: his shoulder behind the shield, and all of him behind his shoulder. From the side its face is turned to us a little, or there is only its edge."""
    g = dict(kit=kit)
    side = {'side': dict(shield=(52, 8, 0)), 'side-left': dict(shield=(-48, 8, 0)), 'up-side': dict(way=(82, 0)), 'down-side-left': dict(rh=(1.0, 5.8, 10.6), way=(-160, -6), sure=True)}
    ahead, aside = {'side-left': dict(way=(26, -24))}, {'up-side-left': dict(rh=(2.4, 8.6, 11.2), way=(98, -12))}
    return [
        Pose(**g, at=(1.0, 0, -1.0), twist=-6, look=4, lean=8, lh=(4.6, -5.4, 12.0), shield=(-20, 4, 0), rh=(2, 7.4, 11.4), way=(70, -10), face='firm', seen=ahead, **lunge(.3)),
        Pose(**g, at=(-1.4, .4, -2.4), twist=-34, look=26, lean=10, tilt=-4, lh=(-.4, -6.4, 11.0), shield=(-26, 2, 0), rh=(5.6, 5.8, 11.4), way=(46, -16), face='grit', wind=(.2, 0, -.2), seen=aside, **lunge(.1)),
        Pose(**g, at=(-2.4, .6, -3.2), twist=-42, look=32, lean=14, tilt=-6, lh=(-1.8, -6.4, 10.4), shield=(-28, 0, 0), rh=(6.4, 5.4, 11.0), way=(40, -18), face='grit', wind=(.2, 0, -.2), seen=aside, **lunge(0)),
        Pose(**g, at=(6.4, 0, -1.8), twist=4, look=-2, lean=20, lh=(12.0, -4.2, 12.6), shield=(-8, 8, 0), rh=(-2.0, 7.6, 11.6), way=(140, 0), face='shout', wind=(-.95, 0, .2), flap=1.8, seen=side, **lunge(.7)),
        Pose(**g, at=(9.6, 0, -2.0), twist=34, look=-26, lean=24, tilt=2, lh=(17.6, -2.2, 13.6), shield=(2, 14, 0), rh=(-1.6, 8.6, 13.2), way=(154, 16), face='shout', wind=(-.95, 0, .3), flap=1.6, seen=side, rf=(13.4, 2.6, 0, 0, 10), lf=(-.6, -3.0, 0, -40, -12)),
        Pose(**g, at=(9.8, 0, -1.6), twist=38, look=-28, lean=20, tilt=3, lh=(17.2, -2.0, 15.0), shield=(4, 24, 0), rh=(-1.6, 9.0, 14.2), way=(158, 24), face='shout', wind=(-.6, 0, .4), flap=.8, seen=side, rf=(13.4, 2.6, 0, 0, 10), lf=(-.4, -3.0, 0, -36, -12)),
        Pose(**g, at=(8.4, 0, -1.6), twist=28, look=-20, lean=14, lh=(14.8, -2.6, 13.4), shield=(-2, 12, 0), rh=(1.2, 8.6, 12.4), way=(120, 6), face='grit', wind=(-.1, 0, -.3), seen=side, rf=(12.4, 2.6, 0, 0, 10), lf=(1.2, -3.0, 0, -24, -12)),
        Pose(**g, at=(4.6, 0, -.8), twist=10, look=-8, lean=8, lh=(8.0, -4.6, 11.8), shield=(-18, 6, 0), rh=(2.4, 7.4, 10.8), way=(70, -16), face='firm', seen=ahead, rf=(6.6, 2.8, 1.2, 8, 14), lf=(1.6, -3.0, 0, 0, -10)),
    ]


def cast(kit):
    """He lifts the sword, and holds it up, and there is light in it (0 to 3; while the attack is held he stays in 2 and 3); then down it comes, all of him behind it (4 to 7)."""
    g = dict(kit=kit, lh=None)
    up = dict(twist=22, look=-18, lean=-4, tilt=3, face='firm', shield=(-20, 6, 0))
    # his arm is too short to hold it over so big a head: he holds it up beside it, or behind it, or before it, wherever one sees his hand
    clear = {'up': dict(rh=(-.4, 10.2, 18.8), way=(100, 60)), 'up-side': dict(rh=(1.6, 10.0, 18.8), way=(84, 62)), 'up-side-left': dict(rh=(-3.4, 10.0, 18.6), way=(124, 54)), 'down': dict(rh=(-.6, 10.4, 18.6), way=(112, 60)),
             'down-side': dict(rh=(-3.6, 9.8, 18.4), way=(128, 56)), 'side': dict(rh=(-8.6, 6.8, 18.0), way=(166, 46)), 'side-left': dict(rh=(-9.0, 6.4, 18.4), way=(164, 44)), 'down-side-left': dict(rh=(3.8, 9.8, 18.4), way=(64, 62))}
    ahead = {'up': dict(way=(36, -10), rh=(11.0, 4.6, 9.6)), 'up-side-left': dict(way=(-16, -22)), 'down': dict(way=(0, -18))}
    stand = dict(rf=(-3.6, 3.4, 0, 0, 26), lf=(3.0, -3.0, 0, 0, -8))
    return [
        Pose(**g, at=(-.4, 0, -1.6), twist=16, look=-10, lean=8, rh=(4.4, 6.0, 9.6), way=(60, -20), face='firm', shield=(-26, 4, 0), seen={'up-side-left': dict(rh=(.6, 9.2, 10.8), way=(106, -14))}, **stand),
        Pose(**g, at=(-.8, 0, -.6), rh=(-1.0, 9.6, 17.0), way=(130, 56), wind=(0, 0, -.2), seen=clear, **up, **stand),
        Pose(**g, at=(-1.4, .2, -1.4), rh=(-1.6, 10.0, 18.6), way=(138, 54), flow=.1, wind=(-.3, .2, .3), flap=.5, seen=clear, **up, **stand),
        Pose(**g, at=(-1.4, .2, -1.8), rh=(-1.6, 10.0, 18.2), way=(142, 50), flow=.6, wind=(-.3, .2, .3), flap=.8, seen=clear, **up, **stand),
        Pose(**g, at=(4.4, 0, -1.6), twist=0, look=0, lean=20, rh=(11.0, 8.0, 15.4), way=(10, 36), face='shout', shield=(-50, 6, 0), wind=(-.6, 0, .6), flap=1.4, sweep=((178, 52), 22.0, 'over'), seen={'down-side': dict(rh=(6.6, 10.6, 15.6), way=(40, 60)), 'down': dict(rh=(9.6, 9.4, 15.4), way=(62, 50)), 'up-side-left': dict(rh=(6.0, 12.0, 15.4), way=(72, 50))}, **lunge(.7)),
        Pose(**g, at=(6.2, 0, -3.6), twist=-14, look=10, lean=32, nod=10, rh=(12.0, .6, 8.2), way=(0, -30), face='shout', shield=(-64, 6, 0), wind=(-.4, 0, .9), flap=1.4, sweep=((4, 78), 18.0, 'over'), seen=ahead, **lunge(1.1)),
        Pose(**g, at=(5.8, 0, -3.2), twist=-12, look=8, lean=28, nod=8, rh=(11.6, .8, 8.8), way=(0, -26), face='grit', shield=(-60, 6, 0), wind=(-.1, 0, .2), seen=ahead, **lunge(1.05)),
        Pose(**g, at=(3.0, 0, -1.4), twist=0, look=0, lean=12, rh=(7.0, 4.0, 10.4), way=(20, -26), face='firm', shield=(-44, 4, 0), seen={'up': dict(way=(60, -20)), 'up-side-left': dict(way=(-10, -26))}, **lunge(.6)),
    ]


def step(kit):
    """The Guard Step: low behind the shield, and gone. 0: he sets off; 1, 2: he flies, his toes just over the ground; 3: he brakes; 4: he stands up again."""
    g = dict(kit=kit, face='grit')
    fly = dict(lh=(9.6, -3.6, 11.4), shield=(-6, 12, 0), rh=(-7.0, 6.6, 11.6), way=(168, 4), wind=(-1, 0, .08), flap=2.2, seen={'side': dict(shield=(44, 10, 0)), 'side-left': dict(shield=(-46, 10, 0)), 'down': dict(way=(112, 12)), 'up': dict(way=(116, -4)), 'up-side': dict(way=(80, -4)), 'down-side-left': dict(rh=(-3.2, 6.0, 10.6), way=(-158, -6), sure=True)})
    return [
        Pose(**g, at=(1.6, 0, -2.8), lean=26, twist=8, look=-6, nod=8, rf=(-5.6, 2.8, 0, -46, 8), lf=(4.6, -2.8, 2.0, 6, -6), **{**fly, 'lh': (7.4, -4.4, 10.6), 'wind': (-.6, 0, 0), 'seen': {**fly['seen'], 'down-side-left': dict(rh=(-3.4, 5.8, 9.2), way=(-156, -16), sure=True)}}),
        Pose(**g, at=(3.0, 0, -1.4), lean=36, twist=18, look=-14, nod=9, rf=(-7.8, 2.8, 2.6, -66, 6), lf=(8.6, -2.8, 2.0, 12, -6), **fly),
        Pose(**g, at=(3.0, 0, -1.0), lean=34, twist=20, look=-16, nod=9, flow=.35, rf=(-8.2, 2.8, 3.2, -70, 6), lf=(8.0, -2.8, 2.6, 16, -6), **{**fly, 'lh': (9.8, -3.6, 12.0)}),
        Pose(**g, at=(-1.0, 0, -3.0), lean=-4, twist=6, look=-4, nod=4, rf=(-4.4, 3.2, 0, 0, 20), lf=(5.0, -3.0, 0, 26, -8), lh=(6.6, -5.0, 11.8), shield=(-24, 4, 0), rh=(1.6, 8.4, 12.8), way=(80, 14), wind=(.7, 0, .3), flap=-.8, seen={'side-left': dict(rh=(-6.4, 7.0, 12.4), way=(154, 10)), 'side': dict(rh=(-6.0, 7.4, 12.0), way=(164, 8))}),
        Pose(**g, at=(-.2, 0, -1.2), lean=2, twist=2, nod=4, rh=(2.2, 7.2, 9.8), way=(50, -20), wind=(.2, 0, -.4), lh=(5.0, -6.0, 10.8), shield=(-30, 4, 0)),
    ]


def hurt(kit):
    g = dict(kit=kit, face='hurt')
    struck = {'up-side-left': dict(rh=(-1.0, 10.8, 13.6), way=(100, 20))}
    ahead = {'side-left': dict(rh=(2.5, 8.5, 11.5), way=(30, -20))} if kit == 'sword' else {}          # (upright, it was a crumb of steel at his forehead)
    return [
        Pose(**g, at=(-2.4, 0, .4), lean=-18, nod=-14, twist=10, rh=(3.0, 9.4, 14.0), way=(60, 26), lh=(4.0, -9.0, 13.4), shield=(-60, 20, 14), wind=(.8, 0, .4), rf=(-3.6, 3.6, 0, 14, 20), lf=(1.6, -3.4, 1.6, 26, -10), seen=struck),
        Pose(**g, at=(-3.6, 0, -.8), lean=-14, nod=10, twist=16, rh=(1.0, 9.6, 12.6), way=(74, 10), lh=(2.2, -9.0, 12.0), shield=(-66, 12, 10), wind=(.6, 0, .3), rf=(-6.0, 3.6, 0, 0, 22), lf=(-.6, -3.2, 0, 12, -10), seen={'up-side-left': dict(rh=(-1.4, 10.6, 12.0), way=(104, 4)), **ahead}),
        Pose(**g, at=(-3.2, 0, -1.8), lean=8, nod=20, twist=10, rh=(1.8, 8.6, 9.4), way=(58, -20), lh=(2.6, -7.8, 10.0), shield=(-50, 2, 4), wind=(.2, 0, -.4), rf=(-5.8, 3.4, 0, 0, 22), lf=(-.2, -3.2, 0, 0, -10), seen={'up-side-left': dict(rh=(.4, 9.4, 9.8), way=(108, -24))}),
        Pose(kit=kit, at=(-1.8, 0, -1.6), lean=10, nod=14, twist=6, face='grit', rf=(-3.4, 3.2, 0, 0, 22), lf=(.6, -3.0, 0, 0, -10), seen=REST),
        Pose(kit=kit, at=(-.6, 0, -.8), lean=6, nod=8, twist=2, face='firm', seen=REST),
    ]


def death(kit):
    g = dict(kit=kit, face='hurt')
    end_on = {'down': dict(turn=-38), 'up': dict(turn=-38)}                                    # he falls a little aside, or one would see a heap
    knees = dict(rf=(-3.8, 2.6, .6, -64, 8), lf=(-3.2, -2.6, .6, -64, -8))
    return slipped([
        Pose(**g, at=(-2.4, 0, .4), lean=-18, nod=-14, twist=10, rh=(3.0, 9.4, 14.0), way=(60, 26), lh=(4.0, -9.0, 13.4), shield=(-60, 20, 14), wind=(.8, 0, .4), rf=(-3.6, 3.6, 0, 14, 20), lf=(1.6, -3.4, 1.6, 26, -10), seen={'up-side-left': dict(rh=(-1.0, 10.8, 13.6), way=(100, 20))}),
        Pose(**g, at=(-2.8, 0, -1.6), lean=6, nod=22, twist=6, rh=(1.8, 8.6, 9.4), way=(50, -26), lh=(2.0, -7.6, 9.6), shield=(-50, 0, 4), wind=(.1, 0, -.5), rf=(-5.0, 3.4, 0, 0, 22), lf=(.6, -3.2, 0, 0, -10), seen={'up-side-left': dict(rh=(.2, 9.6, 9.6), way=(108, -26))}),
        Pose(**g, at=(-1.4, 0, -4.6), lean=14, nod=28, rh=(3.0, 8.0, 5.6), way=(40, -10), lh=(3.0, -7.4, 6.4), shield=(-50, -10, 6), seen={'up-side-left': dict(rh=(.6, 9.8, 5.8), way=(112, -8))}, **knees),
        Pose(**g, at=(-1.0, 0, -4.8), lean=30, nod=38, rh=(5.4, 7.6, 2.8), way=(34, 0), lh=(5.4, -7.0, 3.6), shield=(-50, -30, 10), seen={'up-side-left': dict(rh=(2.4, 10.0, 3.2), way=(112, 0))}, **knees),
        Pose(kit=kit, face='out', at=(-.6, 0, -6.0), lies=62, lean=4, nod=-22, rh=(11.0, 8.0, 3.4), lh=(6.8, -6.4, 1.8), shield=(-40, 70, 10), wind=(-.3, 0, .8), flap=.8, seen=end_on, rf=(-8.6, 2.6, 2.4, -80, 10), lf=(-9.0, -2.6, 1.6, -80, -10)),
        Pose(kit=kit, face='out', at=(-.2, 0, -6.2), lies=84, lean=2, nod=-78, rise=1.4, rh=(12.6, 7.4, 2.6), lh=(8.8, -6.0, 1.4), shield=(-30, 86, 10), wind=(0, 0, .3), seen=end_on, rf=(-9.2, 2.8, 1.0, -84, 14), lf=(-9.6, -2.4, 2.0, -84, -10)),
        Pose(kit=kit, face='out', at=(-.2, 0, -6.4), lies=86, lean=2, nod=-72, rh=(12.8, 7.6, 1.6), lh=(8.8, -6.0, 1.2), shield=(-30, 88, 10), seen=end_on, rf=(-9.2, 2.8, 1.0, -84, 14), lf=(-9.6, -2.4, 1.0, -84, -10)),
    ])


def slipped(ps):
    """What he held slips out of his hand as he hits the ground, hops, and comes to lie before him: on our side of him wherever one sees him from. On the other side, half behind him, it would seem to stick in him."""
    for view, yaw in VIEWS.items():
        v = View(yaw)
        x, _ = v.at(*staged(view, ps[3]).arm(1)[2])
        way = -1 if v.c < -.1 else 1
        for i, (t, hop, deg) in {4: (.7, 2.4, 17), 5: (.95, 1.0, -7), 6: (1, 0, 5)}.items():
            q = ps[i].seen = dict(ps[i].seen)
            q[view] = {**q.get(view, {}), 'dropped': (max(-11, min(11, x + (-10 * way - x) * t)), -6.4, hop, deg if way > 0 else 180 - deg)}
    return ps


def running(blow, kit, pace=1.0, at=1):
    """The same blow with his legs at a run under it: what he does above the hips is the blow's, what he does below is the run's. pace: how far his legs go (he charges a blow at a walk)."""
    out = []
    for i, p in enumerate(blow):
        r = run((i + at) % 8, kit)
        x, y, z = p.at[0] * .55, p.at[1], r.at[2] * pace
        move = lambda q: q and (q[0] - p.at[0] + x, q[1], q[2] + z - p.at[2])
        q = copy.copy(p)
        q.at, q.rf, q.lf = (x, y, z), *((f[0] * pace, f[1], f[2] * pace, f[3] * pace, f[4]) for f in (r.rf, r.lf))
        q.rh, q.lh, q.lean = move(p.rh), move(p.lh), p.lean + 5 * pace
        q.seen = {v: {**d, **{k: move(d[k]) for k in ('rh', 'lh') if k in d}} for v, d in p.seen.items()}
        out.append(q)
    return out


LOOPS = {'idle', 'run', 'hold'}


def chain(name, ps, lead=None):
    """Which drawings led to each, so that what is loose on him can come after."""
    n = len(ps)
    for i, p in enumerate(ps):
        p.before = [ps[(i - j) % n] for j in range(1, 6)] if name in LOOPS else [ps[i - j] if i >= j else lead or ps[0] for j in range(1, 6)]
        p.name = f'{name} {i}'
    return ps


BLOWS = {'sword': novice.BLOWS, 'knight': (slash, backslash, bash), 'heavy': (breaker.chop, breaker.sweep, breaker.charge), 'daggers': (assassin.cut, assassin.recut, assassin.dash), 'bow': archer.BLOWS, 'staff': mage.BLOWS, 'crossbow': artificer.BLOWS}
CAST = {'sword': novice.lift, 'heavy': breaker.slam, 'daggers': assassin.pounce, 'bow': archer.draw, 'staff': mage.call, 'crossbow': artificer.wind}                      # the blow he holds back, and his Step, where they are not the Knight's
STEPS = {'sword': novice.leap, 'heavy': breaker.check, 'daggers': assassin.vanish, 'bow': archer.flip, 'staff': mage.blink, 'crossbow': artificer.hop}


def actions(kit='knight'):
    """All that he does with this kind of weapon: {action: [poses]}. attack, back and third are the three blows of a combo, run_... the same on the run, hold a blow held back at a walk."""
    a, b, c = (held(k, blow(kit), kit) for k, blow in zip(('attack', 'back', 'third'), BLOWS[kit]))
    charge = held('cast', CAST.get(kit, cast)(kit), kit)
    got = {'idle': [idle(i, kit) for i in range(10)], 'run': [run(i, kit) for i in range(8)], 'attack': a, 'back': b, 'third': c, 'run_attack': running(a, kit), 'run_back': running(b, kit), 'run_third': running(c, kit), 'cast': charge,
           'run_cast': running(charge[:4], kit, .55, 0) + running(charge[4:], kit), 'hold': running([charge[2 + i // 2 % 2] for i in range(8)], kit, .55, 0), 'step': STEPS.get(kit, step)(kit), 'hurt': hurt(kit), 'death': death(kit)}
    for name in ('hurt', 'death'):                  # what is long flies out aside as he is hit
        for i, hold in enumerate(getattr(OTHERS.get(kit), 'STRUCK', {}).get(name, ())):
            got[name][i].seen = {**got[name][i].seen, **OTHERS[kit].aside(*hold[:3], got[name][i].at, edge=hold[3])}
    if kit == 'daggers':
        assassin.struck(got)
    if kit == 'bow':
        archer.struck(got)
    if kit == 'staff':
        mage.struck(got)
    if kit == 'crossbow':
        artificer.struck(got)
        got['drive'] = artificer.drives()
    lead = {'back': a[6], 'run_back': a[6], 'third': b[6], 'run_third': b[6]}
    stand = Pose(kit=kit, rests=True, **(OTHERS[kit].stand() if kit in OTHERS else {}))
    return {k: chain(k, tucked(k, held(k, v, kit), kit), lead.get(k, stand)) for k, v in got.items()}


def after(action):
    """The same blow that he strikes standing, or nothing."""
    return action[4:] if action.startswith('run_') else 'cast' if action == 'hold' else None


def tucked(action, ps, kit):
    """The poses without the end of his scarf in the views where it is behind his head, all but a crumb that would look out beside his hair as a black lump: {kit: {action: {drawing: [views]}}}."""
    for i, names in json.loads(TUCKED_FILE.read_text()).get(kit, {}).get(action, {}).items():
        p = ps[int(i)]
        p.seen = {**p.seen, **{v: {**p.seen.get(v, {}), 'gone': (*p.seen.get(v, {}).get('gone', p.gone), 'scarf end')} for v in names}}
    return ps


def held(action, ps, kit):
    """The poses with the holds that a view needs."""
    table = json.loads(HOLDS_FILE.read_text()).get(kit, {}) if HOLDS_FILE.exists() else {}
    ps = [copy.copy(p) for p in ps]
    for view, by in table.get(action, {}).items():
        for i, hold in by.items():
            p = ps[int(i)]
            p.seen = {**p.seen, view: {**p.seen.get(view, {}), 'rh': tuple(hold[:3]), 'way': tuple(hold[3:5]), **({'slide': hold[5]} if hold[5:] else {})}}
    return ps
