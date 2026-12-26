"""What the Cinder Golem's fight is played with, for the game (game/scripts/actors/cinder_golem.gd, smithy.gd) and the preview page (page/js/combat-golem.js). It makes, and
never finishes: so Lio finishes. All that is hot takes one blow of his, till it has gone black:

    sprites/enemies/cinder-golem-forge.png      all of the forge that is seen, 800 x 400 (lib/wide.py): its back wall with the hearth's arch, the racks and the crane's beam, and what
                                                has piled up at its sides
    sprites/enemies/cinder-golem-hall.png       what is fought on, 400 x 304 of it, with the moulds of three giant swords pressed into it and the channel to them, and the same all sooty
    sprites/enemies/cinder-golem-caps.png       the two columns as the forge has them, in cells of 25 x 41, their foot at (12, 38)
    sprites/enemies/cinder-golem-hearth.png     the fire in the back wall, in cells of 64 x 30: they lie at (88, 4) in the hall; a loop of 6
    sprites/enemies/cinder-golem-crucible.png   what hangs before it, in cells of 96 x 128: they lie at (72, -48). It hangs (a loop of 4), it tips (4), it pours (a loop of 4), it cracks (4)
    sprites/enemies/cinder-golem-anvil.png      the anvil, in cells of 56 x 52, its foot at (28, 40): it stands, it has come down, it springs back, it falls
    sprites/enemies/cinder-golem-shade.png      its shadow as it falls, in cells of 72 x 32, its middle at (36, 16): five sizes
    sprites/enemies/cinder-golem-sword.png      a half-made sword that sticks in the floor, in cells of 48 x 56, its foot at (24, 46): a row for each way it leans (3); how it cools
                                                (HEATS, 6), and finished (2)
    sprites/enemies/cinder-golem-spin.png       the same as it flies, in cells of 56 x 56, its middle at (28, 28): hot, and black; twelve ways, from the right clockwise
    sprites/enemies/cinder-golem-home.png       a finished one that flies, in cells of 72 x 56, its middle at (36, 28): sixteen ways, from the right clockwise; its flat side, its edge
    sprites/enemies/cinder-golem-piece.png      what lies on the anvil, in the anvil's cells: a bar, a point, a guard, each as it cools (5), and finished (2)
    sprites/enemies/cinder-golem-flame.png      fire out of a crack, in cells of 44 x 60, its foot at (22, 54): three sizes, seven drawings
    sprites/enemies/cinder-golem-breath.png     fire that is blown, in cells of 40 x 40, its middle at (20, 20): four sizes, seven drawings, till it is smoke
    sprites/enemies/cinder-golem-puff.png       smoke, in cells of 36 x 36, its middle at (18, 18): four sizes, six drawings that roll on
    sprites/enemies/cinder-golem-clang.png      where its hammer strikes, in cells of 144 x 100, its foot at (72, 72): seven drawings
    sprites/enemies/cinder-golem-crack.png      and what is left there, in cells of 80 x 44, its middle at (40, 22): it glows (3), it is cold (1), it goes (1)
    sprites/enemies/cinder-golem-crash.png      the slabs of the floor, thrown up all round, in cells of 256 x 176, their middle at (128, 116): as far as the hammer's blow, as far as the anvil's
                                                (BLOWN_UP); eight drawings
    sprites/enemies/cinder-golem-rift.png       and what is left there, in cells of 208 x 112, its middle at (104, 56), for each of them; as the crack
    sprites/enemies/cinder-golem-blaze.png      fire out of a broad crack, in cells of 72 x 64, its foot at (36, 54): two kinds, seven drawings
    sprites/enemies/cinder-golem-gush.png       what a sword throws up that is white-hot as it comes down, in cells of 104 x 80, its foot at (52, 54): seven drawings
    sprites/enemies/cinder-golem-chip.png       a piece of a great sword as it flies, in cells of 36 x 36, its middle at (18, 18): three kinds, twelve ways
    sprites/enemies/cinder-golem-ting.png       where Lio's blow strikes, in cells of 72 x 72, its middle at (36, 36): six drawings
    sprites/enemies/cinder-golem-glint.png      a glint, in cells of 16 x 16, its middle at (8, 8): five drawings
    sprites/enemies/cinder-golem-gleam.png      the light round what is hot, in cells of 72 x 36, its middle at (36, 18): five of them
    sprites/enemies/cinder-golem-shard.png      a splinter, in cells of 14 x 14: black (2), hot (2) and bright (1); they turn (4), and lie there (2)
    sprites/enemies/cinder-golem-great.png      what lies in a mould, in cells of 104 x 236: they lie at (68, 58) in the hall, and MOULDS px beside that; how it cools (5), and finished
    sprites/enemies/cinder-golem-runner.png     and in the channel to them, in cells of 268 x 22: they lie at (-14, 42); how it cools (5), a row each
    sprites/enemies/cinder-golem-front.png      the iron's front as it runs, in cells of 56 x 20, its middle at (28, 10): a loop of 3
    sprites/enemies/cinder-golem-flaw.png       a flaw in it, in cells of 48 x 28, its middle at (24, 14): a loop of 4
    sprites/enemies/cinder-golem-word.png       what one hears, letter by letter (WORD), in cells of 22 x 26, its foot at (11, 20), two drawings each: hot (its), and bright (Lio's)

    python3 -m handdrawn.golem.things [name ...]
"""
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from builders.common import out
from handdrawn.scorpion.things import STROKES as THIN
from handdrawn.troll.things import LETTERS as FAT
from handdrawn.troll.things import oval
from lib.pen import Canvas, Part, compose, curve, flat, lick, ribbon
from lib.plate import Frame, cross, turned, unit
from lib.wide import FOOT, HIGH, LEFT, RIGHT, X0, Y0, darker
from lib.wide import WIDE as ACROSS

from . import drawing
from .drawing import HOT, Eye, iron, loft
from .palette import DARK, PAL
from .skeleton import DEPTH, Pose, clamp
from .views import VIEWS

TAU = math.tau
RIM = 14                                            # px of canvas round a cell, so that the pen has room at its edges
STONES = {'J': (66, 54, 72), 'K': (84, 70, 88), 'L': (97, 82, 98), 'M': (109, 93, 108), 'N': (118, 101, 114), 'O': (136, 118, 128),              # the floor
          'S': (62, 46, 60), 'T': (76, 58, 70), 'U': (88, 69, 78), 'V': (104, 83, 88)}                                                         # the sand in the mould
BRIGHT = {'6': (92, 104, 140), '7': (142, 160, 192), '8': (196, 212, 230), '9': (232, 242, 250), '0': (255, 255, 255), 'Q': (98, 60, 56), 'R': (150, 98, 70)}   # finished: steel, and leather
WALL = {'h': (30, 24, 40), 'i': (44, 36, 56), 'j': (58, 48, 70), 'k': (74, 62, 84), 'l': (94, 80, 100)}
INK = {**PAL, **STONES, **BRIGHT, **WALL}
SHADE = {**DARK, '0': '8', '9': '7', '8': '6', '7': '6', '6': 'a', 'R': 'Q', 'Q': 'p', 'O': 'M', 'N': 'L', 'M': 'K', 'L': 'J', 'K': 'J', 'J': 'o', 'V': 'T', 'U': 'S', 'T': 'S', 'S': 'o'}
COLD = Pose(fire=0)
VIEW = VIEWS['down']
OVER, TO = (VIEW.c, VIEW.s, 0), (-VIEW.s, VIEW.c, 0)                                       # to the right on the picture, and to us
UP = 0, 0, 1
HEATS = ['HII', 'GHI', 'FGH', 'EFG', 'CDE', 'abd']                                         # as smiths read it: white, yellow, orange, red, dull red, black


def near(x):
    return math.floor(x + .5)


def mix(*parts):
    """Ways, so much of each."""
    return tuple(sum(k * w[i] for k, w in parts) for i in range(3))


def room(w, h, x, y):
    return Canvas(w + 2 * RIM, h + 2 * RIM, x + RIM, y + RIM)


def cell(cv, parts, least=(), cut=False):
    parts = [p for p in parts if p.mask.getbbox()]
    im = flat(compose(parts, SHADE, least=least), INK) if parts else Image.new('RGBA', (cv.w, cv.h))
    x0, y0, x1, y1 = im.getbbox() or (RIM, RIM, RIM, RIM)
    if not cut and (min(x0, y0) < RIM or x1 > cv.w - RIM or y1 > cv.h - RIM):
        raise SystemExit(f'it is cut off: {x0 - RIM, y0 - RIM, x1 - RIM, y1 - RIM} in {cv.w - 2 * RIM, cv.h - 2 * RIM}')
    return im.crop((RIM, RIM, cv.w - RIM, cv.h - RIM))


def solid(w, h, x, y, lay, sunk=None, names=('it',), cut=False, more=None):
    """What a table of solids looks like from the front. more(cv): what is put down over it."""
    cv = room(w, h, x, y)
    e = Eye(cv, VIEW)
    e.sunk = sunk
    lay(e)
    return cell(cv, [*e.parts(names).values(), *(more(cv) if more else ())], least=((3, 'edcba'),), cut=cut)


def dots(im, ox, oy, pts):
    """Sparks, by the pixel: (x, z up, tone, how big)"""
    px = im.load()
    for x, z, ch, n in pts:
        for a in range(n):
            for b in range(n):
                X, Y = near(ox + x) + a, near(oy - z) + b
                if 0 <= X < im.width and 0 <= Y < im.height:
                    px[X, Y] = (*INK[ch], 255)
    return im


# ---- the anvil, and its shadow
def scaled(k, wide, z=0.0):
    """Pressed flat, or drawn out."""
    return Frame((0, 0, z), (wide, 0, 0), (0, wide, 0), (0, 0, k))


def anvil(i):
    k, wide = ((1, 1), (.72, 1.12), (1.12, .94), (1.2, .9))[i]
    return solid(56, 52, 28, 40, lambda e: drawing.anvil(e, COLD, scaled(k, wide), 'it'))


