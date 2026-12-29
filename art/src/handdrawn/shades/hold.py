"""How each view shows what they hold. A pose is planned once, for all eight views; in some of them the blade would then lie over the head, or be gone behind the body, or point at us. `clear` looks for the hold nearest to
the planned one that shows it: its whole length beside the figure, never through a head. In a loop (standing, walking) one hold serves all drawings, or it would twitch."""
import copy
import math

from .skeleton import DEPTH, EYES, clamp, heading, staged

TURNS = range(-98, 99, 14)
TILTS = -42, -28, -14, 0, 14, 28, 42
MOVES = (0, 0, 0), (0, 2, 0), (0, 3.2, 1), (2, 1, 0), (-2, 1, 0), (0, 1.5, 2.2), (2.4, 0, -1), (0, 0, -2), (3.4, -1, 1), (-1.5, 2, 3)


def cost(kind, v, pose, az, el, move, side, plan):
    """How badly this hold shows it. plan: the way it was planned, (to its right, up)."""
    held = kind.HELD
    long, back, wide, tall = held['long'], held.get('back', 2.0), held.get('head', 6.2), held.get('tall', 5.4)
    b = pose.build
    body = pose.hips().o
    q = pose.fist(side)
    q = tuple(p + m * (side if i == 1 else 1) for i, (p, m) in enumerate(zip(q, move)))
    a = pose.shoulder(side)
    far = math.dist(a, q)
    if far > (b.upper + b.lower) * 1.02:
        return 1e6
    way = heading(az + pose.turn, el)
    head = pose.head()
    hx, hz = v.at(*head(-.2, 0, .4))
    near = lambda p: -v.s * p[0] + v.c * p[1] + DEPTH * p[2]
    hn, bn, bx = near(head.o), near((body[0], body[1], body[2] + 2)), v.at(*body)[0]
    top, foot = v.at(*pose.chest()(0, 0, b.neck))[1], v.at(body[0], body[1], 0)[1]
    c = 0.0
    n = 9
    for i in range(n):
        d = 1.5 + (long - 1.5) * i / (n - 1)
        p = tuple(x + d * w for x, w in zip(q, way))
        x, z = v.at(*p)
        e = ((x - hx) / (wide + 1.4)) ** 2 + ((z - hz) / (tall + 1.6)) ** 2
        if e < 1:                                   # over its head, or gone behind it
            c += 2.6 if near(p) > hn else 1.8
        elif abs(x - bx) < 4.4 and foot - 1 < z < top:
            c += .22 if near(p) > bn else 1.7
        if p[2] < .4:                               # in the ground
            c += 1.5
    x0, z0 = v.at(*q)
    x1, z1 = v.at(*(x + long * w for x, w in zip(q, way)))
    c += 16 * max(0, .82 - math.hypot(x1 - x0, z1 - z0) / long)
    if ((x0 - hx) / wide) ** 2 + ((z0 - hz) / tall) ** 2 < 1:     # its fist before its face
        c += 2.5
    turn = abs((az - plan[0] + 180) % 360 - 180)
    return c + (turn / 42) ** 2 * .8 + ((el - plan[1]) / 30) ** 2 * .7 + math.dist(move, (0, 0, 0)) * .16


def best(kind, name, poses, side, last=None):
    """The hold that serves all these poses in this view: (turn, tilt, move)."""
    v = EYES[name]
    shown = [staged(name, p) for p in poses]
    plans = [p.way if side > 0 else p.off for p in shown]
    out = None
    for turn in TURNS:
        for tilt in TILTS:
            for move in MOVES:
                c = sum(cost(kind, v, p, az + turn * side, clamp(el + tilt, -80, 80), move, side, (az, el)) for p, (az, el) in zip(shown, plans)) / len(shown)
                if last:                            # not far from how the drawing before it holds it
                    c += (abs(turn - last[0]) / 40) ** 2 * .5 + (abs(tilt - last[1]) / 30) ** 2 * .4 + math.dist(move, last[2]) * .12
                if out is None or c < out[0] - 1e-6:
                    out = c, (turn, tilt, move)
    return out[1]


def held(name, pose, hold, side):
    """The pose with this hold in this view."""
    turn, tilt, move = hold
    shown = staged(name, pose)
    az, el = shown.way if side > 0 else shown.off
    q = shown.fist(side)
    new = {('way' if side > 0 else 'off'): (az + turn * side, clamp(el + tilt, -80, 80))}
    if any(move):
        q = tuple(p + m * (side if i == 1 else 1) for i, (p, m) in enumerate(zip(q, move)))
        new['rh' if side > 0 else 'lh'] = q
    pose = copy.copy(pose)
    pose.seen = {**pose.seen, name: {**pose.seen.get(name, {}), **new}}
    return pose


LOOPS = 'idle', 'walk', 'run'


def clear(kind, actions, names=tuple(EYES)):
    """All the kind's drawings, each of them held so that one sees it. (Nothing changes for a kind that says nothing of what it holds.)"""
    if not getattr(kind, 'HELD', None):
        return actions
    out = {}
    for act, (poses, ms) in actions.items():
        poses = [copy.copy(p) for p in poses]
        if act in kind.HELD.get('planned', ()):     # (there every view holds it as it was planned: over its shoulder)
            out[act] = poses, ms
            continue
        for side in kind.HELD.get('sides', (1,)):
            what = 'held' if side > 0 else 'left held'
            for name in names:
                if act in LOOPS:
                    for p in poses:
                        p.build = kind.BUILD
                    h = best(kind, name, poses, side)
                    poses = [held(name, p, h, side) for p in poses]
                else:
                    last = None
                    for i, p in enumerate(poses):
                        p.build = kind.BUILD
                        if what in p.loose or what in p.gone or p.seen.get(name, {}).get('sure'):
                            continue
                        last = best(kind, name, [p], side, last)
                        poses[i] = held(name, p, last, side)
        out[act] = poses, ms
    return out
