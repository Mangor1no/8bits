"""The hollow knight: one of the empty suits that stand round the Hollow Keeper, and a small copy of him: black plate with violet light in its cracks, a helm with nothing in it but two embers, frost on his gauntlets and boots.
The gold on his shield is still the sun of the Keepers of the Light."""
from .drawing import FROST, PLATE, PLUM, WOOD, arm, cape, eyes, hat, heater, jag, leg, math, pad, ring, shield, skirt, skull, sword, torso, turned
from .poses import _with, chain, hurt, idle, standing, walk
from .skeleton import Build

BUILD = Build(hip=5.5, thigh=2.9, shin=2.8, ankle=1.0, wide=1.9, neck=5.2, skull=3.9, shoulder=(-.1, 3.7, 4.3), upper=3.2, lower=3.1, feet=((-1.2, 2.3, 0, 0, 22), (1.3, -2.3, 0, 0, -14)), hands=((2.0, 5.0, -.2), (2.6, -4.6, .4)))
CUIRASS = [ring(t, a, b, c, n=20) for t, a, b, c in ((-1.4, 2.6, 2.5, 2.9), (.6, 2.7, 2.6, 3.0), (2.6, 3.4, 3.0, 3.9), (4.2, 3.1, 2.9, 3.8), (5.6, 1.9, 1.9, 2.3))]
TASSET = [ring(t, a, b, c, n=24) for t, a, b, c in ((-3.6, 3.6, 3.4, 3.9), (-1.6, 3.2, 3.0, 3.5), (.2, 2.8, 2.7, 3.1))]
HELM = turned((-3.7, 3.0), (-3.2, 3.9), (-.4, 4.3), (1.8, 4.0), (3.4, 2.9), (4.4, 1.0), n=22)
CREST = [ring(t, a, b, c, n=12) for t, a, b, c in ((1.6, 4.3, 4.7, .75), (3.6, 3.5, 4.2, .7), (5.6, 1.5, 2.8, .5))]
CAPE = (0, 3.4, .8, .6), (3.0, 4.2, .9, 1.2), (6.0, 4.7, .9, 2.0), (9.6, 5.1, .9, 2.8)

HELD = dict(long=13.4, head=6.0, tall=5.8)
SPEED = 34
STAND = standing(BUILD, way=(30, -40), off=(-30, 2))
SMASH = dict(tell=520, wind='attack_windup', play='attack', does='strike', shape='disc', at=26, r=28, go=10, dmg=34, push=12, fx=['mob-smash', 'mob-crack'], shake=3, ms=520)
FIGHT = dict(name='Hollow knight', role='Guardian', hp=2600, game_hp=84, speed=SPEED, r=7, top=28, rest=[800, 1400], moves=[
    dict(id='wall', name='Shield Wall', far=150, near=40, every=[5200, 7400], beats=[
        dict(tell=240, wind='guard', winds=1, play='guard', loop=1, does='guard', speed=74, turns=150, until=34, ms=2300),
        dict(tell=300, wind='sweep_windup', play='sweep', does='strike', shape='fan', r=46, half=104, go=16, dmg=30, push=20, fx='mob-sweep', shake=2, ms=480, steady=1)],
        says=['he ducks behind his shield and comes straight at Lio', 'from the front next to nothing gets through; once he is there his sword sweeps round, far to both sides: 30', 'run round him: he turns slowly, and his back is open']),
    dict(id='bash', name='Bash and Smash', far=54, near=0, every=[3400, 5000], beats=[
        dict(tell=340, wind='bash_windup', play='bash', does='strike', shape='disc', at=20, r=22, go=30, dmg=14, push=26, fx='mob-bash', shake=2, ms=300),
        dict(SMASH, tell=520, go=22)],
        says=['his shield goes back; a red circle right before him', 'he throws himself behind it: 14 and far back; and at once his sword comes down on where Lio lands: 34, and the frost breaks out of the ground', 'step past him at the first one: the smash then falls behind you']),
    dict(id='smash', name='Smash', far=42, near=0, every=[0, 0], beats=[SMASH], says=['his sword goes up over his shoulder; a red circle', 'it splits the ground: 34', 'one blow makes him falter as he draws back'])],
    card=dict(where="The Hollow Keeper's halls; the Heart of Night", group=2, look='An empty suit of armour that stands where a Keeper once stood: a small copy of the Hollow Keeper, with violet light in the cracks of its plate and frost on its gauntlets. The gold on its shield is still the sun of the Keepers of the Light.'))


