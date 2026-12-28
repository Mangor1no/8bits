"""What lies over what in each of his eight views. The solids sort themselves out (drawing.Eye); the order says whose line runs over whose. For him it is the same in every drawing of a view; what he holds comes
before him in one drawing and behind him in the next, so for that it is asked where the two of them meet (sorted_in)."""
from . import gear
from .drawing import Eye, arm, body, canvas, cape, head, leg, scarf
from .skeleton import VIEWS as YAWS
from .skeleton import View, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}
FRONT = ['scarf end', 'satchel', 'left leg', 'right leg', 'skirt', 'body', 'lantern', 'hood', 'left arm', 'right arm', 'cape', 'left pad', 'right pad', 'mantle', 'scarf', 'head', 'hair', 'blade', 'guard', 'grip', 'left hand', 'shield', 'right hand']
BACK = ['shield', 'left hand', 'blade', 'guard', 'grip', 'right hand', 'left leg', 'right leg', 'lantern', 'skirt', 'body', 'satchel', 'left arm', 'right arm', 'head', 'scarf', 'cape', 'left pad', 'right pad', 'mantle', 'hood', 'hair', 'scarf end']


LOOSE = ['shield', 'left hand', 'blade', 'guard', 'grip', 'right hand']        # what moves about before him and behind him


def sorted_in(order, at):
    """The order with each loose part put in where the fewest of its neighbours in the picture lie wrong: under what is nearer than it is where they touch, over what is farther."""
    over = {}
    for (x, y), (d, _, part, _) in at.items():
        for q in ((x + 1, y), (x, y + 1), (x + 1, y + 1), (x + 1, y - 1)):
            o = at.get(q)
            if o and o[2] != part:
                k = (part, o[2]) if d > o[0] else (o[2], part)
                over[k] = over.get(k, 0) + 1
    out = [n for n in order if n not in LOOSE]
    for n in LOOSE:
        if n not in order:
            continue
        was = [m for m in order if m in out]        # where it would be: that decides between places that are equally good
        home = sum(1 for m in was if order.index(m) < order.index(n))
        wrong = lambda i: (sum(over.get((m, n), 0) for m in out[:i]) + sum(over.get((n, m), 0) for m in out[i:]), abs(i - home))
        out.insert(min(range(len(out) + 1), key=wrong), n)
    return out


def draw(name, pose, cv=None, wears='wick', style='short', looks='male', only=None, keep=None):
    """wears: the shape of his clothes (outfits.py); style: his hair; looks: his face. only 'held': what he holds, without him. keep: a dict that gets what one sees where, and how near he himself is there."""
    cv, v, pose = cv or canvas(), VIEWS[name], staged(name, pose)
    e = Eye(cv, v)
    e.wears, e.hair, e.face = wears, style, looks
    if only != 'held':
        body(e, pose)
        for side in (1, -1):
            leg(e, pose, side)
            arm(e, pose, side)
        cape(e, pose)
        scarf(e, pose)
        head(e, pose)
    if keep is not None:
        keep['body'] = {q: a[0] for q, a in e.at.items()}
    gear.lay(e, pose)
    e.close()
    if keep is not None:
        keep['at'] = dict(e.at)
    order = sorted_in([n for n in (BACK if v.s > .3 else FRONT) if n not in pose.gone], e.at)
    far = 'left' if v.c > .3 else 'right' if v.c < -.3 else None
    on = e.parts(order, {f'{far} {n}' for n in ('leg', 'arm', 'hand', 'pad')})
    if 'hair' in on and 'head' in on:
        on['hair'].soft = on['head'].mask           # no line between his hair and his brow: the shade there is painted
    parts = [p for p in (on[n] for n in order) if p.mask.getbbox()]
    for p in parts:
        p.view = v
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