FOOTPRINT = [(-20, -4), (-20, 4), (-12, 5.4), (-12, 9), (10, 9), (10, 5.4), (13, 3.8), (18, 2.4), (23, .3), (23, -.3), (18, -2.4), (13, -3.8), (10, -5.4), (10, -9), (-12, -9), (-12, -5.4)]


def shade(i):
    """One sees what it is from its shadow: the horn, the heel."""
    k = (.6, .8, 1, 1.2, 1.4)[i]
    cv = Canvas(72, 32, 36, 16)
    m = cv.mask([(x * k, -y * k * .72) for x, y in FOOTPRINT]).load()
    im = Image.new('RGBA', (72, 32))
    px = im.load()
    for y in range(32):
        for x in range(72):
            if m[x, y]:
                px[x, y] = (*INK['o'], (70, 90, 112, 134, 156)[i])
    return im


# ---- swords, half-made and finished
def hot(stage, cooler=3.8):
    """The tone of a bit of iron that is so hot; its tang was never in the fire."""
    def tone(s):
        tones = HEATS[min(5, stage + (s.t < cooler))]
        return tones[2 if s.light > .55 else 1 if s.light > -.15 else 0]
    return tone


def half(e, g, stage, name='it', snap=None):
    """As the golem makes them (drawing.sword): a flat bar with a tang, its point cut off askew."""
    f = Frame(g.o, g.r, g.u, g.f)
    rows = [[(w, d, t), (w, -d, t), (-w2, -d, t), (-w2, d, t)] for t, w, w2, d in ((-7, 1.2, 1.2, .9), (3.6, 1.4, 1.4, 1), (4, 3.4, 3.4, 1.2), (drawing.BLADE - 6, 3.6, 3.4, 1.2), (drawing.BLADE, -1.4, 3.2, 1))]
    e.lay(name, loft(e, f, rows, snap), hot(stage))


def done(e, g, name='it', snap=None, lit=0.0):
    """Finished: two edges, a point, a guard, leather round its grip. lit: a glint, so far along it."""
    f = Frame(g.o, g.r, g.u, g.f)
    blade = [[(w, 0, t), (.9, -d, t), (-.9, -d, t), (-w, 0, t), (-.9, d, t), (.9, d, t)] for t, w, d in ((4, 3.7, 1.3), (26, 3.4, 1.2), (31, 2.7, 1), (36.4, 1, .4))]

    def steel(s):
        if lit and abs(s.t - lit) < 2.6:
            return '0'
        return '6789'[0 if s.light < -.2 else 1 if s.light < .25 else 2 if s.light < .66 else 3]
    e.lay(name, loft(e, f, blade, snap), steel)
    e.lay(name, loft(e, f, turned((-6.4, 1.5), (3, 1.7), n=8), snap), lambda s: 'QR'[int((s.t + 9) * .8) % 2])
    guard = [[(x, 1.5, t), (x, -1.5, t), (-x, -1.5, t), (-x, 1.5, t)] for t, x in ((2.6, 7.4), (4.6, 7))]
    e.lay(name, loft(e, f, guard, snap), lambda s: '789'[0 if s.light < .1 else 1 if s.light < .6 else 2])
    e.lay(name, loft(e, f, turned((-9.4, 1), (-8.6, 2.2), (-7.2, 2.4), (-6, 1.4), n=8), snap), lambda s: '789'[0 if s.light < .1 else 1 if s.light < .6 else 2])


LEANS = (-14, -.25), (9, .3), (22, -.1)                    # to the side, in degrees, and to us
STUCK = 7.0                                         # so deep a sword is in the floor


def sword(k, i):
    side, front = LEANS[k]
    up = unit(mix((math.sin(math.radians(side)), OVER), (front, TO), (math.cos(math.radians(side)), UP)))
    way = tuple(-q for q in up)
    r = unit(cross(mix((1, TO), (.35, OVER)), up))         # (its flat side looks a little past us)
    o = tuple(q * (drawing.BLADE - STUCK) for q in up)
    g = Frame(o, way, r, cross(r, way))
    snap = drawing.spot(VIEW, (0, 0, 0))
    lay = (lambda e: half(e, g, i, snap=snap)) if i < 6 else (lambda e: done(e, g, snap=snap, lit=(22 if i == 7 else 0)))
    return solid(48, 56, 24, 46, lay, sunk=0.0)


def spin(black, i):
    a = TAU * i / 12
    way = mix((math.cos(a), OVER), (-math.sin(a), UP), (.0001, TO))
    r = unit(cross(TO, way))
    g = Frame(tuple(-13 * q for q in way), way, r, cross(r, way)).turned(roll=14)
    return solid(56, 56, 28, 28, lambda e: half(e, g, 5 if black else 0, snap=(0, 0)))


def home(edge, i):
    """Flat over the ground."""
    a = TAU * i / 16
    way = mix((math.cos(a), OVER), (math.sin(a), TO))
    r = mix((-math.sin(a), OVER), (math.cos(a), TO))
    g = Frame(tuple(-14 * q for q in way), way, r, UP).turned(roll=(-40, 62)[edge])
    return solid(72, 56, 36, 28, lambda e: done(e, g, snap=(0, 0), lit=20 if edge else 0))


FACE = 17.4                                         # the anvil's, over the ground


def piece(k, i):
    """It lies along the anvil, its tang to its smith's left hand. It gets a point, and then a guard."""
    way, r = tuple(-q for q in OVER), TO
    def lay(e):
        g = Frame(tuple(17 * q for q in OVER)[:2] + (FACE + 1.6,), way, r, UP)
        snap = drawing.spot(VIEW, (0, 0, 0))
        if k == 3:
            done(e, g, snap=snap, lit=(24 if i else 0))
            return
        f = Frame(g.o, g.r, g.u, g.f)
        rows = {0: ((-5, 1.6, 1.5), (3, 1.8, 1.6), (3.4, 4.4, 1.9), (28, 4.6, 1.9)),
                1: ((-6, 1.5, 1.4), (3, 1.7, 1.5), (3.4, 4.2, 1.6), (26, 4.2, 1.5), (34, .6, 1)),
                2: ((-6, 1.5, 1.4), (4, 1.6, 1.5), (4.4, 3.9, 1.4), (27, 3.8, 1.3), (35.6, .5, .8))}[k]
        e.lay('it', loft(e, f, [[(w, d, t), (w, -d, t), (-w, -d, t), (-w, d, t)] for t, w, d in rows], snap), hot(i))
        if k == 2:
            e.lay('it', loft(e, f, [[(6.6, 1.8, t), (6.6, -1.6, t), (-6.6, -1.6, t), (-6.6, 1.8, t)] for t in (2, 4.4)], snap), hot(min(4, i + 1), -9))
    return solid(56, 52, 28, 40, lay)


# ---- fire
def flame(k, i):
    """Out of a crack: it shoots up, stands, and tears off."""
    cv = room(44, 60, 22, 54)
    tall, wide = ((17, 9), (28, 12), (40, 15))[k]
    up = (.5, 1.06, 1.12, 1, .86, .5, .28)[i]
    z0 = (0, 0, 0, 0, .1, .5, .86)[i] * tall
    lean = (0, -4, 6, -5, 7, -8, 5)[i]
    p = Part(cv, 'flame', edge=None, crease=False)
    tongues = [(0, 1, 1, lean), (-.34, .56, .62, 16 - lean), (.36, .66, .6, -14 - lean)] if i < 5 else [(-.12, .9, .62, lean), (.3, .6, .44, -lean)]
    table = ('GHI', 'FGHI', 'EFGH', 'EFGH', 'DEFG', 'DEF', 'CDE')[i]
    for n, ch in enumerate(table):
        q = 1 - n * .25
        for x, much, broad, bend in tongues:
            w, h = wide * broad * q, tall * up * much * (1 - n * .2)
            if w > 1.3 and h > 2:
                line = lick(x * wide, z0 + n * .6, 90 + bend * .5, h, w, bend * 2.4, belly=.24)
                p.tone(line, ch) if n else p.fill(line, ch)
    im = cell(cv, [p])
    rnd = random.Random(9 * k + i)
    return dots(im, 22, 54, [(rnd.uniform(-.7, .7) * wide, z0 + tall * up * rnd.uniform(.8, 1.12), 'HGFEEDD'[i], 1) for _ in range(3 + k)] if 0 < i < 6 else [])


def blaze(k, i):
    """Out of a broad crack: a row of tongues, those behind first; each has its own beat."""
    cv = room(72, 64, 36, 54)
    parts = []
    for n, (x, y, tall, wide, late) in enumerate(((-21, 5, 25, 10, 1), (2, 6, 33, 12, 0), (21, 4, 23, 10, 1), (-11, 0, 38, 14, 0), (12, -1, 42, 14, .5), (-25, -4, 17, 9, 1), (27, -4, 18, 9, .6), (0, -5, 24, 12, .4))):
        x, t = (-x if k else x), max(0, i - late * .7)
        up = curve_at((.5, 1.06, 1.12, 1, .84, .48, .22), t)
        z0, lean = y * DEPTH + (0, 0, 0, 0, .06, .4, .8)[min(6, int(t))] * tall * .6, (0, -5, 6, -6, 7, -8, 5)[(i + n) % 7]
        p = Part(cv, f'tongue{n}', edge=None, crease=False)
        for m, ch in enumerate(('GHI', 'FGHI', 'EFGH', 'EFGH', 'DEFG', 'DEF', 'CDE')[i]):
            q = 1 - m * .25
            w, h = wide * q, tall * up * (1 - m * .2)
            if w > 1.3 and h > 2:
                line = lick(x, z0 + m * .6, 90 + lean * .5 - x * .35, h, w, lean * 2.4, belly=.24)
                p.tone(line, ch) if m else p.fill(line, ch)
        parts.append(p)
    im, rnd = cell(cv, parts), random.Random(5 * k + i)
    return dots(im, 36, 54, [(rnd.uniform(-26, 26), rnd.uniform(24, 46) * (.6, .9, 1, 1, 1, .9, .8)[i], 'HGFEEDD'[i], 1 + (q == 0)) for q in range(7)] if 0 < i < 6 else [])


def curve_at(row, t):
    a = min(len(row) - 1, int(t))
    b = min(len(row) - 1, a + 1)
    return row[a] + (row[b] - row[a]) * (t - int(t))


