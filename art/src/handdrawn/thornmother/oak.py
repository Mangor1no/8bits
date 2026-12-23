"""Old Mother Oak: who the Thornmother was, and is again once her thorns have burned away. The same woman on the same roots, her
bark warm and alive: a kind old face, silver hair in two long braids, a crown of oak leaves, and in her hands the seed of light.

    python3 -m handdrawn.thornmother.oak           writes art/handdrawn/old-mother-oak.pxo, the master from then on: she is in the
                                                   cast (cast/beasts.py reads the project). It refuses to overwrite it unless
                                                   given --force.
"""
import math
import os
import sys

from builders.common import ROOT
from lib.pen import Part, compose, flat

from .drawing import K, TAU, Paper, arm, gown, stamp, trunk
from .heads import whole
from .poses import idle
from .project import Figure, build
from .skeleton import HEAD, NECK, Pose, View, near

W, H, CX, GY = 96, 100, 48, 85                      # the cell in pixels, her middle and the ground row under her
FRONT = View(-90)                                   # she is seen from the front alone


def rgb(text):
    """'a 45281E b 663F2A' -> {'a': (69, 40, 30), 'b': ...}"""
    q = text.split()
    return {k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) for k, v in zip(q[::2], q[1::2])}


PAL = rgb('o 2C1A22 O 12302E'                       # the line; the line round leaves
          ' a 45281E b 663F2A c 86593A d A6774E e C8986A'                                    # bark
          ' f 9A6240 g C48C5E h E0B080 i F4D0A2 j FFE8C6'                                    # her face and hands
          ' q 94602F r C48A44 s F0C070 t FFC64A u FFF3C4 w FFFFFF'                           # light
          ' 1 163E3A 2 246646 3 3E8A48 4 6EB04E 5 B8D86A 6 E4F2A8'                           # leaves
          ' Z 44544C A 667C6C B 9CB49A C CDDCC4 D F4F8EA'                                             # her hair: lichen, gone silver
          ' k 3E2024 m 6A2430 l B8505A y F2A084 v 5E7E4A'                                    # lids, mouth, lips, cheeks, brows
          ' x 7E93AE X C8DAEA p F08CA0 P FFD8DC')                                            # silver; blossom
DARK = {'6': '4', '5': '3', '4': '2', '3': '1', '2': '1', '1': 'O', 'e': 'c', 'd': 'b', 'c': 'a', 'b': 'a', 'a': 'o', 'j': 'h', 'i': 'g',
        'h': 'f', 'g': 'f', 'f': 'b', 'D': 'B', 'C': 'A', 'B': 'A', 'A': 'Z', 'Z': 'o', 'w': 't', 'u': 's', 't': 's', 's': 'r', 'r': 'q', 'q': 'b'}

# her face, its left half and the middle column: a soft round face, creased at the eyes and round the smile
FACE = whole(['....hhii', '..hhiiij', '.hhiiiij', '.hiiiiii', '.hivvvii', '.hviiiii'])
EYES = {'rest': whole(['.hkkkkii', 'gkwtkiii', '.gytghii']), 'shut': whole(['.hhiiiii', 'ghkkkiii', '.kyghkii'])}
CHEEKS = whole(['.yyyhiij', '.hyygihg', '.ghgiiig'])
MOUTH = {False: whole(['..ggkiii', '..hhikll', '...hhiii']), True: whole(['..ggikkk', '..hhikmm', '...hhill'])}
CHIN = whole(['...ghhhh', '.....ggg'])
# her hair round it, parted in the middle
HAIR = whole(['.....ABBCCBA', '....BCDDCCBA', '...BCDDCCBA.', '..ACDDCCBA..', '..BCDCCBA...', '.ABDDCBA....', '.ACDCBA.....', '.ACDCA......', '.ACCB.......',
              '.ABCB.......', '.ABCA.......', '..BCA.......', '..BCB.......', '..ABB.......'])
