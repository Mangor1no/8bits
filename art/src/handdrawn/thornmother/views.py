"""The five views of her, each a list of parts, back to front. The three on the left are these, mirrored."""
import math

from PIL import ImageChops

from lib.pen import patches

from .drawing import CANES, VEIL, arm, cane, cane_line, canvas, crack, fist, gown, heart, inked, smears, sparks, tears, trunk, veil, whip
from .heads import head
from .skeleton import View, staged

VIEWS = {'down': View(-90), 'down-side': View(-45), 'side': View(0), 'up-side': View(45), 'up': View(90)}
BARE = {'side': (64,), 'up-side': (64,)}                # the strands that would hang over her face there

def draw(name, pose):
    cv, v, bare, pose = canvas(), VIEWS[name], BARE.get(name, ()), staged(name, pose)
    facing = name in ('down', 'down-side', 'side')      # we see her face, and what she holds
    lines = {k: cane_line(v, pose, c) for k, c in enumerate(CANES)}
    strands = {100 + k: cane_line(v, pose, c, True) for k, c in enumerate(VEIL) if c[0] not in bare}
    order = sorted(lines, key=lambda k: lines[k][2])
    behind = [k for k in order if facing or lines[k][2] < 0]
    ahead = [k for k in order if k not in behind]
    back, front = veil(cv, v, pose, False, bare), veil(cv, v, pose, True, bare)
    core = [gown(cv, v, pose), trunk(cv, v, pose)]
    top = [*front, sparks(cv, v, pose, {k: q for k, q in strands.items() if q[2] > 0}), *head(cv, name, v, pose)]
    if not facing:
        top = top[-1:] + top[:-1]                       # (from behind the veil hangs over the hood)
    under, held, over = [], [], []                      # her arms: behind her, on her breast under the veil, or before it all
    for side in sorted((-1, 1), key=lambda s: v.near(0, s)):
        free, far = (pose.rh if side > 0 else pose.lh) is not None, v.near(0, side) < -.1
        a = arm(cv, v, pose, side, far=far and not facing or far and name == 'side')
        if name == 'down':
            over.append(a)
        elif name == 'down-side':
            (under if far and not at_face(v, pose, side) else over).append(a)
        elif name == 'side':
            (under if far else over if free else held).append(a)
        elif free and (v.near(*pose.hand(side)[:2]) > 5 or pose.whip and v.near(0, side) > .1):
            over.append(a)
        elif free and shows(a, core + top) > 36:        # (what only peeps out is a stray bit, and so is the arm round the light)
            under.append(a)
    if facing:                                          # the light, on her hands, or, let go of, in her breast
        (held if name == 'side' else over if pose.rh is None or pose.lh is None else core).append(heart(cv, v, pose))
    beyond = None
    if pose.whip:                                       # under the arm that throws it; from behind over it, and her fist over that
        thrower = next((i for i, p in enumerate(over) if p.name == 'right arm'), None)
        beyond, lash = whip(cv, v, pose, split=thrower is None)
        if facing:
            over.insert(thrower, lash)
        else:
            over += [lash] if thrower is None else [lash, fist(cv, v, pose)]
    bang = crack(cv, v, pose) if pose.crack else None
    parts = [smears(cv, v, pose, False), beyond, *(cane(cv, 'thorns', lines[k]) for k in behind),
             sparks(cv, v, pose, {k: lines[k] for k in behind}), *back, *under, *core, *held, *top,
             *(cane(cv, 'thorns', lines[k]) for k in ahead), sparks(cv, v, pose, {k: lines[k] for k in ahead}),
             smears(cv, v, pose, True), *over, bang, tears(cv, v, pose) if pose.drops else None]
    return [p for p in parts if p and p.mask.getbbox()]


def at_face(v, pose, side):
    """That hand is before her face."""
    return math.dist(v.at(*pose.hand(side)), v.at(*pose.head())) < 20


def shows(part, above):
    """The biggest piece of it that nothing hides, in pixels."""
    left = part.mask.copy()
    for p in above:
        left = ImageChops.subtract(left, p.mask)
    return max(map(len, patches(inked(left))), default=0)


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
