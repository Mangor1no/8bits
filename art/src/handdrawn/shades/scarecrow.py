"""The shadow scarecrow: somebody stood it in a field on the Mossback Hills and never came for it again. A sack for a head, a coat with nobody in it, one leg of wood; the straw is still as yellow as it was. It stands with its arms
out until one comes near. Then it hops."""
from .drawing import OCHRE, PLUM, SMOKE, TAU, WOOD, arm, eyes, hat, jag, loft, math, ring, rod, sickle, skirt, skull, tones, torso, turned, unit
from .poses import MS, _with, chain, hurt, standing
from .skeleton import EYES, Build

SACK = tones('FGH', -.05, .62)
BUILD = Build(hip=8.0, thigh=2.6, shin=2.6, neck=4.9, skull=3.7, shoulder=(-.1, 2.7, 4.0), upper=3.3, lower=3.2, hands=((.2, 8.2, 2.9), (.2, -8.2, 2.9)))
COAT = [ring(t, a, b, c, n=18) for t, a, b, c in ((-1.2, 2.3, 2.2, 2.7), (1.2, 2.2, 2.2, 2.6), (3.2, 2.5, 2.4, 3.2), (4.6, 1.9, 1.9, 2.6), (5.2, 1.3, 1.3, 1.7))]
TAILS = [ring(t, a, b, c, n=26) for t, a, b, c in ((-3.9, 3.3, 3.7, 3.9), (-2.0, 2.8, 3.0, 3.4), (.2, 2.3, 2.3, 2.8))]
RUFF = [ring(t, a, a, a, n=22) for t, a in ((-1.2, 3.3), (.3, 2.6), (1.4, 1.6))]
BRIM = [ring(t, a, b, c, n=26) for t, a, b, c in ((-.5, 5.6, 7.0, 6.9), (-.1, 5.7, 7.1, 7.0), (.8, 4.2, 4.4, 4.4))]
CROWN = [ring(t, a, a, a, n=20, at=(o, 0)) for t, a, o in ((.1, 4.0, 0), (1.8, 3.6, -.1), (3.2, 2.7, -.3), (4.1, 1.2, -.5))]

HELD = dict(long=7.4, head=6.4, tall=5.0)
SPEED = 44
NEAR = {'side': dict(rh=(3.0, 6.4, 10.4), lh=(-2.6, -7.2, 11.2)), 'side-left': dict(lh=(3.0, -6.4, 10.4), rh=(-2.6, 7.2, 11.2))}         # (from the side its arms would point at us)
STAND = standing(BUILD, way=(60, -66), lean=2.0, nod=2.0, seen=NEAR)
SURE = {v: {'sure': 1} for v in EYES}               # (its blade is where the turn has it: hold.py leaves it alone)
WHIRL = dict(tell=420, wind='attack_windup', play='attack', does='strike', shape='disc', at=0, r=34, dmg=26, push=14, fx='mob-whirl', shake=1, ms=500)
FIGHT = dict(name='Shadow scarecrow', role='Leaper', hp=1300, game_hp=44, speed=SPEED, r=6, top=27, rest=[700, 1400], moves=[
    dict(id='straw', name='Straw Burst', far=150, near=36, every=[3400, 5200], beats=[
        dict(tell=420, wind='crouch', play='leap', does='leap', shape='disc', at='lio', r=36, air=500, up=62, dmg=32, push=16, fx='mob-straw', shake=3, ms=790),
        dict(WHIRL, tell=300)],
        says=['it sinks down on its pole; a red circle under Lio (0.9 s till it lands)', 'it comes down on him with the pole first: 32, and the straw flies; and at once it whirls round with its sickle: 26', 'out of the circle, and stay out till it has turned round once']),
    dict(id='whirl', name='Sickle Whirl', far=34, near=0, every=[0, 0], beats=[WHIRL], says=['it winds itself up; a red circle all round it', 'it spins on its pole, the sickle far out: 26', 'any blow breaks it off'])],
    card=dict(where='Mossback Hills, the fields', group=3, look='Somebody stood it in a field and never came for it again. A sack for a head, a coat with nobody in it, one wooden leg; but the straw is as yellow as ever. It stands there with its arms out until you are near.'))


