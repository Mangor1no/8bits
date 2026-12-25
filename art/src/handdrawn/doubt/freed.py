"""Who he is: Lio, on the evening he was sixteen (docs/script/arc-1-it-picked-you.md: the cake, that was supposed to look like that; arc-8-unite-the-lights.md: "a scared sixteen-year-old with a burnt cake"). It is
the same boy (drawing.py, poses.py, as small as he gets), in his own colours: his mustard tunic, Elise's scarf, Mae's apron with flour on it, and one candle that burns. From art/src:

    python3 -m handdrawn.doubt.freed [--force]          writes art/handdrawn/lio-at-sixteen.pxo; then scripts/art cast

    shake 26    he looks at whoever is there, and can't believe it; dries his face in the scarf; looks down at his cake, and its candle has gone on
    idle 16     he holds it before him and breathes; looks up; shuts his eyes and wishes for something
    hug 13      not for the cast: he is in Lio's arms, seen from behind (things.py: doubt-hug)
"""
import math
import os
import sys

from PIL import Image

from builders.common import ROOT
from handdrawn.siren import project
from lib.pen import Canvas, flat

from . import drawing as D
from . import views
from .palette import DARK
from .poses import BOTH
from .skeleton import SIZES, Pose

W, H, CX, GY = 64, 56, 32, 46                       # the cast's cell, his middle and the ground row under him
BIG = D.W, D.H, D.CX, D.GY                          # the canvas that he is drawn on
TAU = math.tau

# the same letters as in palette.py, and what they are in the light: art/src/hero/figure.py has his colours
TRUE = {
    'o': (42, 27, 46),
    'a': (92, 58, 34), 'b': (150, 100, 40), 'c': (212, 160, 48), 'd': (242, 196, 80), 'e': (248, 220, 138),                                              # his tunic: mustard
    'f': (150, 132, 140), 'g': (196, 180, 178), 'h': (232, 222, 210), 'i': (255, 250, 238),                                                               # the apron
    'j': (206, 128, 108), 'k': (242, 170, 142), 'l': (255, 196, 166), 'm': (255, 222, 194),                                                               # his skin
    'n': (62, 36, 30), 'p': (94, 56, 36), 'q': (124, 76, 46), 'r': (150, 98, 60), 's': (188, 132, 82),                                                    # his hair
    't': (84, 24, 38), 'u': (126, 34, 40), 'v': (166, 44, 46), 'w': (206, 66, 58), 'x': (238, 106, 88),                                                   # Elise's scarf
    'y': (48, 30, 34), 'z': (78, 50, 40), 'A': (112, 74, 52), 'B': (146, 102, 72),                                                                        # his boots
    'C': (62, 42, 38), 'D': (98, 68, 50), 'E': (142, 102, 66), 'F': (188, 146, 96),
    'G': (34, 20, 22), 'H': (62, 36, 32), 'I': (96, 56, 42), 'J': (134, 82, 54),                                                                          # the cake. It is still burnt
    'K': (176, 60, 34), 'L': (242, 126, 48), 'M': (255, 200, 96), 'N': (255, 246, 208),
    'O': (128, 132, 148), 'P': (178, 184, 200), 'Q': (232, 236, 244),
    'R': (255, 255, 255), 'S': (98, 180, 240), 'T': (46, 100, 180), 'U': (34, 48, 78),                                                                    # his eyes are blue
    'V': (150, 208, 250), 'W': (150, 58, 62), 'X': (92, 30, 44), 'Y': (240, 150, 140),
    '1': (70, 60, 84), '2': (110, 98, 124), '3': (160, 148, 168), '4': (206, 196, 208),
    '5': (178, 52, 52), '6': (250, 244, 232),                                                                                                             # his socks: red and white
    '7': (43, 66, 42), '8': (67, 102, 60), '9': (94, 138, 80), '0': (128, 170, 104),                                                                      # his trousers: moss
}
MOSS = dict(zip('abcde', '78990'))                  # what is cloth on his legs
DARKER = {**DARK, 'm': 'j', 'l': 'j', 'k': 'j', 'j': 't', 'R': 'V', 'S': 'T', 'V': 'T', 'P': 'O', 'O': 'n', '5': 'u', '6': 'P'}        # (a line on his skin was the colour of his tunic)
GONE = ('smoke', 'haze')                            # nothing of him burns away any more


def layers(p, view='down'):
    draw = lambda pose: [q for q in views.draw(view, pose) if q.name not in GONE]
    got = D.layers(draw, p, DARKER)
    x, y = BIG[2] - CX, BIG[3] - GY
    out = []
    for name, ink, mk in got:
        ink, mk = ink.crop((x, y, x + W, y + H)), mk.crop((x, y, x + W, y + H))
        if name.endswith('leg'):
            ink = ink.point([ord(MOSS.get(chr(v), chr(v))) if v else 0 for v in range(256)])
        out.append((name, ink, mk))
    return out