def smash():
    """His sword goes up over his shoulder (3), comes down before him (2), stands in the ground (1), and he draws it out (2)."""
    s = STAND
    on = lambda k: dict(rf=(-1.8 + 6.4 * k, 2.4, 1.4 * math.sin(math.pi * k), 0, 14), lf=(1.2 - 3.0 * k, -2.4, 0, -30 * k, -14))
    lh = (1.0, -5.4, 7.0)
    return [
        _with(s, at=(-.4, .1, -.5), twist=18, look=-12, rh=(.2, 5.6, 12.4), lh=lh, way=(60, 70), eyes='open', seen={}, **on(0)),
        _with(s, at=(-1.6, .3, -1.2), twist=36, look=-28, lean=-6, tilt=5, rh=(-3.0, 5.2, 15.4), lh=lh, way=(160, 58), eyes='wide', wind=(.3, 0, -.1), seen={}, **on(0)),
        _with(s, at=(-1.9, .4, -1.5), twist=40, look=-32, lean=-8, tilt=6, rh=(-3.6, 5.0, 15.6), lh=lh, way=(166, 50), eyes='wide', wind=(.2, 0, -.1), seen={}, **on(0)),
        _with(s, at=(3.0, 0, -1.0), twist=-14, look=10, lean=22, tilt=-2, rh=(6.4, 1.6, 12.0), lh=(.4, -5.6, 7.2), way=(-4, 22), eyes='wide', wind=(-.8, 0, .5), flap=1, seen={}, **on(1)),
        _with(s, at=(4.0, -.2, -2.0), twist=-26, look=18, lean=30, tilt=-4, rh=(7.0, .4, 5.2), lh=(-.4, -5.8, 7.0), way=(-8, -26), eyes='wide', wind=(-.4, 0, .6), flap=.6, seen={}, **on(1)),
        _with(s, at=(3.8, -.2, -2.2), twist=-24, look=18, lean=28, tilt=-4, rh=(6.6, .6, 4.8), lh=(0, -5.7, 6.6), way=(-8, -28), wind=(.1, 0, -.3), seen={}, **on(1)),
        _with(s, at=(3.0, -.1, -1.2), twist=-12, look=10, lean=18, rh=(5.4, 2.6, 6.6), lh=(1.2, -5.2, 7.0), way=(6, -20), seen={}, **on(.9)),
        _with(s, at=(1.2, 0, -.4), twist=-4, look=4, lean=9, rh=(3.6, 4.2, 6.6), lh=(2.0, -4.8, 7.0), way=(20, -32), seen={}, **on(.45)),
    ]


def bash():
    """He draws his shield back (2), and throws himself behind it at whoever stands there (4)."""
    s = STAND
    on = lambda k: dict(lf=(-1.6 + 7.0 * k, -2.4, 1.2 * math.sin(math.pi * k), 0, -8), rf=(1.0 - 3.6 * k, 2.5, 0, -34 * k, 18))
    back = dict(rh=(-1.2, 5.6, 6.4), way=(70, -26))
    return [
        _with(s, at=(-1.2, -.2, -1.2), twist=-24, look=20, lean=6, lh=(1.0, -4.8, 8.6), off=(-26, 6), eyes='open', seen={}, **back, **on(0)),
        _with(s, at=(-2.2, -.3, -1.8), twist=-36, look=30, lean=10, lh=(-.2, -4.6, 8.8), off=(-24, 8), eyes='wide', wind=(.3, 0, -.1), seen={}, **back, **on(0)),
        _with(s, at=(4.2, .2, -.8), twist=26, look=-22, lean=18, lh=(9.2, -1.6, 10.0), off=(-4, 4), rh=(-2.4, 5.8, 7.4), way=(110, -8), eyes='wide', wind=(-1.1, 0, .3), flap=1.4, seen={}, **on(1)),
        _with(s, at=(5.0, .2, -1.2), twist=30, look=-26, lean=20, lh=(9.6, -1.4, 9.6), off=(-4, 4), rh=(-2.0, 5.8, 7.4), way=(104, -8), eyes='wide', wind=(-.5, 0, .4), flap=1, seen={}, **on(1)),
        _with(s, at=(4.0, .1, -.9), twist=20, look=-16, lean=14, lh=(7.6, -2.6, 9.0), off=(-10, 4), rh=(0, 5.6, 7.0), way=(76, -20), wind=(.2, 0, -.2), seen={}, **on(.9)),
        _with(s, at=(1.6, 0, -.4), twist=8, look=-6, lean=8, lh=(4.6, -4.0, 7.8), off=(-20, 2), rh=(1.4, 5.2, 6.4), way=(48, -32), seen={}, **on(.45)),
    ]