def gush(i):
    """It is so hot that the floor splashes: drops leap out all round, and burn out as they fall."""
    cv, parts = room(104, 80, 52, 54), []
    reach, up, root, wide = ((12, 12, 9, 6), (24, 26, 8, 6.4), (31, 27, 5, 5), (35, 20, 1, 3.6), (36, 10, 0, 2.4), (0, 0, 0, 0), (0, 0, 0, 0))[i]
    if reach:
        for back in (True, False):
            for n, ch in enumerate(('GHI', 'FGH', 'EFG', 'DEF', 'CDE')[i]):
                p = Part(cv, f'{back}{ch}', edge=None, crease=False)
                for q in range(13):
                    a = TAU * (q + .3 * math.sin(q * 2.4)) / 13
                    if (math.sin(a) < 0) != back:
                        continue
                    much = .78 + .3 * math.sin(q * 1.7) ** 2
                    c, s = math.cos(a), math.sin(a) * DEPTH
                    x0, z0, x1, z1 = c * reach * .4, -s * reach * .4 + root * .3, c * reach * much, -s * reach * much + up * much
                    w = wide * (1 - n * .3)
                    if w > .9:
                        way = [(x0, z0), (x0 + (x1 - x0) * .55, z0 + (z1 - z0) * .8), (x1, z1), (x1 + c * 3.4, z1 - 2.6 * (i > 1))]
                        p.fill(ribbon(curve([(x, z, False) for x, z in way], False, 4), [w * k for k in _taper(len(curve([(x, z, False) for x, z in way], False, 4)))]), ch)
                parts.append(p)
        if i < 3:
            parts.append(star(cv, 'heart', (19, 24, 12)[i], (8, 7, 3)[i], 8, 'IIH'[i], .5, 2))
    im = cell(cv, parts)
    return dots(im, 52, 54, streaks(random.Random(8), 26, (i + .8) / 7.4, 42, 34, ('IIH', 'IHG', 'HGF', 'GFE', 'FED', 'EDD', 'DDC')[i], .06))


def _taper(n):
    return [.55 + .45 * math.sin(math.pi * min(1, .25 + q / max(1, n - 1) * .8)) for q in range(n)]


CHIPS = [[(-11, -3), (-4, -6), (5, -5.4), (12, 0), (4, 4), (-2, 3), (-8, 6)], [(-8, -4), (0, -7), (8, -3), (6, 3), (-1, 6), (-6, 2)], [(-13, -2), (3, -4), (14, -1), (6, 3.4), (-3, 1.4), (-10, 3.6)]]


def chip(k, i):
    """A piece of it: black, one edge still in the light, and where it broke it glows."""
    cv = room(36, 36, 18, 18)
    a = TAU * i / 12
    c, s = math.cos(a), math.sin(a)
    at = lambda pts: [(x * c - y * s, -(x * s + y * c)) for x, y in pts]
    p = Part(cv, 'chip', edge='o')
    shape = CHIPS[k]
    p.fill(at(shape), 'c')
    lit = [(x, y) for x, y in shape]
    p.tone([(x - 1.2, z + 1.6) for x, z in at(shrunk(lit, 2.2))], 'e')
    p.tone([(x + .8, z - .8) for x, z in at(shrunk(lit, 2.6))], 'd')
    x0, y0 = shape[0]
    x1, y1 = shape[-1]
    p.tone(ribbon(at([(x0 + 1.6, y0 + .8), ((x0 + x1) / 2 + 1.8, (y0 + y1) / 2), (x1 + 1.2, y1 - .8)]), [2.6, 3, 2.2]), 'E')
    return cell(cv, [p])


BLOWN = 4.5, 7.5, 11, 14


def breath(k, i):
    """A gush of fire: white, and then it rolls up into red, and into smoke."""
    cv, r = room(40, 40, 20, 20), BLOWN[k] * (.66, .92, 1.06, 1.12, 1.08, .96, .76)[i]
    tones = ('GHII', 'GHHI', 'FGGH', 'EFFG', 'DEEF', 'uDDE', 'uvvw')[i]
    return cell(cv, [cloud(cv, r, tones, .44 + .07 * i, (.8, .78, .72, .62, .5, .3, 0)[i], (.44, .46, .46, .44, .4, .34, .26)[i], k, i)])


PUFFS = 3.5, 6, 9, 13


def cloud(cv, r, tones, apart, heart, lobe, seed, i):
    """A ball of smaller ones that rolls on and comes apart; lit from the upper left. tones: from its shade to its light"""
    p = Part(cv, 'puff', edge=None, crease=False)
    lobes = [(0, 0, heart)] + [(apart * math.cos(a), apart * math.sin(a), lobe + .06 * math.sin(3 * q + seed)) for q in range(6) for a in (-TAU * i / 30 + TAU * q / 6 + .3 * math.sin(2 * q + seed),)]
    for a, b, w in lobes:
        if r * w > .7:
            p.fill(oval(r * w, r * w, r * a, r * b, 16), tones[0])
    for a, b, w in lobes:
        if r * w > .9:
            p.tone(oval(r * w * .84, r * w * .84, r * a - r * .07, r * b + r * .1, 14), tones[1])
    for a, b, w in lobes:
        if b - a * .7 > -.3 and r * w > 1.4:
            p.tone(oval(r * w * .66, r * w * .6, r * a - r * .13, r * b + r * .2, 14), tones[2])
    for a, b, w in lobes:
        if b - a * .8 > .12 and r * w > 2:
            p.tone(oval(r * w * .42, r * w * .36, r * a - r * .16, r * b + r * .26, 12), tones[3])
    return p


def puff(k, i):
    cv, r = room(36, 36, 18, 18), PUFFS[k] * (.8, 1, 1.05, 1.05, 1, .9)[i]
    return cell(cv, [cloud(cv, r, 'uvwx' if i < 4 else 'uvvw', (.5, .56, .64, .74, .84, .94)[i], (.74, .72, .62, .44, 0, 0)[i], (.46, .46, .42, .36, .28, .18)[i], k, i)])


# ---- blows
def star(cv, name, long, short, n, ch, flatness=1.0, z=0.0, turn=0.0):
    p = Part(cv, name, edge=None, crease=False)
    p.fill([((long * (1 if q % 4 == 0 else .62) if q % 2 == 0 else short) * math.cos(turn + TAU * q / (2 * n)), z + flatness * (long * (1 if q % 4 == 0 else .62) if q % 2 == 0 else short) * math.sin(turn + TAU * q / (2 * n))) for q in range(2 * n)], ch)
    return p


def streaks(rnd, n, t, far, high, tones, long=.07, base=0.0):
    """Sparks on their arcs, t of the way: each a short line along the way it flies."""
    got = []
    for q in range(n):
        a, r, h, late = TAU * (q + .8 * rnd.random()) / n, far * rnd.uniform(.4, 1), high * rnd.uniform(.35, 1), rnd.uniform(.85, 1.25)
        ch = rnd.choice(tones)
        for s in range(5):
            k = t * late - s * long / 4
            if 0 < k < 1:
                got.append((r * k * math.cos(a), base - r * k * DEPTH * math.sin(a) + 4 * h * k * (1 - k), ch, 1 + (s == 0 and q % 3 == 0)))
    return got


def clang(i):
    """Iron on stone: white, a ring of sparks, and they rain down."""
    cv, rnd, parts = room(144, 100, 72, 72), random.Random(5), []
    if i < 3:
        parts.append(star(cv, 'flash', (40, 50, 30)[i], (15, 13, 6)[i], 9, 'GGF'[i], .5, 2))
        parts.append(star(cv, 'heart', (30, 32, 14)[i], (12, 9, 4)[i], 9, 'IHG'[i], .5, 2))
    im = cell(cv, parts)
    tones = ('IIH', 'IHG', 'HGF', 'GFF', 'FFE', 'EED', 'EDD')[i]
    return dots(im, 72, 72, streaks(rnd, 46, (i + .7) / 7.4, 66, 46, tones))


def ting(i):
    """Lio's: small and clear, and as white as finished steel."""
    cv, rnd, parts = room(72, 72, 36, 36), random.Random(2), []
    if i < 4:
        parts.append(star(cv, 'flash', (17, 30, 24, 14)[i], (6, 4.4, 2.4, 1.2)[i], 4, '8877'[i], 1, 0, 0))
        parts.append(star(cv, 'heart', (13, 22, 15, 7)[i], (4.6, 3, 1.6, .8)[i], 4, '0099'[i], 1, 0, 0))
        if i < 2:
            parts.append(star(cv, 'cross', (10, 16)[i], (4, 2.4)[i], 4, '09'[i], 1, 0, TAU / 8))
    im = cell(cv, parts)
    return dots(im, 36, 36, streaks(rnd, 16, (i + .6) / 6.4, 34, 20, ('00', '09', '098', '98', '87', '76')[i], .08))


CRACKS = [[(3, 1), (10, 5), (17, 4), (26, 10), (33, 9)], [(-2, 3), (-5, 9), (-3, 15), (-9, 20)], [(-4, 0), (-12, 2), (-18, -2), (-28, 2), (-35, -1)], [(1, -3), (6, -9), (5, -15), (11, -19)],
          [(-3, -2), (-10, -8), (-16, -8), (-23, -14)], [(4, -1), (13, -4), (20, -9), (29, -8)], [(2, 3), (8, 11), (15, 14)], [(-4, 2), (-13, 8), (-22, 9)]]


def crack(i):
    """What its blow leaves in the stone: it glows, it goes out, and ash fills it."""
    im = Image.new('RGBA', (80, 44))
    px = im.load()
    broad, thin = ('IHG', 'HGF', 'FED', 'oSJ', 'SJJ')[i], ('G', 'F', 'D', 'J', 'J')[i]
    reach = (.8, 1, 1, 1, .72)[i]
    for line in CRACKS:
        pts = [(0, 0)] + line
        whole = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
        done_ = 0
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = max(abs(bx - ax), abs(by - ay))
            for q in range(n + 1):
                far = (done_ + math.dist((ax, ay), (bx, by)) * q / n) / whole
                if far > reach:
                    break
                x, y = near(40 + ax + (bx - ax) * q / n), near(22 + (ay + (by - ay) * q / n) * .9)
                px[x, y] = (*INK[broad[min(len(broad) - 1, int(far * 3))]], 255)
                if far < .55 and i < 4:
                    px[x, y + 1] = (*INK[thin], 255)
                if i == 3 and far < .8 and px[x, y - 1][3] == 0:
                    px[x, y - 1] = (*INK['N'], 255)
            done_ += math.dist((ax, ay), (bx, by))
    return im