PLAIT = ['DCACB', 'CDCBA', '.CBA.']
FLOWER = ['.P.', 'PtP', '.p.']
# a leaf, hanging a little to the left, and to the right: its lit side, its other side, its shade
LEAF = ['..11.', '.1112', '1112.', '1223.', '.3...'], ['.11..', '1112.', '.1122', '.3222', '...3.']
TONES = {'1': '543', '2': '432', '3': '321', '4': '211'}
# her crown, clump by clump, back to front: from her face's middle in pixels (across, up), half as wide, half as high
CROWN = [(0, 22, 14, 9), (-17, 17, 12, 9), (17, 17, 12, 9), (-25, 8, 9, 8), (25, 8, 9, 8), (-8, 15, 11, 6), (9, 15, 11, 6)]
BACK = 5                                            # so many of them are behind her head
# what grows on them: (the clump, from its middle across and up)
BLOSSOMS = [(5, -6, -2), (6, 6, -3), (1, -4, 3), (4, -1, -2), (0, -3, 4)]
ACORNS = [(3, 1, -5), (2, 6, 2), (6, -3, 1), (4, 4, -6), (3, -4, 1)]
ACORN = ['.c.', 'dcb', 'usr', '.s.']
SEED = {0: ['..X..', '.xXx.', 'xXxXx', '.wwX.', '.wwX.', '..X..'], 1: ['..w..', '.xXx.', 'xXxXx', '.www.', '.wwX.', '..w..']}
# the sparks that rise round her: where (across, up, in pixels), how far, and when in her sway
MOTES = [(-34, 24, 11, 0), (-23, 14, 12, 3), (31, 20, 11, 5), (39, 33, 9, 2), (-40, 40, 8, 6), (23, 9, 12, 1), (-20, 36, 9, 5), (41, 10, 9, 7)]


def leaves(cv, x, z, rx, rz, k):
    """A clump of leaves, one over the other like tiles, lit from the top left."""
    p = Part(cv, 'crown', edge='O')
    p.fill([((x + math.cos(TAU * i / 16) * rx * .92) / K, (z + math.sin(TAU * i / 16) * rz * .9) / K) for i in range(16)], '2')
    rows = round(rz * 2 / 3.4)
    for j in range(rows):                           # from the bottom up
        v = -1 + 2 * (j + .5) / rows
        half = math.sqrt(max(0, 1 - v * v)) * rx
        n = max(1, round(half * 2 / 4.4))
        for i in range(n):
            u = (-1 + 2 * (i + .5 + .24 * (-1) ** j) / n) * half / rx if n > 1 else 0
            lum = v * .8 - u * .55 + .16 * math.sin(i * 2.7 + j * 1.9 + k)
            tone = TONES['1' if lum > .52 else '2' if lum > .02 else '3' if lum > -.5 else '4']
            leaf = LEAF[u + .2 * math.sin(i + j * 2 + k) > 0]
            stamp(p, [''.join('.' if c == '.' else tone[int(c) - 1] for c in r) for r in leaf], (x + u * rx) / K, (z + v * rz) / K)
    return p


def braid(cv, pose, side):
    """A braid over her shoulder: knot on knot, swinging a little late; a blossom ties it."""
    p = Part(cv, f'{"right" if side > 0 else "left"} braid', edge='o')
    for i in range(10):
        by = pose.past(.3 * i)
        hx, hz = FRONT.at(*by.head())
        t = i / 9
        x = near(hx * K) + side * (9.6 + 2.2 * math.sin(t * math.pi * .8))
        z = near(hz * K) - 5 - 3 * i
        stamp(p, PLAIT if i < 8 else FLOWER if i == 8 else ['CCB', '.CB', '.B.'], x / K, z / K)
    return p


def head(cv, pose):
    x, u = FRONT.at(*pose.head())
    x, u = near(x * K) / K, near(u * K) / K
    face = Part(cv, 'face')
    stamp(face, FACE + EYES[pose.eye] + CHEEKS + MOUTH[pose.gape > .5] + CHIN, x, u)
    hair = Part(cv, 'hair')
    stamp(hair, HAIR, x, u, up=10)
    return face, hair


def draw(pose):
    cv = Paper(W, H, CX, GY)
    x, u = FRONT.at(*pose.past(.6).head())              # her crown is a little late
    x, u = near(x * K), near(u * K)
    at = [(x + a + near(.9 * math.sin(TAU * pose.flow - 2.4 * k)), u + b) for k, (a, b, _, _) in enumerate(CROWN)]      # each clump sways
    crown = [leaves(cv, *at[k], *CROWN[k][2:], k) for k in range(len(CROWN))]
    fruit = {False: Part(cv, 'fruit behind', edge=None, crease=False), True: Part(cv, 'fruit', edge=None, crease=False)}
    for what, where in ((ACORN, ACORNS), (FLOWER, BLOSSOMS)):
        for k, a, b in where:
            stamp(fruit[k >= BACK], what, (at[k][0] + a) / K, (at[k][1] + b) / K)
    mane = Part(cv, 'mane', edge='o')                   # her hair behind her neck
    hx, hz = FRONT.at(*pose.head())
    mane.fill([(hx + a, hz + b) for a, b in ((-14, 4), (14, 4), (15, -14), (11, -19), (-11, -19), (-15, -14))], 'A')
    seed = stamp(Part(cv, 'seed', edge=None, crease=False), SEED[pose.heart > .84], *[a + b for a, b in zip(FRONT.at(*pose.light()), (0, 1.5))])
    motes = Part(cv, 'motes', edge=None, crease=False)
    for a, b, rise, beat in MOTES:
        k = (round(pose.flow * 8) + beat) % 8
        rows = [['s'], ['.s.', 'sus', '.s.'], ['.s.', 'sus', '.s.'], ['u'], ['t'], ['t'], ['s'], ['r']][k]
        stamp(motes, rows, (a + near(1.4 * math.sin(k * .9 + beat))) / K, (b + rise * k / 7) / K)
    face, hair = head(cv, pose)
    return [*crown[:BACK], fruit[False], mane, gown(cv, FRONT, pose), trunk(cv, FRONT, pose), arm(cv, FRONT, pose, -1, claws=.62),
            arm(cv, FRONT, pose, 1, claws=.62), seed, face, hair, braid(cv, pose, -1), braid(cv, pose, 1), *crown[BACK:], fruit[True], motes]


