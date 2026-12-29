"""The mine shades: the shift that was still below when the galleries of the Ember Mines came down. The Night has them now, beard and boots and all; but nobody has told their lamps, and they are still burning. They go on
digging."""
from .drawing import IRON, SMOKE, WOOD, arm, ball, bent, eyes, jag, leg, loft, math, pad, ring, skirt, skull, staff, tones, torso, worn
from .poses import _with, chain, hurt, idle, standing, walk
from .skeleton import Build

BEARD = tones('LMNO', -.35, .1, .55)
HIDE = tones('wxy', -.1, .62)
BUILD = Build(hip=4.9, thigh=2.35, shin=2.25, wide=2.1, neck=4.3, skull=3.7, shoulder=(-.1, 3.9, 3.2), upper=3.1, lower=3.1, feet=((-1.0, 2.4, 0, 0, 20), (1.1, -2.4, 0, 0, -14)), hands=((2.6, 4.2, .9), (2.0, -5.1, -.2)))
CHEST = [ring(t, a, b, c, n=20) for t, a, b, c in ((-1.6, 3.4, 3.0, 3.8), (.4, 3.8, 3.3, 4.3), (2.4, 3.4, 3.2, 4.4), (3.8, 2.5, 2.5, 3.4), (4.6, 1.6, 1.6, 2.2))]
APRON = [ring(t, a, b, c, n=26) for t, a, b, c in ((-3.0, 4.0, 3.6, 4.4), (-1.4, 3.8, 3.3, 4.2), (.4, 3.6, 3.0, 3.9))]
BRIM = [ring(t, a, b, c, n=26) for t, a, b, c in ((-.5, 4.7, 4.9, 5.0), (0, 4.9, 5.1, 5.2), (.5, 4.2, 4.3, 4.4))]
DOME = [ring(t, a, a, a, n=22) for t, a in ((.2, 4.3), (1.6, 4.0), (2.9, 3.0), (3.7, 1.5), (3.9, .4))]
HELD = dict(long=9.8, back=4.4, head=8.6, tall=7.0, planned=('idle', 'walk', 'hurt', 'death'))
SPEED = 30
STAND = standing(BUILD, way=(158, 44), lean=6.0, nod=5.0)              # (over its shoulder)
FIGHT = dict(name='Mine shade', role='Digger', hp=2100, game_hp=68, speed=SPEED, r=7, top=25, rest=[900, 1600], moves=[
    dict(id='cavein', name='Cave-in', far=170, near=34, every=[3800, 5600], beats=[dict(tell=720, wind='heave', play='dig', does='walks', shape='row', n=7, first=22, step=22, r=21, late=95, dmg=28, push=10, fx='mob-cavein', shake=2, ms=1350)],
         says=['it heaves the pick up over its helmet; a row of red circles runs from it through Lio', 'the ground breaks open, one circle after the other, away from it: 28', 'go sideways, then go for it: its pick is stuck in the ground for a good second']),
    dict(id='pick', name='Pick', far=44, near=0, every=[0, 0], beats=[dict(tell=500, wind='attack_windup', play='attack', does='strike', shape='disc', at=18, r=26, go=12, dmg=34, push=12, fx='mob-pick', shake=2, ms=580)],
         says=['the pick goes back behind it', 'it brings the pick down in front of it, and the stones fly: 34', 'behind it is where to be'])],
    card=dict(where='The Ember Mines, below the third gallery', group=2, look='The shift that was still below when the gallery came down. The Night has got all of them, beard and boots; but nobody told their lamps, and those are still burning. They go on digging, no higher than his shoulder and nearly as broad.'))


def smash(up, more=()):
    """The pick goes up (its wind-up), comes down (1), stands in the ground (2 or more), is wrenched out (1), and it stands again (1)."""
    s = STAND
    wide = dict(rf=(-1.8, 2.6, 0, -10, 24), lf=(2.6, -2.5, 0, 0, -16), seen={})
    down = dict(at=(1.6, 0, -1.8), lean=38, nod=22, rh=(5.6, 1.2, 5.2), lh=(3.6, -1.6, 6.4), way=(-3, -38), **{**wide, 'seen': {'down': {'sure': 1}}})
    return up + [
        _with(s, at=(1.8, 0, -.6), lean=30, nod=14, rh=(5.8, 1.4, 8.2), lh=(4.2, -1.4, 8.4), way=(-2, 4), eyes='wide', wind=(-.5, 0, .8), flow=.5, **wide),
        _with(s, eyes='wide', wind=(-.1, 0, 1.0), flow=.7, **down),
        _with(s, **{**down, 'at': (1.5, 0, -1.6)}, flow=.9),
        *more,
        _with(s, at=(-.2, .2, -.4), lean=6, nod=8, twist=10, rh=(3.6, 2.8, 8.0), lh=(3.0, -3.0, 7.4), way=(10, 30), wind=(.3, 0, 0), flow=.4, **wide),
        _with(s, at=(0, 0, 0), flow=.6, seen={}),
    ]


