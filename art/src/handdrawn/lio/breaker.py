"""How the Breaker moves: both hands on a long haft with something heavy at its end. The weapon goes first and he goes after it; before each blow it has to be fetched from far behind, and at the end of it he hangs on
to the haft. Poses as in poses.py. grip: his left hand's place on the haft."""
import math

from .skeleton import VIEWS, Pose, shown

TAU = math.tau


# from each side: which way his right hand is in the picture (-1: to the left; from the side it is behind him), how far away from us, and how much higher than in the middle of the picture
ASIDE = {'down': (-1, 0, 0), 'down-side': (-1, -4.0, -1.3), 'side': (-1, -5.4, -2.0), 'up-side': (1, -4.8, -1.5), 'up': (1, -.6, 0), 'up-side-left': (1, 4.8, 1.3), 'side-left': (1, 5.2, 2.0), 'down-side-left': (-1, 4.6, 1.5)}


def aside(x, y, deg, at=(0, 0, 0), away=0.0, edge=-1, **other):
    """The axe has to be seen from everywhere, and his head is as big as it is far across: so every view shows it out on the side where his hand is, his fist at (x, y) and the haft at deg in the picture (0: straight
    out, 90: up). at: where his hips are. edge: on the upper side of the haft (1) or under it (-1). other: what a view does instead, x, y, deg and so on (down_side stands for down-side), or None: what the pose says."""
    out = {}
    for name, (o, d, h) in ASIDE.items():
        q = dict(x=x, y=y, deg=deg, d=d, away=away, edge=edge)
        if name.replace('-', '_') in other:
            more = other[name.replace('-', '_')]
            if more is None:
                continue
            q.update(more)
            o = q.pop('o', o)
        a = math.radians(VIEWS[name])
        c, s = math.cos(a), math.sin(a)
        out[name] = shown(name, o * q['x'] + at[0] * c + at[1] * s, q['y'] + h + at[2] + .5 * (at[0] * s - at[1] * c), q['d'] + at[0] * s - at[1] * c, q['deg'] if o > 0 else 180 - q['deg'], q['away'], (q['deg'] + 90 * q['edge']) if o > 0 else 180 - q['deg'] - 90 * q['edge'])
    return out


def only(at, edge=-1, **views):
    """Some views alone: (o: -1 to the left, 1 to the right; x, y, deg, d, away), in the picture as in aside."""
    keep = {k: dict(o=v[0], x=v[1], y=v[2], deg=v[3], d=v[4], away=v[5] if len(v) > 5 else 0.0, edge=v[6] if len(v) > 6 else edge) for k, v in views.items()}
    return aside(0, 0, 0, at, **{n.replace('-', '_'): keep.get(n.replace('-', '_')) for n in ASIDE})


def across_him(x, y, deg, at, **views):
    """The same with the axe before him and past his other side."""
    return {**aside(-x, y, 180 - deg, at, edge=1), **only(at, **views)}


def stand(up=0):
    """At ease, and ready: he holds it at his right side by the end of the haft, its head behind him; up: how far his breath has lifted him."""
    u = .6 * up
    return dict(rh=(2.6, 7.0, 10.2 + u), way=(136, 34), edge=(120, -40), rf=(-1.8, 3.4, 0, 0, 28), lf=(2.0, -3.2, 0, 0, -12),
                seen=aside(5.6, 10.6 + u, 36, down=None, down_side=None, side=dict(x=3.4, deg=28), side_left=dict(x=2.8, y=9.6 + u, deg=22)))


def carried(s, bob):
    """On the run it trails behind him, its head just over the ground."""
    return dict(rh=(-3.0 - 1.4 * s, 7.2, 9.6 + bob), way=(152 + 5 * s, -14 - 4 * s), edge=(0, -90), lh=(3.0 + 4.0 * s, -5.6, 11.4 + bob),
                seen={'down': dict(way=(122, -4 - 4 * s)), 'up': dict(way=(114, -16 - 4 * s)), 'up-side': dict(way=(84, -14 - 4 * s)), 'down-side-left': dict(way=(76, -4 - 4 * s))})


