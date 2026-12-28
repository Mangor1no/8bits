"""The Assassin's fox, a spirit of fox-fire: what he turns into when he steps through a line of foes, what runs beside him as the Red Fox, and what Ashfang sends. It is about as long as Lio is tall.

One body in solids (lib/plate.py), seen from all eight sides; its poses are placed joint by joint, as they look from the side: (ahead, up) in pixels, the ground at 0. The flames on it and its light are the effect's
(pixelfx/src/fx/8bits/_foxes.js); this writes only its drawings, rows of tones, to pixelfx/src/fx/8bits/_fox-drawings.js. From art/src: python3 -m handdrawn.fox [picture.png]"""
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

from handdrawn.doubt.drawing import Eye as Base
from handdrawn.doubt.drawing import ball, hose, loft, tones
from handdrawn.lio.drawing import layers
from handdrawn.lio.skeleton import VIEWS, View
from lib.pen import Canvas, flat
from lib.plate import Frame, along, ring

W, H, CX, GY = 96, 84, 48, 58
# the coat from ember to flame; his pale fur, which is the hottest of him; his socks and the backs of his ears; his nose and mouth
PAL = {'o': '#4A0A16', 'a': '#8E1820', 'b': '#D0341F', 'c': '#F8662A', 'd': '#FF9C40', 'e': '#FFC468', 'w': '#FF9C40', 'x': '#FFD890', 'y': '#FFF6DC', 's': '#4A0A16', 't': '#8E1820', 'u': '#B4281E', 'n': '#2A0712', 'm': '#8E1820', 'E': '#FFFFFF', 'F': '#FFE27A'}
PAL = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in PAL.items()}
DARK = {'e': 'c', 'd': 'b', 'c': 'a', 'b': 'a', 'a': 'o', 'y': 'w', 'x': 'c', 'w': 'b', 'u': 's', 't': 'o', 's': 'o', 'n': 'o', 'm': 'o', 'E': 'o', 'F': 'o', 'o': 'o'}
FAR = {'e': 'd', 'd': 'c', 'c': 'b', 'b': 'a', 'y': 'x', 'x': 'w', 'w': 'c', 'u': 't', 't': 's'}
COAT, PALE, SOCK = tones('abcde', -.34, .02, .5, .88), tones('wxy', -.1, .44), tones('stu', .0, .6)


class Eye(Base):
    dark, deep, k = DARK, FAR, 1.0


class Pose:
    """rump, waist, chest: where its back goes, as (ahead, up); head: the middle of his skull, and how far he bows it; fore, hind: his two near-side legs and then the far ones, joint by joint; ears: how far they are laid
    back (0 to 1); tail: where it goes from the rump, joint by joint; jaw: how far his mouth is open; sway: how far the tail's end lies to his right; aside: how much more, where one looks at him end-on."""

    def __init__(self, rump=(-6.0, 10.6), waist=(-.8, 10.6), chest=(4.6, 10.2), head=(11.2, 15.4, 0), fore=(), hind=(), ears=.2, tail=(), jaw=0, sway=0, aside=9):
        self.rump, self.waist, self.chest, self.head, self.fore, self.hind, self.ears, self.tail, self.jaw, self.sway, self.aside = rump, waist, chest, head, fore, hind, ears, tail, jaw, sway, aside


def mid(a, b, k=.5):
    return tuple(p + (q - p) * k for p, q in zip(a, b))


