"""What lies over what in each of its eight views: the hole, the hands on its far rim, its foot, the lip before it, the hands on that, and then all that
stands up out of there, which may lean out over the lip."""
from .drawing import DEPTH, body, canvas, eyes, fangs
from .growth import REEDS, drips, flying, gill, hand, lily, lily_behind, lip, pool, reed, streak
from .skeleton import YAWS, View, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}


def draw(name, pose):
    cv, v, pose = canvas(), VIEWS[name], staged(name, pose)

    h = pose.head()
    ahead = v.near(*h.f[:2])                        # how far its face is turned to us
    foot, top = body(cv, v, pose)
    parts = [(0, foot), (10, top), (10.2, eyes(cv, v, pose)), (10.1, fangs(cv, v, pose)), (10.1 if ahead >= -.3 else 9.8, drips(cv, v, pose))]
    for side in (1, -1):
        for i in range(3):
            out = v.near(*h.way(0, side, 0)[:2])    # (its far gills show only from behind, or one of them stands up like a horn)
            if out < -.2 and ahead > -.3:
                continue
            before = out > .2 or ahead < -.3
            parts.append((10 + (.3 + .01 * i if before else -.3 - .01 * i), gill(cv, v, pose, side, i)))
        w = pose.hand(side)[2]
        parts.append((2 if v.near(*w[:2]) > -4 else -9, hand(cv, v, pose, side)))
    for j, row in enumerate(REEDS):
        q, o = pose.on(row[0], row[1], 5), pose.on(row[0], row[1], 0)
        out = v.near(q[0] - o[0], q[1] - o[1]) + DEPTH * (q[2] - o[2])
        parts.append((10.05 + .001 * j if out > -1.5 and ahead < .5 else 9.5, reed(cv, v, pose, j)))
    parts += [(9.6 if lily_behind(v, pose) else 10.4, lily(cv, v, pose)), (-10, pool(cv)), (1, lip(cv)), (9, streak(cv, v, pose)), (12, flying(cv, v, pose))]
    parts = [p for _, p in sorted(parts, key=lambda q: q[0]) if p.mask.getbbox() and p.name not in pose.gone]
    for p in parts:
        p.view = v
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