def idle_():
    """Stiff, and a little crooked; the wind turns it to and fro."""
    s = lambda i, d=0: math.sin(TAU * (i + d) / 6)
    return chain([_with(STAND, tilt=2.6 * s(i), twist=4 * s(i, -1), look=6 * s(i, -2), cock=6 + 4 * s(i, -1), lift=.4 * s(i), hang=-.6 * s(i, -1), flow=i / 6) for i in range(6)], loop=True)


def hops():
    """Down (1), off (1), through the air (3), and down on its foot again (1): on the ground the foot goes back as fast as it goes on."""
    step = SPEED * MS / 1000
    rows = ((0, 0, -1.6, .4, 9, -.4, -.2), (-step, 0, .4, .9, 15, .2, -.6), (-step * .6, 2.6, 3.4, .8, 13, -.9, -.8), (.3, 4.2, 4.8, .5, 6, -1.0, .1), (step * .9, 2.4, 3.2, .1, -2, .8, .7), (step, 0, -.6, -.4, 0, 1.6, .5))
    out = []
    for i, (f, z, up, at, lean, hang, blow) in enumerate(rows):
        out.append(_with(STAND, foot=(f, 0, z), at=(at, 0, up), lean=lean, nod=2 + .4 * lean, hang=hang * 1.5, cock=(6, 2, -4, -8, -4, 6)[i], tilt=(0, 2, 3, 0, -3, -2)[i], wind=(-.5, 0, blow), flow=i / 6))
    return chain(out, loop=True)


def whirl():
    """It winds itself up to its right (2), spins once round on its pole (5), and comes to a stand (1)."""
    on = lambda turn, **kw: _with(STAND, **{**dict(turn=turn, lean=4, nod=6, foot=(0, 0, 0), way=(90, 4), eyes='wide', seen=SURE), **kw})
    return [
        on(24, at=(0, 0, -.8), twist=20, look=-30, hang=-.8, way=(110, -20), eyes='open'),
        on(38, at=(0, 0, -1.6), twist=30, look=-46, hang=-1.2, way=(128, -14), wind=(.2, .2, 0)),
        on(-50, at=(0, 0, .4), tilt=-3, hang=1.3, wind=(-.1, .8, .5)),
        on(-140, at=(0, 0, .9), tilt=4, hang=1.9, wind=(-.1, .9, .7)),
        on(-220, at=(0, 0, .9), tilt=-4, hang=1.9, wind=(-.1, .9, .7)),
        on(-295, at=(0, 0, .4), tilt=3, hang=1.3, wind=(-.1, .6, .4)),
        on(-344, at=(0, 0, -.6), tilt=-3, look=-10, hang=.4, way=(76, -20), wind=(0, -.4, .1), eyes='open'),
        on(-366, at=(0, 0, -.2), look=6, hang=0, way=(60, -46), eyes='open'),
    ]


