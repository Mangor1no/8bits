"""What the Siren's fight is played with, for the game (game/scripts/actors/siren.gd, sung.gd) and the preview page (page/js/combat-siren.js), all with
the pen and the colours she is drawn with. What she sings, the water does:

    sprites/enemies/siren-tide.png      the water over the temple's floor, 240 x 304, eight drawings of it (they go round); three rows: grey, as she
                                        sings it in; dark, when the tide is high; and clear, once she is free
    sprites/enemies/siren-rock.png      her rock with the surf round it, in cells of 76 x 56, its foot at (38, 40): eight drawings in which it comes
                                        up out of the water, and four of the surf round it as it stands
    sprites/enemies/siren-reef.png      the teeth of the reef round it, which her song draws up out of the water, in cells of 44 x 48, their foot at
                                        (22, 38): a row for each of five; six drawings in which it comes up, and four of the surf round it
    sprites/enemies/siren-note.png      a note she sings, in cells of 26 x 28, its middle at (13, 15): a row for each of three kinds; two drawings of it
                                        as she sang it, two in gold, struck
    sprites/enemies/siren-spout.png     the water that leaps where a note hung, in cells of 52 x 88, its foot at (26, 74), eight drawings
    sprites/enemies/siren-jet.png       a small one: a held note makes hundreds, in cells of 24 x 40, its foot at (12, 32), six drawings
    sprites/enemies/siren-splash.png    who goes into the water or comes out of it, in cells of 100 x 76, its foot at (50, 54), eight drawings
    sprites/enemies/siren-swell.png     the broad wave that her flag throws up, a bow of it round her rock, in cells of 236 x 176, the crest's middle at
                                        (118, 92): a row for each of eight ways that it runs, from the right clockwise; nine drawings, 19 px further each
    sprites/enemies/siren-shade.png     she herself under the water, seen from above, in cells of 96 x 72, her middle at (48, 36): a row for each of sixteen
                                        ways, from the right clockwise, six drawings
    sprites/enemies/siren-fin.png       all that is seen of her over it: the white flag, in cells of 40 x 44, where it cuts the water at (20, 34): a row
                                        for each of eight ways, four drawings
    sprites/enemies/siren-boat.png      a boat that her song has caught, in cells of 64 x 60, its middle at (32, 40): a row for each of eight ways, two
                                        drawings with its lantern dark, two with it lit
    sprites/enemies/siren-wreck.png     and how it goes to pieces on the reef, in cells of 100 x 80, its foot at (50, 56), seven drawings
    sprites/enemies/siren-choir.png     a drowned voice that sings with her, in cells of 40 x 48, its foot at (20, 40): it comes up, it hums, it sings,
                                        and it bursts: a row of four drawings each

    python3 -m handdrawn.siren.things
"""
import math
import os
import random

from PIL import Image, ImageChops, ImageFilter

from builders.common import out
from handdrawn.mirrorknight.drawing import lay
from lib.pen import Canvas, Part, compose, curve, flat, ribbon
from lib.plate import Frame, look, step
from lib.wide import FOOT, GRASS, STANDS, WIDE, X0, Y0, Temple

from .drawing import inked, rock, whole
from .palette import DARK, PAL
from .skeleton import DEPTH, View, mix, near

TAU = 2 * math.pi
FLOOR = .62                                         # the ground is so flat under rings on it (Boss.Marker.FLAT_RING)
RIM = 12                                            # px of canvas round a cell, so that the pen has room at its edges
GOLD = {'T': (206, 128, 44), 'V': (255, 204, 92), 'U': (255, 248, 206), 'O': (74, 34, 44)}


def room(w, h, x, y):
    return Canvas(w + 2 * RIM, h + 2 * RIM, x + RIM, y + RIM)


def cell(cv, parts, pal=PAL, least=()):
    parts = [p for p in parts if p.mask.getbbox()]
    im = flat(compose(parts, DARK, least=least), pal) if parts else Image.new('RGBA', (cv.w, cv.h))
    x0, y0, x1, y1 = im.getbbox() or (RIM, RIM, RIM, RIM)
    if min(x0, y0) < RIM or x1 > cv.w - RIM or y1 > cv.h - RIM:
        raise SystemExit(f'it is cut off: {x0 - RIM, y0 - RIM, x1 - RIM, y1 - RIM} in {cv.w - 2 * RIM, cv.h - 2 * RIM}')
    return im.crop((RIM, RIM, cv.w - RIM, cv.h - RIM))


