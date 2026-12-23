"""What he flings and what comes up from it, for the game (game/scripts/actors/bramblebeast.gd), drawn with the canes he wears:

    sprites/enemies/bramblebeast-quill.png     one of his thorns in flight, in 24 directions from the right, clockwise
    sprites/enemies/bramblebeast-thorns.png    a patch of brambles, three kinds (rows): it shoots up past its height, stands, and
                                               withers (five drawings at 12 a second)

    python3 -m handdrawn.bramblebeast.thorns
"""
import math

from PIL import Image

from builders.common import out
from lib.pen import Canvas, Part, compose, flat, ribbon

from .drawing import mix, strand, thorn
from .palette import DARK, PAL

TAU = 2 * math.pi
WAYS, Q = 24, 28
W, H, CX, GY, N = 30, 26, 15, 19, 12
RISE = [.5, 1.2, 1, .7, .36]
# each cane: where it comes out of the ground and where it goes in again (across, down the ground), how high and how wide
PATCHES = [[(-3, -3, 11, -3, 8, 2.8), (-11, 1, 7, 2, 12, 3.4)], [(-11, -3, 5, -2, 11, 3), (-5, 2, 11, 3, 9, 3.2)], [(-9, 2, 4, 1, 8, 3), (-7, -3, 11, -1, 14, 3.4), (3, 3, 12, 3, 6, 2.4)]]


def quill(i):
    a = TAU * i / WAYS
    ux, uz = math.cos(a), -math.sin(a)
    cv = Canvas(Q, Q, Q // 2, Q // 2)
    p = Part(cv, 'quill', edge='O')
    pts = [((k - 5.5) * 1.5 * ux, (k - 5.5) * 1.5 * uz) for k in range(12)]
    w = [2.6, 3.6, 4, 4, 3.8, 3.5, 3.1, 2.7, 2.2, 1.7, 1.2, .8]
    for k, side in ((2, 1), (4, -1)):
        thorn(p, pts[k], pts[k + 1], side, 4.6)
    strand(p, pts, w)
    p.tone(ribbon(pts[7:], [q * .8 for q in w[7:]]), '5')
    p.tone(ribbon(pts[9:], w[9:]), '6')
    return flat(compose([p.tidy(gap=0, passes=1)], DARK), PAL)


def patch(canes, rise):
    cv, parts = Canvas(W, H, CX, GY), []
    for x0, y0, x1, y1, high, wide in canes:
        p = Part(cv, 'cane', edge='O')
        pts = [(*mix((x0,), (x1,), k / N), -mix((y0,), (y1,), k / N)[0] + high * rise * (4 * k / N * (1 - k / N)) ** .7) for k in range(N + 1)]
        w = [wide * (1 - .3 * k / N) * (.7 + .3 * min(1, rise)) for k in range(N + 1)]
        for n, k in enumerate((2, 5, 8)):
            if rise > .4:
                thorn(p, pts[k], pts[k + 1], 1 if n % 2 == 0 else -1, w[k] / 2 + 3.2 * min(1, rise))
        parts.append(strand(p, pts, w).tidy(gap=0, passes=1))
    return flat(compose(parts, DARK), PAL)


if __name__ == '__main__':
    sheet = Image.new('RGBA', (Q * WAYS, Q))
    for i in range(WAYS):
        sheet.paste(quill(i), (i * Q, 0))
    sheet.save(out('sprites', 'enemies', 'bramblebeast-quill.png'))
    sheet = Image.new('RGBA', (W * len(RISE), H * len(PATCHES)))
    for r, canes in enumerate(PATCHES):
        for i, rise in enumerate(RISE):
            sheet.paste(patch(canes, rise), (i * W, r * H))
    sheet.save(out('sprites', 'enemies', 'bramblebeast-thorns.png'))
    print('wrote', out('sprites', 'enemies', 'bramblebeast-thorns.png'), 'feet at', (CX, GY))