def draw(name, p):
    cv = Canvas(W, H, CX, GY)
    v = View(VIEWS[name])
    e = Eye(cv, v)
    at = lambda q, r=0: (q[0], r, q[1])
    snap = e.spot(at(p.waist))
    end_on = abs(v.c) < .3                          # seen from the front or from behind it is broader than it is, or it would be a pole; and its tail lies beside it
    wd = 1.5 if end_on else 1.0 if abs(v.c) > .9 else 1.15
    sway = p.sway + (p.aside if end_on else 0)
    # his body, from the root of his tail to the back of his head
    top = at((p.head[0] - 1.6, p.head[1] - 1.0))
    neck = mid(at((p.chest[0] + 2.6, p.chest[1] + 1.0)), top, .55)
    spine = [at((p.rump[0] - 1.8, p.rump[1])), at(p.rump), mid(at(p.rump), at(p.waist), .55), at(p.waist), at(p.chest), at((p.chest[0] + 2.6, p.chest[1] + 1.0)), neck, top]
    thick = [(a, b * wd) for a, b in ((1.7, 1.5), (3.2, 2.7), (3.0, 2.5), (2.6, 2.3), (3.8, 2.9), (3.3, 2.6), (2.6, 2.4), (2.2, 2.2))]

    def coat(s):                                    # a: 0 is his belly
        return PALE(s) if abs(s.a) < (30 if s.t < .55 else 30 + 90 * (s.t - .55)) else COAT(s, .1)
    e.lay('body', hose(e, spine, thick, (0, 1, 0), snap, n=18), coat)
    for side, legs in ((1, 0), (-1, 1)):
        n = 'near' if side > 0 else 'far'
        k = p.fore[legs]
        pts = [(p.chest[0] + .6, side * 1.7 * wd, p.chest[1] - .6), *((f, side * 1.9 * wd, z) for f, z in k)]
        e.lay(f'{n} fore', hose(e, pts, [1.9, 1.15, .95][:len(pts)], (0, 1, 0), snap, n=8), lambda s: SOCK(s) if s.t > .62 else COAT(s))
        e.lay(f'{n} fore', ball(e, (pts[-1][0] + .5, pts[-1][1], pts[-1][2] + .55), 1.15, snap, n=8), SOCK)
        k = p.hind[legs]
        pts = [(p.rump[0] + .5, side * 1.6 * wd, p.rump[1] - .7), *((f, side * 2.1 * wd, z) for f, z in k)]
        e.lay(f'{n} hind', hose(e, pts, [2.5, 1.9, 1.0, .9], (0, 1, 0), snap, n=8), lambda s: SOCK(s) if s.t > .7 else COAT(s))
        e.lay(f'{n} hind', ball(e, (pts[-1][0] + .6, pts[-1][1], pts[-1][2] + .55), 1.15, snap, n=8), SOCK)
    # his tail: thin at its root, a flame at its end
    m = len(p.tail)
    pts = [at((p.rump[0] - 1.2, p.rump[1] + .7))] + [(f, sway * ((i + 1) / m) ** 1.2, z) for i, (f, z) in enumerate(p.tail)]
    fat = [1.0, 2.3, 3.5, 3.4, 2.0, .4]
    e.lay('tail', hose(e, pts, [fat[round(i * 5 / m)] for i in range(m + 1)], (0, 1, 0), snap, n=14), lambda s: PALE(s, .15) if s.t > .66 + .05 * math.sin(s.a / 16) else COAT(s))
    # his head
    f = Frame().turned((p.head[0], 0, p.head[1]), pitch=p.head[2])
    hs = e.spot(f.o)
    hw = 1 + (wd - 1) * .56
    big = [ring(t, a, b, c * hw, n=16) for t, a, b, c in ((-2.9, 1.2, 1.2, 1.4), (-1.6, 2.7, 2.6, 3.4), (0, 3.2, 3.2, 4.0), (1.6, 2.9, 3.0, 3.4), (2.8, 1.5, 1.7, 1.9))]
    skull = lambda s: PALE(s) if s.t < -.5 and abs(s.a) > 22 and abs(s.a) < 120 else COAT(s, .1)       # his cheeks are pale
    e.lay('head', loft(e, f, big, hs), skull)
    snout = [f(1.4, 0, -.5), f(4.4, 0, -1.0), f(6.6, 0, -1.5), f(7.8, 0, -1.7)]
    e.lay('head', hose(e, snout, [(2.0, 2.2), (1.5, 1.5), (1.05, 1.0), (.5, .5)], (0, 1, 0), hs, n=10), lambda s: PALE(s) if abs(s.a) < 100 else COAT(s, .15))
    if p.jaw:
        under = [f(1.2, 0, -1.9), f(4.0, 0, -2.6 - 1.7 * p.jaw), f(6.0, 0, -3.0 - 2.6 * p.jaw)]
        e.lay('jaw', hose(e, under, [(1.2, 1.6), (.8, 1.1), (.4, .5)], (0, 1, 0), hs, n=8), lambda s: 'm' if abs(s.a) > 100 else PALE(s))
    for side in (1, -1):                            # the ruff on his cheeks
        b, t = f(-.2, side * 2.5 * hw, -1.0), f(-2.6, side * 4.6 * hw, -2.9)
        e.lay('head', loft(e, along(b, t), [ring(h * math.dist(b, t), a, a, a, n=8) for h, a in ((-.1, 1.7), (.4, 1.2), (1, .2))], hs), lambda s: PALE(s, -.1))
    for side in (1, -1):                            # his ears: tall, dark behind and at their tips
        b, k = f(-.5, side * 2.2 * hw, 2.0), min(p.ears, .3 if v.s > .9 else .7 if v.s > .3 else 1)          # (from behind they would hide his head, laid flat)
        t = f(-1.3 - 5.6 * k, side * (3.7 + .5 * k) * hw, 8.2 - 3.6 * k)
        ear = [ring(h * math.dist(b, t), a, a, c, n=10) for h, a, c in ((-.12, 1.0, 2.0), (.3, .8, 1.55), (.7, .5, .8), (1, .2, .25))]
        e.lay('right ear' if side > 0 else 'left ear', loft(e, along(b, t, f.way(1, side * .35, 0)), ear, hs), lambda s: 't' if s.t > 4.0 else ('u' if abs(s.a) > 90 else 'x' if abs(s.a) < 48 else COAT(s)))
    e.close()
    place = lambda q: tuple(math.floor(c + o) for c, o in zip(e.px(q), hs))
    if v.s < .3:
        x, y = place(f(7.6, 0, -1.2))
        for i in ((0, 1) if end_on else (0,)):
            e.put((x - i, y), 'n', 'head')
    for side in (1, -1):
        if v.s > .3 or abs(v.c) > .9 and side * v.c < 0:
            continue                                # (one doesn't see that one)
        x, y = place(f(2.3, side * 2.3 * (1.1 if end_on else 1), .6))
        out = 1 if (v.c if abs(v.c) > .9 else e.px(f(2, side, 0))[0] - e.px(f(2, 0, 0))[0]) > 0 else -1      # its outer corner, or the front one from the side
        for q, ch in (((x, y), 'E'), ((x + out, y), 'E'), ((x, y + 1), 'n'), ((x + out, y + 1), 'n'), ((x - out, y), 'n')):
            e.put(q, ch, 'head')
    ahead, away = v.c, v.s
    legs = ['far hind', 'far fore', 'near hind', 'near fore'] if v.c > .1 or abs(v.c) < .1 else ['near hind', 'near fore', 'far hind', 'far fore']
    ears = ['left ear', 'right ear'] if v.c > 0 else ['right ear', 'left ear']
    order = ([ears[0], 'head', 'jaw'] + legs + ['body', 'tail'] + ears[1:]) if away > .3 else (['tail'] + legs[:2] + ['body'] + legs[2:] + ([ears[0], 'jaw', 'head', ears[1]] if away > -.3 else ['jaw', 'head', *ears]))
    if away > .3:
        order = ['jaw', 'head', *ears] + legs[:2] + ['body'] + legs[2:] + ['tail'] if abs(v.c) < .3 else [ears[0], 'jaw', 'head', ears[1]] + legs[:2] + ['body'] + legs[2:] + ['tail']
    on = e.parts([n for n in order], set())
    return [q for q in (on[n] for n in order if n in on) if q.mask.getbbox()]