def sheet(name, rows):
    w, h = rows[0][0].size
    im = Image.new('RGBA', (w * max(map(len, rows)), h * len(rows)))
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            im.paste(c, (i * w, j * h))
    where = out('sprites', 'enemies', f'{name}.png')
    im.save(where, optimize=True)
    print('wrote', where, im.size, os.path.getsize(where) // 1024, 'KB')


# ---- the pen's words for water
def ring(cv, x, y, tones, broken=0.0, at=0.0, thick=1.0, name='ring'):
    """Foam on the water, round a middle: so wide, so deep; it breaks up into arcs."""
    p = Part(cv, name, edge=None, crease=False)
    n = 56
    for k in range(n):
        a = TAU * k / n
        if broken and math.sin(a * 5 + at) + .6 * math.sin(a * 3 - 2 * at + 1) < broken * 2.6 - 1.6:
            continue
        b = a + TAU / n * 1.2
        w = thick * (1.3 if math.sin(a) < 0 else .9)
        p.fill(ribbon([(x * math.cos(a), y * math.sin(a)), (x * math.cos(b), y * math.sin(b))], [w, w]), tones[1] if math.sin(a) < .2 else tones[0])
    return p


def drops(cv, spots):
    """What flies: (x, z, how big)."""
    p = Part(cv, 'drops', edge=None, crease=False)
    for x, z, big in spots:
        p.stamp({1: ['x'], 2: ['U', 'w'], 3: ['.U.', 'xUx', '.w.'], 4: ['.UU.', 'xUUx', 'xxxw', '.ww.']}[big], near(x) - (big > 2), near(z) + (big > 2))
    return p


def column(cv, line, wide, streaks=0.0, name='water'):
    """Water that stands up: dark at the edge away from the light, streaks running up it."""
    p = Part(cv, name, edge='u')
    p.fill(ribbon(line, wide), 'v')
    n = len(line) - 1
    for off, w, ch in ((-.5, .5, 'w'), (.42, .22, 'w'), (-.62, .22, 'x')):
        p.tone(ribbon([(x + off * q * .5, z) for (x, z), q in zip(line, wide)], [max(.8, q * w) for q in wide]), ch)
    for k in range(4):
        t = (k / 4 + streaks) % 1
        i = min(n - 1, int(t * n))
        x, z = mix(line[i], line[i + 1], t * n - i)
        w = wide[i]
        s = (-.24, .2, -.05, .32)[k] * w
        p.tone(ribbon([(x + s, z - 3), (x + s, z + 4)], [1.1, 1.1]), 'U' if k % 2 else 'u')
    return p


def crown(cv, r, high, flare, spikes, back, seed=0, base=2.0):
    """A crown of water: the half of it that is behind, or the half before us. r: its ring, high: its spikes."""
    p = Part(cv, 'crown behind' if back else 'crown', edge='u')
    rnd = random.Random(seed)
    ang = [TAU * (k + .5 * rnd.random()) / spikes for k in range(spikes)]
    tall = [high * (.62 + .38 * rnd.random()) * (1 if k % 2 else .74) for k in range(spikes)]
    body, light = ('u', 'v') if back else ('v', 'w')
    arc = [a for a in (TAU * k / 40 for k in range(41)) if (math.sin(a) > -.02) == back]
    arc.sort(key=lambda a: math.cos(a))
    low = [(r * math.cos(a), r * .5 * math.sin(a)) for a in arc]
    top = [((r + flare * .3) * math.cos(a), r * .5 * math.sin(a) + high * .34) for a in arc]
    if len(low) > 2:
        p.fill(low + top[::-1], body)
        p.tone(ribbon([(x, z + 1) for x, z in top], [1.8] * len(top)), light)
    for a, t in sorted(zip(ang, tall), key=lambda q: -math.sin(q[0])):
        if (math.sin(a) > 0) != back:
            continue
        x, z = r * math.cos(a), r * .5 * math.sin(a)
        tip = x + flare * math.cos(a), z + t
        mid = x + flare * .34 * math.cos(a), z + t * .55
        w = base * (1.7 if not back else 1.4)
        way = curve([(x, z, False), (*mid, False), (*tip, False)], False, 5)
        p.fill(ribbon(way, [w * 2 * (1 - i / len(way)) ** .8 + .8 for i in range(len(way))]), body)
        p.tone(ribbon([(q - .5, s) for q, s in way], [w * (1 - i / len(way)) + .7 for i in range(len(way))]), light)
        if not back:
            p.tone(ribbon(way[len(way) // 2:], [1.1] * (len(way) - len(way) // 2)), 'x')
            p.dot(*way[-1], 'U')
    return whole(p) if p.mask.getbbox() else p


def fountain(cv, z, arcs, wide, name='top'):
    """Where a column breaks open: arcs of water that go out and fall. arcs: (how far out, how high over z, how far down its end hangs)."""
    p = Part(cv, name, edge='u')
    for x, up, down in sorted(arcs, key=lambda q: -q[1]):
        way = curve([(x * .05, z - 6, False), (x * .3, z + up * .8, False), (x * .7, z + up, False), (x, z - down, False)], False, 6)
        n = len(way)
        w = [max(1, wide * (1 - .8 * (i / n) ** 1.6)) for i in range(n)]
        p.fill(ribbon(way, w), 'v' if x > 0 else 'w')
        p.tone(ribbon([(a - .4, b + w[i] * .2) for i, (a, b) in enumerate(way)], [q * .45 for q in w]), 'w' if x > 0 else 'x')
        p.tone(ribbon(way[n // 3:n * 3 // 4], [1] * (n * 3 // 4 - n // 3)), 'U')
        p.dot(*way[-1], 'x')
    return p


# ---- the big one: it swells, it shoots up, it stands and breaks open, it falls, it is gone
def spout(i):
    cv = room(52, 88, 26, 74)
    parts = [ring(cv, *((9, 5), (12, 6.4), (14, 7.4), (16, 8.6), (18, 9.6), (19.6, 10.4), (22, 11.4), (23.6, 12.2))[i], 'wx', (0, 0, 0, .1, .2, .3, .5, .75)[i], i)]
    if i == 0:
        p = Part(cv, 'swell', edge='u')
        p.fill(curve([(-10, -1), (-7, 5), (-2, 8.4), (4, 7), (9, 3), (10, -1), (5, -4.8), (-5, -4.8)]), 'v')
        p.tone(curve([(-8, 1), (-5, 5.4), (-1, 7.6), (3, 6), (-1, 3)]), 'w')
        p.tone(curve([(-6, 3), (-3, 6.4), (0, 6.6), (-2, 4.4)]), 'x')
        parts += [p, drops(cv, [(-8, 11, 2), (3, 14, 3), (10, 9, 2), (-2, 11, 1)])]
    elif i == 1:                                                                # one stroke, ragged at its top
        line = [(0, -3), (.6, 10), (-1, 24), (.6, 38), (-.6, 50)]
        parts += [crown(cv, 10, 12, 6, 8, True, 1), column(cv, line, [18, 14, 12, 9, 5], .1), fountain(cv, 48, [(-5, 8, -5), (4, 13, -9), (8, 5, 0)], 4), crown(cv, 10, 11, 6, 8, False, 1),
                  drops(cv, [(-9, 40, 3), (8, 52, 3), (10, 30, 2), (-6, 62, 2), (3, 66, 1)])]
    elif i in (2, 3):
        k = i - 2
        z = 47 + k
        line = [(0, -3), (-1, 12), (1, 25), (-.8, 37), (0, z)]
        arcs = [[(-13, 9, 4), (-7, 13, -4), (1, 16, -10), (8, 13, -3), (14, 8, 5)], [(-18, 8, 13), (-10, 12, 3), (-1, 14, -7), (9, 12, 4), (19, 7, 14)]][k]
        parts += [crown(cv, 12 + k, 14 - 2 * k, 7, 9, True, 2), column(cv, line, [19 - 2 * k, 14 - k, 12 - k, 11 - k, 11], .35 + .3 * k), fountain(cv, z, arcs, 5.4 - .4 * k), crown(cv, 12 + k, 13 - 2 * k, 7, 9, False, 2),
                  drops(cv, [(-17 - 3 * k, 50 - 12 * k, 3), (18 + 2 * k, 54 - 14 * k, 3), (-10 - 2 * k, 66 - k, 2), (7 + 3 * k, 69 - 2 * k, 2), (14, 36 - 9 * k, 2), (-14 - k, 30 - 8 * k, 2)])]
    elif i == 4:                                                                # its foot gives way
        line = [(-1, 13), (1, 22), (-1, 32), (0, 41)]
        parts += [crown(cv, 14, 10, 8, 10, True, 3), whole(column(cv, line, [4, 9, 9, 8], .8)), fountain(cv, 40, [(-17, 6, 21), (-8, 9, 6), (8, 8, 7), (18, 5, 22)], 4.4), crown(cv, 14, 9, 8, 10, False, 3),
                  drops(cv, [(-21, 30, 3), (22, 28, 3), (-13, 47, 3), (11, 49, 3), (2, 6, 2), (-20, 12, 2), (21, 13, 2)])]
    elif i == 5:
        parts += [crown(cv, 15, 17, 8, 10, True, 4), drops(cv, [(-4, 26, 4), (5, 33, 4), (0, 42, 3)]), crown(cv, 15, 14, 8, 10, False, 4), drops(cv, [(-14, 26, 3), (15, 24, 3), (-21, 12, 2), (22, 14, 2)])]
    elif i == 6:
        parts += [crown(cv, 17, 7, 5, 10, True, 5, 1.6), crown(cv, 17, 6, 5, 10, False, 5, 1.6), drops(cv, [(-12, 10, 2), (10, 13, 2), (2, 15, 2), (-20, 4, 1), (21, 5, 1)])]
    else:
        parts += [ring(cv, 12, 6, 'wx', .7, 2), drops(cv, [(-4, 1, 1), (6, -2, 1)])]
    return cell(cv, parts)


def jet(i):
    """A small one."""
    cv = room(24, 40, 12, 32)
    parts = [ring(cv, *((4, 2), (5.4, 2.6), (6.4, 3), (7.4, 3.6), (8.6, 4.2), (9.4, 4.6))[i], 'wx', (0, 0, 0, .1, .35, .7)[i], i)]
    if i == 0:
        p = Part(cv, 'swell', edge='u')
        p.fill(curve([(-4.6, -.6), (-3, 3.6), (0, 5), (3, 3.6), (4.6, -.6), (0, -2.4)]), 'w')
        p.dot(-1.4, 3, 'U')
        parts += [p, drops(cv, [(-3, 8, 1), (4, 7, 1)])]
    elif i in (1, 2):
        k = i - 1
        parts += [column(cv, [(0, -1), (.4, 6), (-.4, 12), (0, 16 + k)], [7.4, 5.6, 4.6, 4.4], .2 * i), fountain(cv, 15 + k, [[(-3, 7, -3), (3, 9, -6)], [(-7, 5, 4), (0, 8, -5), (7, 4, 5)]][k], 3.2),
                  drops(cv, [(-6, 15, 1), (6, 19, 2)] if k == 0 else [(-8, 19, 2), (8, 18, 2), (1, 27, 1)])]
    elif i == 3:
        parts += [whole(column(cv, [(0, 6), (.4, 11), (0, 16)], [2, 4.4, 3.4], .7)), fountain(cv, 14, [(-8, 4, 10), (8, 3, 11)], 2.6), drops(cv, [(-4, 21, 2), (4, 23, 2), (-9, 3, 1), (9, 4, 1)])]
    elif i == 4:
        parts.append(drops(cv, [(-4, 10, 2), (5, 7, 2), (0, 4, 2), (-8, 3, 1), (8, 2, 1)]))
    return cell(cv, parts)


def splash(i):
    """Who goes into the water, or comes out of it: a crown, as wide as she is."""
    cv = room(100, 76, 50, 54)
    r, high, flare = ((13, 12, 5), (16, 27, 9), (20, 35, 14), (24, 27, 17), (28, 14, 13), (31, 6, 7), (33, 0, 0), (36, 0, 0))[i]
    parts = [ring(cv, r + 4 + i, (r + 4 + i) * .44, 'wx', (0, 0, 0, .1, .2, .4, .6, .8)[i], i, 1.3)]
    if high:
        parts += [crown(cv, r, high, flare, 13, True, 7, 2.4 - .16 * i), crown(cv, r, high * .84, flare, 13, False, 8, 2.6 - .16 * i)]
    rnd, spots = random.Random(5), []
    for k in range(16):
        a, far, up, big = TAU * k / 16 + rnd.random() * .3, 12 + 18 * rnd.random(), 26 + 22 * rnd.random(), 1 + int(rnd.random() * 3.4)
        t = (i + .6) / 5.4 * (1.1 + .3 * rnd.random())
        z = 4 * up * t * (1 - t)
        if 0 < t < 1 and z > 0:
            spots.append(((9 + far * (.3 + t)) * math.cos(a), (9 + far * (.3 + t)) * .42 * math.sin(a) + z, min(big, 4 if t < .7 else 2)))
    parts.append(drops(cv, [q for q in spots if abs(q[0]) < 46 and -14 < q[1] < 50]))
    return cell(cv, parts)


# ---- the broad wave that her flag throws up: a bow of it runs out from her rock, over the water, and thins out
# cut through, in the way it runs: how far ahead, how high; its lip hangs over, and under it there is a hollow
CURL = [(-13, 0), (-9.6, 3), (-6, 6.8), (-2.4, 10.2), (1.4, 12.4), (5, 12.6), (8.2, 10.6), (9.4, 8), (7, 9), (4.8, 8), (3.6, 5.4), (4.4, 2.4), (8, 0)]
WAVE = dict(first=40, step=19, half=34, stands=(.8, 1.2, 1.5, 1.6, 1.55, 1.4, 1.1, .66, 0))                                     # px over the ground, degrees; how high it is, drawing by drawing


def foamy(t, k, seed):
    """An uneven number from -1 to 1 along the crest."""
    return .5 * math.sin(k * t + seed) + .3 * math.sin(2.3 * k * t + 1.7 * seed) + .2 * math.sin(4.1 * k * t + 2.9 * seed)


def swell(d, i):
    far, stands = WAVE['first'] + WAVE['step'] * i, WAVE['stands'][i]
    v, half = View(-45 * d), math.radians(WAVE['half'])
    cv, parts, rnd = room(236, 176, 118, 92), [], random.Random(d * 16 + i)

    def there(f, a, u=0.0):
        """So far ahead of the crest, so far round, so high: in the frame of the crest's middle."""
        r = far + f
        return r * math.cos(a) - far, r * math.sin(a), u

    def foam(f, share, tones, seed, wide=1):
        p = Part(cv, 'foam', edge=None, crease=False)
        n = round(2 * half * (far + f) / 2.2)
        for j in range(n + 1):
            t = 2 * j / n - 1
            if foamy(t, .055 * far + 3, seed) > share or abs(t) > .97:
                continue
            x, z = v.at(*there(f + 2.4 * foamy(t, .1 * far + 2, seed + 5), half * t), FLOOR)
            p.stamp([tones[int(rnd.random() * len(tones))] * wide], near(x), near(z))
        return p
    for back, share, tones, wide in ((-23, .02, 'xw', 3), (-31, -.1, 'w', 3), (-41, -.24, 'wv', 2), (-52, -.38, 'v', 2)):                   # what it leaves behind it
        if far + back > 20:
            parts.append(foam(back, share, tones, i + back, wide))
    if stands:
        rings, placed, n = [], [], 40
        for j in range(n + 1):
            t = 2 * j / n - 1
            tall = stands * (1 - abs(t) ** 4) * (1 + .16 * foamy(t, .07 * far + 2, .8 * i + d))
            row, at = [], []
            for f, u in CURL:
                row.append((f, u, t))
                at.append(there(f * (.5 + .55 * tall) - 6 * t ** 4, half * t, u * tall))
            rings.append(row)
            placed.append(at)
        p = Part(cv, 'swell', edge='u', crease=False)

        def paint(s):
            f, u, t = s.p
            long = .1 * far + 2
            if f > 3 and u < 9.4:                                               # the hollow under its lip
                return 'v' if u > 6.6 or foamy(t, 3 * long, i + 2) > .62 else 'u'
            if f > 1.6 + 2.6 * foamy(t, 2.2 * long, 1.3 * i):                   # its lip is foam, and torn
                return 'U' if f > 5 or foamy(t, 3.4 * long, i) > .1 else 'x'
            if f > -7 and foamy(t, 2.6 * long, 2.1 * i + 1) > .5 + .05 * abs(f):         # and runs down its back in threads
                return 'x' if f > -3 else 'w'
            return 'vw'[s.light + .2 * foamy(t, 1.6 * long, i + 4) > .5]
        lay(p, look(v, Frame(), rings, FLOOR, placed=placed, inside=True), paint)
        parts.append(whole(p))
    parts.append(foam(15 if stands else 4, .0 if stands else -.2, 'Ux', i + 7, 2))          # it runs before it
    spots = []
    for k in range((6, 9, 11, 12, 11, 9, 7, 5, 2)[i]):
        a, up = half * (rnd.random() * 1.8 - .9), (9 + 12 * rnd.random()) * max(.3, stands)
        x, z = v.at(*there(4 + 12 * rnd.random(), a, up), FLOOR)
        spots.append((x, z, 1 + int(rnd.random() * 2.6)))
    parts.append(drops(cv, spots))
    return cell(cv, parts)


# ---- a note, as she sings it: she draws it in light on the air
NOTES = [['......OO....', '......OVO...', '......OVVO..', '......OVVVO.', '......OVOVVO', '......OVOOVO', '......OVO.OO', '......OVO...', '..OOOOOVO...', '.OVVVVVVO...', 'OVVUUVVVO...', 'OVUUVVVTO...', 'OVVVVVTTO...', '.OVVTTTO....', '..OOOOO.....'],
         ['....OOOOOOOOOO', '....OVVVVVVVVO', '....OVUUUUUUVO', '....OVOOOOOOVO', '....OVO....OVO', '....OVO....OVO', '....OVO....OVO', '....OVO....OVO', '.OOOOVO.OOOOVO', 'OVVVVVOOVVVVVO', 'OVUUVVOOVUUVVO', 'OVUVVTOOVUVVTO', 'OVVVTTOOVVVTTO', '.OOOOO..OOOOO.'],
         ['......OOO', '......OVO', '......OVO', '......OVO', '......OVO', '......OVO', '......OVO', '......OVO', '..OOOOOVO', '.OVVVVVVO', 'OVVUUVVVO', 'OVUUVVVTO', 'OVVVVVTTO', '.OVVTTTO.', '..OOOOO..']]


def note(kind, i, gold):
    cv = room(26, 28, 13, 15)
    p = Part(cv, 'note', edge=None, crease=False)
    rows = NOTES[kind]
    up = i % 2
    p.stamp(rows, -(len(rows[0]) // 2), len(rows) // 2 + up)
    glint = Part(cv, 'glint', edge=None, crease=False)                          # it rings
    for x, z, ch in (((-10, 5, 'V'), (9, -5, 'V'), (8, 10, 'U')) if up else ((-9, -8, 'U'), (10, 3, 'V'))):
        glint.stamp([ch], x, z)
    return cell(cv, [p, glint], {**PAL, **GOLD} if gold else PAL)


# ---- her rock and its surf
# the reef's teeth: what each is seen as, its lit faces, its dark ones, and the edges that catch the light
TEETH = [
    ([(-6, -1), (-6.6, 4), (-4.8, 10), (-3.8, 16), (-2, 21.4), (-.4, 23), (.8, 19), (2, 13.4), (4.4, 8.6), (6, 3), (5, -1.6), (0, -2.6)],
     [[(-5.6, 1), (-5.4, 5), (-3.8, 11), (-3, 17), (-1.4, 21), (-1, 13), (-2.2, 6), (-2.6, 1)]], [[(1.4, 15), (4, 8.6), (5.6, 2), (4.4, -1), (2.2, 1), (2.6, 8)]], [[(-5.4, 4.6), (-3.9, 11), (-2.9, 17)]]),
    ([(-9, -1), (-9.2, 4.4), (-7.4, 10), (-5.4, 14.6), (-3.6, 11), (-1.8, 8.6), (.2, 12), (2.4, 19.6), (4, 17), (5.4, 11), (8, 6), (8.8, 1), (6, -2), (-2, -2.8)],
     [[(-8.2, 1), (-8.2, 5), (-6.6, 10), (-5.2, 13), (-4.6, 8), (-5.4, 3)], [(-.4, 9), (.8, 12), (2.2, 18), (2.6, 11), (1.4, 5), (-.6, 4)]], [[(4, 13), (5, 9), (7.6, 5), (8, 1), (5.4, -.6), (4, 5)], [(-3.8, 9), (-2.2, 6.6), (-2.6, 1), (-4.2, 2)]],
     [[(-7.8, 5), (-6.4, 10)], [(.6, 11.6), (1.9, 16.4)]]),
    ([(-8.4, -1), (-8.8, 3.6), (-6.4, 7.4), (-2, 10.4), (2.4, 9.6), (6.2, 6.2), (8.2, 2), (7, -1.6), (2, -2.8), (-4, -2.6)],
     [[(-7.6, 1), (-7.4, 3.6), (-5.6, 6.8), (-1.8, 9.4), (.6, 8.8), (-2.4, 5.6), (-4, 2)]], [[(2.4, 7.8), (5.6, 5.2), (7.4, 1.6), (5.8, -.8), (2.6, .4), (3.4, 4)]], [[(-6.8, 5), (-3.4, 8.4), (-.4, 9.2)]]),
    ([(-5.6, -1), (-5.4, 4.4), (-3.4, 9.4), (-1.4, 15), (.8, 21), (2.8, 25), (4.6, 22), (4.4, 15), (5.4, 8.6), (6.6, 2.4), (4, -2), (-2, -2.4)],
     [[(-4.8, 1), (-4.4, 4.6), (-2.6, 9.4), (-.4, 15.4), (2, 22.4), (1.6, 14), (.2, 7), (-1.4, 1)]], [[(3.6, 19), (3.6, 14), (4.6, 8), (5.8, 2), (3.4, -.6), (2.4, 5), (2.8, 12)]], [[(-3.8, 6), (-1.6, 12), (.5, 18)]]),
    ([(-10, -1), (-9.6, 3), (-7.6, 8.4), (-5.8, 4.8), (-3.4, 5.6), (-1.4, 12.6), (.4, 11), (2, 6.4), (4.2, 5.2), (6.2, 9.8), (8.2, 5), (9.8, .6), (5, -2.2), (-4, -2.6)],
     [[(-9, 1), (-8.6, 4), (-7.4, 7), (-6.6, 3), (-7, .6)], [(-3, 5), (-1.6, 11), (-.8, 6), (-1.6, 1)], [(4.6, 4.6), (6, 8.6), (6.2, 4), (5, 1)]], [[(.8, 8), (2, 5), (2.6, .6), (.6, .4)], [(7, 6), (8.8, 1), (6.6, -.6)]], [[(-8.6, 4), (-7.6, 7)], [(-2.7, 6.4), (-1.5, 11)]])]


def tooth(cv, k):
    """One of them: black, wet, with weed at its foot."""
    whole_, lit, dim, edges = TEETH[k]
    p = Part(cv, 'rock')
    p.fill(curve(whole_), 'S')
    for q in lit:
        p.tone(curve(q), 'P')
    for q in dim:
        p.tone(curve(q), 'R')
    for q in edges:
        p.tone(ribbon(q, [1.5] * len(q)), 'Q')
    x = whole_[0][0]
    for way, ch in (([(x + 3.4, -1.6), (x + 3.8, 2.4), (x + 3.2, 5)], 'I'), ([(x + 9.4, -2.2), (x + 9, 1.4), (x + 9.6, 3.4)], 'H')):
        p.tone(ribbon(way, [2.4, 2, 1.1]), ch)
    tip = max(whole_, key=lambda q: q[1])
    p.dot(tip[0] - .8, tip[1] - 2.4, 'D')
    return p.tidy(gap=0, passes=1)


def reef(high, i=0, which=None):
    """high: how far it has come up, 0 to 1; i: the surf's beat; which: a tooth of the reef, not her rock."""
    cv = room(76, 56, 38, 40) if which is None else room(44, 48, 22, 38)
    p = rock(cv) if which is None else tooth(cv, which)
    px, feet = p.mask.load(), {}
    for x, y in inked(p.mask):                                                  # where it stands in the water, column by column
        feet[x] = max(feet.get(x, 0), y)
    parts = []
    if high > 0:
        down = round((1 - high) * (28 if which is None else 24))
        up = Part(cv, 'rock')
        ink, mask = p.ink.load(), up.mask
        for x, y in inked(p.mask):
            if y + down <= feet[x] and feet[x] - down >= 0:
                mask.putpixel((x, y + down), 255)
                up.ink.putpixel((x, y + down), ink[x, y])
        if mask.getbbox():
            parts.append(whole(up))
        seen = {}
        for x, y in inked(mask):
            seen[x] = max(seen.get(x, 0), y)
        foam = Part(cv, 'foam', edge=None, crease=False)
        beat = (0, 1, 2, 1)[i % 4]
        for x, y in sorted(seen.items()):                                       # it laps at its foot, and runs off again
            w = .5 + .5 * math.sin(x * .55 + i * 1.6) + .5 * math.sin(x * .23 - i * 1.1)
            for k in range(1, 4 + (beat > 1)):
                if k == 1 and w > -.35 or k == 2 and w > .5 - .3 * beat or k == 3 and w > 1.05 - .3 * beat:
                    foam.mask.putpixel((x, y + k - 1), 255)
                    foam.ink.putpixel((x, y + k - 1), ord('U' if k == 1 and w > .4 else 'x' if k < 3 else 'w'))
        parts.append(foam)
        far = max(abs(x - cv.cx) for x in seen) if seen else 6
    else:
        far = 6
    parts.insert(0, ring(cv, far + (5 if which is None else 4) + (0, 1, 2, 1)[i % 4], (far + 5) * .4 + (0, .6, 1, .6)[i % 4], 'wx', .42, i * .9))
    if high < 1:
        parts.append(drops(cv, [(-far - 2, 4, 1), (far + 2, 6, 2), (-far * .5, 9 + (20 if which is None else 16) * high, 1)]))
    return cell(cv, parts)


# ---- she herself, under the water, seen from above
def shade(way, i):
    cv = room(96, 72, 48, 36)
    a = TAU * way / 16
    c, s = math.cos(a), math.sin(a)
    n = math.hypot(c, s / FLOOR)
    f = c / n, -(s / FLOOR) / n                                                 # over the ground, to go that way on the picture

    def at(along, side):
        x, y = along * f[0] - side * f[1], along * f[1] + side * f[0]
        return x, y * FLOOR
    beat = TAU * i / 6

    def spine(q):
        """The line she swims along, from her head (0) back: her tail beats, the more the further back."""
        k = max(0, q / 44)
        return at(16 - q, 8.4 * k ** 1.5 * math.sin(beat - q * .085))
    p = Part(cv, 'shade', edge=None, crease=False)
    for off, long, w, lag in ((-1, 30, 3.4, 0), (1, 32, 3.6, .7), (-2.4, 24, 3, 1.4), (2.4, 25, 3, 2), (0, 27, 3.6, 2.6)):       # her hair, drawn out behind her
        pts = []
        for k in range(9):
            t = k / 8
            pts.append(at(17 - long * t, off * (2.4 + 3.4 * t) + 2.6 * t * math.sin(beat - 3.4 * t - lag)))
        p.fill(ribbon(pts, [max(1, w * (1 - (k / 8) ** 2)) for k in range(9)]), '1')
        p.tone(ribbon(pts[:7], [1] * 7), '2')
    back = [spine(q) for q in range(4, 49, 4)]
    p.fill(ribbon(back, [6, 8.4, 9, 8, 7.4, 7.4, 6.8, 6, 5, 4, 3, 2.4]), 'p')
    p.tone(ribbon(back[3:], [3, 3.4, 3.2, 2.8, 2.4, 2, 1.6, 1.2, 1]), 'q')
    end, before = spine(47), spine(41)
    d = end[0] - before[0], end[1] - before[1]
    m = math.hypot(*d) or 1
    d = d[0] / m, d[1] / m
    lie = max(.5, abs(math.cos(a)) * .4 + .62)
    for side in (1, -1):                                                        # her fin, as broad as it is
        e = -d[1] * side, d[0] * side
        w = 1 + .22 * math.sin(beat - 3.6) * side
        p.fill(curve([(end[0], end[1], True), (end[0] + d[0] * 5 + e[0] * 5 * w, end[1] + d[1] * 5 + e[1] * 5 * w), (end[0] + (d[0] * 12 + e[0] * 11 * w) * lie, end[1] + (d[1] * 12 + e[1] * 11 * w) * lie, True),
                      (end[0] + d[0] * 9 + e[0] * 3.4, end[1] + d[1] * 9 + e[1] * 3.4), (end[0] + d[0] * 7, end[1] + d[1] * 7, True)]), 'q')
        p.tone(ribbon([end, (end[0] + (d[0] * 10 + e[0] * 8 * w) * lie, end[1] + (d[1] * 10 + e[1] * 8 * w) * lie)], [1.2, 1.2]), 'r')
    for side in (1, -1):                                                        # her arms ahead of her
        p.fill(ribbon([at(11, side * 3.6), at(18, side * 5.4), at(27, side * 2.2)], [3, 2.6, 2]), 'p')
    p.fill(curve([(*at(15.6 + 5.4 * math.cos(q), 4.9 * math.sin(q)), False) for q in [TAU * k / 14 for k in range(14)]]), '1')
    p.tone(curve([(*at(15 + 3 * math.cos(q), -.8 + 2.8 * math.sin(q)), False) for q in [TAU * k / 10 for k in range(10)]]), '2')
    rim = Part(cv, 'rim', edge=None, crease=False)                              # a little light round her
    rim.mask = ImageChops.subtract(p.mask.filter(ImageFilter.MaxFilter(3)), p.mask)
    rim.ink.paste(ord('v'), (0, 0), rim.mask)
    eyes = Part(cv, 'eyes', edge=None, crease=False)
    for side in (1, -1):
        eyes.stamp(['E'], near(at(19.4, side * 2.2)[0]), near(at(19.4, side * 2.2)[1]))
    return cell(cv, [rim, p, eyes])


# ---- the flag, over the water: it cuts it like a shark's fin
def fin(way, i):
    cv = room(40, 44, 20, 34)
    a = TAU * way / 8
    dx, dy = math.cos(a), -math.sin(a) * FLOOR                                  # the way it goes, on the picture
    parts = []
    wake = Part(cv, 'wake', edge=None, crease=False)
    for side in (1, -1):
        ox, oy = math.sin(a) * side, math.cos(a) * side * FLOOR
        pts = [(dx * 3, dy * 3), (-dx * 5 + ox * 4, -dy * 5 + oy * 4), (-dx * (13 + i % 2) + ox * 8, -dy * (13 + i % 2) + oy * 8)]
        wake.fill(ribbon(pts, [1.6, 1.4, .9]), 'x')
    wake.stamp(['.UU.', 'UxxU'], near(dx * 3) - 2, near(dy * 3) + 1)
    parts.append(wake)
    lean = -dx * 5                                                              # its staff leans back
    foot, top = (dx * 1, 0), (dx * 1 + lean, 21)
    cloth = Part(cv, 'cloth')
    n, hi, lo = 9, [], []
    back = -dx * (1 if abs(dx) > .2 else 0), -dy
    if abs(dx) < .2:
        back = (.62 if dy > 0 else -.62), back[1]
    for k in range(n + 1):
        t = k / n
        w = math.sin(TAU * (i / 4 - .8 * t)) * 1.9 * min(1, 2 * t)
        go = 15 * t
        hi.append((top[0] - .4 + back[0] * go, top[1] - .6 + back[1] * go * .7 + w))
        lo.append((mix(foot, top, .5)[0] + back[0] * go * .92, top[1] - 11.4 + back[1] * go * .7 + w * .8 + 1.6 * t))
    torn = [mix(hi[-1], lo[-1], .4), mix(mix(hi[-1], lo[-1], .55), hi[-3], .4), mix(hi[-1], lo[-1], .72)]
    cloth.fill([*hi, *torn, *lo[::-1]], 'X')
    for k in range(n):
        v = math.cos(TAU * (i / 4 - .8 * k / n))
        cloth.tone([hi[k], hi[k + 1], lo[k + 1], lo[k]], 'W' if v < -.3 else 'X' if v < .5 else 'Y')
    staff = Part(cv, 'staff')
    staff.mask = cv.stroke([foot, top])
    staff.ink.paste(ord('N'), (0, 0), staff.mask)
    parts += [whole(cloth), whole(staff)]
    return cell(cv, parts)


# ---- the boats that her song has caught: a small one of the harbour's, a lantern at its bow
HULL = [(-19, 5.4, 9.6), (-17, 7.4, 8.6), (-10, 9, 7.4), (0, 9.4, 7), (9, 8.2, 7.4), (15, 5.4, 9), (19.4, 1.6, 11.6)]      # (how far forward; half as wide; how high its side)
WOOD = {'h': (62, 44, 64), 'i': (94, 66, 80), 'j': (134, 98, 96), 'k': (178, 138, 116), 'A': (40, 60, 98), 'B': (54, 100, 130), 'C': (92, 158, 166), 'g': (42, 30, 52)}
UNLIT = {'E': (62, 150, 164), 'F': (116, 232, 212), 'e': (46, 82, 116)}


def boat(way, i, lit):
    cv = room(64, 60, 32, 40)
    v = View(-45 * way)
    up = (0, 1)[i]
    c = Frame((0, 0, up)).turned(roll=(-3, 3)[i], pitch=(1.6, -1.6)[i])
    n = 14
    rings, k = [], .92
    for f, w, high in HULL:                                                     # half rings, from its left rim round under it to its right rim
        row = []
        for j in range(n + 1):
            a = math.pi * j / n
            r, z = -math.cos(a) * w, high - (high + 1.6) * math.sin(a) ** .7
            row.append((f * k, r * k, z * k))
        rings.append(row)
    placed = [[c(*q) for q in r] for r in rings]

    def side(s):
        q = s.p[2]
        rim = q > along_(s.p[0] / k) * k - 1.6
        if inner(s):
            return 'j' if rim else 'gh'[step(s.light, .3)]
        return 'k' if rim else 'ABC'[step(s.light, .1, .6)] if q > along_(s.p[0] / k) * k - 4.4 else 'hij'[step(s.light + (.16 if int(q * .9) % 2 else 0), .0, .5)]

    def along_(f):
        for (a, _, p), (b, _, q) in zip(HULL, HULL[1:]):
            if f <= b:
                return p + (q - p) * max(0, (f - a) / (b - a))
        return HULL[-1][2]

    def inner(s):
        """Do we look into it here? Its side faces us, then, the other way round."""
        out_ = s.p[1] * v.near(*c.r[:2]) + (s.p[0] * .2) * v.near(*c.f[:2])
        return out_ < 0 and s.p[2] > 1.4
    parts = []
    hull = Part(cv, 'hull')
    seen = look(v, c, open_(rings), DEPTH, (0, 0), caps=False, inside=True, placed=open_(placed))
    lay(hull, seen, side)
    parts.append((0, hull))
    stern = Part(cv, 'stern')
    f, w, high = HULL[0]
    board_ = [(-math.cos(math.pi * j / n) * w * k, (high - (high + 1.6) * math.sin(math.pi * j / n) ** .7) * k) for j in range(n + 1)]
    lay(stern, look(v, c, [[(q, r, z) for r, z in board_] for q in (f * k - .5, f * k + .7)], DEPTH, (0, 0), hard=True, placed=[[c(q, r, z) for r, z in board_] for q in (f * k - .5, f * k + .7)], caps=False), side)
    fan = [v.at(*c(f * k, r, z)) for r, z in board_]
    stern.fill(fan, 'j' if v.near(*c.f[:2]) < 0 else 'h')
    stern.tone(ribbon([(x, z - .8) for x, z in (fan[0], fan[-1])], [2, 2]), 'k' if v.near(*c.f[:2]) < 0 else 'j')
    parts.append((.5 if v.near(1, 0) < 0 else -.5, stern))
    for f in (-9, 3):                                                           # its thwarts
        w = 8
        t = Part(cv, 'thwart', crease=False)
        a, b = v.at(*c(f, -w, 5.4)), v.at(*c(f, w, 5.4))
        near_ = v.near(*c.r[:2])
        if abs(near_) < .95:
            t.fill(ribbon([a, b], [2.6, 2.6]), 'j')
            t.tone(ribbon([(a[0], a[1] + .8), (b[0], b[1] + .8)], [1, 1]), 'k')
        else:
            t.fill(ribbon([(a[0] - 1.4, a[1]), (a[0] + 1.4, a[1])], [2, 2]), 'j')
        t.mask = _within(t.mask, hull.mask)
        parts.append((1 + .01 * v.near(f, 0), t))
    post, foot = c(15.4, 0, 22), c(16.4, 0, 9)
    a, m, b = v.at(*foot), v.at(*c(17.6, 0, 19)), v.at(*post)
    pole = Part(cv, 'pole')
    pole.fill(ribbon(curve([(*a, False), (*m, False), (*b, False)], False, 4), [1.7] * 9), 'i')
    lamp = Part(cv, 'lamp')
    x, z = v.at(*c(13.4, 0, 21.4))
    lamp.stamp(['.gg.', 'gEEg', 'EFFE', 'EFFE', 'gEEg', '.gg.'], near(x) - 2, near(z))
    parts += [(20 if v.near(1, 0) > -.2 else -5, pole), (21 if v.near(1, 0) > -.2 else -4, lamp)]
    foam = Part(cv, 'foam', edge=None, crease=False)
    lows = {}
    for x, y in inked(hull.mask):
        lows[x] = max(lows.get(x, 0), y)
    for x, y in sorted(lows.items()):
        w = math.sin(x * .7 + i * 2.4) + .5 * math.sin(x * .31 - i)
        for q in range(3):
            if q == 0 and w > -.7 or q == 1 and w > .5 or q == 2 and w > 1.2:
                foam.mask.putpixel((x, y + q + (0 if q else 0)), 255)
                foam.ink.putpixel((x, y + q), ord('U' if q == 0 and w > .4 else 'x' if q < 2 else 'w'))
    parts.append((30, foam))
    pal = {**PAL, **WOOD, **({} if lit else UNLIT)}
    return cell(cv, [p for _, p in sorted(parts, key=lambda q: q[0])], pal)


def open_(rows):
    """Half rings are a skin with an open top; the plate wants them closed: back the same way, a hair's breadth further in."""
    return [r + [tuple(q * .985 for q in p) for p in r[::-1]] for r in rows]


def _within(a, b):
    return ImageChops.multiply(a, b)


# ---- and on the reef it goes to pieces: boards, with their ends torn, and its lantern
BOARDS = [(-1.0, .5, 26, 36, 15, 'j', 210), (-.45, -.7, 30, 27, 12, 'k', -200), (.35, .8, 22, 40, 17, 'i', 150), (.9, -.3, 28, 31, 14, 'j', -250), (1.0, .7, 20, 25, 10, 'B', 230), (-.8, -.9, 18, 23, 9, 'C', -260), (.1, -1, 24, 45, 12, 'k', 280),
          (-.5, .9, 16, 19, 9, 'i', 190)]


def board(cv, x, z, long, turn, thick, ch):
    p = Part(cv, 'board')
    c, s = math.cos(turn), math.sin(turn) * (1 if thick > 2.6 else .5)
    n = math.hypot(c, s) or 1
    out_ = -s / n * thick / 2, c / n * thick / 2

    def at(a, b):
        return x + a * long / 2 * c + b * out_[0], z + a * long / 2 * s + b * out_[1]
    p.fill([at(-1, -1), at(-.82, -.2), at(-1.06, .3), at(-.9, 1), at(.94, 1), at(.8, .2), at(1.08, -.3), at(.92, -1)], {'k': 'j', 'C': 'B'}.get(ch, ch))
    p.tone([at(-.9, .2), at(-.88, 1), at(.9, 1), at(.82, .2)] if out_[1] >= 0 else [at(-.9, -.2), at(-.88, -1), at(.9, -1), at(.82, -.2)], {'i': 'j', 'j': 'k', 'B': 'C'}.get(ch, ch))
    return p


def wreck(i):
    cv = room(100, 80, 50, 56)
    pal = {**PAL, **WOOD}
    parts = [ring(cv, 14 + 4.4 * i, (14 + 4.4 * i) * .5, 'wx', (0, 0, .1, .2, .4, .6, .8)[i], i, 1.2)]
    if i < 3:
        r, high = (13, 17, 21)[i], (18, 26, 14)[i]
        parts += [crown(cv, r, high, 9, 11, True, 11), crown(cv, r, high * .7, 9, 11, False, 12)]
    t = (i + .7) / 5
    for f, s, far, up, long, ch, spin in BOARDS:
        k = min(1, t * 1.15)
        z = max(0, 4 * up * k * (1 - k)) + (2 if i == 0 else 0)
        x, y = f * far * (.35 + 1.0 * k), s * far * .5 * (.35 + 1.0 * k)
        if i == 6 and (long < 11 or f > .5):                                    # some of it is gone by now
            continue
        parts.append(board(cv, x, y + z, long, math.radians(spin * k + 40 * f), 3.6 if z > 1 else 2.4, ch))
    rnd, spots = random.Random(3), []
    for q in range(12):
        a, far, up = TAU * q / 12 + rnd.random(), 16 + 20 * rnd.random(), 24 + 20 * rnd.random()
        k = (i + .5) / 4.6
        z = 4 * up * k * (1 - k)
        if k < 1:
            spots.append((far * (.4 + k) * math.cos(a) * .9, far * .4 * (.4 + k) * math.sin(a) + z, 1 + q % 3))
    parts.append(drops(cv, [q for q in spots if abs(q[0]) < 45 and q[1] < 50]))
    return cell(cv, parts, pal)


# ---- the choir: voices of those the fog has drowned, heads and shoulders of dark water, that sing what she sings
def choir(act, i):
    cv = room(40, 48, 20, 40)
    up = {'rise': (.18, .5, .86, 1.06), 'hum': (1, 1.02, 1, .97), 'sing': (1.04, 1.1, 1.04, 1), 'burst': (.9, .55, 0, 0)}[act][i]
    sway = {'hum': (0, 1, 0, -1), 'sing': (-1, 0, 1, 0)}.get(act, (0, 0, 0, 0))[i]
    parts = [ring(cv, *((9 + 2 * i, 4 + i * .8) if act in ('rise', 'burst') else (13 + (0, 1, 1.6, 1)[i], 6 + (0, .4, .8, .4)[i])), 'wx', .3 if act != 'burst' else .15 + .2 * i, i)]
    if up:
        low = Part(cv, 'veil', edge='O')
        h = 30 * up
        wob = [math.sin(TAU * i / 4 + k) for k in range(6)]
        x = sway
        low.fill(curve([(-10.4 + .5 * wob[0], -2.4), (-9.6 + .4 * wob[1], h * .3), (-7 + x * .5, h * .5), (-7.8 + x, h * .74), (-4.6 + x, h * .96), (x, h * 1.02), (4.6 + x, h * .96), (7.8 + x, h * .74), (7 + x * .5, h * .5), (9.6 + .4 * wob[2], h * .3),
                        (10.4 + .5 * wob[3], -2.4), (4, -4.6), (-4, -4.6)]), '3')
        low.tone(curve([(-9 + .4 * wob[1], -1), (-8.2, h * .3), (-5.6 + x * .5, h * .5), (-6.4 + x, h * .74), (-3.6 + x, h * .92), (-1 + x, h * .96), (-3.4 + x, h * .7), (-4 + x * .5, h * .46), (-5.4, h * .2)]), '4')
        low.tone(ribbon([(-7 + x * .8, h * .56), (-6.2 + x, h * .78), (-3 + x, h * .94)], [1.2, 1.4, 1]), '5')
        for q, s in ((-5, .16), (-1, .2), (3, .12), (7, .22)):                  # it runs down it, and into the sea
            low.tone(ribbon([(q + .4 * wob[4], h * (.42 + s)), (q * 1.12, h * s), (q * 1.2, -2)], [1, 1.6, 1.2]), '2' if q > 0 else '4')
        parts.append(low)
        if h > 14:
            hood = Part(cv, 'dark', edge=None, crease=False)
            z = h * .73
            hood.fill(curve([(-4.8 + x, z + 1), (-3.4 + x, z + 5), (x, z + 6), (3.8 + x, z + 5), (5 + x, z + 1), (4 + x, z - 4), (x, z - 6), (-3.6 + x, z - 4)]), 'O')
            wide = act == 'sing' or act == 'burst'
            for s in (-3, 2):
                hood.stamp(['VV'] if not wide else ['VV', 'UU'], near(x) + s, near(z) + 2)
            hood.stamp(['.TT.', 'TVVT', 'TVVT', '.TT.'] if wide and i != 3 else ['TT'], near(x) - (2 if wide and i != 3 else 1), near(z) - 1)
            parts.append(hood)
    if act in ('rise', 'burst'):
        k = i if act == 'rise' else i + 1
        spots = [(-9 - 2 * k, 8 + 6 * k * (1 - k / 5), 2), (10 + 2 * k, 10 + 5 * k * (1 - k / 5), 2), (-4 - k, 20 + 4 * k * (1 - k / 4), 1), (5 + k, 24 + 4 * k * (1 - k / 4), 1)]
        if act == 'burst':
            spots += [(-6 - 3 * i, 30 + 3 * i - 5 * i * i, 3), (5 + 3 * i, 33 + 2 * i - 5 * i * i, 3), (0, 36 + 2 * i - 5 * i * i, 2)]
            if i < 3:
                parts += [crown(cv, 9 + 2 * i, (14, 12, 5)[i], 6, 9, True, 21), crown(cv, 9 + 2 * i, (12, 10, 4)[i], 6, 9, False, 22)]
        parts.append(drops(cv, [q for q in spots if abs(q[0]) < 17 and -6 < q[1] < 37]))
    return cell(cv, parts)


# ---- the tide: the temple's floor, seen through water that comes and goes, and the light on it
TIDES = {'grey': [(30, 34, 62), (42, 52, 84), (56, 74, 104), (66, 88, 116), (86, 114, 138), (128, 160, 170)],
         'dark': [(20, 18, 46), (29, 32, 66), (40, 48, 86), (48, 61, 99), (64, 88, 120), (100, 138, 156)],
         'clear': [(52, 92, 120), (70, 126, 146), (98, 162, 168), (138, 200, 192), (190, 234, 214), (250, 255, 238)]}
FRAMES = 8


def tide():
    """All eight drawings, four in a row, and the three waters. It lies over all of the picture (its left edge is at X0), and what is painted on the floor stands in it."""
    temple = Temple()
    w, h = WIDE, FOOT
    what = {(x, y): temple.under(x + X0, y) if y < h - 5 - 2 * math.sin(x * .19) - 1.5 * math.sin(x * .07 + 1) else GRASS for y in range(h + 1) for x in range(-1, w + 1)}
    dry = {q for q, k in what.items() if k or not 0 <= q[0] < w}
    floor = temple.picture.convert('L')
    light = [list(floor.crop((0, y - Y0, w, y - Y0 + 1)).getdata()) for y in range(h)]
    order = sorted(q for y in range(40, h) for x, q in enumerate(light[y]) if (x, y) not in dry)

    def foams(x, y):
        """Foam lies all along the grass, but only round the foot of what stands: higher up it is the floor behind it that is seen."""
        for a, b in ((1, 0), (-1, 0), (0, -1), (0, 1)):
            q = x + a, y + b
            if q in dry and (what.get(q) != STANDS or b == -1 or b == 0 and any((q[0], q[1] + n) not in dry for n in range(1, 5))):
                return True
        return False

    lo, hi = order[len(order) * 3 // 100], order[len(order) * 97 // 100]
    res = Image.new('RGBA', (w * 4, h * 2 * len(TIDES)))
    # the light on moving water: a net of bright lines, the edges of cells that wander (each its own small circle, so that eight drawings go round)
    rnd, wide, deep, spots = random.Random(8), 30, 17, {}
    for y in range(-2, h // deep + 3):
        for x in range(-2, w // wide + 3):
            spots[x, y] = x * wide + (15 if y % 2 else 0) + rnd.uniform(-9, 9), y * deep + rnd.uniform(-5, 5), rnd.uniform(0, TAU), rnd.choice((-1, 1))
    for f in range(FRAMES):
        t = TAU * f / FRAMES
        now = {k: (x + 4.4 * math.cos(t * way + beat), (y + 2.6 * math.sin(t * way + beat)) / .56) for k, (x, y, beat, way) in spots.items()}
        one = Image.new('L', (w, h), 255)
        px = one.load()
        for y in range(34, h):                                                  # (the back wall stands out of it)
            aside = round(1.25 * math.sin(y * .33 + t) + .7 * math.sin(y * .13 - t + 2))              # what lies under it sways, row by row
            row, j = light[y], y // deep
            for x in range(w):
                if (x, y) in dry:
                    continue
                seen = (row[min(w - 1, max(0, x + aside))] - lo) / (hi - lo)
                tone = (seen > .24) + (seen > .8)
                X = x + 6 * math.sin(y * .11 + t + 1) + 3.4 * math.sin(y * .23 - x * .05 - t)                    # (it bends: straight lines are cracks)
                u = (y + 3.4 * math.sin(x * .075 - t) + 2.2 * math.sin(x * .17 + y * .04 + t + 2)) / .56
                i, first, second = int(X // wide), 1e9, 1e9
                for b in range(j - 2, j + 4):
                    for a in range(i - 1, i + 2):
                        if (a, b) not in now:
                            continue
                        cx, cy = now[a, b]
                        d = (X - cx) * (X - cx) + (u - cy) * (u - cy)
                        if d < first:
                            first, second = d, first
                        elif d < second:
                            second = d
                edge = math.sqrt(second) - math.sqrt(first)
                swell = math.sin(y * .045 + x * .012 - t) + .6 * math.sin(y * .021 - x * .03 + 2 + t)            # where the net shows, and where it sinks
                if edge < 1.0 and swell > 1.05:
                    tone = 5
                elif edge < 1.6 and swell > .1:
                    tone = 4
                elif edge < 2.6 and swell > -.8:
                    tone = 3
                if foams(x, y):
                    tone = 5 if (x + y + f) % 7 < 5 else 4
                px[x, y] = tone
        for j, pal in enumerate(TIDES.values()):
            c = one.copy()
            c.putpalette([q for p in pal for q in p] + [0] * (768 - 18))
            c = c.convert('RGBA')
            c.putalpha(one.point(lambda q: 0 if q == 255 else 255))
            res.paste(c, (f % 4 * w, (2 * j + f // 4) * h))
    return res


ROWS = {'siren-rock': lambda: [[reef((k + 1) / 8) for k in range(8)] + [reef(1, i) for i in range(4)]],
        'siren-reef': lambda: [[reef((i + 1) / 6, 0, k) for i in range(6)] + [reef(1, i, k) for i in range(4)] for k in range(len(TEETH))],
        'siren-note': lambda: [[note(kind, i % 2, i > 1) for i in range(4)] for kind in range(3)],
        'siren-spout': lambda: [[spout(i) for i in range(8)]],
        'siren-jet': lambda: [[jet(i) for i in range(6)]],
        'siren-splash': lambda: [[splash(i) for i in range(8)]],
        'siren-swell': lambda: [[swell(d, i) for i in range(9)] for d in range(8)],
        'siren-shade': lambda: [[shade(k, i) for i in range(6)] for k in range(16)],
        'siren-fin': lambda: [[fin(k, i) for i in range(4)] for k in range(8)],
        'siren-boat': lambda: [[boat(k, i % 2, i > 1) for i in range(4)] for k in range(8)],
        'siren-wreck': lambda: [[wreck(i) for i in range(7)]],
        'siren-choir': lambda: [[choir(act, i) for i in range(4)] for act in ('rise', 'hum', 'sing', 'burst')]}


if __name__ == '__main__':
    import sys
    want = sys.argv[1:]
    for name, rows in ROWS.items():
        if not want or name in want:
            sheet(name, rows())
    if not want or 'siren-tide' in want:
        im = tide()
        where = out('sprites', 'enemies', 'siren-tide.png')
        im.save(where, optimize=True)
        print('wrote', where, im.size, os.path.getsize(where) // 1024, 'KB')