def attack():
    s = STAND
    return smash([
        _with(s, at=(-.6, 0, -.2), lean=-4, nod=6, twist=24, rh=(-1.0, 4.6, 11.0), lh=(1.4, -2.4, 9.8), way=(140, 40), flow=.1, seen={}),
        _with(s, at=(-1.0, 0, -.5), lean=-10, nod=8, twist=32, rh=(-2.2, 3.8, 12.4), lh=(.6, -2.0, 11.0), way=(158, 28), eyes='wide', flow=.3, wind=(.2, 0, 0), seen={})])


def dig():
    """Higher, with both hands, and off the ground; then the pick is stuck, and it pulls."""
    s = STAND
    stuck = lambda k, **kw: _with(s, **{**dict(at=(1.2 - k, 0, -1.5 + .5 * k), lean=32 - 12 * k, nod=20, rh=(5.4, 1.2, 5.4), lh=(3.8, -1.6, 6.6), way=(-3, -38), rf=(-1.8, 2.6, 0, -10, 24), lf=(2.6, -2.5, 0, 0, -16), seen={'down': {'sure': 1}}), **kw})
    return smash([
        _with(s, at=(.4, 0, -1.4), lean=22, nod=14, rh=(3.6, 3.0, 6.0), lh=(3.2, -2.6, 6.2), way=(16, 10), flow=.1, seen={}),
        _with(s, at=(-.4, 0, .4), lean=-6, nod=0, rh=(-.6, 2.4, 14.6), lh=(.4, -1.8, 13.4), way=(170, 58), eyes='wide', flow=.3, wind=(0, 0, -.4), rf=(-1.4, 2.4, 0, -24, 20), lf=(1.2, -2.4, 0, -24, -14), seen={}),
        _with(s, at=(-.8, 0, .9), lean=-14, nod=-2, rh=(-1.6, 2.2, 14.8), lh=(-.4, -1.8, 13.8), way=(172, 40), eyes='wide', flow=.5, wind=(.1, 0, -.2), rf=(-1.4, 2.4, 0, -30, 20), lf=(1.2, -2.4, 0, -30, -14), seen={})],
        [stuck(0, flow=.0), stuck(0, flow=.1), stuck(1.4, flow=.2, eyes='shut'), stuck(.4, flow=.3), stuck(1.8, flow=.4, eyes='shut', wind=(.3, 0, 0)), stuck(.4, flow=.5), stuck(2.2, flow=.6, eyes='shut', wind=(.4, 0, 0)), stuck(2.4, flow=.7, eyes='shut')])


def death():
    """Its lamp is the last of it: the helmet comes down, and goes on burning for a moment."""
    s = STAND
    top = BUILD.hip + 1 + BUILD.neck + BUILD.skull + 2.6
    away = dict(at=(-2.6, 0, .2), lean=-18, nod=-16, cock=18, twist=14, rf=(.4, 2.6, .4, 24, 24), lf=(-1.6, -2.6, 0, 0, -20), rh=(-.4, 5.6, 9.0), lh=(-.4, -5.4, 8.6), eyes='shut', wind=(.5, 0, .7), seen={})
    return [
        _with(s, at=(-1.8, 0, .2), lean=-18, nod=-18, cock=14, twist=12, rf=(.8, 2.4, .4, 20, 20), lf=(-1.4, -2.4, 0, 0, -14), rh=(.8, 5.4, 9.4), lh=(1.0, -5.2, 9.0), eyes='hurt', wind=(.8, 0, .4), seen={}),
        _with(s, **away, melt=.14, loose={'held': (-1, 9.0, 1, 13.0, 50, 0)}),
        _with(s, **away, melt=.34, loose={'held': (-1, 10.2, 1.5, 11.0, -20, 0), 'hat': (-3.6, 0, 0, top + 3.0, 0, -20, 14)}),
        _with(s, **away, melt=.58, loose={'held': (-1, 11.2, 2, 9.4, -100, 0), 'hat': (-3.8, 0, 0, 12.0, 0, -36, 24)}),
        _with(s, **away, melt=.82, loose={'held': (-1, 12.6, 2, 1.0, 6, 1), 'hat': (-3.6, 0, 0, 4.6, 0, 10, -10)}),
        _with(s, **away, melt=1.1, loose={'held': (-1, 12.8, 2, 1.8, -4, 1), 'hat': (-3.2, .6, 0, 2.6, 0, -8, 10)}),
        _with(s, **away, melt=1.1, loose={'held': (-1, 13.0, 2, .9, 2, 1), 'hat': (-3.0, .8, 0, .9, 0, 0, 0)}),
    ]