# ---- how it runs: a gallop in six drawings
def legs(*k):
    return k


RUN = [
    # stretched out in the air
    Pose(rump=(-6.6, 12.6), waist=(-1.0, 12.4), chest=(5.0, 12.4), head=(12.4, 16.2, 6), ears=.75, fore=legs([(8.6, 9.8), (14.0, 8.4)], [(8.4, 10.8), (13.6, 11.2)]), hind=legs([(-8.6, 9.6), (-12.4, 9.6), (-15.6, 7.4)], [(-7.4, 9.0), (-11.0, 8.2), (-14.0, 5.6)]),
         tail=[(-11.4, 13.4), (-15.6, 13.8), (-19.8, 13.4), (-23.6, 12.6), (-27.0, 12.4)]),
    # his forepaws come down
    Pose(rump=(-6.2, 12.0), waist=(-.8, 11.6), chest=(4.8, 10.4), head=(12.2, 13.6, 12), ears=.65, fore=legs([(6.6, 6.0), (9.4, .4)], [(8.4, 7.4), (13.2, 3.6)]), hind=legs([(-6.0, 8.4), (-9.4, 7.0), (-10.4, 3.8)], [(-4.8, 8.2), (-8.0, 6.0), (-8.0, 2.8)]),
         tail=[(-10.8, 13.8), (-14.8, 15.4), (-19.0, 16.4), (-22.8, 16.8), (-26.4, 17.8)]),
    # gathered: his hind paws fly past the forepaws
    Pose(rump=(-4.6, 11.0), waist=(-.4, 12.6), chest=(3.8, 10.4), head=(10.8, 14.6, 8), ears=.5, fore=legs([(3.6, 5.4), (.2, 1.6)], [(4.8, 5.6), (2.8, .6)]), hind=legs([(-1.4, 6.8), (-3.0, 3.6), (1.0, 1.8)], [(-.2, 7.2), (-1.4, 4.2), (3.4, 2.8)]),
         tail=[(-9.0, 12.2), (-12.8, 14.2), (-16.8, 16.0), (-20.4, 17.0), (-23.6, 18.6)]),
    # his hind paws take the ground, his forelegs fold
    Pose(rump=(-4.8, 9.2), waist=(-.2, 11.2), chest=(4.2, 11.4), head=(11.0, 16.4, -2), ears=.4, fore=legs([(6.4, 7.6), (5.0, 4.0)], [(7.4, 8.4), (7.6, 4.8)]), hind=legs([(-2.6, 5.6), (-5.0, 3.0), (-1.6, .4)], [(-1.4, 6.0), (-3.4, 3.4), (.8, .4)]),
         tail=[(-9.4, 9.8), (-13.2, 11.0), (-17.2, 12.0), (-21.0, 12.4), (-24.4, 13.4)]),
    # the push
    Pose(rump=(-5.6, 9.8), waist=(-.4, 11.4), chest=(4.8, 12.6), head=(11.8, 18.0, -6), ears=.55, fore=legs([(8.4, 9.6), (10.4, 6.8)], [(8.8, 10.8), (12.2, 9.4)]), hind=legs([(-6.0, 5.8), (-9.0, 4.4), (-9.0, .4)], [(-4.8, 5.8), (-7.6, 4.0), (-6.6, .4)]),
         tail=[(-10.2, 9.4), (-14.2, 9.2), (-18.2, 9.4), (-22.0, 9.6), (-25.4, 9.4)]),
    # and off
    Pose(rump=(-6.4, 11.4), waist=(-.8, 12.2), chest=(5.0, 13.0), head=(12.2, 17.6, 0), ears=.7, fore=legs([(8.8, 10.2), (13.0, 7.8)], [(8.8, 11.4), (13.6, 10.8)]), hind=legs([(-8.2, 7.8), (-11.6, 6.8), (-13.6, 3.4)], [(-7.0, 7.4), (-10.2, 6.0), (-11.6, 2.2)]),
         tail=[(-11.2, 11.4), (-15.4, 11.0), (-19.6, 10.8), (-23.4, 10.4), (-26.8, 10.4)]),
]


