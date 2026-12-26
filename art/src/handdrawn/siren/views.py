"""What lies over what in each of her eight views. The rock isn't drawn, but it hides what is behind it: her tail goes over its edge."""
import math

from lib.plate import Frame

from .drawing import DEPTH, arm, body, canvas, crescent, drops, faces, fin, flag, fringe, hair, hand, inked, rock, smears, tail
from .heads import head
from .skeleton import SEAT, View, mix, staged

VIEWS = {'down': View(-90), 'down-side': View(-45), 'side': View(0), 'up-side': View(45), 'up': View(90),
         'up-side-left': View(135), 'side-left': View(180), 'down-side-left': View(225)}
_rock = {}


def behind_rock(p, v, pts):
    """Leaves out what the rock hides: what is on its far side, where the rock stands before it. pts: the line that carries the part."""
    if 'mask' not in _rock:
        _rock['mask'] = rock(canvas()).mask
    m = _rock['mask'].load()
    seen = [(*p.cv.xy(*v.at(*q)), v.near(*q[:2]), q[2]) for q in pts]
    for x, y in inked(p.mask):
        if m[x, y]:
            _, _, n, z = min(seen, key=lambda s: (s[0] - x) ** 2 + (s[1] - y) ** 2)
            if n < -1 and z < SEAT + 2:
                p.mask.putpixel((x, y), 0)
    return p


def draw(name, pose):
    cv, v, pose = canvas(), VIEWS[name], staged(name, pose)

    def key(q, more=0):
        return v.near(q[0], q[1]) + DEPTH * q[2] + more
    turn = faces(v, pose.head() if abs(pose.pitch) < 60 else Frame(pose.at).turned(yaw=pose.turn))
    axis = pose.body(0, 0, 9)
    mid = key(axis)
    pts = pose.tail_at(18)
    lap, root = pts[5], pts[-1]
    parts = [(mid, body(cv, v, pose))]
    t = tail(cv, v, pose)
    f = fin(cv, v, pose, name)
    if SEAT - 6 < pose.at[2] < SEAT + 12 and not pose.cut:
        t, f = behind_rock(t, v, pts), behind_rock(f, v, [root, *pts[-3:]])
    over = v.near(*lap[:2]) > v.near(*axis[:2]) - 1
    parts.append((mid + 6 if over else mid - 6, t))
    ahead = v.near(*root[:2]) - v.near(*pts[-5][:2])
    parts.append((mid + 7 if root[2] > SEAT + 8 and over else mid + 7 if ahead > 0 and v.near(*root[:2]) > -4 else mid - 7, f))
    top = mid + 30
    hood = head(cv, v, pose, turn)
    parts.append((top, hood[0]))
    parts.append((top + 2.5 if abs(turn) < 3 else top + 3.5, hood[1]))
    if len(hood) > 2:
        parts.append((top + 1, hood[2]))
    parts.append((mid - 40, hair(cv, v, pose, name, True)))
    parts.append((top + 3 if abs(turn) > 2 else mid + 3, hair(cv, v, pose, name, False)))
    for side in (1, -1):
        p, n = fringe(cv, v, pose, side, name)
        if abs(turn) < 3:
            parts.append((top + 2 if n > v.near(*axis[:2]) - 1 else top - 1, p))
        elif n > v.near(*axis[:2]):
            parts.append((top - 1, p))
    for side in (1, -1):
        s, e, w = pose.arm(side)
        n = v.near(*mix(e, w, .4)[:2]) - v.near(*axis[:2])
        ours = n > (-1.5 if abs(turn) < 3 else 1)
        at = top + 10 if ours else mid - 12
        parts.append((at + .01 * n, arm(cv, v, pose, side)))
        held = side < 0 and pose.flag and 'flag' not in pose.gone
        if held:
            cloth, staff = flag(cv, v, pose, name)
            shown = top + 6 if name in ('up', 'up-side-left') and not pose.hugs else at                  # (never behind her hair)
            parts += [(shown + 1, cloth), (shown + 1.5, staff)]
            if shown != at:
                parts.append((shown + 2, hand(cv, v, pose, side)))
                continue
        parts.append((at + 2, hand(cv, v, pose, side)))
    if pose.smears:
        parts.append((top + 14, smears(cv, v, pose, name)))
    if pose.sweep:
        parts += [(top + 14, crescent(cv, v, pose, True)), (mid - 50, crescent(cv, v, pose, False))]
    if pose.drops:
        parts.append((top + 20, drops(cv, v, pose)))
    parts = [p for _, p in sorted(parts, key=lambda q: q[0]) if p.mask.getbbox() and p.name not in pose.gone]
    if pose.cut:                                                                # what is under water isn't seen
        row = round(cv.gy - DEPTH * (pose.cut[0] * v.s - pose.cut[1] * v.c))
        for p in parts:
            p.mask.paste(0, (0, row, cv.w, cv.h))
        if pose.at[0] > 10 and v.s > .5:                                        # (away from us she dives behind the rock)
            m = _rock.setdefault('mask', rock(canvas()).mask)
            for p in parts:
                p.mask.paste(0, (0, 0), m)
        parts = [p for p in parts if p.mask.getbbox()]
    for p in parts:
        p.view = v
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