def small(**more):
    return Pose(**{'broom': None, 'both': True, 'candle': 'lit', 'glow': .55, 'puff': 0, 'tame': 1, **SIZES['small'], **more})


def held(b=0.0, rh=(4, 10.5, 9)):
    """The cake stands on his left hand, beside him, so that its flame isn't before his face; b: how high; rh: where his right hand is."""
    return dict(lh=(7, -23, 15 + b), rh=(rh[0], rh[1], rh[2] + .5 * b), both=False)


HEART = 11, 2, 19                                   # his hand at the scarf


def wipe(i):
    """He rubs his face in Elise's scarf; his other hand keeps the cake up."""
    return dict(held(0, (11, 2, (20, 23, 24, 23, 24, 21)[i])), nod=(14, 26, 30, 30, 30, 18)[i], cock=(0, 0, 9, -9, 9, 0)[i], face='dries', tears=0)


def shake(i):
    b = (0, 1, 1, 0)[i // 2 % 4]
    if i < 5:                                       # nobody has gone
        return small(**held(b, HEART), nod=-4, lean=4, face='awed', tears=(1, .8, .9, 1, .7)[i], candle='out', flow=i / 8)
    if i < 8:
        return small(**held(b, HEART), nod=2, lean=4, face='moved', tears=1, candle='out', flow=i / 8)
    if i < 14:
        return small(**wipe(i - 8), lean=5, candle='out', flow=i / 8)
    if i < 17:
        return small(**held(0), nod=(10, 16, 16)[i - 14], look=-24, lean=7, face='moved', candle='out', flow=i / 8)
    if i < 20:                                      # it has gone on
        return small(**held((1, 2, 1)[i - 17], HEART), nod=8, look=-24, lean=2, face='awed', candle='lit', flow=i / 8, glow=.9)
    return small(**held((2, 3, 2, 1, 1, 0)[i - 20]), nod=(4, 0, 0, 0, 2, 4)[i - 20], lean=(3, 0, 0, 2, 3, 5)[i - 20], face='glad', candle='lit', flow=i / 8)


def idle(i):
    b = (0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0)[i]
    face = 'wish' if 8 <= i < 14 else 'smile'
    return small(**held(b * 1.6), lift=1.2 * b, nod=(6, 6, 6, 6, 4, 2, 2, 6, 10, 12, 12, 12, 12, 10, 8, 6)[i], lean=5, face=face, candle='lit', flow=i / 16, glow=.5 + .12 * math.sin(TAU * i / 8))


ACTIONS = {'idle': [idle(i) for i in range(16)], 'shake': [shake(i) for i in range(26)]}
for _a, _ps in ACTIONS.items():
    for _i, _p in enumerate(_ps):
        _p.name = f'{_a} {_i}'


class Flat:
    """The drawings are laid out on the picture itself: across, and up."""
    at = staticmethod(lambda x, z: (x, z))


class Figure(project.Figure):
    size, pal, root = (W, H), TRUE, 'body'
    loose = ()
    actions = {a: (len(ps), 1) for a, ps in ACTIONS.items()}

    def __init__(self):
        self.name, self.view = 'down', Flat
        drawn = {id(p): layers(p) for ps in ACTIONS.values() for p in ps}
        self.loose = tuple(dict.fromkeys(n for ls in drawn.values() for n, _, _ in ls if n != 'body'))
        self.sort(drawn, {})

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


PATH = os.path.join(ROOT, 'handdrawn', 'lio-at-sixteen.pxo')

if __name__ == '__main__':
    if '--look' in sys.argv:                        # all of its drawings in one picture: --look ZOOM PATH
        z = int(sys.argv[2])
        ims = [flat(layers(p), TRUE) for ps in ACTIONS.values() for p in ps]
        n = 14
        im = Image.new('RGBA', (n * W, -(-len(ims) // n) * H), (150, 122, 128, 255))
        for i, q in enumerate(ims):
            im.alpha_composite(q, (i % n * W, i // n * H))
        im.resize((im.width * z, im.height * z), 0).convert('RGB').save(sys.argv[-1])
        raise SystemExit(f'{len(ims)} drawings, extent {[max(b) if k > 1 else min(b) for k, b in enumerate(zip(*(q.getbbox() for q in ims)))]} in {W, H}')
    if os.path.exists(PATH) and '--force' not in sys.argv:
        raise SystemExit(f'{PATH} exists: it is the master now (edit it in Pixelorama); pass --force to redo it')
    print('wrote', PATH, len(project.build(Figure(), PATH)), 'frames')
