"""The Light Arts' icons: four for each of the six classes, 24 x 24 px, one family, in the HUD's palette (hud_art.INK). Each shows what the Art does, as its effects look (sprites/fx/vfx, page/js/combat-arts.js), and
the colour of its class. Light comes from the upper left, and the line round each is laid on at the end.

Writes, as a part of `build.py hud`
  extras/art-icons.png   a row a class, a column an Art: first the four as they are, then the four while they recover; and at the end its weapon, 30 x 30 px, for the Attack button
  extras/art-icons.json  classes -> by the name fx/arts.json gives them (`moves`): title, gauge, weapon, and arts: id, name, key, cooldown_s, aims (AIMS), at and spent (x, y, w, h on the sheet).
                         Names and times come from fx/arts.json: whoever changes them there runs `build.py hud`.
"""
import json
import math

from builders.common import out

SIZE = 24
CLASSES = {'knight': 'icb', 'heavy': 'iLB', 'daggers': 'sRr', 'bow': 'iWS', 'staff': 'WwV', 'crossbow': 'csR'}             # by fx/arts.json; the three tones of their accent: Knight, Breaker, Assassin, Archer, Mage, Artificer
AIMS = {**dict.fromkeys(('chain-of-dawn', 'dawn-shield', 'glacier-cleave', 'frost-quake', 'fox-step', 'pinning-shot', 'split-arrow', 'chain-lightning', 'bouncing-bomb', 'ballista-turret'), 'line'),
        **dict.fromkeys(('sanctuary-bell', 'venom-bloom', 'storm-rune', 'ball-lightning', 'chain-mines'), 'spot'), 'wickhaven-stand': 'wall'}          # by hand: along a line, at a spot, as a wall across the way. The others go off round him, or over the whole field
SPENT = {**dict.fromkeys('iWcpsLw', 'S'), **dict.fromkeys('4gbSR3aVGB', 'v'), **dict.fromkeys('r21x', 'k')}


