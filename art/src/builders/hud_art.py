"""Lio's HUD (game/scripts/ui/hud.gd and its parts), drawn here pixel by pixel, in one palette of 24 colours: warm wood, parchment and lantern gold for what is his, violet for what is the Night's. Light
comes from the upper left, every outline is plum, nothing is half transparent.

It is made for a phone held on its side: there a pixel of ours is 0.16 to 0.19 mm wide, so what a thumb has to hit needs some 40 to 47 px (44 pt, 48 dp), and a number that is read in a fight is 8 px high.

Writes
  extras/hud.png    every picture, packed, with its colours as an index
  extras/hud.json   at       where each one lies on it: x, y, w, h
                    inside   the windows in the frames, which the game fills: x, y, w, h in the frame's own pixels
                    faces    where Lio's head is in his own sheet: x, y of a window as big as the portrait's
                    colours  the palette, for what the game draws itself (a mark on the map, the ink on parchment)
  extras/art-icons.png, .json   the 24 Light Arts (art_icons)

    python3 build.py hud            (a second; no numpy)
"""
import json
import math

from PIL import Image

from builders import art_icons
from builders.common import out

INK = {'k': '#2B2230',                                                       # every outline
       'n': '#1E1926',                                                       # the dark in an empty window
       '1': '#4E3430', '2': '#7A5236', '3': '#A8743F', '4': '#DCAA66',       # wood
       'a': '#B5662A', 'b': '#F0A83C', 'c': '#FFD96A', 'i': '#FFF6DC',       # gold, and the lightest light
       'p': '#EFD9A7',                                                       # parchment
       'x': '#45202F', 'r': '#A3243A', 'R': '#E23C42', 's': '#FF8B73',       # red
       'v': '#3A2D54', 'V': '#6E50AC', 'w': '#AE8CEC', 'W': '#E0D0FF',       # the Night
       'B': '#3468B4', 'L': '#78C8FF', 'S': '#8C95B8',                       # blue, steel
       'G': '#3F7F42', 'g': '#86C850'}                                       # green
NAMES = {'k': 'line', '3': 'brown', 'c': 'light', 'i': 'cream', 'w': 'lilac'}          # those the game asks for