def leap():
    """Down on its pole (2); off, all of it one line (1), up with its arms trailing (2), over the top (1), down with the sickle over its head (2); there (1), and it stands up again (2)."""
    s = STAND
    up = lambda **kw: _with(s, **{**dict(eyes='wide', seen={}), **kw})
    return [
        up(at=(-.2, 0, -2.6), lean=14, nod=16, rh=(-1.6, 7.0, 6.4), lh=(-1.6, -7.0, 6.4), foot=(0, 0, 0), eyes='open', flow=.1),
        up(at=(-.5, 0, -3.8), lean=20, nod=14, rh=(-3.0, 6.6, 4.6), lh=(-3.0, -6.6, 4.6), foot=(0, 0, 0), flow=.3, wind=(.2, 0, .2)),
        up(at=(1.4, 0, 1.4), lean=16, nod=-8, rh=(-1.8, 5.4, 6.6), lh=(-1.8, -5.4, 6.6), foot=(-2.8, 0, .4), flow=.5, wind=(-.7, 0, -1.2)),
        up(at=(1.0, 0, 1.2), lean=12, nod=-6, rh=(-1.0, 6.6, 7.6), lh=(-1.0, -6.6, 7.6), foot=(-2.2, 0, .8), flow=.7, wind=(-.6, 0, -.9)),
        up(at=(.6, 0, 1.0), lean=6, rh=(0, 8.2, 11.4), lh=(0, -8.2, 11.4), foot=(-1.0, 0, 1.0), flow=.9, wind=(-.3, 0, -.2)),
        up(at=(.2, 0, .8), lean=0, nod=10, rh=(.6, 7.4, 14.6), lh=(.6, -7.8, 13.2), way=(60, 60), foot=(.2, 0, .6), flow=.1, wind=(-.1, 0, .6)),
        up(at=(0, 0, .8), lean=-4, nod=14, rh=(.4, 5.4, 17.4), lh=(.4, -6.4, 15.6), way=(50, 72), foot=(1.0, 0, .2), flow=.3, wind=(0, 0, 1.0)),
        up(at=(0, 0, .8), lean=-5, nod=16, rh=(.2, 5.0, 17.8), lh=(.2, -6.0, 16.2), way=(50, 74), foot=(1.2, 0, 0), flow=.4, wind=(0, 0, 1.2)),
        up(at=(.8, 0, -4.0), lean=26, nod=20, rh=(5.2, 4.6, 5.6), lh=(1.8, -7.4, 8.4), way=(14, -30), foot=(0, 0, 0), flow=.6, wind=(0, 0, 1.0)),
        up(at=(.6, 0, -2.6), lean=17, nod=12, rh=(4.0, 6.0, 7.0), lh=(1.2, -7.6, 8.8), way=(30, -34), foot=(0, 0, 0), flow=.8, wind=(0, 0, -.3), eyes='open'),
        up(at=(.1, 0, -.6), lean=6, nod=9, rh=(1.6, 7.6, 9.8), lh=(.6, -7.9, 10.4), way=(50, -50), foot=(0, 0, 0), flow=.0, eyes='open'),
    ]


def death():
    """The coat burns from the hem up; hat and sickle fall, and nobody stands in the field any more."""
    s = STAND
    top = BUILD.hip + 1 + BUILD.neck + BUILD.skull + 2.4
    lies = dict(at=(-1.6, 0, 1.0), lean=-18, nod=-20, cock=22, twist=16, foot=(-.4, 0, 0), eyes='shut', wind=(.4, 0, .7), seen={})
    return [
        _with(s, at=(-1.8, 0, .4), lean=-16, nod=-20, cock=16, twist=14, foot=(0, 0, 0), eyes='hurt', wind=(.8, 0, .4), hang=1.4, seen={}),
        _with(s, **lies, hang=1.0, melt=.14, loose={'held': (-1, 11.4, 1, 14.0, 30, 0)}),
        _with(s, **lies, hang=.4, melt=.34, loose={'held': (-1, 12.6, 1.5, 11.0, -40, 0), 'hat': (-3.4, 0, 0, top + 3.0, 0, -14, 10)}),
        _with(s, **lies, melt=.56, loose={'held': (-1, 13.6, 2, 5.4, -120, 0), 'hat': (-3.6, 0, 0, 13.0, 0, -22, 20)}),
        _with(s, **lies, melt=.8, loose={'held': (-1, 15.0, 2, 1.0, 4, 1), 'hat': (-3.4, 0, 0, 6.4, 0, 12, -16)}),
        _with(s, **lies, melt=1.1, loose={'held': (-1, 15.0, 2, 2.0, 8, 1), 'hat': (-3.0, .6, 0, 1.6, 0, -4, 8)}),
        _with(s, **lies, melt=1.1, loose={'held': (-1, 15.2, 2, .8, 4, 1), 'hat': (-2.8, .8, 0, .9, 0, 0, 0)}),
    ]


def actions():
    one, two = whirl(), leap()
    return {
        'idle': (idle_(), 167), 'walk': (hops(), 83),
        'attack_windup': (chain(one[:2], STAND), 125), 'attack': (chain(one[2:], one[1]), 83),
        'crouch': (chain(two[:2], STAND), 125), 'leap': (chain(two[2:], two[1]), 83),
        'hurt': (hurt(STAND, far=1.4, rh=None, lh=None, foot=(0, 0, 0)), 83), 'death': (chain(death(), STAND), 83)}


