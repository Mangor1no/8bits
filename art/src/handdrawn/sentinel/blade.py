"""His blade's shadow, thrown (on the preview page: "Shade Blade"). It whirls flat over the ground, as long as the sword in his fist. From art/src:

    python3 -m handdrawn.sentinel.blade      writes art/sprites/enemies/sentinel-blade.png: 84 x 60, its middle at (42, 30), 4 drawings, one turn
"""
import math

from PIL import Image

from builders.common import out

from .drawing import BLADE, GUARD, NOTCH, POMMEL
from .palette import PAL

W, H, MIDDLE = 84, 60, (42, 30)
FLAT = .62                                          # the ground lies so flat
BEHIND = 9.0                                        # px along it from his fist to the middle it whirls round
SWEEP = math.radians(104)                           # so far back one sees where its point has been


def drawing(i):
    a = math.radians(24 + 90 * i)
    c, s = math.cos(a), math.sin(a)
    tip, end, guard = GUARD + BLADE - BEHIND, -POMMEL - BEHIND, GUARD - BEHIND
    px = {}
    for y in range(-MIDDLE[1], H - MIDDLE[1]):
        for x in range(-MIDDLE[0], W - MIDDLE[0]):
            gx, gy = x + .5, (y + .5) / FLAT
            t, side = gx * c + gy * s, -gx * s + gy * c
            r, back = math.hypot(gx, gy), (a - math.atan2(gy, gx)) % math.tau
            for far, much in ((tip, .56), (-end, .3)):   # where its point has been, and its pommel, on the other side
                late = back if far == tip else (back - math.pi) % math.tau
                u = 1 - late / SWEEP
                if u > .09 and far * (1 - much * u ** 1.5) < r <= far:
                    px[x, y] = '5' if u > .72 and r > far * .93 else '4' if u > .45 and r > far * (1 - much * .45 * u) else '3' if u > .22 else '2'
            thick = 3.5 if t < tip - 9 else 3.5 * (tip - t) / 9
            if guard < t < tip and abs(side) < max(thick, .4):
                if any(abs(t - guard - n) + abs(side - 3.5 * q) * .9 < 2.0 for n, q in NOTCH):
                    continue                        # it is as notched as the sword is
                up = side * (-1 if c > 0 else 1)     # its edge towards the light
                px[x, y] = 'W' if up > 1.5 else '5' if up > -.4 else '4'
            elif abs(t - guard) <= 1.9 and abs(side) < 8.4:
                px[x, y] = '5' if t > guard else '3'
            elif end < t <= guard and abs(side) < 1.9:
                px[x, y] = '2' if math.floor(t) % 3 == 0 else '3'
            elif math.hypot(t - end, side) < 2.9:
                px[x, y] = '4'
    im = Image.new('RGBA', (W, H))
    for (x, y), ch in px.items():
        im.putpixel((x + MIDDLE[0], y + MIDDLE[1]), (*PAL[ch], 255))
        for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + u, y + v) not in px:
                im.putpixel((x + u + MIDDLE[0], y + v + MIDDLE[1]), (*PAL['1'], 255))
    return im


if __name__ == '__main__':
    sheet = Image.new('RGBA', (4 * W, H))
    for n in range(4):
        sheet.paste(drawing(n), (n * W, 0))
    path = out('sprites', 'enemies', 'sentinel-blade.png')
    sheet.save(path, optimize=True)
    print('wrote', path, sheet.size)