PICTURES = {
    'heart': '''
.kkk.kkk.
kRRRkRRRk
kRssRRRRk
kRsRRRRrk
kRRRRRRrk
.kRRRRrk.
..kRRrk..
...krk...
....k....''',
    'heart-low': '''
.kkk.kkk.
ksssksssk
ksiisssRk
ksissssRk
kssssssRk
.kssssRk.
..kssRk..
...kRk...
....k....''',
    'coin': '''
..kkkkk..
.kcccbbk.
kcicccbbk
kciabbbak
kccabbaak
kcbabbaak
kbbaaabak
.kbbbaak.
..kkkkk..''',
    'boot': '''
.....kkkkk.
.kk..kLLBk.
kiWk.kLLBk.
kWiWkkLLBk.
.kWiWkLLBk.
..kWWkLLBkk
...kkLLLLLk
....kBBBBBk
....kkkkkkk''',
    # the camp's fire: three drawings of each, warm and the Night's
    'warm-0': '''
....k....
...kbk...
...kbbk..
..kbbbk..
.kbbbbbk.
.kbbcbbk.
kbbccbbak
kbcccccbk
kbcciccbk
kbciiicak
.kbciibk.
..kkkkk..''',
    'warm-1': '''
.....k...
....kbk..
...kbbk..
..kbbbk..
..kbbbbk.
.kbbcbbk.
kbbcccbak
kbccccbbk
kbcciccbk
kbciiicak
.kbiicbk.
..kkkkk..''',
    'warm-2': '''
...k.....
..kbk....
..kbbk...
..kbbbk..
.kbbbbk..
.kbbcbbk.
kabcccbbk
kbbccccbk
kbcciccbk
kaciiicbk
.kbciibk.
..kkkkk..''',
    # an Art that can be called back
    'call': '''
....kk.......
...kck.......
..kcckkkkk...
.kciiiccccbk.
kciccccccccbk
.kcccbbbbccbk
..kcckkkkkcbk
...kck..kcbbk
....kk.kcbbk.
.......kbbk..
........kk...''',
    # on the small map
    'mark-lio': '''
...k...
..kik..
.kiiik.
kiicciik
.kiiik.
..kik..
...k...''',
    'mark-post': '''
.kkk.
kcick
kiiik
kbcbk
.kkk.''',
    'mark-lair': '''
.kkkkk.
kiiiiik
kikikik
kiiiiik
.kikik.
..kkk..''',
    # what the two keys open: his bag, and everybody in the game
    'bag': '''
....kkkkkkkkk....
...ksRRcRRRcRk...
...kRRrcRRrcrk...
..kkkkkkkkkkkkk..
.k4444444433333k.
.k4443333333332k.
kk4333333333332kk
k3k33333333332k2k
k3kkkk33333kkkk2k
k3k33kkkkkkk22k2k
k3k3333kck3322k2k
k3k3333kbk3322k2k
k2k3333kkk3322k1k
k2k33333333322k1k
kkk33333333222kkk
..k22222222221k..
...kkkkkkkkkkk...''',
    'cast': '''
....kkkkkk.......
..kkVwwwVVkk.....
.kVwwVVVVVVvk....
.kwVVVVVVVVVvk...
kVVVVVVVkkkkkkk..
kVWWVVkk2222222k.
kVWWVk223333322k.
kVVVVk233pppp322k
kVVVVk23pppppp32k
kvVVVk3pkppkpp32k
kvVVVkppkppkpppk.
.kvVVkspppppspik.
.kvvVVkpppppppk..
..kkvvVkkppppkk..
....kkkrRRRRRRRk.
.....krRRRRRRRRRk
.....kkkkkkkkkkkk''',
    # the things one finds, as they look in the bag
    'thing-0': '''
....kkkk....
....k43k....
....kkkk....
....kWSk....
...kWnnSk...
..kWnnnnSk..
.kWnnnnnnSk.
.kWRRRRRRSk.
.kSRiRRRrSk.
.kSRRRRrrSk.
..kSSSSSSk..
...kkkkkk...''',
    'thing-3': '''
......kkkk..
.....ksRRRk.
....kssRRRrk
....ksRRRRrk
....kRRRRRrk
.kkkkRRRRrrk
ksRRRkRRrrk.
kssRRrkrrk..
kRRRRrrkk...
kRRRrrk.....
.krrrk......
..kkk.......''',
    'thing-4': '''
............
.kkkkkkkk...
kLLWWLLLLk..
kBLLLLLLBkk.
kBBBBBBBBBk.
kBBBBBBBkkkk
kBBvBBBBkLWk
kBvvBBBBkLLk
.kvvvBBkLLBk
..kkkvvvkBBk
.....kkkkkk.
............''',
    'thing-5': '''
...kkkkkk...
.kkbbccbbkk.
kbbcciccbbbk
kbccbbbbccak
kabbaaaabbak
.kkaakkaakk.
...kkbbkk...
....kbak....
....kbak....
...kkbaak...
...kaaaak...
....kkkk....''',
    'thing-6': '''
.....kk.....
.....kik....
....kiick...
....kicck...
...kiccbk...
...kiccbbk..
..kkccbbak..
.kckcbbbakk.
.kcbkbbaabk.
kcbbkbbakbak
kbbaakaakaak
.kkkkkkkkkk.''',
    # the boot of his Step
    'step': '''
..............kkkkkkk.....
..............kLLLLBk.....
..kkkkk.......kWWLLBk.....
.kiiWWWkk.....kLLLLBk.....
kiiiiiWWWkk...kLLLLBk.....
kWWiiiiiWWWk..kLLLLBk.....
.kkWWiiiiiWWk.kLLLLBk.....
..kiSWWiiiiWWkLLLLLBk.....
..kWiiSWWiiiWkLLLLLBk.....
...kSWiiSWWWWkLLLLLBk.....
....kkSWWWSSSkLLLLLLBk....
......kkSWWWkkLLLLLLLLkk..
........kkkkkLLLLLLLLLLLk.
.......kLLLLLLLLLLLLLLLLBk
.......kLLLLLLLLLLLLLLLBBk
.......kBBBBBBBBBBBBBBBBBk
.......k22222222222222222k
........kkkkkkkkkkkkkkkkk.'''}
DIGITS = ['.###. ##.## ##.## ##.## ##.## ##.## ##.## .###.', '.##. ###. .##. .##. .##. .##. .##. ####', '.###. ##.## ...## ..##. .##.. ##... ##... #####', '.###. ##.## ...## ..##. ...## ...## ##.## .###.',
          '...## ..### .#### ##.## ##.## ##### ...## ...##', '##### ##... ##... ####. ...## ...## ##.## .###.', '.###. ##... ##... ####. ##.## ##.## ##.## .###.', '##### ...## ...## ..##. ..##. .##.. .##.. .##..',
          '.###. ##.## ##.## .###. ##.## ##.## ##.## .###.', '.###. ##.## ##.## ##.## .#### ...## ...## .###.']