def layers(pose):
    return compose([p for p in draw(pose) if p.mask.getbbox()], DARK, shade='a', least=((4, '654321edcba'),))


def ink(pose):
    return flat(layers(pose), PAL)


# she speaks: one hand keeps hold of the seed, the other opens to Lio
SPEAK = [dict(lean=(1.4, .8), nod=8, tip=2, rh=(16, 15, 57)), dict(lean=(2.4, 1.8), nod=6, tip=5, rh=(15, 22, 61), gape=1),
         dict(lean=(3, 2.4), nod=9, tip=7, rh=(14, 26, 65)), dict(lean=(2.8, 2.2), nod=5, tip=5, rh=(14, 27, 66), gape=1),
         dict(lean=(2, 1.4), nod=7, tip=2, rh=(15, 24, 62), gape=1), dict(lean=(1.2, .6), nod=11, tip=0, rh=(16, 18, 58), eye='shut')]
ACTIONS = {'idle': 8, 'talk': 6}                    # held for two twelfths of a second each


def poses(action):
    n = ACTIONS[action]
    if action == 'idle':
        ps = [Pose(**{**idle(i), 'eye': 'shut' if i == 5 else 'rest', 'heart': .84 + .1 * math.sin(TAU * i / 4)}) for i in range(n)]
    else:
        ps = [Pose(flow=i / n, heart=.8 + .1 * (i % 2), splay=(.7, .2), reach=(.8, .35), **q) for i, q in enumerate(SPEAK)]
    for i, p in enumerate(ps):
        p.before = [ps[(i - k) % n] for k in range(1, 5)]
    return ps


class Oak(Figure):
    name, view, size, pal, loose = 'down', FRONT, (W, H), PAL, ('motes',)
    actions = {a: (n, 2) for a, n in ACTIONS.items()}
    order = ['crown behind', 'fruit behind', 'mane', 'gown', 'trunk', 'left arm', 'right arm', 'seed', 'face', 'hair', 'left braid',
             'right braid', 'crown', 'fruit', 'motes']

    def __init__(self):
        pass

    def poses(self, action):
        return poses(action)

    def drawn(self, pose):
        return [(name.removesuffix(' behind'), ink_, mask) for name, ink_, mask in layers(pose)]

    def flat(self, pose):
        return ink(pose)

    def canvas(self):
        return Paper(W, H, CX, GY)

    def ends(self, part, pose):
        if part in ('gown', 'trunk', 'left arm', 'right arm', 'face'):
            return super().ends(part, pose)
        if part.endswith('braid'):
            side = 1 if part == 'right braid' else -1
            return pose.body(0, -9 * side, HEAD - 4), pose.past(2).body(0, -14 * side, 48)      # (her right is on our left)
        if part == 'seed':
            f, r, z = pose.light()
            return (f, r, z), (f, r, z + 6)
        if part == 'motes':
            return (0, 0, 20), (0, 0, 40)
        return pose.body(0, 0, NECK if part in ('mane', 'hair') else HEAD + 14), pose.body(0, 0, HEAD + (10 if part in ('mane', 'hair') else 40))


PATH = os.path.join(ROOT, 'handdrawn', 'old-mother-oak.pxo')

if __name__ == '__main__':
    if os.path.exists(PATH) and '--force' not in sys.argv:
        raise SystemExit(f'{PATH} exists: it is the master now (edit it in Pixelorama); pass --force to redo it')
    print('wrote', PATH, len(build(Oak(), PATH)), 'frames')
