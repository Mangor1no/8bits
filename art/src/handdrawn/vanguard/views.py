"""What lies over what in each of its eight views: its solids sort themselves out (drawing.Eye), the lines between them go round the near ones."""
from .drawing import Eye, banner, canvas, captain, cloak, flood, great, heap, helm, man
from .skeleton import PLACES, YAWS, View, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}
MEN = [f'man {i}' for i in range(len(PLACES))]
FANS = {'side': 40, 'side-left': -40, 'down-side': 14, 'down-side-left': -14, 'up-side': 10, 'up-side-left': -10}
STREAMS = {'down': -1, 'down-side': -1, 'side': 1, 'up-side': 1, 'up': 1, 'up-side-left': 1, 'side-left': -1, 'down-side-left': -1}          # his banner is in his right hand, and flies off to that side
PARTS = ['flood', *(p for m in MEN for p in (m, f'{m} shield', f'{m} hand')), 'shield', 'cloak', 'legs', 'body', 'left arm', 'right arm', 'left hand', 'head', 'crest', 'staff', 'cloth', 'right hand']


def whole(e, names, least=16):
    """A corner of cloth that a fold cuts off from the rest is a crumb in the air: away with it."""
    for name in names:
        left = {q for q, it in e.at.items() if it[2] == name}
        while left:
            one, edge = set(), [left.pop()]
            while edge:
                x, y = q = edge.pop()
                one.add(q)
                for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if n in left:
                        left.discard(n)
                        edge.append(n)
            if len(one) < least:
                for q in one:
                    del e.at[q]


def draw(name, pose):
    cv, v, pose = canvas(), VIEWS[name], staged(name, pose)
    e = Eye(cv, v)
    e.streams, e.fans = STREAMS[name], FANS.get(name, 0)
    if 'flood' not in pose.gone:
        flood(e, pose)
    for i in range(len(PLACES)):
        if i not in pose.gone:
            man(e, pose.man(i), pose.ground(), MEN[i])
    if 'shield' not in pose.gone:
        great(e, pose)
    if 'captain' not in pose.gone:
        if pose.heap:
            heap(e, pose)
        else:
            captain(e, pose)
            cloak(e, pose)
        helm(e, pose)
    if 'banner' not in pose.gone:
        banner(e, pose)
    whole(e, ('cloth', 'cloak', 'crest'))
    parts = [p for p in e.parts(PARTS).values() if p.mask.getbbox()]
    for p in parts:
        p.view = v
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
