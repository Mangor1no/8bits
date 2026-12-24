"""The Council Stone: what is left when the Echo has scattered (docs/script/arc-6-no-one-offered.md). It is the very table that it leaned on: the same solids as in the fight, only that it is
stone again, of a warm grey, and one sees its top at last. Six signs are cut into it, one for each of the peoples that sat here, and one after another they light up. From art/src:

    python3 -m handdrawn.echo.freed [--force]         writes art/handdrawn/council-stone.pxo; then scripts/art cast

    shake 18     it lies there under the dust; one people after another is heard; then all six at once
    idle 12      they all glow, and the light goes round among them
"""
import math
import os
import sys

from builders.common import ROOT
from handdrawn.thornmother import project
from lib.pen import Canvas, Part, compose, flat
from lib.plate import step, turned

from .drawing import PEOPLES, SIGNS, Eye, board, clamp, loft, near
from .palette import DARK as DIM
from .skeleton import DEPTH, ROUND, TOP
from .views import VIEWS

W, H, CX, GY = 96, 88, 48, 62
PAL = {'o': (40, 30, 42), 'h': (66, 56, 70), 'i': (96, 86, 96), 'j': (130, 120, 124), 'k': (166, 156, 152), 'l': (204, 196, 182), 'm': (240, 232, 210),                                  # stone, in the light again
       '3': (40, 74, 62), '4': (72, 118, 84), '5': (146, 134, 108), '6': (190, 176, 140),                                                                                       # weed, and the sand of many years
       'Q': (150, 92, 36), 'R': (222, 158, 62), 'S': (252, 214, 112), 'T': (255, 246, 208),                                                                                     # gold: the middle, and what rises
       'a': (150, 98, 34), 'b': (232, 176, 75), 'c': (255, 236, 170),                                                                                                           # humans: a lantern
       'd': (92, 104, 118), 'e': (201, 211, 220), 'f': (250, 254, 255),                                                                                                         # elves: a leaf
       'p': (116, 36, 28), 'q': (222, 84, 50), 'r': (255, 188, 140),                                                                                                            # dwarves: a hammer
       's': (56, 104, 140), 't': (127, 200, 232), 'u': (232, 252, 255),                                                                                                         # orcs: a mountain
       'v': (20, 84, 88), 'w': (63, 186, 172), 'x': (200, 255, 236),                                                                                                            # merfolk: waves
       'E': (128, 58, 26), 'F': (230, 128, 62), 'G': (255, 214, 158)}                                                                                                           # beastkin: a paw
DARK = {**DIM, 'o': 'o', 'm': 'k', 'l': 'j', 'k': 'i', 'j': 'h', 'i': 'h', 'h': 'o', '4': '3', '3': 'h', '6': '5', '5': 'i'}
OWN = {'lantern': 'abc', 'leaf': 'def', 'hammer': 'pqr', 'mountain': 'stu', 'waves': 'vwx', 'paw': 'EFG'}
IDLE, SHAKE = 12, 18
GLINT = {1: ['.S.', 'STS', '.S.'], 2: ['..S..', '..T..', 'STTTS', '..T..', '..S..'], 3: ['.R.', 'RTR', '.R.']}


def spot(k, r=17.0):
    """Where the k-th sign lies on the top, from its middle: they go round it, from the one at the back."""
    a = math.radians(-90 + 60 * k)
    return r * math.cos(a), -r * DEPTH * math.sin(a)


