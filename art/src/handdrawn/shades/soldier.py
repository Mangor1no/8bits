"""The Long Night shade: one of the many who marched for the Dark. A kettle hat with nothing under it but two embers, a ragged coat, a short sword; the shield is still as red as on the day he set out."""
from .drawing import IRON, SMOKE, WINE, WOOD, arm, disc, eyes, hat, jag, leg, math, ring, shield, skirt, skull, sword, torso, turned
from .poses import _with, chain, hurt, idle, standing, walk
from .skeleton import Build

BUILD = Build(hip=5.0, neck=5.2, skull=3.7, shoulder=(-.1, 3.1, 4.0), hands=((1.7, 4.4, .1), (1.8, -4.4, .1)))
COAT = [ring(t, a, b, c, n=18) for t, a, b, c in ((-1.4, 2.9, 2.8, 3.2), (.8, 2.9, 2.8, 3.2), (2.8, 3.2, 3.0, 3.7), (4.3, 2.8, 2.8, 3.4), (5.6, 1.7, 1.7, 2.1))]
HEM = [ring(t, a, b, c, n=24) for t, a, b, c in ((-2.9, 3.9, 3.8, 4.3), (-1.4, 3.5, 3.3, 3.8), (.2, 3.0, 2.9, 3.3))]
KETTLE = turned((-.7, 6.0), (-.1, 6.5), (.5, 4.8), (1.8, 4.5), (3.2, 3.4), (4.2, 1.8), (4.6, .4), n=22)


HELD = dict(long=11.5)                              # what is in its right hand, from the fist to the tip (hold.py)
SPEED = 46                                          # px a second that its walk is drawn for
STAND = standing(BUILD)
CUT = dict(tell=460, wind='attack_windup', play='attack', does='strike', shape='fan', r=36, half=78, go=12, dmg=24, push=10, fx='mob-cut', ms=330)
FIGHT = dict(name='Long Night shade', role='Soldier', hp=1100, game_hp=38, speed=SPEED, r=6, top=27, rest=[700, 1300], moves=[
    dict(id='twocuts', name='Two Cuts', far=84, near=0, every=[3200, 4600], beats=[dict(CUT, go=44), dict(tell=190, play='trick', does='strike', shape='fan', r=40, half=84, go=26, dmg=28, push=14, fx='mob-backcut', ms=420)],
         says=['its sword goes back over its shoulder; a red fan before Lio (0.5 s), and at once another from the other side', 'it leaps in with a broad cut, and cuts again as it goes on: 24 and 28', 'Step through the first; the second comes after you']),
    dict(id='cut', name='Cut', far=32, near=0, every=[0, 0], beats=[CUT], says=['the same red fan, once', 'a broad cut: 24', 'strike it as it draws back: that breaks its blow'])],
    card=dict(where="Concord (the Long Night, in memory); Wickhaven's walls (Ch 24)", look='One of the many who marched for the Dark: a kettle hat with nothing under it but two embers, and a shield still as red as on the day he set out. They come in ranks.'))


