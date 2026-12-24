"""What lies over what in each of its eight views: its solids sort themselves out (drawing.Eye), the lines between them go round the near ones."""
from PIL import ImageChops

from .drawing import PALER, Eye, arm, body, canvas, chain, echo, eyes, head, rim, stars, table
from .skeleton import TOP, YAWS, View, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}
PARTS = ['table', 'body', 'right arm', 'left arm', 'chain', 'head', 'right hand', 'left hand']
NIGHTLY = {'body', 'right arm', 'left arm', 'head', 'right hand', 'left hand'}
_was = {}


def shape(name, pose):
    """All of it but the table, as one mask."""
    if (name, id(pose)) not in _was:
        m = None
        for p in figure(name, pose):
            if p.name != 'table':
                m = p.mask if m is None else ImageChops.lighter(m, p.mask)
        _was[name, id(pose)] = m, pose               # (the pose is kept, so its id is)
    return _was[name, id(pose)][0]


def figure(name, pose):
    cv, v, pose = canvas(), VIEWS[name], staged(name, pose)
    e = Eye(cv, v)
    if 'table' not in pose.gone:
        table(e, pose)
    if 'it' not in pose.gone:
        if pose.sink > 0:
            e.over = TOP
        body(e, pose)
        for side in (1, -1):
            if f'{side} arm' not in pose.gone:
                arm(e, pose, side)
        chain(e, pose)
        head(e, pose)
        rim(e, NIGHTLY)
        eyes(e, pose)
        stars(e, {'body', 'head', 'right arm', 'left arm'})
    far = 'left' if v.c > .3 else 'right' if v.c < -.3 else None
    on = e.parts(PARTS, {n for n in PARTS if far and n.startswith(far)})
    parts = [p for p in on.values() if p.mask.getbbox()]
    for p in parts:
        if pose.fade and p.name in NIGHTLY:
            p.remap(PALER[pose.fade])
            p.edge = PALER[pose.fade].get('o', 'o')
        p.view = v
    return parts


def draw(name, pose):
    parts = figure(name, pose)
    was = [shape(name, b) for b in pose.before[:pose.echoes] if b is not pose]
    was = [m for m in was if m is not None]
    if was:
        p = echo(canvas(), was)
        p.view = VIEWS[name]
        parts.insert(0, p)
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
