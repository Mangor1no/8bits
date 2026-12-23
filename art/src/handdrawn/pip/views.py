"""What lies over what in each of his eight views: whatever is nearer to us, or higher, as we look down on him; and the blanket hides,
pixel by pixel, what is inside it."""
from .drawing import DEPTH, blanket, boy, candle, canvas, cloth, ear, ear_of, faces, fingers, glare, hand, hidden, peg, sleeve, smear
from .skeleton import NECK, View, mix, staged

VIEWS = {'down': View(-90), 'down-side': View(-45), 'side': View(0), 'up-side': View(45), 'up': View(90),
         'up-side-left': View(135), 'side-left': View(180), 'down-side-left': View(225)}


def draw(name, pose):
    cv, v, pose = canvas(), VIEWS[name], staged(name, pose)

    def key(q, more=0):
        return v.near(q[0], q[1]) + DEPTH * q[2] + more
    seen = blanket(v, pose)
    parts = [(0, cloth(cv, v, pose, seen))]
    for side in (1, -1):
        root = ear_of(pose, side)[0]
        parts.append((-1 + .1 * key(root) / 100 - (abs(faces(v, pose.hood())) > 2) * 0, ear(cv, v, pose, side)))
    if abs(faces(v, pose.hood())) <= 2 and pose.lump < .4:
        parts.append((2, glare(cv, v, pose)))
    if pose.lump < .6:
        parts.append((3, peg(cv, v, pose)))
    for k, p in boy(cv, v, pose):
        parts.append((10 + k, hidden(cv, p, seen, pose, k) if k < 200 else p))
    for side in (1, -1):
        held = pose.rh if side > 0 else pose.lh
        s, e, w = pose.arm(side)
        if held is None and pose.lump > .3:
            continue
        if held is None:                                # it is in the blanket: only its fingers are out
            k = faces(v, pose.boy())                    # (from a quarter the far one lies behind him)
            parts.append((5 if abs(k) == 1 and side * k < 0 else 9 if abs(k) == 1 else 40, hidden(cv, fingers(cv, v, pose, side), seen, pose, key(pose.boy()(3, side * 5, 12), 5))))
            continue
        arm, seen_ = sleeve(cv, v, pose, side)
        for (x, y), q in seen_.items():                 # where the body is nearer, it hides the arm
            c = seen.get((x, y))
            if c and c.near > q.near + 1.5:
                at = cv.cx + x, cv.gy - 1 - y
                if 0 <= at[0] < cv.w and 0 <= at[1] < cv.h:
                    arm.mask.putpixel(at, 0)
        parts.append((10 + key(mix(e, w, .4), 2), arm))
        parts.append((10 + key(w, 8), hidden(cv, hand(cv, v, pose, side), seen, pose, key(w, 3))))
        if pose.candle and side < 0:
            parts.append((10 + key(w, 7.9), hidden(cv, candle(cv, v, pose), seen, pose, key(w, 3))))
        if pose.smear and not (pose.candle and side < 0):
            parts.append((10 + key(w, 7.8), hidden(cv, smear(cv, v, pose, side), seen, pose, key(w, 3))))
    parts = [p for _, p in sorted(parts, key=lambda q: q[0]) if p.mask.getbbox() and p.name not in pose.gone]
    for p in parts:
        p.view = v
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
