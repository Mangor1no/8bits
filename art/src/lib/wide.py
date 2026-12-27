"""The arenas lie on their side, as the screen does, and there is ground to fight on as far as the screen reaches: 640 x 304 px of it, inside a
picture of 800 x 400 that goes on past it. NOTHING STANDS AT THE SIDES, and it isn't darker there: no trees, no rocks, no fence that would say
"no further" (the user, 2026-12-27: "Don't cap the sides of the playground like that"). What there is to be seen stands behind, along the upper
edge, or lies flat on the ground; and in front of it all, at the foot, there are only low things.

The fights keep their own measures: x = 120 is the middle, as it was when the arenas were 240 wide; the ground now runs from x = -200
to 440 (the preview page's stage shows -150 to 390 of it), y from 0 to 304. A picture is drawn with its upper left corner at (X0, Y0).
"""
from PIL import Image

from builders.common import out

LEFT, RIGHT, FOOT = -200, 440, 304
BESIDE = 36                                            # px: so far past them it is still as light as on the ground: only a very wide window shows more
X0, Y0, WIDE, HIGH = -280, -48, 800, 400
NIGHT = (0x14, 0x10, 0x1A)                             # what lies outside every picture (Game's clear colour, the page's stage)
BAYER = (0, 32, 8, 40, 2, 34, 10, 42, 48, 16, 56, 24, 50, 18, 58, 26, 12, 44, 4, 36, 14, 46, 6, 38, 60, 28, 52, 20, 62, 30, 54, 22,
         3, 35, 11, 43, 1, 33, 9, 41, 51, 19, 59, 27, 49, 17, 57, 25, 15, 47, 7, 39, 13, 45, 5, 37, 63, 31, 55, 23, 61, 29, 53, 21)
TONES = (1.0, .84, .67, .5, .34, .19, .08, 0.0)         # how much of a colour is left, a step further out each
GRASS, WALL, STANDS = 128, 192, 255                    # what is seen at a place of the temple, if it isn't its floor (0)
TEMPLE_OVER = 62                                       # px: so far past its foot the temple can be seen


def lay(im, what, x, y):
    """Lays a piece with its upper left corner at (x, y), in the fights' measures; what sticks out of the picture is cut off."""
    x, y = x - X0, y - Y0
    x0, y0, x1, y1 = max(0, -x), max(0, -y), min(what.width, im.width - x), min(what.height, im.height - y)
    if x1 > x0 and y1 > y0:
        im.alpha_composite(what.crop((x0, y0, x1, y1)), (x + x0, y + y0))


def outside(x, y, side=52.0, over=44.0):
    """How far (x, y), in the fights' measures, lies out of the ground: 0 at its edge, 1 where nothing is left to be seen."""
    dx = max(LEFT - BESIDE - x, x - RIGHT - BESIDE + 1, 0) / side
    dy = max(-y, y - FOOT + 1, 0) / over
    return (dx * dx + dy * dy) ** .5


def dimmed(c, k):
    return tuple(round(n + (v - n) * k) for v, n in zip(c[:3], NIGHT))


def kept(fx, fy, side=52.0, over=44.0, first=.04, row=None):
    """How much of a colour is left at (fx, fy), in the fights' measures: all of it on the ground, less the further out. `row`: where that pixel is, if it is to be as dark as another one
    (without it one column of dots runs down all that way, as a stripe)."""
    far = outside(fx, fy, side, over)
    if far <= 0:
        return 1.0
    step = first * (len(TONES) - 1) + far * (len(TONES) - 1 - first * (len(TONES) - 1)) if far < 1 else len(TONES) - 1
    i = int(step)
    if i < len(TONES) - 1 and step - i > (BAYER[((fy if row is None else row) // 2 % 8) * 8 + fx // 2 % 8] + .5) / 64:
        i += 1
    return TONES[i]


def darker(c, fx, fy, side=52.0, over=44.0, first=.04, row=None):
    """The colour `c` as it is seen at (fx, fy): itself on the ground, darker the further out."""
    return dimmed(c, kept(fx, fy, side, over, first, row)) + tuple(c[3:])


class Temple:
    """The temple as it is painted, for a fight that floods it, freezes it or snows it in: the colour that is seen at a place, in
    the fights' measures, and whether that is its floor (0), GRASS, the back WALL or something that STANDS there."""
    def __init__(self):
        self.picture = Image.open(out('sprites', 'arena', 'temple.png')).convert('RGB')
        self._px, self._what = self.picture.load(), Image.open(out('sprites', 'arena', 'temple-what.png')).convert('L').load()

    def at(self, x, y):
        return self._px[x - X0, y - Y0]

    def bare(self, x, y):
        """The same, but as it was before the Night took its share of it: for what is recoloured first and darkened then."""
        c, k = self.at(x, y), kept(x, y, over=TEMPLE_OVER)
        return c if k == 1.0 else NIGHT if k < .02 else tuple(max(0, min(255, round(n + (v - n) / k))) for v, n in zip(c, NIGHT))

    def what(self, x, y):
        return self._what[x - X0, y - Y0] if 0 <= x - X0 < WIDE and 0 <= y - Y0 < HIGH else STANDS

    def under(self, x, y):
        """The same for water or mud: the grass lies flat between the stones, so it goes under like the floor (0)."""
        k = self.what(x, y)
        return 0 if k == GRASS else k


def into_night(im, x0=X0, y0=Y0, side=52.0, over=44.0, first=.04, keep=None):
    """Darkens what lies outside the ground, in hard steps that melt into each other by dithering (2 x 2 px blocks, so that it
    reads as a pattern and not as noise). `first`: how much of the way it has gone right at the edge. `keep(x, y)`: what stays as
    it is out there, a lamp or a window."""
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            c = px[x, y]
            if len(c) == 4 and not c[3]:
                continue
            fx, fy = x + x0, y + y0
            if not (keep and keep(fx, fy)):
                px[x, y] = darker(c, fx, fy, side, over, first)
    return im