def pen(grid, size=SIZE):
    """The tools these are drawn with, on a Grid (hud_art)."""

    class Pen(grid):
        def __init__(self):
            super().__init__(size, size)

        def line(self, pts, c, w=1):
            """Through these points, w px wide."""
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                n = max(1, round(max(abs(x1 - x0), abs(y1 - y0)) * 2))
                for i in range(n + 1):
                    self.box(math.floor(x0 + (x1 - x0) * i / n - (w - 1) / 2 + 0.5), math.floor(y0 + (y1 - y0) * i / n - (w - 1) / 2 + 0.5), w, w, c)
            return self

        def poly(self, pts, c):
            for y in range(size):
                for x in range(size):
                    px, py, inside = x + 0.5, y + 0.5, False
                    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
                        if (ay > py) != (by > py) and px < (bx - ax) * (py - ay) / (by - ay) + ax:
                            inside = not inside
                    if inside:
                        self.dot(x, y, c)
            return self

        def ball(self, cx, cy, rx, ry, c, less=0.0):
            """An ellipse; with `less` only its rim, so wide."""
            for y in range(size):
                for x in range(size):
                    dx, dy = x + 0.5 - cx, y + 0.5 - cy
                    if (dx / rx) ** 2 + (dy / ry) ** 2 <= 1.0 and not (less and (dx / max(rx - less, 0.1)) ** 2 + (dy / max(ry - less, 0.1)) ** 2 <= 1.0):
                        self.dot(x, y, c)
            return self

        def rows(self, text, x=1, y=1):
            return self.put(grid.of(text), x, y)

        def bolt(self, pts, edge, core, w=3):
            return self.line(pts, edge, w).line(pts, core)

        def star(self, x, y, r, c, core='i'):
            """Four points."""
            self.box(x - r, y, 2 * r + 1, 1, c).box(x, y - r, 1, 2 * r + 1, c)
            return self.box(x - 1, y - 1, 3, 3, c).dot(x, y, core) if r > 2 else self.dot(x, y, core)

        def lined(self):
            """The dark line round it."""
            for y in range(size):
                for x in range(size):
                    if self.px[y][x] == '.' and any(0 <= x + a < size and 0 <= y + b < size and self.px[y + b][x + a] not in '.#' for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                        self.px[y][x] = '#'
            self.px = [['k' if c == '#' else c for c in row] for row in self.px]
            return self

    return Pen


# ---- Knight: sword and shield, the light of dawn
def chain_of_dawn(p):
    for x, y in ((3.6, 20.4), (8.2, 15.8), (12.8, 11.2)):                    # link by link, and at its end a barbed head of light
        p.ball(x, y, 3.5, 3.5, 'a', 1.6).ball(x - 0.3, y - 0.3, 3.1, 3.1, 'c', 1.2)
    for x, y in ((6, 18), (10.5, 13.5)):
        p.line([(x - 1, y + 1), (x + 1, y - 1)], 'b', 2).dot(round(x - 1), round(y - 1), 'i')
    p.poly([(23, 1), (11, 2.6), (14, 5.4), (15.4, 8.6), (18.6, 10), (21.4, 13)], 'b').poly([(23, 1), (11, 2.6), (14, 5.4), (15.4, 8.6)], 'c').line([(20, 2), (14, 3)], 'i').line([(20, 3), (16, 7)], 'i').line([(21, 4), (21, 10)], 'a')


def dawn_shield(p):
    c = 12
    teeth = []                                                               # a disc of sunlight, hooked like a saw: it spins as it flies
    for k in range(10):
        for r, off in ((11.3, 0.0), (8.2, 9.0)):
            w = math.radians(k * 36 + off)
            teeth.append((c + r * math.cos(w), c + r * math.sin(w)))
    p.poly(teeth, 'b').ball(c, c, 8.4, 8.4, 'c').ball(c, c, 8.4, 8.4, 'i', 1.0)
    p.rows('''
kkkkkkkkkkk
kWWWWcWWWSk
kWLLLcBBBSk
kWLLLcBBBSk
kccccccccak
kWLBBcBBBSk
kWBBBcBBBSk
.kBBBcBBSk.
.kSBBcBBSk.
..kSBaBSk..
...kSaSk...
....kkk....''', 6, 6)


def sanctuary_bell(p):
    p.rows('''
.........cc.........
........cbba........
........cbba........
......iccccbba......
.....iccccccbba.....
....iciccccccbba....
....iciccccccbba....
....iciccccccbba....
....iciccccccbba....
....iciccccccbba....
...icciccccccbbba...
...iccccccccccbba...
..iccccccccccccbba..
.iiccccccccccccbbaa.
.aaaabbbbbbbbbbaaaa.
........cbba........
........cbba........
.........aa.........''', 2, 2)
    for x, d in ((2, 1), (21, -1)):                                          # it rings
        p.line([(x, 5), (x - d, 7), (x - d, 10), (x, 12)], 'i')


def wickhaven_stand(p):
    def shield(x, y, h, lit, field, low):
        rows = ['iiiiiiii', 'i' + lit * 3 + field * 3 + 'c'] + ['i' + lit * 2 + field * 3 + low + 'c'] * (h - 6) + ['.i' + lit + field * 2 + low + 'c.', '..i' + field + low + 'c..', '...ic...']
        p.rows('\n' + '\n'.join('k' + r.replace('.', 'k' if 0 < j < h - 4 else '.') + 'k' for j, r in enumerate(rows)), x - 1, y)
    shield(1, 5, 15, 'b', 'b', 'a')                                          # shoulder to shoulder, a wall of shields of light
    shield(15, 5, 15, 'b', 'b', 'a')
    shield(8, 2, 18, 'i', 'c', 'b')
    p.star(11, 9, 2, 'i').dot(4, 10, 'i').dot(18, 10, 'i')
    p.box(1, 21, 22, 1, 'c').box(4, 22, 16, 1, 'a')                          # and the ground they stand on, lit


# ---- Breaker: axe and maul, ice
def glacier_cleave(p):
    p.line([(3, 20), (13, 7)], '2', 3).line([(3, 19), (13, 6)], '3', 2).line([(3, 19), (12, 7)], '4')
    p.poly([(9, 3), (17, 0.5), (22.5, 3), (23, 9), (20, 14), (16, 11), (12.5, 8)], 'S').poly([(9, 3), (17, 0.5), (21, 2), (17, 7), (12, 8)], 'W').line([(20, 1), (22, 4), (22, 9), (20, 12)], 'i', 2)
    for x, y, h in ((8, 22, 6), (13, 22, 9), (18, 22, 7), (22, 22, 5)):        # where it has gone by there stands a wall of ice
        p.poly([(x - 3, y + 1), (x, y - h), (x + 3, y + 1)], 'B').poly([(x - 3, y + 1), (x, y - h), (x + 0.4, y + 1)], 'L').line([(x - 1, y - 1), (x, y - h + 2)], 'i')


def frost_quake(p):
    cx, cy = 12, 12.5
    for k in range(6):                                                       # cracks in the shape of a star, and ice out of each of them
        w = math.radians(k * 60 + 30)
        d, n = (math.cos(w), math.sin(w)), (-math.sin(w), math.cos(w))
        at = lambda r, s: (cx + d[0] * r + n[0] * s, cy + d[1] * r + n[1] * s)
        p.poly([at(0, 0), at(5.5, 3.1), at(11.8, 0), at(5.5, -3.1)], 'B').poly([at(0, 0), at(5.5, 3.1 if d[0] < 0.1 else -3.1), at(11.8, 0)], 'L').line([at(2, 0), at(8, 0)], 'i')
        q = math.radians(k * 60)
        p.line([(cx + 5 * math.cos(q), cy + 5 * math.sin(q)), (cx + 8.5 * math.cos(q), cy + 8.5 * math.sin(q))], 'W')
    p.ball(cx, cy, 2.6, 2.6, 'i')


def blizzard(p):
    for y, x, rx in ((20, 10, 3), (17, 12, 4.6), (13.5, 11, 6.6), (9.5, 12.5, 8.4), (5, 11.8, 10.4)):        # a whirl of snow, as wide as he wants it
        p.ball(x, y, rx, 2.9, 'B').ball(x - 0.6, y - 0.5, rx - 0.6, 2.3, 'L').ball(x - 0.4, y - 1.2, rx - 1.4, 1.3, 'B').ball(x - 0.4, y + 1.1, rx - 1.6, 0.9, 'i')
    for x, y in ((2, 12), (4, 17), (20, 15), (18, 20), (21, 11)):
        p.dot(x, y, 'i')


def avalanche(p):
    p.poly([(1, 23), (12, 1), (23, 23)], 'B').poly([(12, 1), (23, 23), (13, 23)], 'S').poly([(12, 1), (7, 11), (10, 9.5), (12, 12.5), (14, 9.5), (17, 11.4)], 'i').poly([(12, 1), (12.4, 11.6), (14, 9.5), (17, 11.4)], 'W')
    for x, y, r in ((20, 18, 3.4), (3.8, 18, 3.2), (15, 17, 4.2), (8.4, 17.4, 4), (19, 20.8, 2.6), (4.6, 20.8, 2.6), (12, 20, 3.6)):        # and all its snow comes down
        p.ball(x, y, r, r, 'L').ball(x - 0.3, y - 0.6, r - 0.5, r - 0.6, 'W').ball(x - 0.7, y - 1.1, r - 1.2, r - 1.3, 'i')
    p.box(1, 22, 22, 1, 'L').box(0, 23, 24, 1, '.').box(0, 0, 1, 24, '.').box(23, 0, 1, 24, '.')
    for x, y in ((3, 12), (20, 12), (21, 14)):
        p.box(x, y, 2, 2, 'W')


# ---- Assassin: two daggers, and the fox of fire
def fox_step(p):
    p.rows('''
c.....................
bc....................
.bcc..................
.sbcc.................
..sbcc................
..rRbcc..........R..R.
...rRbbbs.......RR.RR.
....rRRbssRRRRRRRRRRR.
.....rRRRsssRRRRRRkRRR
......rRRRRsssRRRRRRRk
.......rRRRRRRRRRiiii.
......rRRRRRRRRRriii..
.....rRRrrrRRRRrrRR...
....rRRr....rRr..rRr..
...xRr.......xRr..xRr.
..xxx.........xxx..xxx''', 1, 2)
    p.line([(3, 20), (8, 20)], 'b').line([(1, 22), (11, 22)], 'R').dot(5, 21, 'c').dot(12, 20, 'b').dot(15, 21, 'R')          # the ground burns behind him


def thousand_cuts(p):
    for (ax, ay), (bx, by), w in (((2, 9), (15, 22), 3), ((3, 2), (22, 21), 5), ((9, 1), (22, 14), 3), ((22, 3), (11, 14), 3), ((13, 12), (2, 23), 3)):          # cut across cut, each thin at its ends, and they hang in the air
        far = math.hypot(bx - ax, by - ay)
        n = (-(by - ay) / far, (bx - ax) / far)
        at = lambda k, o: (ax + (bx - ax) * k + n[0] * o, ay + (by - ay) * k + n[1] * o)
        p.poly([at(0, 0), at(0.35, w / 2), at(0.65, w / 2), at(1, 0), at(0.65, -w / 2), at(0.35, -w / 2)], 'R').line([at(0.1, 0), at(0.9, 0)], 's').line([at(0.25, 0), at(0.75, 0)], 'i')


def red_fox(p):
    p.rows('''
.R..................r.
.RR................Rr.
.RsR..............RRr.
.RxsR............RRxr.
.RxxsRRRRRRRRRRRRRxxr.
.RxxRsssssRRRRRRRRxxr.
.RRRssssRRRRRRRRRRRRr.
.RRsssRRRRRRRRRRRRRRr.
.RRssRRRRRRRRRRRRRRRr.
.RRsRRRRRRRRRRRRRRRRr.
.iRRkkRRRRRRRRRRkkRRi.
.iiRkckRRRRRRRRkckRii.
.iiiRkkRRRRRRRRkkRiii.
..iiiiRRRRRRRRRRiiip..
...iiiiiRRRRRRiiiip...
....iiiiiiRRiiiiip....
......iiiiiiiiip......
........iikkip........
.........ikkp.........
..........ip..........''', 1, 2)


def pack_hunt(p):
    p.ball(12, 10.4, 10.2, 10, 'r').ball(11.4, 9.8, 9.3, 9.2, 'R').ball(9, 7.4, 6, 5.6, 's').ball(10, 8.4, 5.6, 5.4, 'R')
    for x, y, r in ((6, 6, 1.5), (4.6, 12, 1.3), (19.6, 13, 1.2)):
        p.ball(x, y, r, r, 'r')
    p.rows('''
..........kk...
.........kkk.k.
........kkkkkk.
..k....kkkkkk..
..kk..kkkkkk...
..kkkkkbkkk....
...kkkkkkk.....
...kkkkkk......
...kkkkkkk.....
..kkkkkkkk.....
..kkkkkkkkk....
.kkkkkkkkkkk...
.kkkkkkkkkkk...
kkkkkkkkkkkkk..''', 5, 5)
    for x, h in ((2, 4), (5, 5), (8, 3), (11, 4), (14, 3), (17, 5), (21, 4)):          # one howls before the red moon, and fire goes with him
        p.poly([(x - 2, 23), (x + 0.5, 23 - h), (x + 2.5, 23)], 'R').line([(x, 23 - h + 2), (x, 22)], 'b')
    p.box(1, 21, 22, 2, 'b').box(1, 22, 22, 1, 'c')


# ---- Archer: bow, and starlight
def arrow(p, a, b, head=4, feathers=True, w=2):
    (ax, ay), (bx, by) = a, b
    far = math.hypot(bx - ax, by - ay)
    d, n = ((bx - ax) / far, (by - ay) / far), (-(by - ay) / far, (bx - ax) / far)
    at = lambda r, s: (bx - d[0] * r + n[0] * s, by - d[1] * r + n[1] * s)
    p.line([a, at(head * 0.8, 0)], 'S', w).line([a, at(head * 0.8, 0)], 'i')
    p.poly([at(-1, 0), at(head, head * 0.66), at(head * 0.7, 0), at(head, -head * 0.66)], 'W').poly([at(-1, 0), at(head, -head * 0.66), at(head * 0.7, 0)], 'i')
    if feathers:
        for r in (0, 2, 4):
            p.line([at(far - r, 0), at(far - r + 2, 2.6)], 'L').line([at(far - r, 0), at(far - r + 2, -2.6)], 'B')


def pinning_shot(p):
    p.ball(13.5, 19, 9.4, 3.6, 'S').ball(13.5, 19, 8, 2.5, 'n')              # an arrow of light stands in somebody's shadow: he can't go from there
    arrow(p, (3, 1), (14, 19), 6, True, 3)
    for a, b in (((16, 15), (19, 11)), ((18, 17), (22, 15)), ((9, 17), (4, 15)), ((8, 19), (3, 20))):
        p.line([a, b], 'L')
    p.ball(13.5, 19, 2.6, 1.6, 'i').star(20, 9, 1, 'W').star(3, 12, 1, 'W')


def split_arrow(p):
    arrow(p, (2, 22), (8, 16), 1)
    for b in ((22, 16.5), (20, 4), (7.5, 2)):                                # one arrow, and out of it come three
        arrow(p, (9, 15), b, 5, False)
    p.star(8, 15, 3, 'W').ball(8.5, 15.5, 1.9, 1.9, 'i')


def venom_bloom(p):
    p.line([(12, 13), (12, 21)], 'G', 2)
    for s in (-1, 1):
        p.poly([(12, 21), (12 + s * 5, 16), (12 + s * 11, 17), (12 + s * 7, 21.5)], 'G').line([(12 + s * 2, 20), (12 + s * 8, 18)], 'g')
    for k in range(5):                                                       # a nightshade, five-petalled, that breathes
        w = math.radians(k * 72 - 90)
        at = lambda r, o: (12 + r * math.cos(w + o), 9.6 + r * math.sin(w + o))
        p.poly([at(1, 0), at(6, 0.62), at(9.4, 0), at(6, -0.62)], 'V').poly([at(1, 0), at(6, -0.62), at(9.4, 0)], 'w').line([at(3, 0), at(7, 0)], 'W')
    p.ball(12, 9.6, 2.7, 2.7, 'b').ball(11.7, 9.2, 1.9, 1.9, 'c').dot(11, 8, 'i')
    for x, y in ((3, 11), (20, 12), (4, 14), (21, 15)):
        p.box(x, y, 2, 2, 'g').dot(x, y, 'i')


def starfall(p):
    for (x, y), (tx, ty), r, w in (((7, 16), (22, 1), 5, 3.6), ((18, 19), (23, 10), 2, 1.7), ((3, 6), (9, 0), 2, 1.6)):          # stars fall, each with a long tail
        far = math.hypot(tx - x, ty - y)
        n = (-(ty - y) / far * w, (tx - x) / far * w)
        p.poly([(x + 0.5 + n[0], y + 0.5 + n[1]), (tx, ty), (x + 0.5 - n[0], y + 0.5 - n[1])], 'S').poly([(x + 0.5 + n[0] * 0.2, y + 0.5 + n[1] * 0.2), (tx, ty), (x + 0.5 - n[0] * 0.8, y + 0.5 - n[1] * 0.8)], 'W')
        p.star(x, y, r, 'W')
    p.ball(7.5, 16.5, 2.5, 2.5, 'i').line([(9, 14), (16, 7)], 'i').line([(11, 16), (17, 9)], 'L')


# ---- Mage: staff, violet lightning
def chain_lightning(p):
    spots = [(4, 5), (19, 9), (6, 19)]                                       # from one to the next to the next
    p.bolt([(4, 5), (9, 3), (10, 8), (15, 6), (19, 9)], 'w', 'i').bolt([(19, 9), (15, 12), (17, 15), (10, 14), (11, 18), (6, 19)], 'w', 'i')
    for x, y in spots:
        p.ball(x + 0.5, y + 0.5, 3.6, 3.6, 'V').ball(x + 0.5, y + 0.5, 2.6, 2.6, 'W').ball(x + 0.5, y + 0.5, 1.6, 1.6, 'i')


def storm_rune(p):
    p.ball(12, 16.5, 10.8, 6, 'V').ball(12, 16.5, 9.6, 5, 'v').ball(12, 16.5, 10.8, 6, 'w', 1.3)              # a circle written on the floor
    pts = [(12 + 9 * math.cos(math.radians(k * 144 - 90)), 16.5 + 4.8 * math.sin(math.radians(k * 144 - 90))) for k in range(6)]
    p.line(pts, 'w')
    p.bolt([(14, 1), (9, 7), (14, 8), (11, 16)], 'w', 'i', 3).ball(11.5, 16.5, 2.8, 1.9, 'i')                 # and lightning falls into it


def ball_lightning(p):
    for pts in ([(7, 8), (5, 6), (6, 4), (2, 1)], [(17, 8), (18, 5), (20, 6), (22, 2)], [(7, 16), (4, 16), (4, 19), (1, 20)], [(17, 16), (19, 19), (21, 18), (22, 22)], [(12, 19), (11, 21), (13, 22)], [(5, 12), (1, 11)], [(19, 12), (23, 12)]):
        p.line(pts, 'w')                                                     # it hangs there and crackles
    p.ball(12, 12, 8, 8, 'w').ball(12, 12, 7, 7, 'v').ball(12, 12, 5.8, 5.8, 'V').ball(11, 11, 4.4, 4.4, 'w')
    p.line([(8, 8), (11, 10), (10, 13), (14, 13), (13, 16), (16, 17)], 'W', 2).line([(8, 8), (11, 10), (10, 13), (14, 13), (13, 16), (16, 17)], 'i')


def tempest(p):
    for pts in ([(5, 11), (3, 15), (6, 15), (3, 21)], [(12, 11), (9, 16), (13, 16), (10, 22)], [(19, 11), (17, 15), (20, 15), (18, 21)]):
        p.bolt(pts, 'w', 'i')
    for x, y, r in ((5.5, 8.5, 4.6), (18.5, 8.5, 4.6), (12, 6.5, 5.6), (9, 9.4, 4), (15.5, 9.4, 4)):          # a cloud over the whole field
        p.ball(x, y, r, r, 'v')
    for x, y, r in ((5.5, 8, 3.8), (18.5, 8, 3.6), (12, 6, 4.8)):
        p.ball(x, y, r, r - 0.4, 'V').ball(x - 0.8, y - 1, r - 1.4, r - 1.8, 'w')
    p.box(2, 11, 20, 1, 'v').box(9, 3, 3, 1, 'W')


# ---- Artificer: crossbow, fire and clockwork
def bouncing_bomb(p):
    for x, y, c in ((1, 9, 'a'), (1, 12, 'a'), (2, 15, 'b'), (3, 18, 'c'), (5, 18, 'c'), (6, 15, 'b'), (8, 18, 'b'), (10, 20, 'c')):          # down, and up, and down
        p.box(x, y, 2, 2, c)
    p.box(1, 21, 7, 1, 'R').box(2, 22, 5, 1, 'r').box(9, 22, 6, 1, 'R')
    p.ball(15, 12, 7.2, 7.2, 'v').ball(14.5, 11.5, 6.4, 6.3, 'S').ball(16, 12.8, 5.6, 5.4, 'v').ball(11.5, 8.6, 1.9, 1.7, 'i')
    for x in range(9, 22):                                                   # its brass band
        y = 12 + round(1.6 * math.sin(math.pi * (x - 8) / 13))
        p.dot(x, y, 'c' if x < 15 else 'b').dot(x, y + 1, 'a')
    p.box(13, 3, 5, 2, 'S').box(13, 3, 5, 1, 'W').line([(16, 2), (18, 1)], '4').star(20, 2, 2, 'c').dot(21, 4, 'R').dot(22, 1, 'R')


def ballista_turret(p):
    p.rows('''
.........WS.........
.........WS.........
.S......cWSb......v.
.WSS....cWSb....SSv.
..WWSSSScWSbSSSSSv..
....WWWWWWSSSSSv....
.......ccRRba.......
......cccRRbba......
.....ccbbbbbbaa.....
.....SkccccbbkS.....
....WS.cbRRba.Sv....
....WS.aRccRa.Sv....
...WS...aRRa...Sv...
...WS....aa....Sv...
..WS............Sv..
..WS............Sv..
.ccb............cba.
.cbba..........cbba.''', 2, 3)
    p.line([(1, 7), (11, 3), (22, 7)], 'i')                                  # its string is drawn


def chain_mines(p):
    p.line([(11, 8), (5, 15)], 'b', 2).line([(13, 8), (18, 15)], 'b', 2).line([(6, 18), (18, 18)], 'b', 2)         # one sets off the next
    p.line([(11, 8), (5, 15)], 'c').line([(13, 8), (18, 15)], 'c').star(8, 11, 2, 'c').star(16, 12, 2, 'c')
    mine = '''
...kkkk...
..kSSSvk..
.kWSRRSvk.
.kSSRRSvk.
kccbbbbbak
.kakkkkak.'''
    for x, y in ((7, 1), (1, 15), (13, 15)):
        p.rows(mine, x, y)


def forge_titan(p):
    p.rows('''
......b......b......
......S......S......
.....cccccccccc.....
.SSSkcbbbbbbbbakSSS.
SWWSkWWSSSSSSvkSSSvv
SWSSkWSSSSSSSvkSSvvv
SSSSkWkkkkkkkkkSvvvv
.SSvkWkRcRcRckvkvvv.
..kkkSkcRcRcRkvkkk..
.WSSkSkicicickvkSSv.
.WSSkSkkkkkkkkvkSvv.
.ccbkSSSSSSvvvvkcba.
cccbbkkSSSvvvkkccbba
WSSSvk.cbkkcb.kWSSSv
WSSSvk.cbk.cb.kWSSSv
SSSvvk.SSk.Sv.kSSSvv
.kkkk.ccbk.cba.kkkk.
......cbba.cbba.....''', 2, 3)                                            # a stove on two legs, and the fire in it


# ---- the weapon of each class, 30 x 30 px, for the Attack button
def sword(p):
    p.rows('''
........................kkkkkk
.......................kiiiiSk
......................kiiiWWSk
.....................kiiWWWWSk
....................kiiWWWWSSk
...................kiiWWWWSSk.
..................kiiWWWWSSk..
.................kiiWWWWSSk...
................kiiWWWWSSk....
...............kiiWWWWSSk.....
..............kiiWWWWSSk......
.............kiiWWWWSSk.......
............kiiWWWWSSk........
...kk......kiiWWWWSSk.........
..kcck....kiiWWWWSSk..........
..kcbbk..kiiWWWWSSk...........
...kcbbkkiiWWWWSSk............
....kcbbkiWWWWSSk.............
.....kcbbkWWWSSk..............
......kcbbkWSSk...............
.......kcbbkSk................
......kk3bbbk.................
.....k43kkabbk................
....k43k..kabbk...............
...k43k....kabbk..............
..k43k......kaaak.............
.kcbk........kkk..............
kcbbk.........................
kbbak.........................
.kkk..........................''', 0, 0)


def axe(p):
    p.line([(3, 26), (20, 8)], '2', 4).line([(3, 25), (20, 7)], '3', 3).line([(3, 25), (19, 7)], '4').line([(5, 26), (9, 22)], 'r', 3)
    p.poly([(12, 5), (19, 1), (26, 2), (28.5, 8), (28.5, 15), (24, 20), (20, 14), (16, 9)], 'S').poly([(12, 5), (19, 1), (26, 2), (21, 9), (16, 9)], 'W')
    p.line([(19, 1), (25, 2), (28, 7), (28, 14), (24, 19)], 'i', 2).line([(17, 6), (23, 12)], 'L', 2)          # a great axe, and frost in its runes


def daggers(p):
    for s, hi, lo in ((1, 'i', 'S'), (-1, 'W', 'S')):
        x = lambda v: 14.5 + s * (v - 14.5)
        p.poly([(x(8), 18), (x(25.5), 2), (x(24.5), 8), (x(12), 21.5)], lo).poly([(x(8), 18), (x(25.5), 2), (x(21), 8.5), (x(9.5), 19.5)], hi)
        p.line([(x(5), 16), (x(13), 24)], 'b', 2).line([(x(5), 16), (x(12), 23)], 'c').line([(x(8), 21), (x(4), 25)], 'r', 3).line([(x(8), 20), (x(4), 24)], 'R').box(int(x(3)) - 1, 25, 3, 3, 'b')


def bow(p):
    bend = [(5, 4), (12, 3), (19, 5), (24, 10), (26, 17), (25, 24)]
    p.line(bend, '2', 4).line(bend, '3', 3).line([(5, 3), (12, 2), (19, 4), (23, 9), (25, 16)], '4').line([(18, 5), (24, 11)], 'B', 4).line([(18, 4), (23, 9)], 'L', 2)
    p.line([(5, 4), (11, 18), (25, 24)], 'W')                                # drawn
    p.line([(5, 24), (22, 7)], 'S', 2).line([(5, 24), (22, 7)], 'i').poly([(28, 1), (19, 4.5), (22, 7), (24.5, 10)], 'i').poly([(28, 1), (22, 7), (24.5, 10)], 'W')
    for r in (0, 2, 4):
        p.line([(4 + r, 25 - r), (3 + r, 21 - r)], 'L').line([(4 + r, 25 - r), (8 + r, 26 - r)], 'B')


def staff(p):
    p.line([(3, 27), (18, 12)], '2', 4).line([(3, 26), (18, 11)], '3', 3).line([(3, 26), (17, 11)], '4')
    p.line([(14, 9), (13, 4), (17, 1)], 'b', 3).line([(21, 16), (26, 17), (29, 13)], 'b', 3).line([(14, 8), (13, 4), (16, 1)], 'c').line([(21, 15), (26, 16)], 'c')
    p.ball(21, 9, 6, 6, 'V').ball(20.5, 8.5, 5, 5, 'w').ball(21.6, 9.8, 4, 4, 'V').ball(19, 7, 2, 1.8, 'i').star(25, 4, 2, 'W').star(28, 9, 1, 'W')


def crossbow(p):
    p.line([(3, 26), (20, 9)], '2', 5).line([(3, 25), (20, 8)], '3', 4).line([(3, 24), (19, 8)], '4').line([(7, 27), (11, 23)], '2', 3)
    bend = [(8, 3), (14, 4), (20, 9), (25, 15), (26, 21)]
    p.line(bend, 'v', 4).line(bend, 'S', 3).line([(8, 2), (14, 3), (20, 8)], 'W').line([(8, 4), (13, 16), (26, 21)], 'i')
    p.line([(11, 18), (23, 6)], 'b', 2).poly([(28, 1), (20, 4.5), (22.5, 6.8), (24.8, 9.4)], 'c').poly([(28, 1), (22.5, 6.8), (24.8, 9.4)], 's').ball(15, 14, 2.2, 2.2, 'R').dot(14, 13, 'c')


WEAPONS = {'knight': sword, 'heavy': axe, 'daggers': daggers, 'bow': bow, 'staff': staff, 'crossbow': crossbow}
ICONS = [chain_of_dawn, dawn_shield, sanctuary_bell, wickhaven_stand, glacier_cleave, frost_quake, blizzard, avalanche, fox_step, thousand_cuts, red_fox, pack_hunt,
         pinning_shot, split_arrow, venom_bloom, starfall, chain_lightning, storm_rune, ball_lightning, tempest, bouncing_bomb, ballista_turret, chain_mines, forge_titan]


def icons(grid):
    """{id: Grid}"""
    Pen, all_ = pen(grid), {}
    for f in ICONS:
        p = Pen()
        f(p)
        all_[f.__name__.replace('_', '-')] = p.lined()
    return all_


def write(grid, save):
    """save(path, [(x, y, Grid)], w, h): the HUD's own way to write a picture (hud_art.paint)."""
    with open(out('sprites', 'fx', 'arts.json')) as f:
        moves = json.load(f)['moves']
    drawn, cell, laid, book = icons(grid), SIZE + 1, [], {}
    Big = pen(grid, 30)
    for row, (kind, accent) in enumerate(CLASSES.items()):
        m = moves[kind]
        assert len(m['arts']) == 4
        big = Big()
        WEAPONS[kind](big)
        laid.append((8 * cell, row * 31, big.lined()))
        book[kind] = {'title': m['class'], 'gauge': m['gauge']['name'], 'weapon': [8 * cell, row * 31, 30, 30], 'arts': []}
        for i, a in enumerate(m['arts']):
            g = drawn.pop(a['id'])
            laid += [(i * cell, row * cell, g), ((i + 4) * cell, row * cell, g.dyed(SPENT))]
            book[kind]['arts'].append({'id': a['id'], 'name': a['name'], 'key': str(i + 1), 'cooldown_s': a['cooldown_s'], 'aims': AIMS.get(a['id'], ''), 'at': [i * cell, row * cell, SIZE, SIZE], 'spent': [(i + 4) * cell, row * cell, SIZE, SIZE]})
    assert not drawn, f'no Art is called {list(drawn)}'
    save(out('sprites', 'extras', 'art-icons.png'), laid, 8 * cell + 30, len(CLASSES) * 31 - 1)
    with open(out('sprites', 'extras', 'art-icons.json'), 'w') as f:
        json.dump({'sheet': 'extras/art-icons.png', 'classes': book}, f, separators=(',', ':'))
    return len(laid)