def feet(k):
    """A long step into a blow with his right foot, k: how far it has come."""
    return dict(rf=(-3.4 + 11.4 * k, 3.4, 2.4 * math.sin(math.pi * min(1, k)), 12 * math.sin(math.pi * min(1, k)), 16), lf=(1.8 - 4.6 * k, -3.2, 0, -32 * k, -14))


def chop(kit):
    """From behind his right shoulder straight down before him; the head goes into the ground."""
    g = dict(kit=kit, grip=-5.0)
    return [
        Pose(**g, at=(-.6, .2, -1.0), twist=20, look=-14, lean=4, rh=(3.0, 7.6, 13.0), way=(112, 30), edge=(20, 0), face='firm', seen=aside(6.0, 13.0, 40, (-.6, .2, -1.0)), **feet(0)),
        Pose(**g, at=(-1.8, .4, -1.8), twist=40, look=-30, lean=-4, tilt=4, rh=(-.4, 8.8, 17.0), way=(148, 50), edge=(0, 50), face='firm', wind=(.2, 0, -.2), seen=aside(7.4, 19.4, 62, (-1.8, .4, -1.8), edge=1), **feet(0)),
        Pose(**g, at=(-2.4, .5, -2.4), twist=48, look=-36, lean=-7, tilt=6, rh=(-1.6, 9.0, 17.4), way=(156, 42), edge=(0, 60), face='grit', wind=(.2, 0, -.2), seen=aside(8.4, 19.4, 48, (-2.4, .5, -2.4), edge=1), **feet(.06)),
        Pose(**g, at=(3.4, 0, -.4), twist=8, look=-6, lean=16, rh=(9.4, 6.0, 16.8), way=(16, 40), edge=(0, -50), face='shout', wind=(-.7, 0, .6), flap=1.5, seen=only((3.4, 0, -.4), up=(1, 6.2, 13.4, 34, 3.4, .25), down=(-1, 6.4, 15.6, -66, -4, -.45), down_side=(1, 3.4, 13.4, -14, -5, -.3), up_side_left=(-1, 5.0, 15.6, 22, 5.5, .2)), sweep=((160, 46), 21.0, 'over'), **feet(.75)),
        Pose(**g, at=(6.2, 0, -4.4), twist=-10, look=8, lean=36, nod=10, rh=(11.4, 1.6, 8.0), way=(4, -20), edge=(0, -90), face='shout', wind=(-.4, 0, .9), flap=1.5, seen=only((6.2, 0, -4.4), up=(1, 4.6, 10.2, 10, 4.5, .4), up_side_left=(-1, 3.6, 9.4, -6, 5.0, .1)), sweep=((8, 70), 18.0, 'over'), **feet(1.06)),
        Pose(**g, at=(6.0, 0, -3.8), twist=-8, look=6, lean=32, nod=8, rh=(11.0, 1.8, 8.2), way=(4, -19), edge=(0, -90), face='grit', wind=(-.1, 0, .3), flap=.6, seen=only((6.0, 0, -3.8), up=(1, 4.6, 9.4, 14, 4.5, .4), up_side_left=(-1, 3.6, 8.2, -2, 5.0, .1)), **feet(1.04)),
        Pose(**g, at=(5.8, 0, -4.0), twist=-8, look=6, lean=32, nod=9, rh=(11.0, 1.8, 8.0), way=(6, -21), edge=(0, -90), face='grit', seen=only((5.8, 0, -4.0), up=(1, 4.6, 10.2, 10, 4.5, .4), up_side_left=(-1, 3.6, 9.4, -6, 5.0, .1)), **feet(1.0)),
        Pose(**g, at=(3.0, 0, -1.8), twist=2, look=-2, lean=14, rh=(7.4, 3.0, 8.8), way=(34, -34), edge=(34, -90), face='firm', seen=only((3.0, 0, -1.8), up=(1, 5.4, 9.6, -16, 1.0), up_side_left=(-1, 3.8, 9.4, -22, 4.0), side_left=(-1, 4.6, 9.8, -24, 4.6)), **feet(.55)),
    ]