BLOWN_UP = 64, 92                                   # px over the ground


def crash(k, i):
    """Iron on stone, and the floor breaks up: its slabs tip up, those further out later, fire comes out between them, and they fall back."""
    far, rnd = BLOWN_UP[k], random.Random(3 + k)
    cv = room(256, 176, 128, 116)
    slabs = []
    for ring, n, w in ((.36, 6, .30), (.66, 10, .29), (.93, 14, .27)):
        for q in range(n):
            a = TAU * (q + rnd.uniform(-.22, .22)) / n + ring * 7
            slabs.append((a, ring * far, w * far * rnd.uniform(.8, 1.1), rnd.uniform(.5, 1), rnd.uniform(.85, 1.2), ring))
    parts = []
    if i < 6:                                       # what glows below them
        for much, ch in ((1, 'EFFEDC'[i]), (.8, 'GHGFED'[i]), (.5, 'IIHGFE'[i])):
            p = Part(cv, f'fire{ch}{much}', edge=None, crease=False)
            r = far * (.42, .8, .98, 1, .94, .8)[i] * much
            p.fill([(r * (1 + .09 * math.sin(5 * TAU * q / 48 + k) + .06 * math.sin(11 * TAU * q / 48)) * math.cos(TAU * q / 48), r * DEPTH * (1 + .09 * math.sin(5 * TAU * q / 48 + k) + .06 * math.sin(11 * TAU * q / 48)) * math.sin(TAU * q / 48)) for q in range(48)], ch)
            parts.append(p)
    for a, r, w, lean, tall, ring in sorted(slabs, key=lambda s: math.sin(s[0]) * s[1]):
        t = i + .55 - ring * 2.2                    # (its own time)
        if t < 0:
            continue
        up = far * .46 * tall * max(0, math.sin(math.pi * min(1, t / 5.2))) * (1.18 - .5 * ring)
        tip = lean * (1.05 if t < 3 else .7) * min(1, t / 1.2) * (max(0, 1 - max(0, t - 3.4) / 2.6)) * (1 if math.cos(a) > 0 else -1)
        cx, cz = (r + up * .22) * math.cos(a), -(r + up * .22) * DEPTH * math.sin(a)
        d = w * .52
        rim = [(-w / 2, -d * .4), (-w * .2, -d * .56), (w * .34, -d * .5), (w / 2, -d * .1), (w * .42, d * .46), (-w * .1, d * .54), (-w * .48, d * .3)]
        c, s = math.cos(tip), math.sin(tip)
        top = [(cx + x * c, cz + up - y * DEPTH * 1.5 + x * s * .9) for x, y in rim]
        p = Part(cv, 'slab', edge='o')
        p.fill([(x, z - 4.6) for x, z in top], 'S')
        p.fill([(x, z - 2.2) for x, z in top], 'J')
        lit = 'L' if abs(tip) < .16 else 'M' if tip > 0 else 'K'
        p.fill(top, lit)
        inner = shrunk([(x, -z) for x, z in top], 1.7)
        p.tone([(x, -z) for x, z in inner], {'L': 'M', 'M': 'N', 'K': 'L'}[lit])
        if up > 5:                                  # lit from below
            low = sorted(top, key=lambda q: q[1])[:3]
            p.tone([(x, z - 4.8) for x, z in sorted(low)] + [(x, z - 3) for x, z in sorted(low, reverse=True)], 'F' if i < 4 else 'D')
        parts.append(p)
    if i < 3:
        parts.append(star(cv, 'flash', far * (.62, .9, .5)[i], far * (.24, .24, .1)[i], 11, 'GGF'[i], .5, 4))
        parts.append(star(cv, 'heart', far * (.5, .62, .24)[i], far * (.2, .16, .07)[i], 11, 'IHG'[i], .5, 4))
    im = cell(cv, parts, cut=True)
    return dots(im, 128, 116, streaks(random.Random(9 + k), 40 + 26 * k, (i + .7) / 8.4, far * 1.16, far * .72, ('IIH', 'IHG', 'HGF', 'GFF', 'FFE', 'EED', 'EDD', 'DD')[i]))


def rift(k, i):
    """What such a blow leaves: long cracks that fork, and between them the slabs lie loose."""
    im = Image.new('RGBA', (208, 112))
    px, rnd, far = im.load(), random.Random(21 + k), BLOWN_UP[k] * .98
    broad, thin = ('IHG', 'HGF', 'FED', 'oSJ', 'SJJ')[i], ('G', 'F', 'D', 'J', 'J')[i]
    reach = (.86, 1, 1, 1, .74)[i]

    def draws(x, y, a, long, much, thick):
        done_ = 0
        while done_ < long * reach:
            step = rnd.uniform(4, 8)
            a += rnd.uniform(-.5, .5)
            nx, ny = x + step * math.cos(a), y + step * DEPTH * math.sin(a)
            n = max(1, near(max(abs(nx - x), abs(ny - y))))
            for q in range(n):
                X, Y = near(104 + x + (nx - x) * q / n), near(56 + y + (ny - y) * q / n)
                w = much + (1 - much) * (done_ + step * q / n) / long
                if 0 <= X < 208 and 1 <= Y < 111:
                    px[X, Y] = (*INK[broad[min(2, int(w * 3))]], 255)
                    if w < thick and i < 4:
                        px[X, Y + 1] = (*INK[thin], 255)
                    if w < thick - .3 and i < 3:
                        px[X, Y - 1] = (*INK[broad[min(2, int(w * 3) + 1)]], 255)
                    if i == 3 and w < .8 and px[X, Y - 1][3] == 0:
                        px[X, Y - 1] = (*INK['N'], 255)
            x, y, done_ = nx, ny, done_ + step
        return x, y, a
    for q in range(9 + 2 * k):
        a = TAU * (q + rnd.uniform(-.2, .2)) / (9 + 2 * k)
        x, y, b = draws(0, 0, a, far * .52, 0, .62)
        for turn in (-.42, .42):
            draws(x, y, a + turn + rnd.uniform(-.12, .12), far * rnd.uniform(.3, .46), .5, .62)
    return im


GLINTS = ['.....', '.....', '..9..', '.....', '.....'], ['.....', '..9..', '.909.', '..9..', '.....'], ['..8..', '..0..', '80009', '..0..', '..8..'], ['.....', '..9..', '.909.', '..9..', '.....'], ['.....', '.....', '..8..', '.....', '.....']


def glint(i):
    im = Image.new('RGBA', (16, 16))
    px = im.load()
    for y, row in enumerate(GLINTS[i]):
        for x, ch in enumerate(row):
            if ch != '.':
                px[6 + x, 6 + y] = (*INK[ch], 255)
    if i == 2:
        for x, y in ((8, 4), (8, 12), (4, 8), (12, 8)):
            px[x, y] = (*INK['8'], 255)
    return im


def gleam(i):
    """Two bands of light on the floor."""
    im = Image.new('RGBA', (72, 36))
    px = im.load()
    tone, k = INK['GGFED'[i]], (1, .96, .88, .76, .6)[i]
    for y in range(36):
        for x in range(72):
            r = math.hypot((x + .5 - 36) / 34, (y + .5 - 18) / 17) / k
            if r < 1:
                px[x, y] = (*tone, 74 if r < .62 else 38)
    return im


SHARDS = [[['.de', 'dcb', 'cba', 'b..'], ['dde.', '.cba', '..ba'], ['..d', '.dc', 'cba', 'ba.'], ['b...', 'cdd.', '.bcd']], [['dc', 'ba'], ['.d', 'cb', 'b.'], ['bc', 'cd'], ['b.', 'cd', '.d']],
          [['.IH', 'HGF', 'GF.'], ['HI.', '.GH', '..F'], ['..H', '.IG', 'HGF', 'F..'], ['F..', 'GHI', '.FG']], [['H'], ['I'], ['G'], ['H']], [['.9', '98', '8.'], ['99', '.8'], ['8.', '99', '.8'], ['.8', '09']]]


def shard(k, i):
    im = Image.new('RGBA', (14, 14))
    rows = SHARDS[k][i] if i < 4 else [['dcb', 'b..'], ['dc'], ['FE.', '.ED'], ['E'], ['98']][k] if i == 4 else [['.b.', 'b.a'], ['b'], ['D.D'], ['D'], ['8']][k]
    x0, y0 = 7 - len(rows[0]) // 2, 7 - len(rows) // 2
    px, got = im.load(), {(x0 + x, y0 + y): c for y, row in enumerate(rows) for x, c in enumerate(row) if c != '.'}
    for x, y in got:
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + a, y + b) not in got and i < 4 and k in (0, 2, 4):
                px[x + a, y + b] = (*INK['o' if k != 2 else 'D'], 255)
    for (x, y), c in got.items():
        px[x, y] = (*INK[c], 255)
    return im


# ---- the great sword: it lies in the mould, and the mould is the floor
GREAT = 104, 236
AT = 68, 58                                         # there it lies in the hall,
MOULDS = -126, 0, 126                               # and one to each side of it,
CHANNEL = 43, 51                                    # with a channel to them, in these rows
POMMEL = 9, 8.6                                     # the row of its middle, and how big
GRIP = [(-6, 14), (6, 14), (6.6, 44), (-6.6, 44)]
GUARD = [(-49, 41), (-44, 38.6), (-12, 41.4), (12, 41.4), (44, 38.6), (49, 41), (49, 51), (44, 53.4), (12, 50.6), (-12, 50.6), (-44, 53.4), (-49, 51)]
SWORD = [(-22, 49), (22, 49), (20.6, 130), (18.4, 196), (0, 234), (-18.4, 196), (-20.6, 130)]


