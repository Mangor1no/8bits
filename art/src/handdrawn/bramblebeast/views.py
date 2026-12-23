"""What lies over what in each of his eight views: whatever is nearer to us, or higher, as we look down on him."""
from .drawing import DEPTH, body, canvas, crest, ear, eyes, head, jaw, leg, mane, swoosh, tail, tusk, wound
from .skeleton import View, staged

VIEWS = {'down': View(-90), 'down-side': View(-45), 'side': View(0), 'up-side': View(45), 'up': View(90),
         'up-side-left': View(135), 'side-left': View(180), 'down-side-left': View(225)}


def draw(name, pose):
    cv, v, pose = canvas(), VIEWS[name], staged(name, pose)

    def key(q, more=0):
        return v.near(q[0], q[1]) + DEPTH * q[2] + more
    mid = key(pose.back(-4, 0, 27))
    legs = {n: key(pose.leg(n)[3]) for n in ('rf', 'lf', 'rh', 'lh')}
    parts = []
    for n, k in legs.items():
        far = (n[0] == 'l') == (v.c > .2) and abs(v.c) > .2
        low = pose.lies(n) and not far and v.s < .9                  # (on the ground beside him as he lies, else under his belly)
        parts.append((mid + 36 if low else -200 + k, leg(cv, v, pose, n, far)))
    parts += [(mid, body(cv, v, pose)), (mid + 31, mane(cv, v, pose))]
    parts += [(mid - 60, p) for p in crest(cv, v, pose, False)] + [(mid + 30, p) for p in wound(cv, v, pose)] + [(mid + 32, p) for p in crest(cv, v, pose, True)]
    if name != 'down':                                               # (from the front all of him stands before it)
        parts.append((mid + 33 if v.s > .2 else mid - 59, tail(cv, v, pose)))
    f = pose.skull()
    ahead = v.near(*f.f[:2])                                         # whether his face looks our way
    top = mid + 40 if ahead > -.3 else mid - 50
    parts += [(top, jaw(cv, v, pose)), (top + 1, head(cv, v, pose)), (top + 3, eyes(cv, v, pose))]
    for side in (1, -1):
        out = v.near(*(side * q for q in f.r[:2]))
        parts.append((top + (2 if out > -.2 else -1), tusk(cv, v, pose, side)))
        parts.append((top + (2.5 if out > -.5 and ahead > -.3 or ahead <= -.3 else -2), ear(cv, v, pose, side)))
    if pose.sweep:
        parts.append((top + 4, swoosh(cv, v, pose)))
    return [p for _, p in sorted(parts, key=lambda q: q[0]) if p.mask.getbbox() and p.name not in pose.bare]


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