def actions():
    one, two = attack(), dig()
    return {
        'idle': (idle(STAND), 208), 'walk': (walk(STAND, SPEED, lean=10, arms=.7, high=1.9, wide=2.3), 83),
        'attack_windup': (chain(one[:2], STAND), 167), 'attack': (chain(one[2:], one[1]), 83),
        'heave': (chain(two[:3], STAND), 167), 'dig': (chain(two[3:], two[2]), 83),
        'hurt': (hurt(STAND, far=1.8), 83), 'death': (chain(death(), STAND), 83)}


def pick(e, pose, long=8.6, back=4.4):
    """A handle, and a head that comes to a point on either side."""
    snap, at, way, g = staff(e, pose, long + .6, back, lambda s: WOOD(s, -.05), .68)
    tone = lambda s: 'p' if s.light > .72 else 'n' if s.light > .2 else 'm' if s.light > -.4 else 'l'
    for k in (1, -1):
        bent(e, at, tuple(k * q for q in g), [(long, -.4), (long + .1, 1.5), (long - .3, 3.1), (long - 1.2, 4.6), (long - 2.0, 5.4)], [1.05, 1.0, .85, .55, .2], snap, tone)


def draw(e, pose):
    hide = lambda s: abs(s.a) < 64
    torso(e, pose, CHEST, lambda s: ('w' if abs(s.a) > 55 else HIDE(s, -.05)) if hide(s) and s.t < 2.8 else SMOKE(s))
    skirt(e, pose, APRON, lambda s: ('w' if abs(s.a) > 56 or s.t < -2.5 else HIDE(s, -.1)) if hide(s) else None if s.t < -2.2 + 1.5 * jag(s.a + 10, 36) else 'w' if -.5 < s.t < .3 else SMOKE(s, -.05), wave=.25)
    for side in (1, -1):
        leg(e, pose, side, lambda s: SMOKE(s, -.15), lambda s: 'x' if s.light > .2 else 'w', thick=(1.6, 1.5), shoe=(2.7, 1.5, 1.7), shaft=2.0)
        arm(e, pose, side, SMOKE, lambda s: SMOKE(s, .3), thick=(1.6, 1.45), big=1.75)
        pad(e, pose, side, 2.0, lambda s: SMOKE(s, .1), out=0, up=.2)
    skull(e, pose, 3.9, lambda s: 'v')
    f, snap = e.head, e.head_snap
    e.lay('beard', loft(e, f, [ring(t, a, a * .5, b, n=24, at=(1.0, 0)) for t, a, b in ((-6.6, 1.5, 1.0), (-5.2, 3.0, 2.8), (-3.2, 3.7, 3.9), (-1.2, 3.5, 4.1), (.2, 3.0, 4.0))], snap, caps=False), lambda s: None if abs(s.a) > 96 or s.t > -1.1 + .024 * max(0, abs(s.a) - 34) else 'K' if abs(s.t + 2.6) < .45 and abs(s.a) < 22 else BEARD(s, .2 * math.sin(math.radians(s.a) * 9)))
    g, hs = worn(e, pose, (-.5, 0, 2.7))
    g = g if 'hat' in pose.loose else g.turned(pitch=-14)
    e.lay('hat', loft(e, g, BRIM, hs), lambda s: 'n' if s.light > .5 else 'm' if s.light > -.1 else 'l')
    e.lay('hat', loft(e, g, DOME, hs), lambda s: 'k' if s.t < .7 else 'l' if abs(s.p[1]) < .5 and s.p[0] < 2 and s.light < .8 else IRON(s, .05))
    e.lay('hat', ball(e, g(4.0, 0, 1.7), 1.75, hs, n=12), lambda s: 'j' if s.p[0] > .5 else 'E' if s.p[0] > -.2 else 'C')
    eyes(e, pose, spots={0: ((-3, 0), (1, 0)), 1: ((-1, 0), (2, 0)), 2: ((2, 0),)}, drop=1)
    if 'held' not in pose.gone:
        pick(e, pose)
