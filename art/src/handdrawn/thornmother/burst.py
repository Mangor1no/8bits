"""The thorns that burst out of the ground where she wants them (her Slam in the game): sprites/enemies/thornmother-burst.png, six
drawings at 12 a second. Up in one, too fast to be seen; past their height; they settle, stand, and sink back.

    python3 -m handdrawn.thornmother.burst
"""
import math

from PIL import Image

from builders.common import out
from lib.pen import Part, compose, curve, flat, lick, points

from .drawing import Paper, STEPS, cane, stamp
from .palette import DARK, PAL

W, H, CX, GY = 60, 52, 30, 39                       # in pixels; the rest in her units (drawing.K)
# each thorn: where it comes out (across, down the ground), the way it points, its height, its width, its curl
THORNS = [(6, 8, 80, 25, 6.4, -20), (-8, 7, 104, 23, 6.4, 24), (19, 3, 52, 20, 6, -34), (-19, 3, 128, 21, 6, 34), (0, 0, 92, 42, 8.4, -16),
          (13, -4, 64, 30, 7.4, -26), (-12, -4, 114, 32, 7.4, 28), (4, -8, 74, 17, 6, 30)]
RISE = [.62, 1.14, 1.0, .97, .66, .28]
HOLE = '-27,2! -20,5 -13,8 -4,7 3,10 11,7 19,6 28,3! 21,0 25,-4! 14,-5 6,-9 -3,-6 -12,-8 -18,-4 -26,-5! -20,0'
CLODS = [(-20, 34, 3), (-11, 46, 2), (-3, 52, 3), (8, 48, 2), (17, 40, 3), (24, 30, 2), (-27, 24, 2)]


def spike(cv, x, y, way, tall, wide, curl, up):
    a, pts = math.radians(way), [(x, y)]
    for i in range(STEPS):
        px, pz = pts[-1]
        pts.append((px + math.cos(a) * tall * up / STEPS, pz + math.sin(a) * tall * up / STEPS))
        a += math.radians(curl) / STEPS
    return cane(cv, 'thorn', (pts, [wide * (1 - i / STEPS) ** .8 + .6 for i in range(STEPS + 1)]), spikes=(.3, .55, .76), size=3.4)


def drawing(i):
    cv = Paper(W, H, CX, GY)
    hole = Part(cv, 'hole', edge=None, crease=False)
    k = (1, 1, 1, 1, .9, .7)[i]
    hole.fill([(x * k, z * k) for x, z in curve(points(HOLE))], 'a')
    hole.tone([(x * k * .74, z * k * .7) for x, z in curve(points(HOLE))], 'o')
    parts = [hole]
    if i == 0:                                          # the smear of it: the ground flung up
        blur = Part(cv, 'smear', edge=None, crease=False)
        for x, y, way, tall, wide, curl in THORNS[:7:2]:
            blur.fill(lick(x, y, way, tall * 1.25, wide * 1.5, curl), '4')
        parts.append(blur)
    parts += [spike(cv, *t, RISE[i]) for t in sorted(THORNS, key=lambda t: -t[1])]
    earth = Part(cv, 'earth', edge=None, crease=False)
    for n, (x, high, big) in enumerate(CLODS):
        t = (i + 1) / 5
        z = high * 4 * t * (1 - t) if t < 1 else 0
        if i < 4:
            stamp(earth, [['b'], ['cb', 'ba']][big - 2], x * (.6 + .6 * t), z + 1)
    glow = Part(cv, 'sparks', edge=None, crease=False)
    if 0 < i < 5:
        for x, z in ((-3, 24), (12, 12), (-14, 15)):
            stamp(glow, ['.t.', 'tut', '.t.'] if (i + x) % 2 else ['s'], x, z * RISE[i])
    return flat(compose(parts + [earth, glow], DARK), PAL)


if __name__ == '__main__':
    sheet = Image.new('RGBA', (W * len(RISE), H))
    for i in range(len(RISE)):
        sheet.paste(drawing(i), (i * W, 0))
    sheet.save(out('sprites', 'enemies', 'thornmother-burst.png'))
    print('wrote', out('sprites', 'enemies', 'thornmother-burst.png'), 'feet at', (CX, GY))
