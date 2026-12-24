"""What lies over what in each of its eight views: whatever is nearer to us, or higher, as we look down on it."""
from .drawing import DEPTH, barrel, bed, board, canvas, cargo, cloth, coil, facing, fallen, fist, harness, hem, hub, lamp, lantern, mouth, opens, peeks, rags, sleeve, arm_of, under, wheel, whole
from .skeleton import FRONT, RAIL, REAR, TRACK, View, staged

VIEWS = {'down': View(-90), 'down-side': View(-45), 'side': View(0), 'up-side': View(45), 'up': View(90),
         'up-side-left': View(135), 'side-left': View(180), 'down-side-left': View(225)}


def draw(name, pose):
    cv, v, pose = canvas(), VIEWS[name], staged(name, pose)
    c, b = pose.chassis(), pose.bed()

    def key(q, more=0.0):
        return v.near(q[0], q[1]) + DEPTH * q[2] + more
    parts = [(-60, under(cv, v, pose)), (0, bed(cv, v, pose))]
    for side in (1, -1):
        ours = facing(v, c, 0, side)
        for front in (True, False):
            if f'{"right" if side > 0 else "left"} {"front" if front else "back"} wheel' in pose.off:
                if pose.fallen:
                    p = fallen(cv, v, pose, side, front)
                    parts.append(((90 if v.near(0, side) + v.near(.3 if front else -.3, 0) > .2 else -95), p))
                continue
            at = c(FRONT if front else REAR, side * TRACK, 6)
            # It stands outside the bed: before it on the side that we see, behind it on the other. The rope (30) hangs on the bed behind them,
            # the barrel (30) stands out between the two. Straight from the front or the back the nearer pair is before it, the other behind.
            if abs(ours) > .12:
                place = (-80 if ours < 0 else 31 if side > 0 or facing(v, c, 1 if front else -1) > .1 else 29) + .01 * key(at)
            else:
                place = (40 if key(at) > key(c(0, 0, 6)) else -80) + key(at)
            parts.append((place, wheel(cv, v, pose, side, front)))
            if ours > -.1:
                parts.append((place + .05, hub(cv, v, pose, side, front)))
    parts.append((20, cloth(cv, v, pose)))
    if opens(v, pose) > .06:
        parts += [(21, mouth(cv, v, pose)), (22, lantern(cv, v, pose, 1)), (22, lantern(cv, v, pose, -1)), (23, rags(cv, v, pose)), (24, hem(cv, v, pose))]
    elif abs(facing(v, b)) < .3:
        near_ = 1 if facing(v, b, 0, 1) > 0 else -1
        parts.append((21, lantern(cv, v, pose, near_)))
    parts.append((26 if facing(v, b) > -.3 else -5, board(cv, v, pose)))
    parts.append((30 if facing(v, b, 0, -1) > -.1 else -90, barrel(cv, v, pose)))
    parts.append((30 if facing(v, b, 0, 1) > .1 else -6, coil(cv, v, pose)))
    ahead = facing(v, b)
    for k, p in harness(cv, v, pose):
        parts.append((60 + .1 * k if ahead > -.1 else -90 + .1 * k, p))
    for side in (1, -1):
        a, e, w = arm_of(pose, side)
        hidden = [p.mask for _, p in parts if p.name in ('canvas', 'board')] if abs(ahead) < .3 else ()
        over = 62 if ahead > -.1 and (abs(ahead) > .3 or facing(v, b, 0, side) > 0) else 12 if ahead > -.1 else -71
        if pose.arms and ahead > 0:                     # one goes by the harness on our side of it, the other beyond it
            over = 70 if facing(v, b, 0, side) > 0 else 50
        dark = next((p for _, p in parts if p.name == 'mouth'), None) if ahead > .3 else None
        parts.append((over + .1 * key(e), sleeve(cv, v, pose, side, hidden, dark)))
        parts.append((over + 7.5 + .1 * key(w), fist(cv, v, pose, side)))
        for f, z in RAIL[side]:
            if (p := peeks(cv, v, pose, f, side, z)):
                parts.append((28, p))
    if ahead < -.1 and not pose.fallen:                 # (from anywhere else a wheel hides it, and it goes out in the fall)
        parts.append((28.5, lamp(cv, v, pose)))
    if pose.cargo:
        parts.append((68 if ahead > -.1 else -69.5, cargo(cv, v, pose)))
    parts = [p for _, p in sorted(parts, key=lambda q: q[0]) if p.mask.getbbox() and p.name not in pose.gone]
    if ahead < -.1:
        parts = [p for p in whole(parts) if p.mask.getbbox()]
    for p in parts:
        p.view, p.tag = v, p.name
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