def sweep(kit):
    """Level, from far on his left round to far on his right: whoever stands there goes along."""
    g = dict(kit=kit, grip=-5.0)
    stride = lambda k: dict(lf=(-3.6 + 11.0 * k, -3.4, 2.2 * math.sin(math.pi * min(1, k)), 12 * math.sin(math.pi * min(1, k)), -12), rf=(6.0 - 9.4 * k, 3.6, 0, -30 * k, 22))
    return [
        Pose(**g, at=(1.8, -.4, -1.6), twist=-28, look=20, lean=10, rh=(6.2, -1.4, 9.6), way=(-62, -14), edge=(-150, 0), face='firm', seen=across_him(1.8, 9.8, -6, (1.8, -.4, -1.6), side=(-1, .4, 11.6, -4, 4.4), side_left=(1, .6, 8.6, -10, -4.6)), **stride(0)),
        Pose(**g, at=(.4, -1.0, -2.6), twist=-48, look=38, lean=10, tilt=-5, rh=(3.4, -4.8, 10.6), way=(-112, -8), edge=(-20, 0), face='firm', wind=(.1, -.3, -.3), seen=across_him(4.2, 10.4, 2, (.4, -1.0, -2.6), side=(-1, 1.6, 12.4, 6, 4.6), side_left=(1, 2.4, 9.0, -2, -5.0)), **stride(0)),
        Pose(**g, at=(-.2, -1.2, -3.0), twist=-58, look=46, lean=12, tilt=-6, rh=(2.0, -5.8, 10.6), way=(-128, -8), edge=(-36, 0), face='grit', wind=(.1, -.3, -.3), seen=across_him(5.2, 10.4, 8, (-.2, -1.2, -3.0), side=(-1, 2.6, 12.6, 12, 4.6), side_left=(1, 3.4, 9.4, 4, -5.0)), **stride(.05)),
        Pose(**g, at=(3.8, -.2, -2.0), twist=-8, look=6, lean=14, rh=(10.4, .6, 11.8), way=(-14, 2), edge=(76, 0), face='shout', wind=(-.7, 0, .3), flap=1.4, seen=only((3.8, -.2, -2.0), up=(1, 4.6, 12.0, 18, 4.5, .4, 1)), sweep=((-130, -6), 16.0), **stride(.7)),
        Pose(**g, at=(4.6, .6, -1.6), twist=42, look=-32, lean=6, tilt=6, rh=(7.0, 8.0, 12.6), way=(62, 8), edge=(150, 0), face='shout', wind=(-.6, -.6, .3), flap=1.2, seen=only((4.6, .6, -1.6), down_side=(-1, 4.6, 11.0, -20, -5.5), side=(1, 1.6, 10.4, -22, -6.5), up_side_left=(1, 5.4, 13.4, 8, 5.2, 0, 1), side_left=(-1, 1.6, 13.4, 8, 6.0, .2, 1)), sweep=((-50, 0), 17.0), **stride(1)),
        Pose(**g, at=(4.6, .9, -1.4), twist=58, look=-46, lean=2, tilt=8, rh=(2.4, 9.4, 13.6), way=(108, 16), edge=(-162, 0), face='shout', wind=(-.2, -.9, .2), flap=.7, seen=aside(7.6, 13.6, 22, (4.6, .9, -1.4), edge=1), sweep=((40, 6), 17.0), **stride(1.02)),
        Pose(**g, at=(4.0, .7, -1.8), twist=50, look=-40, lean=4, tilt=6, rh=(3.0, 9.0, 12.8), way=(102, 10), edge=(-168, 0), face='grit', wind=(0, -.4, -.3), seen=aside(7.4, 12.6, 15, (4.0, .7, -1.8), edge=1), **stride(1)),
        Pose(**g, at=(2.0, .2, -1.2), twist=24, look=-18, lean=6, rh=(4.8, 6.4, 10.4), way=(82, -16), edge=(82, -90), face='firm', seen=aside(6.2, 10.6, -14, (2.0, .2, -1.2)), **stride(.6)),
    ]


