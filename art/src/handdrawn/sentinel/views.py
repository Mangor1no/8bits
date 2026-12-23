"""What lies over what in each of his eight views: whatever is nearer to us, or higher, as we look down on him."""
from .drawing import (DEPTH, LEAKS, arm, canvas, chest, eyes, faulds, grip, helm, leg, neck, shield, shield_frame, shoulder, sleeve, swoosh,
                      sword, tasset, wisp)
from .skeleton import View, mix, staged

VIEWS = {'down': View(-90), 'down-side': View(-45), 'side': View(0), 'up-side': View(45), 'up': View(90),
         'up-side-left': View(135), 'side-left': View(180), 'down-side-left': View(225)}


def draw(name, pose):
    cv, v, pose = canvas(), VIEWS[name], staged(name, pose)

    def key(q, more=0):
        return v.near(q[0], q[1]) + DEPTH * q[2] + more
    c, h = pose.chest(), pose.hips()
    body = c(0, 0, 9)
    parts = [(key(h(0, 0, -2)), faulds(cv, v, pose)), (key(body, 2), chest(cv, v, pose)), (key(c(0, 0, 20), 1), neck(cv, v, pose))]
    top = key(pose.helm()(0, 0, 9), 4)
    parts += [(top, helm(cv, v, pose)), (top + .1, eyes(cv, v, pose))]
    for side in (1, -1):
        hip, knee, ankle, foot = pose.leg(side)
        parts.append((key(mix(hip, ankle, .5), -4), leg(cv, v, pose, side)))
        parts.append((key(h(9, side * 6, -9), .5), tasset(cv, v, pose, side)))
        a, e, w = pose.arm(side)
        parts.append((key(mix(e, w, .6), 1), arm(cv, v, pose, side)))
        over = key(c(0, side * 14, 18), 3)
        parts += [(over - .1, sleeve(cv, v, pose, side)), (over, shoulder(cv, v, pose, side))]
    f = shield_frame(pose).o                            # (right from his left, it covers the shoulder wherever it hangs further out)
    out = v.near(0, -1) > .9 and c(0, -14, 18)[1] - f[1] > 3
    parts.append((max(key(f, 4), over + .1) if out else key(f, 4), shield(cv, v, pose)))
    blade, hilt, guard = sword(cv, v, pose)
    held, way = grip(pose)
    mid = tuple(p + 24 * q for p, q in zip(held, way))
    parts += [(key(mid, 6), blade), (hand := key(held, 4) if 'sword' in pose.apart else key(mix(*pose.arm(1)[1:], .6), .9), hilt)]
    parts.append((max(hand, key(mid, 6)) + .05, guard))    # (over his fist, too, where the sword points at us)
    if pose.sweep:
        parts.append((key(mid, 5.9), swoosh(cv, v, pose)))
    for n, leak in enumerate(LEAKS):                    # behind his helm in every view: it is what everybody knows him by
        parts.append((min(key(c(*leak[0]), -1), top - 1 if n < 3 else 99), wisp(cv, f'smoke {n + 1}', v, pose, leak)))
    return [p for _, p in sorted(parts, key=lambda q: q[0]) if p.mask.getbbox() and p.name not in pose.gone]


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