def layers(p):
    """p: (action, drawing)"""
    action, i = p
    cv = Canvas(W, H, CX, GY)
    e = Eye(cv, VIEWS['down'])
    f = board(e)
    seen = loft(e, f, turned((0, 17), (2.4, 17), (3, 14.6), (6, 13.4), n=28), (0, 0))
    e.lay('foot', seen, {q: 'hijk'[clamp(step(s.light, 0, .4, .8) - (s.t > 3), 0, 3)] for q, s in seen.items()})
    seen = loft(e, f, turned((5, ROUND - 3), (6, ROUND), (TOP, ROUND), n=36), (0, 0))
    dust = clamp(1 - i / 9, 0, 1) if action == 'shake' else 0
    if action == 'idle':
        glow = [2 if (i // 2) % 6 == k else 1 for k in range(6)]
    else:
        glow = [2 if i in (2 + 2 * k, 3 + 2 * k) or i in (14, 15) else 1 if i > 3 + 2 * k else 0 for k in range(6)]
    px = {}
    for q, s in seen.items():
        if s.cap == 1:
            x, y = s.p[0], s.p[1]
            r, a = math.hypot(x, y), math.degrees(math.atan2(y, x)) % 60
            ch = 'm' if r > ROUND - 1.5 and s.light > .3 else 'l' if r > ROUND - 1.5 else 'i' if ROUND - 4.2 < r < ROUND - 2.8 else 'k' if r < ROUND - 3 else 'l'
            if 5.4 < r < ROUND - 4 and min(a, 60 - a) * r < 34:
                ch = 'j'                            # a groove between one people and the next
            elif 4.2 < r < 5.4:
                ch = 'i'
            elif r <= 4.2:
                ch = 'S' if action == 'idle' or i > 13 else 'l'
            if dust:                                # the sand of many years
                k = .5 + .3 * math.sin(x * .31 + 1) + .22 * math.sin(y * .43 + x * .2) + .1 * math.sin(x * 1.3 - y)
                if k < dust * 1.1 - .12:
                    ch = '6' if k < dust * .72 - .1 or (q[0] + q[1]) % 2 else '5'
            px[q] = ch
        elif s.t > TOP - 1:
            px[q] = 'm' if s.light > .3 else 'l'
        else:
            px[q] = 'hijk'[step(s.light, -.1, .3, .72)]
    e.lay('top', seen, px)
    parts = [q for q in e.parts(['foot', 'top']).values()]
    top = TOP + 0.0
    signs, light = Part(cv, 'signs', edge=None, crease=False), Part(cv, 'light', edge=None, crease=False)
    for k, name in enumerate(PEOPLES):
        x, z = spot(k)
        x, z = near(x - 2.5), near(top + z + 1.6)
        table = {'.': '.', '#': 'h', 'o': 'i'} if glow[k] == 0 else dict(zip('.#o', '.' + OWN[name][1:])) if glow[k] == 1 else {'.': '.', '#': OWN[name][2], 'o': 'T'}
        if glow[k] == 0 and dust > .3:
            continue
        signs.stamp([''.join(table[c] for c in row) for row in SIGNS[name]], x, z)
        if glow[k] == 2:                            # it is heard: a light round it, and a mote that rises
            for dx, dz in ((-2, -2), (6, -2), (2, 2), (2, -6)):
                light.stamp([OWN[name][1]], x + dx, z + dz)
        up = (i - 2 - 2 * k) if action == 'shake' else (i - 2 * k) % IDLE
        if 0 <= up < 8:
            light.stamp([OWN[name][2] if up < 4 else OWN[name][1]] * (2 if up < 3 else 1), x + 2 + round(1.4 * math.sin(up * .9 + k)), z + 3 + round(3.4 * up))
    if action == 'shake' and i in (14, 15, 16):
        rows = GLINT[{14: 2, 15: 3, 16: 1}[i]]
        light.stamp(rows, -(len(rows[0]) // 2), near(top) + len(rows) // 2 + 2)
    if action == 'shake' and i < 10:                # the sand runs off
        for q in range(5):
            u = (i / 5 + q * .37) % 1
            light.stamp(['6' if q % 2 else '5'], near((-20, -9, 4, 15, 22)[q]), near(2 + (1 - u) * 6 - (3 if q in (1, 2) else 0)))
    weed = Part(cv, 'weed', edge=None, crease=False)
    for x, z, rows in ((-17, 6, ['4.', '44', '.4', '34', '3.']), (13, 5, ['.4', '4.', '43', '.3'])):
        weed.stamp(rows, x, z)
    return compose([q for q in parts + [weed, signs, light] if q.mask.getbbox()], DARK)


class Stone(project.Figure):
    name, view, size, pal, loose = 'down', VIEWS['down'], (W, H), PAL, ('light', 'signs', 'weed')
    actions, root, rest, part_of = {'idle': (IDLE, 2), 'shake': (SHAKE, 2)}, 'foot', staticmethod(lambda: ('idle', 0)), staticmethod(lambda layer: layer)

    def __init__(self):
        self.order = ['foot', 'top', 'weed', 'signs', 'light']

    def poses(self, action):
        return [(action, i) for i in range(self.actions[action][0])]

    def drawn(self, p):
        return layers(p)

    def flat(self, p):
        return flat(layers(p), PAL)

    def canvas(self):
        return Canvas(W, H, CX, GY)

    def ends(self, part, p):
        return {'foot': ((0, 0, 0), (0, 0, 6)), 'top': ((0, 0, 6), (0, 0, 16))}.get(part, ((0, 0, 12), (0, 0, 20)))


PATH = os.path.join(ROOT, 'handdrawn', 'council-stone.pxo')

if __name__ == '__main__':
    if os.path.exists(PATH) and '--force' not in sys.argv:
        raise SystemExit(f'{PATH} exists: it is the master now (edit it in Pixelorama); pass --force to redo it')
    print('wrote', PATH, len(project.build(Stone(), PATH)), 'frames')