def charge(kit):
    """The third: his left shoulder goes ahead, and all of him behind it; the axe trails."""
    g = dict(kit=kit, grip=-5.0)
    low = dict(wind=(-1, 0, .1), flap=2.0, face='shout')
    return [
        Pose(**g, at=(.2, 0, -1.8), twist=14, look=-10, lean=12, rh=(2.2, 7.4, 10.4), way=(112, -10), edge=(22, 0), face='firm', seen=only((.2, 0, -1.8), side=(-1, 3.6, 10.0, -12, -5.4), up_side=(1, 5.8, 10.4, -18, -4.8), side_left=(1, 3.4, 12.6, -6, 5.2)), **feet(.2)),
        Pose(**g, at=(-2.2, .2, -3.6), twist=32, look=-26, lean=20, tilt=-4, rh=(-1.4, 8.0, 9.4), way=(146, -8), edge=(50, 0), face='grit', wind=(.2, 0, -.2), seen=only((-2.2, .2, -3.6), side=(-1, 4.2, 10.4, -8, -5.4), up_side=(1, 5.6, 9.6, -22, -5.0), down_side_left=(1, 2.4, 14.4, 6, 5.6, 0, 1)), rf=(-6.4, 3.6, 0, -20, 20), lf=(3.0, -3.0, 0, 0, -8)),
        Pose(**g, at=(4.0, 0, -2.4), twist=44, look=-36, lean=36, nod=8, rh=(-1.0, 7.4, 11.2), way=(164, -2), edge=(70, 0), seen=only((4.0, 0, -2.4), down=(-1, 8.4, 12.4, 14, 4.0, .2, 1), up_side=(-1, .6, 9.8, -10, -7.0, -.25), up=(1, 5.6, 9.8, -38, -4.0, -.3), down_side_left=(1, 2.4, 13.8, 10, 6.0, .1, 1)), rf=(-7.6, 3.0, 1.6, -62, 8), lf=(9.6, -2.8, 1.6, 14, -6), **low),
        Pose(**g, at=(6.4, 0, -2.6), twist=50, look=-42, lean=36, nod=8, rh=(1.0, 7.6, 11.4), way=(168, 0), edge=(74, 0), seen=only((6.4, 0, -2.6), down=(-1, 8.4, 12.6, 14, 4.0, .2, 1), up_side=(-1, .6, 10.0, -10, -7.0, -.25), up=(1, 5.6, 10.0, -38, -4.0, -.3), down_side_left=(1, 2.4, 14.0, 10, 6.0, .1, 1)), rf=(11.4, 3.0, 1.2, 14, 8), lf=(-5.6, -2.8, 2.0, -64, -6), **low),
        Pose(**g, at=(9.4, 0, -2.4), twist=58, look=-50, lean=32, tilt=6, nod=6, rh=(3.6, 8.2, 12.0), way=(160, 6), edge=(66, 0), seen=only((9.4, 0, -2.4), down=(-1, 8.4, 13.2, 20, 4.0, .2, 1), up_side=(-1, .6, 10.6, -10, -7.0, -.25), up=(1, 5.6, 10.6, -38, -4.0, -.3), down_side_left=(1, 2.4, 14.6, 16, 6.0, .1, 1)), rf=(13.6, 2.8, 0, 0, 10), lf=(-1.4, -3.2, 0, -44, -12), wind=(-.95, 0, .4), flap=1.6, face='shout'),
        Pose(**g, at=(9.2, 0, -1.8), twist=56, look=-48, lean=24, tilt=5, nod=2, rh=(3.6, 8.6, 13.0), way=(156, 12), edge=(66, 0), seen=only((9.2, 0, -1.8), down=(-1, 8.4, 13.8, 26, 4.0, .2, 1), up_side=(-1, .6, 11.2, -10, -7.0, -.25), up=(1, 5.6, 11.2, -38, -4.0, -.3), down_side_left=(1, 2.4, 15.2, 22, 6.0, .1, 1)), rf=(13.4, 2.8, 0, 0, 10), lf=(-1.0, -3.2, 0, -38, -12), wind=(-.5, 0, .5), flap=.8, face='shout'),
        Pose(**g, at=(8.0, 0, -2.0), twist=40, look=-32, lean=16, rh=(4.6, 8.2, 11.2), way=(130, -4), edge=(40, 0), seen=aside(5.6, 11.6, 4, (8.0, 0, -2.0), edge=1, down=None, down_side=None, up=None, side=dict(x=4.0), side_left=dict(x=4.0)), rf=(12.4, 3.0, 0, 0, 12), lf=(1.0, -3.2, 0, -22, -12), wind=(-.1, 0, -.3), face='grit'),
        Pose(**g, at=(4.4, 0, -1.4), twist=18, look=-14, lean=10, rh=(5.4, 5.4, 9.8), way=(88, -26), edge=(88, -90), seen=aside(5.6, 10.6, -16, (4.4, 0, -1.4), down=None, down_side=None, up=None, up_side=None, side=dict(x=3.8), side_left=dict(x=3.6), down_side_left=None), rf=(6.6, 3.2, 1.0, 8, 16), lf=(1.6, -3.2, 0, 0, -12), face='firm'),
    ]