POTIONS = {'thing-1': {'R': 'b', 'r': 'a'}, 'thing-2': {'R': 'L', 'r': 'B'}}                                    # the same flask, with something else in it
NIGHT = {'b': 'V', 'c': 'w', 'i': 'W', 'a': 'v'}                              # a fire of the Night, and its pearl
SPENT = {**{c: 'v' for c in 'LBWiS'}, '2': '1'}                               # a step that is used up

# the sky over the map: 13 x 13 px in a ring
SUN = '''
......c......
..c.......c..
.............
.....ccc.....
....ciicc....
...ciicccb...
c..ciccccb..c
...ccccccb...
....ccccb....
.....bbb.....
..c.......c..
......c......'''
LOW = '''



.....iii.....
....iiccc....
...iiccccc...
..ciccccccc..
VVVVVVVVVVVVV
VVcVcccVcVVVV
vvVVVcVVVvvvv
vvvvvvvvvvvvv
vvvvvvvvvvvvv
vvvvvvvvvvvvv'''
MOON = '''

.....iii..W..
....iic......
...iic.......
...iic....W..
...iic.......
...iiic..i...
....iiiii....
..W..ccc.....
.........W...'''
PEEP = {'day': '''
.......ccc...
......ciicc..
......cicccb.
......ccccb..''', 'afternoon': '''
.......iii...
......iiccc..
......icccc..
......ccccc..''', 'night': '''
.......iic...
......iic....
......iic..i.
......iiiii..'''}
CLOUD = '''


....iii......
...iiiii.ii..
.iiiiiiiiiii.
iiiiiiiiiiiWi
WWiiWWiiiWWWW
.WWWWWWWWWWW.'''
FALLS = {'rain': '''








..L..L..L..L.
.L..L..L..L..
....L..L..L..
...L..L..L...''', 'snow': '''








..i...i...i..
....i...i....
...i..i...i..
.....i..i....''', 'storm': '''






.....ccc.....
....ccc......
...icccc.....
.....cc......
....cc.......
....c........'''}
MIST = '''

..WWWWWW.....
.............
iiiiiiiiiii..
....WWWWWWWWW
.............
WWWWWWWWW....
..iiiiiiiiiii
.............
..WWWWWWWW...
....iiiii....'''