def sweep():
    """Out from behind his shield: drawn far back to his left (2), and right round to his other side (4)."""
    s = STAND
    on = lambda k: dict(rf=(-1.4 + 5.6 * k, 2.6, 1.2 * math.sin(math.pi * k), 0, 26), lf=(1.4 - 3.0 * k, -2.5, 0, -28 * k, -20))
    lh = (.6, -5.6, 7.4)
    return [
        _with(s, at=(-.6, -.2, -1.4), twist=-44, look=38, lean=10, tilt=-5, rh=(1.4, -4.4, 9.2), lh=lh, way=(-120, 6), off=(-70, 4), eyes='open', seen={}, **on(0)),
        _with(s, at=(-1.4, -.4, -2.0), twist=-56, look=48, lean=12, tilt=-7, rh=(.4, -5.4, 9.4), lh=lh, way=(-142, 10), off=(-80, 4), eyes='wide', wind=(.3, -.2, -.1), seen={}, **on(0)),
        _with(s, at=(2.6, 0, -1.6), twist=0, look=0, lean=16, rh=(8.4, 1.4, 8.4), lh=(-.6, -5.8, 7.0), way=(8, 0), off=(-100, 4), eyes='wide', wind=(-.9, -.4, .4), flap=1.2, seen={}, **on(1)),
        _with(s, at=(3.0, .4, -1.8), twist=52, look=-40, lean=12, tilt=6, rh=(1.6, 8.0, 8.6), lh=(-.4, -5.6, 7.4), way=(112, 4), off=(-60, 4), eyes='wide', wind=(-.3, -.8, .3), flap=.8, seen={}, **on(1)),
        _with(s, at=(2.6, .4, -1.4), twist=44, look=-34, lean=11, tilt=5, rh=(1.4, 7.6, 8.2), lh=(0, -5.4, 7.4), way=(106, -6), off=(-54, 4), wind=(.1, .2, -.2), seen={}, **on(.95)),
        _with(s, at=(1.2, .1, -.5), twist=16, look=-12, lean=7, rh=(2.0, 5.8, 7.0), lh=(1.6, -4.9, 7.2), way=(60, -28), off=(-36, 2), seen={}, **on(.45)),
    ]


def guard():
    """Behind his shield, step by step."""
    out = walk(STAND, 40, lean=12, arms=.0, bob=(0, -.6, .4), high=1.8, wide=2.4)
    for p in out:
        z = p.at[2]
        p.lh, p.off, p.rh, p.way, p.twist, p.look, p.eyes = (6.0, -1.4, 9.4 + z), (-2, 5), (-1.6, 5.6, 7.0 + z), (74, -22), 16, -14, 'wide'
        p.more['hides'] = 1
    return chain(out, loop=True)


def death():
    """His knees give way. There is nobody in the armour: it burns out from within, and helm, shield and sword fall where he stood."""
    s = STAND
    top = BUILD.hip + 1 + BUILD.neck + BUILD.skull
    down = dict(at=(-3.0, 0, -2.6), lean=-14, nod=-18, cock=10, twist=10, rf=(-1.6, 2.6, 0, -20, 26), lf=(1.4, -2.8, 0, 10, -22), rh=(1.4, 6.8, 7.4), lh=(1.4, -6.6, 6.6), eyes='shut', wind=(.4, 0, .4))
    lies = dict(seen={}, **down)
    return [
        _with(s, at=(-2.4, 0, .2), lean=-20, nod=-24, cock=12, twist=16, rf=(.6, 2.6, .2, 22, 22), lf=(-1.8, -2.6, 0, 0, -16), rh=(1.6, 7.0, 11.4), lh=(1.4, -6.8, 10.2), way=(62, 26), off=(-50, 20), eyes='hurt', wind=(.7, 0, .3), seen={}),
        _with(s, **{**lies, 'at': (-3.0, 0, -1.4)}, melt=.14, loose={'held': (-1, 9.6, 1, 11.6, 58, 0)}),
        _with(s, **lies, melt=.32, loose={'held': (-1, 11.4, 1.5, 8.6, 4, 0), 'shield': (-1, -8.6, 1, 8.6, 0, 62, 0), 'hat': (-5.2, 0, 0, top - 2.4, 0, -10, 8)}),
        _with(s, **lies, melt=.52, loose={'held': (-1, 10.0, 2, 8.0, -40, 0), 'shield': (-1, -9.6, 1, 4.4, 0, 40, 18), 'hat': (-4.4, 0, 0, 9.6, 0, -18, 16)}),
        _with(s, **lies, melt=.76, loose={'held': (-1, 9.8, 2, .9, 6, 1), 'shield': (-1, -10.2, 1, 1.0, 0, 8, 0), 'hat': (-3.6, 0, 0, 4.0, 0, -8, 30)}),
        _with(s, **lies, melt=1.1, loose={'held': (-1, 9.8, 2, 1.9, 10, 1), 'shield': (-1, -10.6, 1, 2.6, 0, 26, -10), 'hat': (-3.2, .4, 0, 5.8, 0, 4, -10)}),
        _with(s, **lies, melt=1.1, loose={'held': (-1, 9.8, 2, .9, 8, 1), 'shield': (-1, -10.8, 1, .8, 0, 12, 0), 'hat': (-3.0, .8, 0, 3.8, 0, -4, 16)}),
    ]