def slam(kit):
    """He heaves it up and holds it over his shoulder (0 to 3; while the attack is held he stays in 2 and 3); then he leaps, and comes down with it (4 to 7)."""
    g = dict(kit=kit, grip=-5.0)
    up = dict(twist=36, look=-28, lean=-5, tilt=4, face='grit')
    base = dict(rf=(-4.2, 3.8, 0, 0, 28), lf=(3.4, -3.4, 0, 0, -12))
    return [
        Pose(**g, at=(-.2, 0, -2.8), twist=10, look=-6, lean=14, rh=(4.8, 6.2, 9.4), way=(84, -18), edge=(84, 60), face='grit', seen=aside(5.6, 10.4, -8, (-.2, 0, -2.8), edge=1), **base),
        Pose(**g, at=(-1.0, .2, -1.0), rh=(-.4, 8.8, 16.4), way=(140, 50), edge=(0, 50), wind=(0, 0, -.2), seen=aside(7.4, 18.8, 62, (-1.0, .2, -1.0), edge=1), **up, **base),
        Pose(**g, at=(-1.6, .3, -1.8), rh=(-1.0, 9.0, 17.6), way=(148, 48), edge=(0, 50), flow=.1, wind=(-.3, .2, .3), flap=.5, seen=aside(8.2, 19.8, 55, (-1.6, .3, -1.8), edge=1), **up, **base),
        Pose(**g, at=(-1.6, .3, -2.2), rh=(-1.0, 9.0, 17.2), way=(152, 44), edge=(0, 50), flow=.6, wind=(-.3, .2, .3), flap=.8, seen=aside(8.2, 19.8, 51, (-1.6, .3, -2.2), edge=1), **up, **base),
        Pose(**g, at=(3.0, 0, 4.4), twist=26, look=-20, lean=8, rh=(2.6, 8.8, 24.0), way=(140, 56), edge=(0, 40), face='shout', wind=(-.3, 0, -.9), flap=1.6, rf=(-1.6, 3.2, 6.4, -50, 14), lf=(4.6, -2.8, 7.2, -10, -10), sweep=((170, 20), 20.0, 'over'), seen=aside(7.8, 19.0, 50, (3.0, 0, 4.4), edge=1)),
        Pose(**g, at=(6.4, 0, -5.4), twist=-10, look=8, lean=42, nod=12, rh=(11.8, 1.8, 7.4), way=(4, -16), edge=(0, -90), face='shout', wind=(-.3, 0, 1), flap=1.8, seen=only((6.4, 0, -5.4), up=(1, 4.6, 11.6, 10, 4.5, .4), up_side_left=(-1, 3.6, 11.0, -6, 5.0, .1)), sweep=((8, 80), 19.0, 'over'), rf=(8.6, 3.8, 0, 0, 18), lf=(-1.4, -3.8, 0, -36, -18)),
        Pose(**g, at=(6.0, 0, -4.6), twist=-8, look=6, lean=36, nod=10, rh=(11.2, 2.0, 7.8), way=(6, -19), edge=(0, -90), face='grit', wind=(-.1, 0, .3), flap=.6, seen=only((6.0, 0, -4.6), up=(1, 4.6, 10.2, 10, 4.5, .4), up_side_left=(-1, 3.6, 9.4, -6, 5.0, .1)), rf=(8.6, 3.8, 0, 0, 18), lf=(-1.2, -3.8, 0, -30, -18)),
        Pose(**g, at=(3.4, 0, -2.2), twist=2, look=-2, lean=16, rh=(7.6, 3.2, 8.6), way=(34, -33), edge=(34, -90), face='firm', seen=only((3.4, 0, -2.2), up=(1, 5.4, 9.6, -16, 1.0), up_side_left=(-1, 3.8, 9.4, -22, 4.0), side_left=(-1, 4.6, 9.8, -24, 4.6)), rf=(5.0, 3.6, 0, 0, 18), lf=(.4, -3.4, 0, 0, -14)),
    ]