for _p, _p.aside in zip(RUN, (9, 7, 1, -8, -6, 2)):   # from side to side, once in a stride
    pass


def standing(i):
    """Four drawings: it breathes, and its tail burns."""
    u = (0, .7, 1, .4)[i]
    s = (0, 1.6, 2.2, .8)[i]
    return Pose(rump=(-5.6, 10.6), waist=(-.6, 10.7 + .3 * u), chest=(4.4, 10.7 + .5 * u), head=(9.8, 17.0 + .6 * u, 2), ears=.05 + .12 * (i == 2), fore=legs([(4.6, 5.4), (5.2, .4)], [(5.2, 5.6), (6.6, .4)]), hind=legs([(-4.0, 6.4), (-7.4, 4.4), (-6.6, .4)], [(-3.0, 6.4), (-6.4, 4.2), (-5.0, .4)]),
                tail=[(-9.8, 9.8), (-13.2, 10.6 + .3 * s), (-16.4, 13.0 + .6 * s), (-18.4, 16.4 + .8 * s), (-19.6 + .8 * s, 20.4 + .6 * s)], sway=1.2 * s - 1.2)


STAND = [standing(i) for i in range(4)]
BITE = [
    # it gathers itself
    Pose(rump=(-5.0, 9.6), waist=(-.6, 9.4), chest=(3.4, 7.6), head=(9.8, 11.0, 6), ears=.85, fore=legs([(5.0, 4.2), (8.2, .4)], [(5.8, 4.4), (9.6, .4)]), hind=legs([(-2.4, 5.6), (-6.0, 3.4), (-3.6, .4)], [(-1.4, 5.6), (-4.8, 3.2), (-2.2, .4)]),
         tail=[(-9.0, 11.6), (-12.2, 14.6), (-14.8, 18.0), (-16.6, 21.4), (-17.0, 24.6)]),
    # the spring, its mouth open
    Pose(rump=(-6.8, 11.6), waist=(-1.0, 13.4), chest=(5.0, 15.0), head=(12.4, 19.0, -4), ears=.9, jaw=1, fore=legs([(9.4, 13.0), (14.2, 12.6)], [(9.2, 14.2), (14.2, 15.2)]), hind=legs([(-9.0, 8.4), (-12.4, 7.0), (-14.8, 3.8)], [(-7.8, 8.0), (-11.0, 6.2), (-12.8, 2.8)]),
         tail=[(-11.4, 11.0), (-15.6, 10.0), (-19.8, 9.2), (-23.6, 8.6), (-27.0, 8.0)]),
    # the bite: down on it
    Pose(rump=(-6.0, 15.0), waist=(-.4, 14.4), chest=(4.8, 12.0), head=(11.6, 12.4, 24), ears=.8, fore=legs([(8.2, 8.0), (12.2, 5.4)], [(8.4, 9.2), (13.0, 8.0)]), hind=legs([(-7.4, 11.4), (-11.0, 11.0), (-13.4, 8.4)], [(-6.2, 11.0), (-9.6, 10.0), (-11.4, 7.0)]),
         tail=[(-10.4, 17.0), (-14.2, 19.0), (-18.2, 20.4), (-21.8, 21.2), (-25.2, 22.6)]),
    # and it lands
    Pose(rump=(-5.6, 12.2), waist=(-.4, 11.4), chest=(4.2, 9.2), head=(10.6, 12.2, 12), ears=.5, fore=legs([(6.0, 5.0), (8.6, .4)], [(7.0, 5.4), (10.4, .4)]), hind=legs([(-4.4, 8.4), (-7.8, 6.8), (-6.8, 3.0)], [(-3.4, 8.2), (-6.6, 6.0), (-5.0, 1.8)]),
         tail=[(-10.0, 14.6), (-13.8, 16.8), (-17.6, 18.6), (-21.2, 19.6), (-24.4, 21.2)]),
]
ACTIONS = {'run': RUN, 'stand': STAND, 'bite': BITE}
DIRS = {'right': 'side', 'down-right': 'down-side', 'down': 'down', 'down-left': 'down-side-left', 'left': 'side-left', 'up-left': 'up-side-left', 'up': 'up', 'up-right': 'up-side'}


