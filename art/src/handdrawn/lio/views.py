"""What lies over what in each of his eight views. The solids sort themselves out (drawing.Eye); the order says whose line runs over whose. For him it is the same in every drawing of a view; what he holds comes
before him in one drawing and behind him in the next, so for that it is asked where the two of them meet (sorted_in)."""
import copy

from . import gear
from .drawing import Eye, arm, body, canvas, cape, head, leg, scarf
from .skeleton import VIEWS as YAWS
from .skeleton import K, View, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}
FRONT = ['scarf end', 'satchel', 'left leg', 'right leg', 'skirt', 'body', 'lantern', 'hood', 'left arm', 'right arm', 'cape', 'left pad', 'right pad', 'mantle', 'scarf', 'head', 'hair', 'blade', 'guard', 'grip', 'left blade', 'left guard', 'left grip', 'left hand', 'shield', 'point', 'right hand', 'string', 'arrow']
BACK = ['shield', 'left blade', 'left guard', 'left grip', 'left hand', 'blade', 'guard', 'grip', 'point', 'right hand', 'left leg', 'right leg', 'lantern', 'skirt', 'body', 'satchel', 'left arm', 'right arm', 'head', 'scarf', 'cape', 'left pad', 'right pad', 'mantle', 'hood', 'hair', 'scarf end', 'string', 'arrow']


LOOSE = ['shield', 'left blade', 'left guard', 'left grip', 'left hand', 'blade', 'guard', 'grip', 'point', 'right hand']        # what moves about before him and behind him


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
    e.wears, e.hair, e.face, e.bow = wears, style, looks, pose.kit == 'bow'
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
    under = dict(e.at) if pose.bare else {}
    gear.lay(e, pose)
    for q in pose.bare:                             # crumbs of it (fitted)
        if e.at.get(q, ('', '', ''))[2] in ('grip', 'blade', 'guard', 'string', 'arrow', 'point'):
            if q in under:
                e.at[q] = under[q]
            else:
                del e.at[q]
    e.close()
    if keep is not None:
        keep['at'] = dict(e.at)
    order = sorted_in([n for n in (BACK if v.s > .3 else FRONT) if n not in pose.gone], e.at)
    far = 'left' if v.c > .3 else 'right' if v.c < -.3 else None
    on = e.parts(order, {f'{far} {n}' for n in ('leg', 'arm', 'hand', 'pad')})
    if 'hair' in on and 'head' in on:
        on['hair'].soft = on['head'].mask           # no line between his hair and his brow: the shade there is painted
    for n in ('string', 'arrow'):
        if n in on:
            on[n].edge, on[n].crease, on[n].thin = None, False, True
    parts = [p for p in (on[n] for n in order) if p.mask.getbbox()]
    for p in parts:
        p.view = v
    return parts


MANY = K * K                                        # (these were counted at a pixel to a unit)
CRUMB = 6 * MANY                                    # fewer pixels than that are no haft, and no dagger


def fitted(name, pose):
    """The pose with the haft of what he holds cut off behind him, where so little of its end would look out on the other side of him that it is a crumb; and without the crumbs of it that show between his arm and his hair."""
    if pose.holds in gear.DAGGERS:
        return hidden(name, pose)
    if pose.holds in gear.BOWS or pose.holds in gear.CROSSBOWS:
        return one_piece(name, pose)
    if pose.holds not in gear.HEAVY and pose.holds not in gear.STAVES or pose.dropped or pose.butt is not None:
        return pose
    q = staged(name, pose)
    if 'blade' in q.gone:
        return pose
    keep = {}
    draw(name, pose, keep=keep)
    at, v, way, palm = keep['at'], VIEWS[name], q.blade(), q.palm()
    x0, y0 = v.at(*(K * p for p in palm))
    x1, y1 = v.at(*(K * (p + d) for p, d in zip(palm, way)))
    dx, dy = x1 - x0, y1 - y0
    if dx * dx + dy * dy < .04:
        return pose
    held, left, bits = {c for c, s in at.items() if s[2] in ('blade', 'grip', 'right hand', 'left hand')}, [], []
    while held:
        bit = [held.pop()]
        for x, y in bit:
            for c in [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]:
                if c in held:
                    held.remove(c)
                    bit.append(c)
        ts = [((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy) for x, y in bit]
        if len(bit) < CRUMB and max(ts) < -2 and all(at[c][2] == 'grip' for c in bit):
            left.append(max(ts))
        bits.append(bit)
    bare = [c for b in bits if len(b) < CRUMB and b is not max(bits, key=len) for c in b if at[c][2] in ('blade', 'grip')]
    if not left and not bare:
        return pose
    out = copy.copy(pose)
    out.butt, out.bare = max(2.2, -max(left) - 1.0) if left else None, frozenset(bare)
    return out


def one_piece(name, pose):
    """The pose without the crumbs of a bow or a crossbow that show between his legs, or on the other side of his head."""
    if pose.let_go or pose.dropped or 'blade' in pose.gone:
        return pose
    keep = {}
    draw(name, pose, keep=keep)
    at = keep['at']
    ours = ('blade', 'grip', 'string', 'left hand') if pose.holds in gear.BOWS else ('blade', 'grip', 'guard', 'string', 'arrow', 'point', 'left hand', 'right hand')
    left, bits = {c for c, s in at.items() if s[2] in ours}, []
    while left:
        bit = [left.pop()]
        for x, y in bit:
            for c in [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]:
                if c in left:
                    left.remove(c)
                    bit.append(c)
        bits.append(bit)
    limbs = lambda b: sum(at[c][2] in ('blade', 'grip') for c in b)
    most = max(bits, key=limbs, default=None)
    bare = [c for b in bits if b is not most and len(b) < 9 * MANY for c in b if at[c][2] not in ('left hand', 'right hand')]
    if not bare:
        return pose
    out = copy.copy(pose)
    out.bare = frozenset(bare)
    return out


def hidden(name, pose):
    """The pose without a dagger that is behind him, all but a crumb of it."""
    keep = {}
    draw(name, pose, keep=keep)
    gone = ()
    for n, side in (('', 'right '), ('left ', 'left ')):
        mine = [s[2] for s in keep['at'].values() if s[2] in (n + 'blade', n + 'guard', n + 'grip', side + 'hand')]
        if mine.count(n + 'blade') <= 2 * CRUMB and len(mine) - mine.count(n + 'blade') < 4 * MANY or mine.count(n + 'blade') < 3 * MANY:
            gone += (n + 'blade', n + 'guard', n + 'grip')
    if not gone:
        return pose
    out = copy.copy(pose)
    out.gone = (*pose.gone, *gone)
    return out


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
