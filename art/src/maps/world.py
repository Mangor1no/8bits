"""How the regions lie beside each other, and the rule by which one gets from one into the next ("to travel between Wickhaven and Mossback we have to go on a road. This rule should be aligned with other maps in the future
too", the user, 2027-01-02):

1. **Two regions that touch share a road.** It leaves the one where it comes into the other, at the same height (in the south and north: as far from the west), just as broad, and runs straight over the border.
2. **From the village of the one there is road all the way** to the border, and from there to the village of the other.
3. **What else lies on the border goes on beyond it**: walls of rock, rivers, woods.
4. **Lio walks over it.** He comes in where he went out, with the same step; while the next land is fetched one sees him walk on along the road (game/scripts/ui/road.gd).

`BORDERS` holds each of them once. Whichever of the two regions was planned first says what lies there, its neighbour is planned to it; `check`, called by each bake, refuses a map that keeps to none of this. Regions that
are still small (builders/regions.py) have no border yet: one comes into them as before."""
import importlib.util

import numpy as np
from scipy import ndimage

from maps.lay import ROAD, STREET

LESS = {'west': 'east', 'east': 'west', 'north': 'south', 'south': 'north'}

# the region, which side of it, its neighbour: where the middle of the road runs (px from the north, or from the west), how broad it is, and [where else there is what]. `shift`: a neighbour that does not begin where the
# region begins (the sea lies south of Mossback and of Wickhaven, half under each): so many px less it is there
BORDERS = {
    ('wickhaven', 'west', 'mossback'): {'at': 1930, 'wide': ROAD, 'cliffs': [(417, 507), (915, 1004), (1652, 1730)], 'water': [(2306, 2361), (2570, 2621)],
                                        'woods': [(0, 211), (219, 417), (507, 915), (1004, 1258), (1552, 1652), (2017, 2306), (2391, 2564), (2621, 2848)]},
    ('wickhaven', 'east', 'sylvanreach'): {'at': 2190, 'wide': ROAD - 10},
    ('wickhaven', 'south', 'saltmere'): {'at': 4744, 'wide': ROAD, 'shift': -1100, 'water': [(855, 921), (1106, 1182), (2453, 2543)], 'woods': [(84, 226), (469, 631), (921, 1062), (2543, 2907), (2944, 3058), (3168, 3322), (4860, 4990)]},
    ('mossback', 'south', 'saltmere'): {'at': 5162, 'wide': STREET, 'shift': 5044, 'water': [(5946, 6017)], 'woods': [(5240, 5477), (5576, 5693)]},
    ('mossback', 'north', 'frostpeak'): {'at': 1892, 'wide': STREET - 8},
}


def borders(region):
    """[(side, the neighbour, what lies there, as this region counts)]. A side may have two neighbours: the sea lies south of Mossback and of Wickhaven, half under each."""
    got = []
    for (a, side, b), q in BORDERS.items():
        s = q.get('shift', 0)
        if region == a:
            got.append((side, b, {**q, 'there': q['at'] - s}))
        if region == b:
            got.append((LESS[side], a, {**q, **{k: [(x - s, y - s) for x, y in q[k]] for k in ('cliffs', 'water', 'woods') if k in q}, 'at': q['at'] - s, 'there': q['at']}))
    return got


def exits(region, w, h):
    """The ways out of a region, as its json holds them: who steps on `rect` goes over, and comes in at `there` on the other side."""
    got = []
    for side, to, q in borders(region):
        a, n = q['at'] - q['wide'] // 2 - 14, q['wide'] + 28
        got.append({'to': to, 'side': side, 'at': q['at'], 'there': q['there'], 'wide': q['wide'], 'rect': {'west': [0, a, 10, n], 'east': [w - 10, a, 10, n], 'north': [a, 0, n, 10], 'south': [a, h - 10, n, 10]}[side]})
    return got


def over(region, side, w, h, far=90, to=None):
    """The points of its road over this border (to this neighbour, if there are two): [beyond the edge, at the edge, `far` px inside]. They lie in one line: nobody turns a corner on a border."""
    q = next(q for s, n, q in borders(region) if s == side and to in (None, n))['at']
    return {'west': [(-70, q), (0, q), (far, q)], 'east': [(w + 70, q), (w, q), (w - far, q)], 'north': [(q, -70), (q, 0), (q, far)], 'south': [(q, h + 70), (q, h), (q, h - far)]}[side]