def shrunk(pts, by):
    """The same shape, so many pixels smaller all round."""
    out, n = [], len(pts)
    for i in range(n):
        (ax, ay), (bx, by_), (cx, cy) = pts[i - 1], pts[i], pts[(i + 1) % n]
        def normal(px, py, qx, qy):
            d = math.hypot(qx - px, qy - py) or 1
            return -(qy - py) / d, (qx - px) / d
        (nx, ny), (mx, my) = normal(ax, ay, bx, by_), normal(bx, by_, cx, cy)
        k = max(.35, 1 + nx * mx + ny * my)
        out.append((bx + (nx + mx) * by / k, by_ + (ny + my) * by / k))
    return out


def great(i):
    w, h = GREAT
    cv = Canvas(w + 4, h + 4, w // 2 + 2, h + 2)
    at = lambda pts: [(x, h - y) for x, y in pts]
    edge = 'BBBCoo'[i]
    p, g, c = Part(cv, 'grip', edge=edge), Part(cv, 'blade', edge=edge), Part(cv, 'guard', edge=edge)
    knob = oval(POMMEL[1], POMMEL[1], 0, h - POMMEL[0], 24)
    if i < 5:
        tones = ['GHI', 'FGH', 'EFG', 'CDE', 'abc'][i]
        for part, shape, steps in ((p, GRIP, (0, 2, 4)), (g, SWORD, (0, 3, 9)), (c, GUARD, (0, 2, 4))):
            for n, by in enumerate(steps):
                line = at(shrunk(shape, by))
                part.tone(line, tones[n]) if n else part.fill(line, tones[n])
        p.fill(knob, tones[0])
        p.tone(oval(POMMEL[1] - 2, POMMEL[1] - 2, 0, h - POMMEL[0], 24), tones[1])
        p.tone(oval(POMMEL[1] - 5, POMMEL[1] - 5, 0, h - POMMEL[0], 24), tones[2])
        g.tone(at([(-3, 54), (3, 54), (2.4, 190), (0, 214), (-2.4, 190)]), tones[1])
        rnd = random.Random(i)                      # scale: it is no even thing yet
        for _ in range(0 if i < 1 else 26):
            y = rnd.uniform(56, 205)
            x = rnd.uniform(-1, 1) * (19 if y < 180 else 12)
            g.tone(oval(rnd.uniform(1.6, 4), rnd.uniform(1.4, 3), x, h - y, 10), rnd.choice(tones[:2]))
    else:
        p.fill(at(GRIP), 'Q')
        for n in range(6):
            y = 17 + n * 5
            p.tone(at([(-8, y + 1), (8, y - 3), (8, y), (-8, y + 4)]), 'R')
        p.fill(knob, '7')
        p.tone(oval(POMMEL[1] - 1.4, POMMEL[1] - 1.4, -.8, h - POMMEL[0] + .8, 24), '8')
        p.tone(oval(4, 4, 0, h - POMMEL[0], 16), 'E')
        p.tone(oval(2.6, 2.6, -.8, h - POMMEL[0] + .8, 14), 'G')
        g.fill(at(SWORD), '8')
        g.tone(at([(0, 49), (30, 49), (30, 240), (0, 240)]), '7')                     # its right side looks away from the light
        g.tone(at([(-26, 49), (-19.4, 49), (-18.2, 130), (-16, 194), (0, 230), (0, 240), (-30, 240)]), '9')
        g.tone(at([(26, 49), (19.6, 49), (18.4, 130), (16.2, 194), (0, 230), (0, 240), (30, 240)]), '8')
        g.tone(at([(-4, 49), (4, 49), (3, 180), (0, 206), (-3, 180)]), '6')
        g.tone(at([(1.6, 49), (4, 49), (3, 180), (0, 206), (1, 180)]), '9')
        for y in (84, 92, 150, 156, 162):            # and the light runs over it
            g.tone(at([(-22, y + 10), (22, y - 12), (22, y - 9), (-22, y + 13)]), '0' if y in (92, 156) else '9')
        c.fill(at(GUARD), '7')
        c.tone(at([(-50, 36), (50, 36), (50, 44.4), (12, 45), (-12, 45), (-50, 44.4)]), '9')
        c.tone(at([(-47, 45), (47, 45), (47, 48), (-47, 48)]), '8')
    return flat(compose([p, g, c], SHADE, least=((3, 'abcde'),)), INK).crop((2, 2, w + 2, h + 2))


def runner(i):
    """The iron in the channel: from the middle to both sides, and down into the pommels."""
    im = Image.new('RGBA', (268, 22))
    px, (top, foot), rnd = im.load(), CHANNEL, random.Random(i)
    tones = ['GHI', 'FGH', 'EFG', 'CDE', 'abc'][i]
    for y in range(22):
        for x in range(268):
            X, Y = x - 14, y + 42
            deep = min((in_channel(X, Y, less) and less + 1) or 0 for less in (0,))
            if deep:
                n = 1 + (in_channel(X, Y, 1.4) is True) + (in_channel(X, Y, 2.7) is True)
                px[x, y] = (*INK[tones[n - 1]], 255)
    for _ in range(0 if i < 1 else 14):             # scale
        x, y = rnd.randrange(8, 258), rnd.randrange(3, 7)
        for a in range(rnd.randrange(2, 5)):
            if px[x + a, y][3]:
                px[x + a, y] = (*INK[tones[0]], 255)
    return im


def front(i):
    """The iron's foremost edge as it runs: thick, and white."""
    cv = room(56, 20, 28, 10)
    p = Part(cv, 'front', edge=None, crease=False)
    a = TAU * i / 3
    line = [(x, -3 - 3.4 * math.cos(x / 23 * math.pi / 2) + .8 * math.sin(x * .4 + a)) for x in range(-20, 21, 4)]
    top = [(20, 4), (-20, 4)]
    p.fill(curve([(x, z, False) for x, z in line] + [(x, z, False) for x, z in top], True, 3), 'G')
    p.tone([(x * .92, z + 1.6) for x, z in line] + [(18, 3), (-18, 3)], 'H')
    p.tone([(x * .8, z + 3) for x, z in line] + [(14, 2.4), (-14, 2.4)], 'I')
    return cell(cv, [p])


FLAW = [(-19, 1), (-14, -1), (-11, 2), (-6, 0), (-3, 3), (1, -1), (5, 1), (8, -2), (13, 1), (18, -1)]


def flaw(i):
    """There it hasn't run together: a crack right across it, and somebody has to strike it shut."""
    im = Image.new('RGBA', (48, 28))
    px = im.load()
    for (ax, ay), (bx, by) in zip(FLAW, FLAW[1:]):
        for q in range(bx - ax + 1):
            x, y = 24 + ax + q, near(14 + ay + (by - ay) * q / (bx - ax))
            thick = 3 if abs(ax + q) < 12 else 2
            for b in range(-1, thick + 1):
                px[x, y + b] = (*INK['D' if b in (-1, thick) else 'o'], 255)
    big = (3, 5, 7, 5)[i]
    for q in range(-big, big + 1):
        for x, y in ((24 + q, 15), (24, 15 + q)):
            px[x, y] = (*INK['0' if abs(q) < big - 1 else '8'], 255)
    for a, b in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        if i:
            px[24 + a, 15 + b] = (*INK['9'], 255)
    return im


# ---- what one hears
WORD = 'KLANGTIBOCRF!'
STROKES = {**{ch: FAT[ch] for ch in 'LGBR!'}, **{ch: THIN[ch] for ch in 'KANIOC'}, 'T': [[(1.2, 12), (8.8, 12)], [(5, 12), (5, .8)]], 'F': [[(1.8, .8), (1.8, 12.2)], [(1.8, 12), (8.6, 12)], [(1.8, 6.8), (7.2, 6.8)]]}


def word(tone, ch, i):
    """Fat strokes: of hot iron, or of bright steel. The second drawing is squashed: it lands."""
    cv = room(22, 26, 11, 20)
    p = Part(cv, 'letter', edge='o')
    low, mid, high_ = ('F', 'G', 'H') if tone == 0 else ('7', '8', '0')
    wide, high = (1, 1) if i == 0 else (1.16, .82)
    ways = []
    for line in STROKES[ch]:
        way = [((x - 5) * wide, z * high) for x, z in line]
        ways.append(curve([(x, z, False) for x, z in way], False, 4) if len(way) > 3 else way)
        p.fill(ribbon(ways[-1], [3.5] * len(ways[-1])), low)
    for way in ways:
        p.tone(ribbon([(x - .4, z + .4) for x, z in way], [2.1] * len(way)), mid)
    for way in ways:
        top = [(x - .7, z + .9) for x, z in way if z > 4 * high]
        if len(top) > 1:
            p.tone(ribbon(top, [1.1] * len(top)), high_)
    return cell(cv, [p])


# ---- the forge
EDGE = 34
ARCH = 88, 152, 5                                   # the hearth in the back wall: from, to, its top row


def inside_arch(x, y, less=0.0):
    x0, x1, top = ARCH
    r = (x1 - x0) / 2
    dx, dy = abs(x + .5 - (x0 + x1) / 2), top + 17 - (y + .5)
    return dx < r - less and (dy <= 0 or math.hypot(dx / (r - less), dy / (17 - less)) < 1)


def hearth(i):
    """A bed of coals, and flames that lick up to the crucible."""
    w, h = 64, 30
    cv = Canvas(w + 28, h + 28, 14 + w // 2, 14 + h)
    p = Part(cv, 'fire', edge=None, crease=False)
    for n, ch in enumerate('EFGH'):
        for q in range(9):
            a = TAU * (i / 6 + q * .37)
            x = -27 + q * 6.75 + 1.4 * math.sin(a)
            tall = (13 + 7 * math.sin(q * 2.3) ** 2 + 5 * math.sin(a)) * (1 - .24 * n)
            p.fill(lick(x, 2, 90 + 6 * math.sin(a + 1), tall, 9.5 * (1 - .24 * n), 22 * math.sin(a), belly=.3), ch)
    fire = flat(compose([p], SHADE), INK).crop((14, 14, 14 + w, 14 + h))
    im = Image.new('RGBA', (w, h))
    px, fp, rnd = im.load(), fire.load(), random.Random(3)
    coals = {(x, y): rnd.random() for x in range(w) for y in range(h)}
    for y in range(h):
        for x in range(w):
            if not inside_arch(ARCH[0] + x, 4 + y, 2):
                continue
            c = INK['B' if y < 9 else 'C' if y < 15 else 'D']
            if fp[x, y][3]:
                c = fp[x, y][:3]
            low = h - 6 + 1.6 * math.sin(x * .5) + math.sin(x * 1.1)
            if y >= low:
                k = coals[x // 3 * 3 + (y // 2 % 2), y // 2 * 2]
                c = INK['IHGFEDC'[clamp(int(k * 5 + 1.2 * math.sin(TAU * i / 6 + x * .4)), 0, 6)]]
            px[x, y] = (*c, 255)
    return im


PIVOT = 48, 75                                      # of the crucible, in its cell


def bucket(e, tip, name='it', open_=0.0, half_=0):
    """half_: only its right half (1) or its left (-1), that far aside."""
    f = Frame(mix((half_ * open_, OVER))).turned(pitch=tip)
    snap = (0, 0)

    def keep(seen):
        return seen if not half_ else {q: s for q, s in seen.items() if (s.p[1] * -half_) > .9 * math.sin(s.t * 1.3 + (3 if s.cap else 0)) - .2}
    seen = keep(loft(e, f, turned((-16, 7), (-13.4, 12.4), (-7, 17), (3, 18.8), (7.6, 19), n=24), snap, hard=False))
    px = iron(e, COLD, f, seen, line=False)
    for q, s in seen.items():
        if not s.cap and (-4.8 < s.t < -2.2):
            px[q] = 'bcdef'['abcde'.index(px[q])] if px[q] in 'abcde' else px[q]
        elif not s.cap and (-5.8 < s.t <= -4.8):
            px[q] = 'a'
        elif not s.cap and s.n[1] < -.25 and px[q] in 'abc':                         # the fire below it shines on it
            px[q] = 'pqr'['abc'.index(px[q])]
    e.lay(name, seen, px)
    seen = keep(loft(e, f, [*turned((7.6, 21.4), (11.6, 21.4), n=24)], snap, hard=False))
    px = iron(e, COLD, f, seen, line=False)
    for q, s in seen.items():
        if s.cap == 1:
            r = math.hypot(s.p[0], s.p[1])
            px[q] = 'e' if r > 19.6 else 'a' if r > 18.4 else ('IHG'[clamp(int(r / 7.4 + .5 * math.sin(s.p[1] * .7 + s.p[0] * .4)), 0, 2)] if not half_ else 'DCB'[clamp(int(r / 7), 0, 2)])
    e.lay(name, seen, px)
    if half_ <= 0 or True:
        lip = [[(19 + d, r * k, t) for d, r in ((0, 5.5), (0, -5.5), (6, -3), (6, 3))] for t, k in ((7, .8), (11.6, 1))]
        seen = keep(loft(e, f, lip, snap))
        e.lay(name, seen, lambda s: ('H' if not half_ else 'C') if s.cap == 1 and abs(s.p[1]) < 2.6 else 'd' if s.light > .2 else 'c')


def rigging(e):
    """The bow it hangs by, and a chain that goes up out of the picture."""
    for side in (1, -1):
        a, b, c = mix((21.4 * side, OVER)), mix((21.4 * side, OVER), (12, UP)), mix((3 * side, OVER), (21, UP))
        for p, q in ((a, b), (b, c)):
            e.lay('bow', drawing.rod(e, p, q, ((-.04, 1.7), (1.04, 1.7)), (0, 0), n=6, hard=True), lambda s: 'e' if s.light > .5 else 'd' if s.light > 0 else 'b')
        e.lay('bow', drawing.ball(e, a, 3, (0, 0)), lambda s: 'e' if s.light > .5 else 'd' if s.light > 0 else 'b')
    for i in range(12):
        f = Frame((0, 0, 19 + 6 * i), *((OVER, TO) if i % 2 else (TO, OVER)), UP)
        seen = loft(e, f, [[(x, y, z) for x, y in ((1, 2.6), (1, -2.6), (-1, -2.6), (-1, 2.6))] for z in (-.6, 6.6)], (0, 0))
        e.lay('bow', seen, lambda s, i=i: 'o' if not i % 2 and abs(s.p[1]) < 1.0 and 1.4 < s.t < 4.8 else 'e' if s.p[1] < -1 else 'd')


def crucible(kind, i):
    tip = {'hangs': 0, 'tips': (8, 24, 42, 56)[i], 'pours': 58 + (0, 1, 0, -1)[i], 'cracks': 0}[kind]

    def lay(e):
        rigging(e)
        if kind == 'cracks' and i > 1:
            for side in (1, -1):
                bucket(e, 0, 'it', (0, 0, 2.2, 5)[i], side)
        else:
            bucket(e, tip)

    def more(cv):
        out = []
        if kind == 'pours':                         # from its lip into the pommel of the mould
            p = Part(cv, 'iron', edge=None, crease=False)
            a = TAU * i / 4
            line = [(0, -20), (.5 * math.sin(a + 1), -25), (.7 * math.sin(a + 2), -31), (.7 * math.sin(a + 3), -39)]
            for wide, ch in ((8.6, 'F'), (6.8, 'G'), (5, 'H'), (2.8, 'I')):
                p.fill(ribbon([(x, z, ) for x, z in line], [wide * k for k in (1.15, .95, .9, 1.25)]), ch)
            p.fill(oval(9.4 + math.sin(a), 3.6, 0, -39.5, 16), 'G')
            p.tone(oval(6.6 + math.sin(a), 2.4, 0, -39.4, 16), 'I')
            out.append(p)
        if kind == 'cracks' and i in (0, 1, 2):     # right down its middle, and the light comes out
            p = Part(cv, 'split', edge=None, crease=False)
            way = [(0, 6), (2, 1), (-1.6, -4), (1.4, -9), (-.6, -14), (.8, -19)][:(4, 6, 6)[i]]
            p.fill(ribbon(way, [(1.4, 2.4, 3.4)[i]] * len(way)), 'F')
            p.tone(ribbon(way, [(.8, 1.4, 1.8)[i]] * len(way)), 'I')
            out.append(p)
        return out
    return solid(96, 128, *PIVOT, lay, names=('it', 'bow'), cut=True, more=more)


def flagstones():
    """Rows of slabs, as wide as they please: (from, to, top, foot, how light)."""
    rnd, out, y = random.Random(14), [], EDGE - 5
    while y < Y0 + HIGH:
        h, x = rnd.choice((21, 23, 26)), X0 - rnd.randrange(8, 30)
        while x < X0 + ACROSS:
            w = rnd.choice((29, 34, 38, 43))
            out.append((x, x + w, y, y + h, rnd.choice((0, 0, 0, 0, 1, -1))))
            x += w
        y += h
    return out


def in_channel(x, y, less=0.0):
    """From under the crucible to the outer moulds, and round its corners down into them."""
    top, foot = CHANNEL
    u, out_ = abs(x + .5 - 120), MOULDS[2]
    return top + less <= y + .5 <= foot - less and u <= out_ + 4 - less or out_ - 4 + less <= u <= out_ + 4 - less and top + less <= y + .5 <= AT[1] + 4


def in_mould(x, y, less=0.0):
    """Whether that place of the hall lies in one of the moulds, or in the channel to them (less: so far inside its edge)."""
    return in_channel(x, y, less) or any(in_one(x - at, y, less) for at in MOULDS)


def in_one(x, y, less=0.0):
    u, v = x + .5 - AT[0] - 52, y + .5 - AT[1]
    if math.hypot(u, v - POMMEL[0]) < POMMEL[1] - less:
        return True
    if y < AT[1] + 8 and abs(u) < 3.6 - less and y > EDGE + 2:                                 # the gutter, from under the crucible
        return True
    if abs(u) < 6.4 - less and 12 < v < 45:
        return True
    if abs(u) < 49 - less and 39.4 + less + (1.6 if abs(u) < 30 else 0) < v < 52.6 - less - (1.6 if abs(u) < 30 else 0):
        return True
    if 48 < v < 234:
        half_ = 22 - 1.4 * (v - 49) / 81 if v < 130 else 20.6 - 2.2 * (v - 130) / 66 if v < 196 else 18.4 * (234 - v) / 38
        return abs(u) < half_ - less * (1 if v < 196 else 1.1)
    return False


RACKS = (-166, -80, 6, 160, 246, 332)               # along the back wall: what it never finished hangs there, by the tang
CHAINS = ((-44, 5), (43, 3), (200, 4), (288, 6), (-128, 4), (366, 3))                                  # from the crane's beam: where, and so many links
# and what has piled up beside what is fought on, and before it: which kind, its middle, its foot, half as wide, as high, a seed
PILES = [('coal', -150, 78, 46, 30, 1), ('bars', -98, 62, 13, 13, 2), ('scrap', -190, 142, 52, 44, 3), ('tub', -104, 118, 13, 22, 4), ('coal', -96, 168, 12, 10, 5), ('bars', -138, 190, 27, 22, 6), ('scrap', -122, 256, 32, 30, 7),
         ('coal', -212, 236, 48, 36, 8), ('tub', -94, 288, 13, 22, 9), ('coal', -168, 318, 50, 30, 10), ('scrap', -240, 330, 46, 40, 11),
         ('scrap', 388, 88, 46, 36, 12), ('tub', 338, 70, 13, 22, 13), ('coal', 440, 144, 50, 38, 14), ('bars', 342, 130, 18, 17, 15), ('scrap', 362, 196, 30, 28, 16), ('coal', 334, 232, 11, 9, 17),
         ('tub', 372, 238, 13, 22, 18), ('coal', 424, 262, 50, 38, 19), ('bars', 344, 290, 24, 17, 20), ('scrap', 402, 328, 48, 38, 21),
         ('coal', -62, 322, 30, 19, 22), ('bars', -8, 324, 22, 17, 23), ('coal', 52, 326, 23, 13, 24), ('scrap', 124, 332, 34, 20, 25), ('bars', 190, 324, 18, 13, 26), ('coal', 246, 328, 32, 20, 27), ('bars', 304, 324, 22, 17, 28)]


def blade(put, x, y, deg, long, wide, tones, guard=True):
    """A half-made sword, point first from (x, y) up that way: its line, its lit side, its dark one."""
    dx, dy = math.cos(math.radians(deg)), -math.sin(math.radians(deg))
    for py in range(near(y - long - 6), near(y + long + 7)):
        for px in range(near(x - long - 6), near(x + long + 7)):
            a, b = (px - x) * dx + (py - y) * dy, (px - x) * -dy + (py - y) * dx
            half = wide / 2 * min(1, (long - a) / (wide * 1.6)) if a > 0 else 1.1
            if -5 < a < long and abs(b) <= half + 1:
                put(px, py, 'o' if abs(b) > half or a > long - 1.4 or a < -4 else tones[0] if b * (1 if dx < 0 else -1) > .2 else tones[1])
            elif guard and abs(a) < 1.6 and abs(b) < wide * .5 + 3.4:
                put(px, py, 'o' if abs(a) > .9 or abs(b) > wide * .5 + 2.4 else tones[0])


def pile(put, kind, cx, foot, half, high, seed):
    rnd = random.Random(seed * 13 + half)
    for x in range(near(cx - half * .92), near(cx + half * 1.12) + 1):                                     # its shade, to the right
        u = (x - cx - half * .1) / (half * 1.02)
        for y in range(foot - 2, foot + near(4.5 * math.sqrt(max(0, 1 - u * u))) + 1):
            put(x, y, 'J', True)
    if kind == 'coal':                              # one lump before the other, each lit from the upper left; some of them still glow
        lumps = []
        for _ in range(int(half * high / 9)):
            u, v = rnd.uniform(-1, 1), rnd.random() ** 1.4
            if abs(u) + v * .92 < 1.02:
                lumps.append((cx + u * half, foot - v * high, rnd.uniform(3, 4.6)))
        for x, y, q in sorted(lumps, key=lambda l: l[1]):
            hot = rnd.random() < .05
            for py in range(near(y - q), near(y + q) + 1):
                for px in range(near(x - q), near(x + q) + 1):
                    d, l = math.hypot(px - x, (py - y) * 1.15), (px - x) + (py - y) * 1.2
                    if d <= q:
                        put(px, py, 'h' if d > q - 1 else 'l' if l < -q * .75 else 'D' if hot and l > -q * .2 else 'j' if l < q * .55 else 'i')
    elif kind == 'scrap':                           # all that it threw away: they stick out as they fell
        for y in range(near(foot - high * .62), foot + 1):
            w = half * .84 * math.sqrt(max(0, 1 - ((foot - y) / (high * .66)) ** 2)) + 1.6 * math.sin(y * 1.3 + seed)
            for x in range(near(cx - w), near(cx + w) + 1):
                put(x, y, 'h' if (x * 3 + y * 5) % 7 else 'i')
        got = []
        for _ in range(int(half * .95)):
            u, v = rnd.uniform(-.9, .9), rnd.random()
            if abs(u) + v * .7 < 1:
                got.append((cx + u * half * .86, foot - 3 - v * high * .5, 90 - u * 74 + rnd.uniform(-26, 26), rnd.uniform(.34, .56) * high + 5, rnd.choice((4, 5, 5, 6))))
        for x, y, deg, long, wide in sorted(got, key=lambda q: q[1]):
            blade(put, x, y, deg, long, wide, rnd.choice(('dc', 'cb', 'db', 'cb')), rnd.random() < .6)
    elif kind == 'bars':                            # ingots, one layer across the other
        n, y = max(2, high // 5), foot
        for row in range(n):
            w = half - row * half * .22
            x = near(cx - w)
            while x < cx + w - 4:
                long = 6 if row % 2 else 15
                long = min(long, near(cx + w) - x)
                hot = rnd.random() < .08
                for py in range(y - 5, y + 1):
                    for px in range(x, x + long):
                        edge = px in (x, x + long - 1) or py == y
                        put(px, py, 'o' if edge else ('E' if hot else 'e') if py == y - 5 else ('D' if hot else 'c') if py < y - 2 else ('C' if hot else 'b'))
                x += long
            y -= 5
        for x in range(near(cx - half + n * half * .11), near(cx + half - n * half * .22)):                # its top
            put(x, y, 'o')
    else:                                           # a tub to quench them in: staves, two hoops, black water
        for y in range(foot - high, foot + 1):
            v = (foot - y) / high
            w = half * (.86 + .14 * math.sin(math.pi * v))
            for x in range(near(cx - w), near(cx + w) + 1):
                u = (x + .5 - cx) / (w + .5)
                low = foot - 2.6 * (1 - math.sqrt(max(0, 1 - u * u)))
                top = foot - high + 4 + 3.4 * math.sqrt(max(0, 1 - u * u))
                if y > low:
                    continue
                if y < top:                         # looked down into
                    r = math.hypot(u, (y - (foot - high + 4)) / 3.6)
                    if r <= 1:
                        put(x, y, 'R' if r > .78 and y < foot - high + 4 else 'Q' if r > .78 else 'b' if y < foot - high + 4 and abs(u) < .5 else 'a')
                    continue
                hoop = any(abs(y - (top + at * (low - top))) < 1.2 for at in (.22, .74))
                stave = near((math.asin(max(-1, min(1, u))) / 1.5708 * 3.5) * 10) % 10 < 1
                put(x, y, ('d' if u < -.2 else 'c' if u < .5 else 'b') if hoop else 'p' if stave else 'R' if u < -.1 else 'Q')


def _forge():
    """All that is seen of it: place by place, the colour; and of the floor, what it is when it is all sooty."""
    rnd = random.Random(41)
    ground = {}
    for x0, x1, y0, y1, k in flagstones():
        chip = rnd.randrange(4)
        for y in range(max(EDGE, y0), min(Y0 + HIGH, y1)):
            for x in range(max(X0, x0), min(X0 + ACROSS, x1)):
                corner = min(x - x0, x1 - 1 - x) + min(y - y0, y1 - 1 - y)
                ch = 'M' if k == 0 else 'N' if k > 0 else 'L'
                if x == x1 - 1 or y == y1 - 1 or corner < (2 if chip else 1):
                    ch = 'K'
                elif (y == y0 or x == x0) and k >= 0 and (x + y) % 23 > 5:
                    ch = 'N' if k == 0 else 'O'
                ground[x, y] = ch
        if rnd.random() < .3:                       # a crack in one of them
            x, y = rnd.randrange(x0 + 5, x1 - 5), y0 + 1
            for _ in range(rnd.randrange(6, 13)):
                if (x, y) in ground and y < y1 - 1 and x0 < x < x1 - 1:
                    ground[x, y] = 'K'
                x, y = x + rnd.choice((-1, 0, 1, 1)), y + 1
    for _ in range(300):                            # ash, in small drifts
        x, y, n = rnd.randrange(X0, X0 + ACROSS - 6), rnd.randrange(EDGE + 6, Y0 + HIGH - 4), rnd.randrange(2, 5)
        for q in range(n):
            if ground.get((x + q, y)) in ('M', 'L'):
                ground[x + q, y] = {'M': 'N', 'L': 'M'}[ground[x + q, y]]
    warm = lambda c, k: tuple(near(a + (b - a) * k) for a, b in zip(c, (232, 112, 62)))
    slots = {}
    for side, x0 in enumerate(RACKS):
        for n in range(6):
            if (side, n) in ((0, 1), (1, 4), (2, 3), (3, 1), (4, 2), (5, 0), (5, 4)):                          # (one is out)
                continue
            x, long, askew = x0 + 4 + n * 12, (17, 21, 19, 22, 18, 20)[(n * 5 + side) % 6], 1 if (n + side) % 3 else -1
            for y in range(6, 11):
                slots[x + 2, y], slots[x + 3, y] = 'c', 'a'
            for y in range(11, 11 + long):
                for a in range(6):
                    cut = (a if askew > 0 else 5 - a) * .8
                    if y < 11 + long - cut:
                        slots[x + a, y] = 'o' if a in (0, 5) or y in (11,) or y + 1 >= 11 + long - cut else 'dcba'[a - 1]
    beam = {}                                       # the crane's, over all of it, and the chains that hang from it
    for x in range(X0, X0 + ACROSS):
        for y in range(-26, -16):
            beam[x, y] = 'o' if y in (-26, -17) else 'd' if y == -25 else 'c' if y == -24 else 'a' if y in (-21, -20) else 'b'
        if x % 17 < 2:
            beam[x, -23], beam[x, -19] = 'e' if x % 17 == 0 else 'c', 'd' if x % 17 == 0 else 'b'
    for x, n in CHAINS:
        for i in range(n):
            for y in range(7):
                for a, ch in ((-2, 'o'), (-1, 'd'), (0, 'o' if 1 < y < 5 else 'c'), (1, 'b'), (2, 'o')) if i % 2 == 0 else ((-1, 'o'), (0, 'c'), (1, 'o')):
                    beam[x + a, -17 + i * 6 + y] = ch
        y0 = -17 + n * 6 + 1                        # and its hook
        for a, row in enumerate(('.oco.', '.oco.', '.obo.', 'o.obo', 'oooco', '.obo.')):
            for b, ch in enumerate(row):
                if ch != '.':
                    beam[x - 2 + b, y0 + a] = ch
    res, soot, floor = {}, {}, set()
    for y in range(Y0, Y0 + HIGH):
        for x in range(X0, X0 + ACROSS):
            if y < EDGE:
                row = y // 9
                a = (x + (row % 2) * 11 + row * 5) % 23
                ch = 'h' if y % 9 == 8 or a == 22 else 'k' if y % 9 == 0 and a > 1 else 'j' if (x // 23 + row * 3) % 4 == 1 else 'i'
                if y > EDGE - 4:
                    ch = 'h' if y < EDGE - 1 else 'o'
                rack = any(x0 <= x < x0 + 74 for x0 in RACKS) and y in (4, 5, 6)
                if rack:
                    ch = 'k' if y == 4 else 'i' if y == 5 else 'h'
                if (x, y) in slots:
                    ch = slots[x, y]
                elif (x - 2, y - 2) in slots and not rack:
                    ch = 'h'
                if (x, y) in beam:
                    ch = beam[x, y]
                elif (x - 3, y - 4) in beam:        # (its shade on the wall)
                    ch = 'h' if ch in 'ijk' else ch
                c = INK[ch]
                near_ = math.hypot((x + .5 - 120) / 62, (y + .5 - 30) / 40)
                if inside_arch(x, y, 2):
                    c = INK['C']
                elif inside_arch(x, y, -5):         # its arch: cut stones
                    a = math.degrees(math.atan2(22 - y, x + .5 - 120))
                    seam = near(a / 18) != near((a + 3.4) / 18) if y < 22 else y % 8 == 0
                    c = warm(INK['h' if seam else 'l' if x < 120 and not inside_arch(x, y, -3.6) else 'k'], .16)
                elif near_ < 1:
                    c = warm(c, .2 if near_ < .82 else .1)
                res[x, y] = c
                continue
            floor.add((x, y))
            ch = ground[x, y]
            if y < EDGE + 3:
                ch = 'J' if y < EDGE + 2 else 'K'   # the wall's shade
            if in_mould(x, y):
                ch = 'T'
                if not in_mould(x - 1, y - 1) or not in_mould(x, y - 1) or not in_mould(x - 1, y):
                    ch = 'J' if y > EDGE + 3 else 'S'
                elif not in_mould(x - 2, y - 2) or not in_mould(x, y - 2):
                    ch = 'S'
                elif not in_mould(x + 1, y + 1) or not in_mould(x + 1, y) or not in_mould(x, y + 1):
                    ch = 'V'
                elif min(abs(x - 120 - at) for at in MOULDS) < 1 and AT[1] + 60 < y < AT[1] + 200:
                    ch = 'S'                        # where its fuller will be
                elif any(x == 121 + at for at in MOULDS) and AT[1] + 60 < y < AT[1] + 200:
                    ch = 'U'
                elif (x * 7 + y * 13 + (x * y) % 11) % 37 == 0:
                    ch = 'U'
            elif -66 < x < 306 and y < AT[1] + 240 and any(in_mould(x + a, y + b) for a, b in ((-1, -1), (0, -1), (-1, 0), (1, 1), (0, 1), (1, 0))):
                ch = 'O' if in_mould(x - 1, y - 1) or in_mould(x, y - 1) or in_mould(x - 1, y) else 'K'       # its rim catches the light where it looks to it
            c, d = INK[ch], INK[{'O': 'M', 'N': 'L', 'M': 'K', 'L': 'K', 'K': 'J', 'J': 'J', 'V': 'T', 'U': 'S', 'T': 'S', 'S': 'S'}[ch]]
            near_ = math.hypot((x + .5 - 120) / 78, (y + .5 - 32) / 34)
            if near_ < 1:                           # the hearth shines out on the floor
                k = .24 if near_ < .55 else .15 if near_ < .8 else .07
                c, d = warm(c, k), warm(d, k)
            res[x, y], soot[x, y] = c, d

    def put(x, y, ch, low=False):
        if (x, y) in res and not (low and (x, y) not in floor):
            res[x, y] = INK[ch]
            soot.pop((x, y), None)
    for one in sorted(PILES, key=lambda q: q[2]):
        pile(put, *one)
    return {(x, y): darker(c, x, y, side=190, over=66, first=0) if y < 0 else darker(c, x, y, over=52) for (x, y), c in res.items()}, soot


def forge():
    im = Image.new('RGB', (ACROSS, HIGH))
    px = im.load()
    for (x, y), c in _forge()[0].items():
        px[x - X0, y - Y0] = tuple(c)
    return im


def hall():
    """What is fought on, as it lies there and all sooty."""
    seen, soot = _forge()
    im = Image.new('RGBA', ((RIGHT - LEFT) * 2, FOOT))
    px = im.load()
    for y in range(FOOT):
        for x in range(LEFT, RIGHT):
            px[x - LEFT, y] = (*seen[x, y], 255)
            px[x - LEFT + RIGHT - LEFT, y] = (*soot.get((x, y), seen[x, y]), 255)
    return im


def caps(k):
    """A column of the temple as the forge has it: smoked stone, two bands of iron, and what was raked out of the hearth lies round its foot."""
    was = Image.open(out('sprites', 'arena', f'column-{"ab"[k]}.png')).convert('RGBA')
    px, im = was.load(), Image.new('RGBA', (25, 41))
    to = im.load()
    at = 3, 5
    stone = [(38, 30, 50), (92, 82, 106), (130, 118, 142), (168, 156, 176), (202, 192, 208)]
    for y in range(was.height):
        for x in range(was.width):
            r, g, b, a = px[x, y]
            if a:
                q = clamp((r + g + b) * 6 // 768 - 1, 0, 4)
                band = next((y - n for n in (9, 19) if n <= y < n + 4), -1)
                to[at[0] + x, at[1] + y] = (*(stone[q] if band < 0 or q == 0 else INK['o'] if band == 3 else INK['abcde'[clamp(q + (band == 0), 0, 4)]]), 255)
    foot = {}
    for x in range(was.width):                      # (all of the grass has to be under it)
        for y in range(was.height):
            r, g, b, a = px[x, y]
            if a and (g > b + 24 and g > r or y >= 27):
                foot[x, y] = 'h'
    lumps = (-1.5, 27.5, 3.0), (20, 27.5, 3.0), (3.5, 25.8, 3.3), (15.5, 25.8, 3.3), (9.5, 27, 3.4), (1.2, 30.6, 3.2), (17.6, 30.8, 3.2), (6, 30.6, 3.6), (13, 30.8, 3.6), (9.6, 32.4, 3.0)
    for n, (cx, cy, q) in enumerate(lumps):         # one lump of coal before the other, each lit from the upper left
        for x in range(-3, was.width + 3):
            for y in range(20, 36):
                d = math.hypot(x - cx, (y - cy) * 1.15)
                if d <= q:
                    l = (x - cx) + (y - cy) * 1.2
                    foot[x, y] = 'h' if d > q - 1 else 'l' if l < -q * .75 else 'j' if l < q * .55 else 'i'
    for (x, y), ch in foot.items():
        if 0 <= at[0] + x < 25 and at[1] + y < 41:
            to[at[0] + x, at[1] + y] = (*INK[ch], 255)
    for x, y, ch in ((9, 29, 'F'), (10, 29, 'E'), (3, 29, 'E'), (16, 33, 'E'), (6, 33, 'F'), (7, 33, 'E'), (13, 28, 'E')):          # some of it still glows
        to[at[0] + (x if k == 0 else 18 - x), at[1] + y] = (*INK[ch], 255)
    return im


ROWS = {'forge': [[(forge,)]],
        'hall': [[(hall,)]],
        'caps': [[(caps, k) for k in range(2)]],
        'hearth': [[(hearth, i) for i in range(6)]],
        'crucible': [[(crucible, kind, i) for i in range(4)] for kind in ('hangs', 'tips', 'pours', 'cracks')],
        'anvil': [[(anvil, i) for i in range(4)]],
        'shade': [[(shade, i) for i in range(5)]],
        'sword': [[(sword, k, i) for i in range(8)] for k in range(3)],
        'spin': [[(spin, k, i) for i in range(12)] for k in range(2)],
        'home': [[(home, k, i) for i in range(16)] for k in range(2)],
        'piece': [[(piece, k, i) for i in range(5)] for k in range(3)] + [[(piece, 3, i) for i in range(2)]],
        'flame': [[(flame, k, i) for i in range(7)] for k in range(3)],
        'breath': [[(breath, k, i) for i in range(7)] for k in range(4)],
        'puff': [[(puff, k, i) for i in range(6)] for k in range(4)],
        'clang': [[(clang, i) for i in range(7)]],
        'crack': [[(crack, i) for i in range(5)]],
        'crash': [[(crash, k, i) for i in range(8)] for k in range(2)],
        'rift': [[(rift, k, i) for i in range(5)] for k in range(2)],
        'blaze': [[(blaze, k, i) for i in range(7)] for k in range(2)],
        'gush': [[(gush, i) for i in range(7)]],
        'chip': [[(chip, k, i) for i in range(12)] for k in range(3)],
        'runner': [[(runner, i)] for i in range(5)],
        'ting': [[(ting, i) for i in range(6)]],
        'glint': [[(glint, i) for i in range(5)]],
        'gleam': [[(gleam, i) for i in range(5)]],
        'shard': [[(shard, k, i) for i in range(6)] for k in range(5)],
        'great': [[(great, i) for i in range(6)]],
        'front': [[(front, i) for i in range(3)]],
        'flaw': [[(flaw, i) for i in range(4)]],
        'word': [[(word, tone, ch, i) for ch in WORD for i in range(2)] for tone in range(2)]}


def _one(job):
    try:
        return job[0](*job[1:])
    except SystemExit as e:
        return f'{job[0].__name__}{job[1:]}: {e}'


def build(names=None):
    jobs = [(name, j, i, job) for name in names or ROWS for j, row in enumerate(ROWS[name]) for i, job in enumerate(row)]
    jobs.sort(key=lambda q: q[0] not in ('forge', 'hall', 'great'))
    with ProcessPoolExecutor(8) as ex:
        done_ = list(ex.map(_one, [q[3] for q in jobs], chunksize=1))
    if any(isinstance(q, str) for q in done_):
        raise SystemExit('\n'.join(q for q in done_ if isinstance(q, str)))
    sheets = {}
    for (name, j, i, _), im in zip(jobs, done_):
        if name not in sheets:
            sheets[name] = Image.new(im.mode, (im.width * len(ROWS[name][0]), im.height * len(ROWS[name])))
        sheets[name].paste(im, (i * im.width, j * im.height))
    for name, im in sheets.items():
        where = out('sprites', 'enemies', f'cinder-golem-{name}.png')
        im.save(where, optimize=True)
        print('wrote', where, im.size, os.path.getsize(where) // 1024, 'KB')


if __name__ == '__main__':
    build(sys.argv[1:])