class Grid:
    """A picture of the letters of INK; '.' is nothing."""

    def __init__(self, w, h, c='.'):
        self.w, self.h = w, h
        self.px = [[c] * w for _ in range(h)]

    @classmethod
    def of(cls, text):
        rows = text[1:].split('\n')
        g = cls(max(map(len, rows)), len(rows))
        for y, row in enumerate(rows):
            g.px[y][:len(row)] = row
        return g

    def dot(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c
        return self

    def box(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.dot(i, j, c)
        return self

    def put(self, g, x, y):
        for j, row in enumerate(g.px):
            for i, c in enumerate(row):
                if c != '.':
                    self.dot(x + i, y + j, c)
        return self

    def dyed(self, by):
        g = Grid(self.w, self.h)
        g.px = [[by.get(c, c) for c in row] for row in self.px]
        return g

    def turned(self, over=False):
        g = Grid(self.w, self.h)
        g.px = [row[:] for row in self.px[::-1]] if over else [row[::-1] for row in self.px]
        return g


def board(w, h, rings, fill, cut=2):
    """A frame with its corners cut, ring by ring from outside: each (lit from the upper left, in the shade); then what is in it."""
    g = Grid(w, h)
    for y in range(h):
        for x in range(w):
            l, t, r, b = x, y, w - 1 - x, h - 1 - y
            d = min(l, t, r, b, l + t - cut, r + t - cut, l + b - cut, r + b - cut)
            if d >= 0:
                lit = min(l, t) < min(r, b) or min(l, t) == min(r, b) and t < b
                g.px[y][x] = rings[d][0 if lit else 1] if d < len(rings) else fill
    return g


def disc(d, rings, fill):
    """The same for a round one."""
    g = Grid(d, d)
    m = (d - 1) / 2.0
    for y in range(d):
        for x in range(d):
            n = int(d / 2.0 - ((x - m) ** 2 + (y - m) ** 2) ** 0.5 + 1.0) - 1
            if n >= 0:
                g.px[y][x] = rings[n][0 if x + y < d - 1 else 1] if n < len(rings) else fill(x, y)
    return g


def stud(g, x, y):
    """A nail of brass."""
    g.dot(x, y, 'i').dot(x + 1, y, 'c').dot(x, y + 1, 'b').dot(x + 1, y + 1, 'a')


WOOD = [('k', 'k'), ('4', '2'), ('3', '2'), ('k', 'k')]


def portrait():
    """A window in a wooden frame, dusk behind it; Lio himself comes from his own sheet."""
    g = board(30, 30, WOOD, 'v', 3)
    for y in range(4, 26):
        for x in range(4, 26):
            if g.px[y][x] == 'v' and ((x - 14.5) ** 2 + (y - 16.5) ** 2) ** 0.5 < (9.4 if (x + y) % 2 else 11.2):
                g.px[y][x] = 'V'                                             # some light round his head
    for x, y in ((3, 3), (25, 3), (3, 25), (25, 25)):
        stud(g, x, y)
    return g


def strip():
    """His health, and under it the light he has gathered on the way to the next level, in one piece of wood."""
    g = Grid(86, 16)
    g.put(board(78, 7, [('k', 'k'), ('k', '2')], 'n', 1), 0, 9)
    g.put(board(86, 11, [('k', 'k'), ('4', '3')], 'x', 2), 0, 0)
    g.box(0, 2, 15, 7, '3').box(0, 2, 15, 1, '4').box(0, 8, 15, 1, '2')
    g.box(15, 2, 1, 7, 'k').box(80, 2, 1, 7, 'k').box(81, 2, 3, 7, '3')
    stud(g, 81, 4)
    return g


def key():
    """One of the two wide keys under the map."""
    g = board(43, 24, WOOD, 'v', 3)
    g.box(4, 19, 35, 1, 'n')
    for x, y in ((3, 3), (38, 3), (3, 19), (38, 19)):
        stud(g, x, y)
    return g


def small_map():
    g = board(90, 46, WOOD, 'G', 3)
    for i in range(12, 82, 13):                                              # the grain of the wood
        g.box(i, 2, 2 + i % 2, 1, '2')
    for x, y in ((85, 3), (3, 39), (85, 39)):
        stud(g, x, y)
    return g


def ribbon(w=90, h=13):
    """A strip of parchment with swallow's tails: the place he is in."""
    g = Grid(w, h)
    m = h // 2
    for y in range(h):
        for x in range(w):
            edge = min(x, w - 1 - x) - max(0, 3 - abs(y - m))
            if edge >= 0:
                g.px[y][x] = 'k' if y in (0, h - 1) or edge == 0 else 'i' if y == 1 else '4' if y == h - 2 or edge == 1 else 'p'
    return g


def sky(time, weather):
    """What the sky is like, in a ring of gold: the sun, high or low, or the moon, and what falls."""
    dull = weather in FALLS
    ground = {'day': 'S' if dull else 'L', 'afternoon': 's', 'night': 'v'}[time]
    g = disc(17, [('k', 'k'), ('c', 'a')], lambda x, y: ground)
    inside = {(x, y) for y in range(17) for x in range(17) if g.px[y][x] == ground}

    def lay(text, by=()):
        for y, row in enumerate(Grid.of(text).px):
            for x, c in enumerate(row):
                if c != '.' and (x + 2, y + 2) in inside:
                    g.px[y + 2][x + 2] = dict(by).get(c, c)
    if dull:
        lay(PEEP[time])
        dark = {'i': 'V', 'W': 'v'} if time == 'day' else {'i': 'S', 'W': 'V'}
        lay(CLOUD, dark if weather == 'storm' else {'i': 'W', 'W': 'S'} if time == 'night' else ())
        lay(FALLS[weather], {'L': 'L' if time == 'night' else 'B'})
    else:
        lay({'day': SUN, 'afternoon': LOW, 'night': MOON}[time])
        if weather == 'fog':
            lay(MIST)
    return g


def boss():
    """The Night's own: violet, with a claw at either end."""
    claw = Grid.of('''
.......kk.....
.....kkwVk....
....kwwVk.....
...kwVVk......
..kwVVk.......
.kwVVk..kkkkkk
.kwVVkkkwwwwww
kwVVVVVkkkkkkk
kwVRsVVkxxxxxx
kwVRRVVkxxxxxx
kVVrRVVkxxxxxx
kVVVVVVkxxxxxx
kvVVVVVkxxxxxx
.kvVVVkkxxxxxx
.kvVVkkkVVVVVV
..kvVvk.kkkkkk
...kvvvk......
....kvvvk.....
.....kkvvk....
.......kk.....''')
    g = Grid(224, 20)
    for y, c in [(5, 'k'), (6, 'w'), (7, 'k')] + [(y, 'x') for y in range(8, 14)] + [(14, 'V'), (15, 'k')]:
        g.box(12, y, 200, 1, c)
    return g.put(claw, 0, 0).put(claw.turned(), 224 - claw.w, 0)


def scroll():
    """A title's parchment between two rollers: the left one (the other is the same, turned), and a piece of the parchment, to be repeated."""
    end = Grid.of('\n..kkkk..\n..kcbk..\n.kkkkkk.\n' + '.k4332k.\n' * 15 + '.kkkkkk.\n..kbak..\n..kkkk..')
    sheet = Grid(16, 21)
    for y, c in [(2, 'k'), (3, 'i')] + [(y, 'p') for y in range(4, 17)] + [(17, '4'), (18, 'k')]:
        sheet.box(0, y, 16, 1, c)
    return end, sheet


def hollow(g, rim):
    """The dark along its upper edge."""
    m = g.w // 2
    for y in range(g.h):
        for x in range(g.w):
            if g.px[y][x] == 'v' and ((x - m) ** 2 + (y - m - 2) ** 2) ** 0.5 > m - rim:
                g.px[y][x] = 'n'
    return g


def button(d, icon=None, down=False):
    """For the thumb: a hollow in a ring of wood, and what it does in it. Pressed, it is lit, and the picture sinks in."""
    g = disc(d, [('k', 'k'), ('4', '3'), ('3', '2'), ('3', '2'), ('k', 'k')], lambda x, y: 'V' if down else 'v')
    m = d // 2
    hollow(g, 5)
    for x, y in ((m, 1), (m, d - 3), (1, m), (d - 3, m)):
        stud(g, x, y)
    return g.put(icon, m - icon.w // 2, m - icon.h // 2 + int(down)) if icon else g


def art_button(tones, state):
    """Round, for a thumb: the ring of wood, and in it one in the colour of his class."""
    rings = [('k', 'k'), ('4', '3'), ('3', '2'), (tones[1], tones[2]), ('k', 'k')] if state != 'spent' else [('k', 'k'), ('3', '2'), ('2', '1'), ('1', '1'), ('k', 'k')]
    return hollow(disc(41, rings, lambda x, y: {'ready': 'v', 'down': 'V', 'spent': 'n'}[state]), 5)


def art_tile(tones, state):
    """Square and smaller, beside the keys 1 to 4: what is in it is as big as an icon."""
    return board(30, 30, [('k', 'k'), ('4', '2'), (tones[1], tones[2])] if state != 'spent' else [('k', 'k'), ('3', '1'), ('1', '1')], 'n' if state == 'spent' else 'v', 2)


def pip(tones):
    """One of the three of his gauge; without tones only its setting, in brass, that waits for the stone."""
    if not tones:
        return Grid.of('''
.....k.....
....k4k....
...k4n3k...
..k4nnn3k..
.k4nnnnn2k.
k4nnnnnnn2k
.k3nnnnn2k.
..k3nnn2k..
...k3n2k...
....k2k....
.....k.....''')
    t = tones
    return Grid.of('''
.....k.....
....kxk....
...kxxyk...
..kxixyyk..
.kxixyyyyk.
kxxxyyyyzzk
.kyyyyyzzk.
..kyyyzzk..
...kyzzk...
....kzk....
.....k.....''').dyed({'x': t[0], 'y': t[1], 'z': t[2], 'i': 'i'})


def rays(d, turn, square=0):
    """Light that breaks out round a button: the next Art is Surged. Two pictures, and it flickers."""
    g = Grid(d, d)
    m = d / 2.0
    for y in range(d):
        for x in range(d):
            dx, dy = x + 0.5 - m, y + 0.5 - m
            far = max(abs(dx), abs(dy)) - square if square else (dx * dx + dy * dy) ** 0.5 - (m - 6)
            along = (((dx if abs(dy) > abs(dx) else dy) + 60) / 6.0 if square else math.degrees(math.atan2(dy, dx)) / 30.0) + turn / 2.0          # a ray every 6 px, or twelve in the round
            side = abs(along % 1.0 - 0.5) * (6.0 if square else 2 * math.pi * (m - 4) / 12)
            long = 5.0 if int(along // 1) % 2 else 4.0
            if 0 <= far < long and side < 2.4 * (1.0 - far / long) + 0.3:
                g.px[y][x] = 'i' if side < 0.9 else 'c'
    for y in range(d):
        for x in range(d):
            if g.px[y][x] == '.' and any(0 <= x + a < d and 0 <= y + b < d and g.px[y + b][x + a] in 'ic' for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                g.px[y][x] = '#'
    return g.dyed({'#': 'k'})


def stick():
    """Where the other thumb rests, and the knob under it."""
    d = 65
    ring = disc(d, [('k', 'k'), ('4', '3'), ('3', '2'), ('3', '2'), ('k', 'k')], lambda x, y: '.')
    up = Grid.of('''
....k....
...kck...
..kccbk..
.kcccbbk.
kcccbbbak
kkkkkkkkk''')
    side = Grid(up.h, up.w)
    side.px = [[up.px[y][x] for y in range(up.h)] for x in range(up.w)]
    ring.put(up, 28, 7).put(up.turned(True), 28, d - 7 - up.h).put(side, 7, 28).put(side.turned(), d - 7 - up.h, 28)
    knob = disc(27, [('k', 'k'), ('4', '2'), ('3', '2'), ('k', 'k')], lambda x, y: '3' if x + y < 29 else '2')
    return ring, knob.put(Grid.of('''
.....k.....
....kck....
....kck....
...kccbk...
.kkcciibkk.
kccciiibbbk
.kkcciibkk.
...kcbbk...
....kbk....
....kbk....
.....k.....'''), 8, 8)


def digit(rows, light, low):
    """A number's sign with its line, a little darker in its lower part."""
    rows = rows.split(' ')
    g = Grid(len(rows[0]) + 2, len(rows) + 2)
    on = [(x + 1, y + 1) for y, row in enumerate(rows) for x, c in enumerate(row) if c == '#']
    for x, y in on:
        g.box(x - 1, y - 1, 3, 3, 'k')
    for x, y in on:
        g.dot(x, y, light if y < 6 else low)
    return g


def bar(w, rows):
    g = Grid(w, len(rows))
    for y, c in enumerate(rows):
        g.box(0, y, w, 1, c)
    return g


def faces():
    """Where his head is in his own sheet, well and hurt: the first drawing of each (Hero.ACTIONS), seen from the front."""
    with Image.open(out('sprites', 'hero', 'full', 'male-wick.png')) as im:
        sheet = im.convert('RGBA').getchannel('A')
    at = {}
    for name, block in (('well', 0), ('hurt', 4)):
        y0 = block * 8 * 56
        cell = sheet.crop((0, y0, 64, y0 + 56))
        top = cell.getbbox()[1]
        hair = cell.crop((0, top + 2, 64, top + 10)).getbbox()
        at[name] = [(hair[0] + hair[2]) // 2 - 11, y0 + top - 2]
    return at


def build():
    g = {n: Grid.of(t) for n, t in PICTURES.items()}
    step = g.pop('step')
    for n, by in POTIONS.items():
        g[n] = g['thing-0'].dyed(by)
    g['thing-7'] = g['thing-6'].dyed(NIGHT)
    for i in range(3):
        g[f'dusk-{i}'] = g[f'warm-{i}'].dyed(NIGHT)
    g['boot-spent'] = g['boot'].dyed(SPENT)
    for n, rows in enumerate(DIGITS):
        g[f'white-{n}'] = digit(rows, 'i', 'W')
        g[f'gold-{n}'] = digit(rows, 'c', 'b')
    g.update({'portrait': portrait(), 'strip': strip(), 'level': board(21, 13, [('k', 'k'), ('c', 'a')], 'v', 2), 'key': key(), 'frame': small_map(), 'ribbon': ribbon(),
              'embers': board(84, 8, [('k', 'k'), ('3', '2')], 'n', 1), 'boss': boss()})
    for t in ('day', 'afternoon', 'night'):
        for w in ('clear', 'rain', 'snow', 'fog', 'storm'):
            g[f'sky-{t}-{w}'] = sky(t, w)
    g['scroll-end'], g['scroll'] = scroll()
    g['stick'], g['knob'] = stick()
    g['attack'], g['attack-down'] = button(61), button(61, None, True)                 # (the weapon of his class comes on it: art_icons)
    g['step'], g['step-down'], g['step-spent'] = button(43, step), button(43, step, True), button(43, step.dyed(SPENT))
    # the Light Arts: a button for a thumb and one beside a key, for each class
    for kind, tones in art_icons.CLASSES.items():
        g[f'art-{kind}'], g[f'art-{kind}-down'], g[f'tile-{kind}'], g[f'pip-{kind}'] = art_button(tones, 'ready'), art_button(tones, 'down'), art_tile(tones, 'ready'), pip(tones)
    g['art-spent'], g['tile-spent'], g['pip-spent'], g['pip-full'] = art_button('', 'spent'), art_tile('', 'spent'), pip(''), pip('iic')
    g['art-flash'], g['tile-flash'] = disc(41, [('k', 'k'), ('c', 'c'), ('i', 'i')], lambda x, y: 'i'), board(30, 30, [('k', 'k'), ('c', 'c')], 'i', 2)
    for i in range(2):
        g[f'art-surge-{i}'], g[f'tile-surge-{i}'] = rays(53, i), rays(42, i, 15)
    # what fills the windows; the game cuts each to its length
    for n, rows in {'hp': 'sRRRRrr', 'hp-low': 'issssRR', 'hp-lost': 'iiiippp', 'hp-hit': 'iiiiiii', 'hp-heal': 'igggGGG'}.items():
        g[n] = bar(64, rows)
    for n, rows in {'boss-hp': 'sRRRrr', 'boss-lost': 'iiiipp', 'boss-hit': 'iiiiii'}.items():
        g[n] = bar(200, rows)
    g['xp'], g['warm'], g['dusk'] = bar(74, 'cbb'), bar(80, 'ccbb'), bar(80, 'wwVV')
    pack(g, {'portrait': [4, 4, 22, 22], 'hp': [16, 2, 64, 7], 'xp': [2, 11, 74, 3], 'frame': [4, 4, 82, 38], 'embers': [2, 2, 80, 4], 'boss': [12, 8, 200, 6]})
    print(f'  art-icons: {art_icons.write(Grid, paint)} pictures')


def pack(pictures, inside, wide=272):
    """On shelves, the highest first; one clear pixel between them."""
    at, x, y, shelf = {}, 0, 0, 0
    for n, g in sorted(pictures.items(), key=lambda q: (-q[1].h, -q[1].w, q[0])):
        if x + g.w > wide:
            x, y, shelf = 0, y + shelf + 1, 0
        at[n] = [x, y, g.w, g.h]
        x += g.w + 1
        shelf = max(shelf, g.h)
    paint(out('sprites', 'extras', 'hud.png'), [(*at[n][:2], g) for n, g in pictures.items()], wide, y + shelf)
    with open(out('sprites', 'extras', 'hud.json'), 'w') as f:
        json.dump({'sheet': 'extras/hud.png', 'at': at, 'inside': inside, 'faces': faces(), 'colours': {v: INK[c] for c, v in NAMES.items()}}, f, separators=(',', ':'))
    print(f'  hud: {len(pictures)} pictures on {wide} x {y + shelf} px, {len(INK)} colours')


def paint(path, laid, w, h):
    """An indexed picture with these on it: x, y, Grid."""
    letters = list(INK)
    im = Image.new('P', (w, h), 0)
    im.putpalette([0, 0, 0] + [int(INK[c][i:i + 2], 16) for c in letters for i in (1, 3, 5)])
    for x, y, g in laid:
        for j, row in enumerate(g.px):
            for i, c in enumerate(row):
                if c != '.':
                    im.putpixel((x + i, y + j), letters.index(c) + 1)
    im.save(path, optimize=True, transparency=0)