def check(kit):
    """The Shoulder Check, his Step: low, his left shoulder ahead."""
    g = dict(kit=kit, face='grit', grip=-5.0, edge=(60, 0))
    fly = dict(rh=(-1.4, 7.6, 11.0), way=(164, 0), wind=(-1, 0, .08), flap=2.2)
    return [
        Pose(**g, at=(1.4, 0, -3.2), lean=26, twist=26, look=-20, nod=8, rf=(-5.8, 3.0, 0, -46, 8), lf=(4.6, -2.8, 2.0, 6, -6), seen=only((1.4, 0, -3.2), down=(-1, 8.4, 11.0, 10, 4.0, .2, 1), up_side=(-1, .6, 8.4, -10, -7.0, -.25), up=(1, 5.6, 11.0, -34, -4.0, -.3), down_side_left=(1, 2.4, 12.4, 6, 6.0, .1, 1)), **{**fly, 'rh': (-.4, 7.8, 9.6), 'way': (150, -6), 'wind': (-.6, 0, 0)}),
        Pose(**g, at=(3.0, 0, -1.8), lean=38, twist=44, look=-36, nod=9, rf=(-7.8, 2.8, 2.4, -66, 6), lf=(8.6, -2.8, 2.0, 12, -6), seen=only((3.0, 0, -1.8), down=(-1, 8.4, 12.4, 14, 4.0, .2, 1), up_side=(-1, .6, 9.8, -10, -7.0, -.25), up=(1, 5.6, 9.8, -38, -4.0, -.3), down_side_left=(1, 2.4, 13.8, 10, 6.0, .1, 1)), **fly),
        Pose(**g, at=(3.0, 0, -1.4), lean=36, twist=46, look=-38, nod=9, flow=.35, rf=(-8.2, 2.8, 3.0, -70, 6), lf=(8.0, -2.8, 2.6, 16, -6), seen=only((3.0, 0, -1.4), down=(-1, 8.4, 12.8, 16, 4.0, .2, 1), up_side=(-1, .6, 10.2, -10, -7.0, -.25), up=(1, 5.6, 10.2, -38, -4.0, -.3), down_side_left=(1, 2.4, 14.2, 12, 6.0, .1, 1)), **{**fly, 'rh': (-1.2, 7.6, 11.6)}),
        Pose(**g, at=(-1.0, 0, -3.2), lean=0, twist=20, look=-14, nod=4, rf=(-4.4, 3.4, 0, 0, 20), lf=(5.0, -3.2, 0, 26, -10), rh=(3.0, 7.4, 11.6), way=(100, 4), wind=(.7, 0, .3), flap=-.8, seen=aside(6.2, 12.6, 6, (-1.0, 0, -3.2), down=None, up=None, side=dict(x=4.4), side_left=dict(x=4.0))),
        Pose(**g, at=(-.2, 0, -1.4), lean=4, twist=8, look=-6, nod=4, rh=(4.2, 5.2, 10.0), way=(80, -22), wind=(.2, 0, -.4), seen=aside(5.8, 10.8, 8, (-.2, 0, -1.4), side=dict(x=3.8), side_left=dict(x=3.2)), rf=(-2.4, 3.4, 0, 0, 26), lf=(2.6, -3.2, 0, 0, -12)),
    ]


# As he is hit, and as he falls: where the axe is in the picture while he still has it (x, y, degrees, the side its edge is on).
STRUCK = {'hurt': ((7.4, 14.6, 26, 1), (7.8, 12.4, 6, 1), (6.8, 9.8, -18, -1), (6.4, 10.2, -8, -1), (6.2, 11.4, 8, -1)), 'death': ((7.4, 14.6, 26, 1), (6.8, 9.4, -24, -1), (7.0, 7.4, -14, 1), (7.0, 5.0, -8, 1))}