def marks(view, p):
    """Where the flames sit: the end of his tail, its middle, his nape and his rump, in the picture (y down), from the ground under him."""
    v, m = View(VIEWS[view]), len(p.tail)
    sway = p.sway + (p.aside if abs(v.c) < .3 else 0)
    qs = [(p.tail[-1][0], sway, p.tail[-1][1]), (p.tail[m // 2][0], sway * .55, p.tail[m // 2][1] + 2.6), (p.head[0] - 2.4, 0, p.head[1] + 1.6), (p.rump[0], 0, p.rump[1] + 2.4)]
    return [[round(x, 1), round(-y, 1)] for x, y in (v.at(*q) for q in qs)]


def one(job):
    action, i, view = job
    got = layers(lambda p: draw(view, p), ACTIONS[action][i], DARK)
    out = Image.new('L', got[0][1].size)
    for _, ink, mk in got:
        out.paste(ink, (0, 0), mk)
    return out.size, out.tobytes()


def drawn():
    jobs = [(a, i, v) for a, ps in ACTIONS.items() for i in range(len(ps)) for v in DIRS.values()]
    with ProcessPoolExecutor() as ex:
        return {j: Image.frombytes('L', *d) for j, d in zip(jobs, ex.map(one, jobs, chunksize=4))}


def rows(im):
    """[x, y, rows of tones]: from his middle on the ground."""
    x0, y0, x1, y1 = im.getbbox()
    return [x0 - CX, y0 - GY, [''.join(chr(im.getpixel((x, y))) if im.getpixel((x, y)) else '.' for x in range(x0, x1)) for y in range(y0, y1)]]


def picture(got, path, zoom=4, w=60, h=44):
    per = [(a, i) for a, ps in ACTIONS.items() for i in range(len(ps))]
    sheet = Image.new('RGB', (w * len(DIRS), h * len(per)), (86, 118, 74))
    for r, (a, i) in enumerate(per):
        for c, v in enumerate(DIRS.values()):
            im = got[a, i, v]
            for y in range(h):
                for x in range(w):
                    n = im.getpixel((CX - w // 2 + x, GY - h + 8 + y))
                    if n:
                        sheet.putpixel((c * w + x, r * h + y), PAL[chr(n)])
    sheet.resize((sheet.width * zoom, sheet.height * zoom), Image.NEAREST).save(path)
    print(path, sheet.width * zoom, sheet.height * zoom)


if __name__ == '__main__':
    got = drawn()
    if len(sys.argv) > 1:
        picture(got, sys.argv[1])
    else:
        out = Path(__file__).resolve().parents[1] / 'pixelfx/src/fx/8bits/_fox-drawings.js'
        data = {a: {d: [[*rows(got[a, i, v]), marks(v, p)] for i, p in enumerate(ps)] for d, v in DIRS.items()} for a, ps in ACTIONS.items()}
        out.write_text('// Written by art/src/handdrawn/fox.py: the fox, drawing by drawing, as [x, y, rows of tones, where its flames sit] from the ground under him.\nexport const FOX_ROWS = ' + json.dumps(data, separators=(',', ':')) + ';\n')
        print(out, len(got), 'drawings')
