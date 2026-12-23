"""What lies over what in each of his eight views: whatever is nearer to us, or higher, as we look down on him."""
import copy

from .drawing import (DEPTH, arm, canvas, cape, chest, faulds, flash, grip, hair, head, leg, shield, shield_frame, shoulder, sleeve, streak_of, swoosh, sword,
                      tasset)
from .skeleton import SWORD, View, heading, mix, staged

VIEWS = {'down': View(-90), 'down-side': View(-45), 'side': View(0), 'up-side': View(45), 'up': View(90),
         'up-side-left': View(135), 'side-left': View(180), 'down-side-left': View(225)}


def tilted(v, pose):
    """A level cut is a thin line where it passes us or goes away from us. So it leans towards each view: it dips on our side of
    him and rises on the far side."""
    def lean(way):
        f, r, _ = heading(way[0], 0)
        return way[0], way[1] - pose.dip * v.near(f, r)
    pose = copy.copy(pose)
    pose.blade, pose.sweep = lean(pose.blade), [(at, lean(way)) for at, way in pose.sweep]
    return pose


def draw(name, pose):
    cv, v, pose = canvas(), VIEWS[name], staged(name, pose)
    if pose.sweep:
        pose = tilted(v, pose)

    def key(q, more=0):
        return v.near(q[0], q[1]) + DEPTH * q[2] + more
    c, h = pose.chest(), pose.hips()
    body = key(c(0, 0, 9), 2)
    parts = [(key(h(0, 0, -2)), faulds(cv, v, pose)), (body, chest(cv, v, pose))]
    behind = v.near(*c.f[:2])                           # above 0 he looks our way: then his cape is behind him; from the side it lies over
    #                                                     his legs and the far arm
    top = key(pose.head()(0, 0, 9), 4)
    parts += [(top, head(cv, v, pose)), (top + .1, hair(cv, v, pose))]
    for side in (1, -1):
        hip, knee, ankle, foot = pose.leg(side)
        parts.append((key(mix(hip, ankle, .5), -4), leg(cv, v, pose, side)))
        parts.append((key(h(8, side * 5, -8), .5), tasset(cv, v, pose, side)))
        a, e, w = pose.arm(side)
        parts.append((key(mix(e, w, .6), 1), arm(cv, v, pose, side)))
        over = key(c(0, side * 11.6, 16), 3)
        parts += [(over - .1, sleeve(cv, v, pose, side)), (over, shoulder(cv, v, pose, side))]
    parts.append((-99 if behind > .3 else body + 1 if behind < -.3 else min(p[0] for p in parts[:2]) - .1, cape(cv, v, pose)))
    f = shield_frame(pose).o
    parts.append((key(f, 4), shield(cv, v, pose)))
    blade, hilt, guard = sword(cv, v, pose)
    held, way = grip(pose)
    mid = tuple(p + 22 * q for p, q in zip(held, way))
    hand = key(held, 4) if 'sword' in pose.apart else key(mix(*pose.arm(SWORD)[1:], .6), .9)
    parts += [(key(mid, 6), blade), (hand, hilt), (max(hand, key(mid, 6)) + .05, guard)]
    if pose.sweep:
        parts.append((key(mid, 5.9), swoosh(cv, v, pose)))
    if pose.thrust:
        parts.append((key(held, .8), streak_of(cv, v, pose)))
    if pose.flash:
        parts.append((99, flash(cv, v, pose)))
    parts = [p for _, p in sorted(parts, key=lambda q: q[0]) if p.mask.getbbox() and p.name not in pose.gone]
    for p in parts:
        p.view = v
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