def cut(step=0.0):
    """From its right shoulder across to its left hip: drawn back (3), the blow (2), and back to the guard (2). step: how far it goes on with it."""
    s = STAND
    on = lambda k: dict(rf=(-1.6 + 6.2 * k, 2.2, 1.6 * math.sin(math.pi * k), 0, 14), lf=(1.0 - 3.0 * k, -2.2, 0, -30 * k, -12))
    return [
        _with(s, at=(-.4, .2, -.4), twist=20, look=-14, rh=(.4, 5.8, 9.6), way=(110, 24), off=(-30, 4), seen={}, **on(0)),
        _with(s, at=(-1.4, .4, -1.0), twist=42, look=-34, lean=-2, tilt=5, rh=(-2.8, 6.4, 12.8), way=(148, 40), off=(-14, 6), eyes='wide', wind=(.3, 0, -.1), seen={}, **on(0)),
        _with(s, at=(-1.7, .5, -1.3), twist=48, look=-38, lean=-3, tilt=6, rh=(-3.4, 6.4, 13.0), way=(156, 36), off=(-10, 6), eyes='wide', wind=(.2, 0, -.1), seen={}, **on(0)),
        _with(s, at=(3.2, -.2, -1.2), twist=-34, look=26, lean=18, tilt=-3, rh=(6.6, -2.2, 8.2), way=(-46, -8), off=(-80, 4), eyes='wide', wind=(-.8, .3, .3), flap=1, seen={}, **on(1)),
        _with(s, at=(3.8, -.5, -1.5), twist=-46, look=36, lean=20, tilt=-5, rh=(4.6, -4.6, 7.6), way=(-96, -12), off=(-90, 4), eyes='wide', wind=(-.3, .5, .1), seen={}, **on(1)),
        _with(s, at=(3.2, -.4, -1.0), twist=-36, look=28, lean=14, rh=(4.2, -3.8, 7.6), way=(-84, -18), off=(-80, 4), wind=(.1, .1, -.2), seen={}, **on(.95)),
        _with(s, at=(1.4, 0, -.4), twist=-14, look=10, lean=8, rh=(4.0, .8, 7.4), way=(-30, -30), off=(-54, 4), seen={}, **on(.5)),
    ]


def back_cut():
    """And back again, rising, from its left hip to over its right shoulder, with the left foot ahead."""
    s = STAND
    on = lambda k: dict(lf=(-2.0 + 6.4 * k, -2.2, 1.6 * math.sin(math.pi * k), 0, -10), rf=(4.6 - 6.4 * k, 2.4, 0, -30 * k, 16))
    return [
        _with(s, at=(2.4, -.4, -1.4), twist=-50, look=40, lean=16, tilt=-6, rh=(1.4, -5.4, 7.0), way=(-138, -14), off=(-94, 4), eyes='wide', wind=(.2, -.2, -.1), seen={}, **on(0)),
        _with(s, at=(4.4, .2, -.6), twist=30, look=-22, lean=8, tilt=3, rh=(6.4, 4.4, 10.8), way=(40, 18), off=(-24, 4), eyes='wide', wind=(-.8, -.3, .3), flap=1, seen={}, **on(1)),
        _with(s, at=(4.8, .4, -.2), twist=48, look=-38, lean=3, tilt=6, rh=(2.8, 6.8, 13.6), way=(98, 40), off=(-8, 4), eyes='wide', wind=(-.3, -.6, .1), seen={}, **on(1)),
        _with(s, at=(4.0, .3, -.4), twist=38, look=-30, lean=4, rh=(2.8, 6.2, 12.4), way=(92, 34), off=(-14, 4), wind=(.1, -.1, -.2), seen={}, **on(.95)),
        _with(s, at=(1.8, .1, -.3), twist=14, look=-10, lean=5, rh=(2.6, 5.2, 8.6), way=(56, -6), off=(-28, 4), seen={}, **on(.5)),
    ]