def actions():
    one, two, three = smash(), bash(), sweep()
    return {
        'idle': (idle(STAND), 167), 'walk': (walk(STAND, SPEED, lean=8), 83),
        'attack_windup': (chain(one[:3], STAND), 125), 'attack': (chain(one[3:], one[2]), 83),
        'bash_windup': (chain(two[:2], STAND), 125), 'bash': (chain(two[2:], two[1]), 83),
        'guard': (guard(), 83), 'sweep_windup': (chain(three[:2], STAND), 125), 'sweep': (chain(three[2:], three[1]), 83),
        'hurt': (hurt(STAND, far=1.4), 83), 'death': (chain(death(), STAND), 83)}


def cracks(s):
    """Where his plate has burst, and the light comes out."""
    x, t = s.p[1], s.t
    return abs(x - .9 + .7 * (t - 2.4) - .8 * ((t * 1.7) % 1 > .5)) < .42 and .6 < t < 4.6 and s.p[0] > 0


def draw(e, pose):
    torso(e, pose, CUIRASS, lambda s: ('D' if abs(s.a) < 22 else 'x') if -.3 < s.t < .7 else 'Q' if cracks(s) else PLATE(s))
    skirt(e, pose, TASSET, lambda s: None if s.t < -3.6 + 1.7 * jag(s.a + 20, 45) else PLUM(s, .25 * math.sin(math.radians(s.a) * 5)))
    cape(e, pose, CAPE, lambda s: None if s.t < -9.6 + 2.2 * jag(s.p[1] * 24 + 10, 60) else 'Q' if s.t < -9.0 + 2.2 * jag(s.p[1] * 24 + 10, 60) else sun(s.p[1], -s.t - 4.6) or PLUM(s, .28 + .3 * math.sin(s.p[1] * 1.9 + 1)), at=(-1.8, 0, 4.2))
    for side in (1, -1):
        leg(e, pose, side, lambda s: PLATE(s, -.15), FROST, thick=(1.65, 1.5), shoe=(2.8, 1.5, 1.8), shaft=2.4)
        arm(e, pose, side, PLATE, FROST, cuff=FROST, thick=(1.5, 1.45), big=1.6)
        pad(e, pose, side, 2.3, lambda s: PLATE(s, .12))
    skull(e, pose, 3.8, lambda s: 'v')

    def helm(s):
        if s.cap < 0:
            return 'v'
        a = abs(s.a)
        if a < 62 and -.6 < s.t < 1.5 or a < 11 and s.t < 0:
            return 'v'
        if a < 74 and 1.5 <= s.t < 2.3 or a < 78 and a > 62 and -.6 < s.t < 1.5 or 11 <= a < 24 and s.t < -.6:
            return 'O' if s.light > .2 else 'N'
        return PLATE(s, -.28)
    hat(e, HELM, helm, at=(0, 0, .4), pose=pose)
    hat(e, CREST, lambda s: 'O' if s.light > -.1 else 'N', at=(0, 0, .4), pose=pose)
    eyes(e, pose, spots={0: ((-3, 0), (1, 0)), 1: ((-1, 0), (3, 0)), 2: ((2, 0),)}, on=('hat',), part='hat')
    if 'sword' not in pose.gone:
        sword(e, pose, long=11.2, wide=1.5, bar=2.5, ink='OL', core='Q')
    if 'shield' not in pose.gone:
        shield(e, pose, heater(), ((-.3, 1), (.5, 1), (1.0, .8), (1.5, .3)), arms, off=2.0)


def sun(x, z):
    """The Keepers' sun, in gold: its middle, and four rays."""
    d = math.hypot(x, z)
    return 'E' if d < .95 else 'D' if min(abs(x), abs(z)) < .5 and d < 2.4 else None


def arms(s):
    if s.cap < 0:
        return 'x' if abs(s.p[0]) > .9 else 'w'
    x, z = s.p[0], s.p[1]
    edge = max(abs(x) / 3.7, z / 3.2, (-z / 5.4) + abs(x) / 9)
    return 'O' if edge > .82 and s.light > .1 else 'M' if edge > .82 else sun(x, z + .3) or PLUM(s, .1)