def edge(L, side):
    return {'west': np.s_[:, 1], 'east': np.s_[:, L.w - 2], 'north': np.s_[1, :], 'south': np.s_[L.h - 2, :]}[side]


def runs(v, least=6):
    """[(from, to)] of what is set."""
    d = np.diff(np.pad(v.astype(np.int8), 1))
    return [(int(a), int(b)) for a, b in zip(np.nonzero(d > 0)[0], np.nonzero(d < 0)[0]) if b - a >= least]


def woods(L, region):
    """Where a wood comes up to a border it stands on both sides of it: the tall grass under it goes on as it is there, for so far as one sees over it."""
    for side in LESS:
        runs_ = [r for s, _, q in borders(region) if s == side for r in q.get('woods', ())]                 # (of both, if it has two)
        if not runs_:
            continue
        n = L.h if side in ('west', 'east') else L.w
        want = np.zeros(n, bool)
        for a, b in runs_:
            want[max(0, a):max(0, b)] = True
        deep = 120
        d = np.arange(deep)[:, None]
        m = np.broadcast_to(want, (deep, n)).copy()
        keep = ndimage.distance_transform_edt(m) > d * 0.34                                # (it narrows into the land, and ends round)
        new = np.broadcast_to(np.zeros(n, bool), (deep, n)).copy()
        new[m & keep] = True
        here = {'west': np.s_[:, :deep], 'east': np.s_[:, L.w - deep:], 'north': np.s_[:deep, :], 'south': np.s_[L.h - deep:, :]}[side]
        t = {'west': lambda a: a.T, 'east': lambda a: a.T[:, ::-1], 'north': lambda a: a, 'south': lambda a: a[::-1]}[side](new)
        near = {'west': lambda a: a.T, 'east': lambda a: a.T[:, ::-1], 'north': lambda a: a, 'south': lambda a: a[::-1]}[side](np.broadcast_to(d < 46, (deep, n)).copy())
        bare = ~(L.road | L.trod | L.water | L.cobble | L.face | L.soil)[here]
        L.grove[here] = np.where(near, t & bare, L.grove[here] | t & bare)


def check(region, L, village):
    """What a bake asks before it paints: is the road where it has to be, does it go all the way, does what lies on the border go on? -> what is wrong"""
    wrong = []
    ways = (L.road | L.cobble | L.stairs | L.free_way) & ~L.soil
    small = ndimage.binary_dilation(ways, iterations=3)
    name, _ = ndimage.label(small, np.ones((3, 3)))
    x, y = village
    mine = name[max(0, y - 60):y + 60, max(0, x - 60):x + 60]
    mine = np.bincount(mine[mine > 0]).argmax() if (mine > 0).any() else -1
    for side, to, q in borders(region):
        if not importlib.util.find_spec('maps.' + to):                                   # (a neighbour that is not planned yet has nothing to go on from)
            continue
        line = edge(L, side)
        near = [r for r in runs(ways[line]) if r[0] < q['at'] < r[1]]
        if not near:
            wrong.append(f'no road goes over the {side}ern border to {to} at {q["at"]}')
            continue
        a, b = near[0]
        if abs((a + b) / 2 - q['at']) > 7 or abs(b - a - q['wide']) > 20:
            wrong.append(f'the road to {to} runs from {a} to {b} over the {side}ern border; it should be {q["wide"]} broad, its middle at {q["at"]}')
        if name[line][q['at']] != mine:
            wrong.append(f'there is no road all the way from the village to {to}')
        for what, m in (('cliffs', L.face), ('water', L.water)):
            got, want = runs(m[line], 12), q.get(what)
            if want is None:
                continue
            for a, b in want:
                if not any(abs(a - c) < 16 and abs(b - d) < 16 for c, d in got):
                    wrong.append(f'{what} on the border to {to} from {a} to {b} do not go on here: {got}')
    return wrong