def death():
    """The last blow lifts it off its feet; the smoke burns, and what it wore for so long falls to the ground: its hat, its shield, its sword."""
    s = STAND
    top = BUILD.hip + 1 + BUILD.neck + BUILD.skull + 2.7
    away = dict(at=(-5.4, 0, .4), lean=-34, nod=-34, cock=12, twist=18, rf=(-.4, 2.6, 2.2, 34, 24), lf=(-3.6, -2.6, .8, 20, -20), rh=(-2.2, 6.6, 12.0), lh=(-1.6, -6.4, 11.4), eyes='shut', wind=(.7, 0, .5))
    lies = dict(seen={}, **away)
    return [
        _with(s, at=(-2.6, 0, .2), lean=-22, nod=-26, cock=10, twist=16, rf=(.8, 2.4, .4, 24, 20), lf=(-1.8, -2.4, 0, 0, -14), rh=(1.6, 6.6, 11.6), lh=(1.4, -6.4, 10.6), way=(60, 30), off=(-50, 30), eyes='hurt', wind=(.8, 0, .4), seen={}),
        _with(s, **lies, melt=.16, loose={'held': (-1, 9.4, 1, 12.4, 64, 0)}),
        _with(s, **lies, melt=.34, loose={'held': (-1, 11.0, 1.5, 9.0, 8, 0), 'shield': (-1, -8.4, 1, 9.4, 0, 60, 0), 'hat': (-7.0, 0, 0, top + .4, 0, -16, 10)}),
        _with(s, **lies, melt=.54, loose={'held': (-1, 9.4, 2, 7.4, -38, 0), 'shield': (-1, -9.4, 1, 4.0, 0, 34, 20), 'hat': (-6.0, 0, 0, 10.4, 0, -24, 18)}),
        _with(s, **lies, melt=.78, loose={'held': (-1, 9.6, 2, .8, 6, 1), 'shield': (-1, -10.0, 1, 1.0, 0, 6, 0), 'hat': (-5.0, 0, 0, 2.4, 0, -20, 26)}),
        _with(s, **lies, melt=1.1, loose={'held': (-1, 9.6, 2, 1.8, 10, 1), 'shield': (-1, -10.4, 1, 2.6, 0, 26, -12), 'hat': (-4.4, .6, 0, 4.2, 0, 4, -14)}),
        _with(s, **lies, melt=1.1, loose={'held': (-1, 9.6, 2, .8, 8, 1), 'shield': (-1, -10.6, 1, .8, 0, 10, 0), 'hat': (-4.0, 1, 0, 1.6, 0, -6, 12)}),
    ]


def actions():
    """{name: (its drawings, how long each is up)}"""
    one, two = cut(), back_cut()
    return {
        'idle': (idle(STAND), 167), 'walk': (walk(STAND, SPEED), 83),
        'attack_windup': (chain(one[:3], STAND), 100), 'attack': (chain(one[3:], one[2]), 83),
        'trick': (chain(two, one[4]), 83),
        'hurt': (hurt(STAND), 83), 'death': (chain(death(), STAND), 83)}


def draw(e, pose):
    torso(e, pose, COAT, lambda s: ('w' if abs(s.a) > 24 else 'D') if -.6 < s.t < .7 else SMOKE(s, .22))
    skirt(e, pose, HEM, lambda s: None if s.t < -2.9 + 1.3 * jag(s.a, 40) else 'b' if s.t < -2.1 + 1.3 * jag(s.a, 40) else SMOKE(s, .15 + .3 * math.sin(math.radians(s.a) * 6)))
    for side in (1, -1):
        leg(e, pose, side, lambda s: SMOKE(s, -.25), lambda s: WOOD(s, -.2))
        arm(e, pose, side, SMOKE, lambda s: WOOD(s), cuff=lambda s: IRON(s))
    skull(e, pose, 4.2, lambda s: 'v' if abs(s.a) < 78 else SMOKE(s, -.2))
    hat(e, KETTLE, lambda s: 'v' if s.cap < 0 else 'n' if s.t < .1 and s.light > .3 else IRON(s, -.3), at=(-.5, 0, 2.7), pose=pose)
    eyes(e, pose, drop=2)
    if 'sword' not in pose.gone:
        sword(e, pose, bar=1.9)
    if 'shield' not in pose.gone:
        shield(e, pose, disc(4.7), ((-.3, 1), (.5, 1), (1.1, .5), (2.1, .32), (2.4, .08)), red)


def red(s):
    if s.cap < 0:
        return 'x' if abs(s.p[0]) > .9 else 'y'
    r = math.hypot(s.p[0], s.p[1])
    return IRON(s, .25) if r < 1.7 or r > 3.9 else WINE(s, -.35 if (math.degrees(math.atan2(s.p[1], s.p[0])) // 60) % 2 else .1)