def straws(e, part, q, way, snap, long=2.6, spread=.5, n=4, thick=.5):
    """A tuft that sticks out of a sleeve."""
    g = unit((-way[1] - .01, way[0], 0))
    for i in range(n):
        k = i - (n - 1) / 2
        d = unit((way[0] + spread * k * g[0], way[1] + spread * k * g[1], way[2] + .45 * ((i * 7) % 3 - 1)))
        e.lay(part, rod(e, q, tuple(a + (long + .5 * (i % 2)) * b for a, b in zip(q, d)), ((0, thick), (1, thick * .8)), snap, n=6), lambda s, i=i: '78'[(i + (s.t > 1.2)) % 2] if s.light > -.4 else '6')


def draw(e, pose):
    h, g = pose.hips(), pose.ground()
    snap = e.hip_snap = e.spot(h.o)
    foot = pose.foot or (0, 0, 0)
    e.lay('pole', rod(e, g(*foot), h(0, 0, 1.2), ((0, .85), (.9, .95), (1, .95)), snap, n=8), WOOD)
    torso(e, pose, COAT, lambda s: patch(s) or ('w' if -.6 < s.t < .4 else PLUM(s, .08)))
    skirt(e, pose, TAILS, lambda s: None if s.t < -3.9 + 2.2 * jag(s.a + 10, 40) or abs(s.a) < 9 and s.t < -1 else PLUM(s, .2 * math.sin(math.radians(s.a) * 5)), wave=.6)
    c = pose.chest()
    e.lay('ruff', loft(e, type(c)(c(0, 0, 4.9), c.f, c.r, c.u), RUFF, e.chest_snap, caps=False), lambda s: None if s.t < -1.2 + 1.7 * jag(s.a, 33) else OCHRE(s, .12 if (s.a // 16) % 2 else -.12))
    for side in (1, -1):
        name = {1: 'right', -1: 'left'}[side]
        arm(e, pose, side, lambda s: PLUM(s, .05), lambda s: None, cuff=lambda s: PLUM(s, -.2), thick=(1.45, 1.6), big=.1)
        _, el, w = pose.arm(side)
        straws(e, f'{name} hand', w, unit(tuple(b - a for a, b in zip(el, w))), e.chest_snap)
    skull(e, pose, 3.9, lambda s: SACK(s, .1) if s.cap >= 0 else 'F')
    f = e.head
    e.lay('hat', loft(e, *_on(e, pose, BRIM)), lambda s: None if math.hypot(s.p[0] + .6, s.p[1]) > 5.7 + 1.3 * jag(s.a + 7, 27) else ('6' if (s.a // 13) % 2 else '7') if s.light > .1 and s.t > -.5 else '5')
    e.lay('hat', loft(e, *_on(e, pose, CROWN)), lambda s: 'x' if s.t < 1.0 else OCHRE(s, .1 if int(s.t * 1.4 + s.a / 40) % 2 else -.14))
    if e.facing in (0, 1, -1):                      # its mouth: a seam
        x, z = e.px(f.o)
        x, z = round(x + e.head_snap[0]) + 1 * e.facing, round(z + e.head_snap[1]) - 3
        e.stamp((x - 2, z), ('F.F.F',), 'head', ('head',))
    eyes(e, pose, spots={0: ((-3, 0), (1, 0)), 1: ((-1, 0), (2, 0)), 2: ((2, 0),)}, on=('head',), part='head', drop=1)
    if 'sickle' not in pose.gone:
        sickle(e, pose)


def _on(e, pose, rings):
    from .drawing import worn
    f, snap = worn(e, pose, (-.7, 0, 2.9))
    return f if 'hat' in pose.loose else f.turned(pitch=-9), rings, snap


def patch(s):
    """Somebody mended it once."""
    if 28 < s.a < 74 and 1.4 < s.t < 3.6:
        return 'e' if s.light > .1 else 'd'
    if -70 < s.a < -34 and .8 < s.t < 2.2:
        return 'd'
    return None
