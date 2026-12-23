"""The empty armour: what is left of the Shade Sentinel once the shadow has burned away. The same suit, sitting as it fell, its
iron only old and rusty now, its bronze warm again; and in its chest, for all to see, the journal that was there all the time:
Aldric's. (In the chest, not before its feet: Lio stands there, and hid it.)

    python3 -m handdrawn.sentinel.remains          writes art/handdrawn/empty-armour.pxo, the master from then on: it is in the
                                                   cast (cast/cleansed.py reads the project). It refuses to overwrite it unless
                                                   given --force.
"""
import copy
import math
import os
import sys

from builders.common import ROOT
from handdrawn.thornmother import project
from lib.pen import Canvas, Part, compose, flat

from . import drawing
from .palette import DARK, PAL as DIM
from .poses import poses
from .views import VIEWS, draw

W, H, CX, GY = 128, 72, 64, 52                      # the cell, the suit's middle and the ground row under it
PAL = {**DIM, 'o': (42, 26, 34), '1': (40, 28, 36), '2': (62, 44, 50),
       'a': (66, 38, 40), 'b': (110, 60, 48), 'c': (140, 98, 82), 'd': (164, 142, 128), 'e': (202, 192, 176), 'f': (240, 236, 220),
       'g': (104, 66, 42), 'h': (156, 108, 58), 'i': (208, 160, 86), 'j': (248, 216, 138), 'q': (150, 78, 46), 'r': (198, 120, 66),
       'k': (40, 52, 94), 'l': (64, 90, 144), 'm': (104, 136, 186), 'x': (156, 108, 54), 'y': (226, 172, 80), 'z': (255, 228, 146),
       'J': (128, 62, 26), 'K': (224, 134, 48), 'L': (255, 196, 92), 'P': (255, 250, 226)}      # the light is on the journal now
GLINT = {1: ['.F.', 'FWF', '.F.'], 2: ['..F..', '..W..', 'FWWWF', '..W..', '..F..'], 3: ['.F.', 'FWF', '.F.']}
N = 8


def pose(i):
    """As he fell: i is the drawing, only the light on the journal moves."""
    p = copy.copy(poses('death')[-1])
    p.flow = i / N
    return p


def layers(p):
    kept = drawing.canvas
    from . import views
    views.canvas = lambda: Canvas(W, H, CX, GY)
    try:
        parts = draw('down', p)
        cv = views.canvas()
    finally:
        views.canvas = kept
    i = round(p.flow * N)
    light = Part(cv, 'light', edge=None, crease=False)
    if i in GLINT:
        rows = GLINT[i]
        light.stamp(rows, 1 - len(rows[0]) // 2, 17 + len(rows) // 2)
    for k, (x, z) in enumerate(((-16, 8), (-2, 20), (22, 12))):        # sparks of the light that freed it still drift up
        u = (i / N + k / 3) % 1
        if u < .8:
            light.stamp(['F' if u < .5 else 'y'], round(x + 2 * math.sin(6 * u + k)), round(z + 26 * u))
    return compose([q for q in parts + [light] if q.mask.getbbox()], DARK, least=((4, 'fedcbajihg'),))


class Remains(project.Figure):
    name, view, size, pal, loose = 'down', VIEWS['down'], (W, H), PAL, ('light', 'helm', 'blade', 'hilt', 'guard', 'shield')
    actions, root, rest, part_of = {'idle': (N, 2)}, 'faulds', staticmethod(lambda: pose(0)), staticmethod(lambda layer: layer)

    def __init__(self):
        self.order = [name for name, _, _ in layers(pose(0))]
        for i in range(1, N):
            for k, (name, _, _) in enumerate(q := layers(pose(i))):
                if name not in self.order:
                    self.order.insert(self.order.index(q[k - 1][0]) + 1, name)

    def poses(self, action):
        return [pose(i) for i in range(N)]

    def drawn(self, p):
        return layers(p)

    def flat(self, p):
        return flat(layers(p), PAL)

    def canvas(self):
        return Canvas(W, H, CX, GY)

    def ends(self, part, p):
        hips, chest = p.hips(), p.chest()
        return {'light': (chest(12, 0, 8), chest(12, 0, 16)), 'chest': (chest.o, chest(0, 0, 18)),
                'helm': (p.helm().o, p.helm()(0, 0, 14))}.get(part, (hips.o, hips(0, 0, 8)))


PATH = os.path.join(ROOT, 'handdrawn', 'empty-armour.pxo')

if __name__ == '__main__':
    if os.path.exists(PATH) and '--force' not in sys.argv:
        raise SystemExit(f'{PATH} exists: it is the master now (edit it in Pixelorama); pass --force to redo it')
    print('wrote', PATH, len(project.build(Remains(), PATH)), 'frames')
