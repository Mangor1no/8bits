"""What it guarded: nothing. "The ink rains down. The pedestal is empty. Carved on it: WHOEVER READS, PAYS." (docs/script/arc-7-you-didnt-ask.md) For a thousand years the Book lay here, and its ink had run down
over the writing, so that nobody could read it who came for the Book. Now the ink runs down into the letters. What is left is the gold ribbon, and the moths, that had always kept away from it. Drawn from the front
alone (things.lectern: it stands in the fight, too). From art/src:

    python3 -m handdrawn.codex.freed [--force]        writes art/handdrawn/empty-pedestal.pxo; then scripts/art cast

    shake 20    the ink runs down into the letters, till one can read them; the ribbon settles; a moth comes
    idle 16     the ribbon stirs; the moth sits there, flies up and round, and comes back
"""
import math
import os
import sys

from builders.common import ROOT
from handdrawn.siren import project
from lib.pen import Canvas, Part, compose, flat

from . import things
from .drawing import TAU
from .palette import PAL
from .skeleton import near

W, H, CX, GY = 80, 72, 40, 62
PAL = {**PAL, **things.MORE}
PARTS = ['foot', 'stem', 'head', 'letters', 'ink', 'ribbon', 'moth']


class Stand:
    """stage: how far the ink has run into its letters (things.lectern); sway: how far the ribbon hangs off to its right; moth: (x, z, which of its drawings), or None."""

    def __init__(self, stage=9, sway=0, moth=None):
        self.name, self.stage, self.sway, self.moth = '', stage, sway, moth


def layers(q):
    cv = Canvas(W, H, CX, GY)
    parts = things.lectern(cv, q.stage, q.sway)
    if q.moth:
        x, z, i = q.moth
        p = Part(cv, 'moth', edge=None, crease=False)
        p.stamp(things.MOTH[i], near(x) - 5, near(z) + 6)
        parts.append(p)
    return compose([p for p in parts if p.mask.getbbox()], things.DIM, least=())


SITS = -9, 35


def round_(k):
    """Where the moth is at k of its way round over the pedestal."""
    a = TAU * k
    return SITS[0] + 15 * math.sin(a), SITS[1] + 5 * (1 - math.cos(a)) + 3 * math.sin(2 * a)


STAGES = (1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 7, 7, 7, 7, 7, 7)
SWAY = {12: 2, 13: -1, 14: 1, 15: 1, 16: 0, 17: 1, 18: 0, 19: 0}
SHAKE = [Stand(STAGES[i], SWAY.get(i, 0), None if i < 13 else (SITS[0] - 24 * (1 - (i - 13) / 5) ** 1.4, SITS[1] + 9 * math.sin((i - 13) * .9) * (1 - (i - 13) / 6), i % 4) if i < 18 else (*SITS, 4 + (i % 2))) for i in range(20)]
IDLE = [Stand(7, (0, 0, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0)[i], (*SITS, 5 if i < 4 or i > 13 else 4) if i < 6 or i > 12 else (*round_((i - 5) / 8), i % 4)) for i in range(16)]
ACTIONS = {'idle': IDLE, 'shake': SHAKE}
for _a, _ps in ACTIONS.items():
    for _i, _p in enumerate(_ps):
        _p.name = f'{_a} {_i}'


class Flat:
    """The drawings are laid out on the picture itself: across, and up."""
    at = staticmethod(lambda x, z: (x, z))


class Figure(project.Figure):
    size, pal, root = (W, H), PAL, 'stem'
    loose = tuple(p for p in reversed(PARTS) if p != 'stem')
    actions = {a: (len(ps), 1) for a, ps in ACTIONS.items()}

    def __init__(self):
        self.name, self.view = 'down', Flat
        self.sort({id(p): layers(p) for ps in ACTIONS.values() for p in ps}, {})

    def rest(self):
        return ACTIONS['idle'][0]

    def poses(self, action):
        return ACTIONS[action]

    def canvas(self):
        return Canvas(W, H, CX, GY)

    def ends(self, part, pose):
        """A part's handle lies in its middle, and points up it."""
        x0, y0, x1, y1 = next((mask.getbbox() for name, _, mask in self.drawn(pose) if name == part and mask.getbbox()), (CX, GY - 8, CX, GY - 2))
        return ((x0 + x1) / 2 - CX, GY - (y0 + y1) / 2), ((x0 + x1) / 2 - CX, GY - y0)


PATH = os.path.join(ROOT, 'handdrawn', 'empty-pedestal.pxo')

if __name__ == '__main__':
    if '--look' in sys.argv:                        # all of its drawings in one picture: --look ZOOM PATH
        from PIL import Image
        z = int(sys.argv[2])
        ims = [flat(layers(p), PAL) for ps in ACTIONS.values() for p in ps]
        n = 9
        im = Image.new('RGBA', (n * W, -(-len(ims) // n) * H), (112, 104, 140, 255))
        for i, q in enumerate(ims):
            im.alpha_composite(q, (i % n * W, i // n * H))
        im.resize((im.width * z, im.height * z), 0).convert('RGB').save(sys.argv[-1])
        raise SystemExit(f'{len(ims)} drawings, extent {[max(b) if k > 1 else min(b) for k, b in enumerate(zip(*(q.getbbox() for q in ims)))]} in {W, H}')
    if os.path.exists(PATH) and '--force' not in sys.argv:
        raise SystemExit(f'{PATH} exists: it is the master now (edit it in Pixelorama); pass --force to redo it')
    print('wrote', PATH, len(project.build(Figure(), PATH)), 'frames')
