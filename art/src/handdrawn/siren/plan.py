"""The plan of the Siren's animations: she as a few simple lines, one over the other from the first drawing (dim) to the last (bright), and
the paths her parts travel, a dot for every drawing. Close dots are slow, far ones fast; a good path is an arc, winds up the other way
first and swings past its mark."""
from PIL import Image, ImageDraw

from lib.pen import curve
from lib.px import font

from .drawing import BACK, lock
from .poses import ACTIONS, FPS, poses
from .skeleton import SEAT, staff_of
from .views import VIEWS

Z, W, H, CX, GY, SIDE = 4, 160, 172, 80, 130, VIEWS['side']
PATHS = [('her head', (255, 210, 90), lambda p: SIDE.at(*p.head().o)), ('the top of the flag', (243, 237, 224), lambda p: SIDE.at(*staff_of(p)[1])), ('her right hand', (150, 170, 255), lambda p: SIDE.at(*p.arm(1)[2])),
         ('a lock of her hair', (120, 245, 170), lambda p: lock(SIDE, p, BACK[2], 'side')[0][-1]), ('the root of her fin', (120, 215, 255), lambda p: SIDE.at(*p.tail_at(8)[-1])), ('her hips', (225, 110, 240), lambda p: SIDE.at(*p.at))]


def panel(action):
    ps, (_, n, beats, loop, _) = poses(action), ACTIONS[action]
    im = Image.new('RGB', (W * Z, H * Z), (28, 23, 34))
    d = ImageDraw.Draw(im, 'RGBA')

    def at(p):
        return (CX + p[0]) * Z, (GY - p[1]) * Z
    d.line([at((-CX, 0)), at((W - CX, 0))], fill=(90, 80, 100, 255), width=2)
    d.polygon([at(q) for q in ((-22, -4), (-12, SEAT), (12, SEAT), (22, -4))], outline=(70, 66, 90, 255), fill=(40, 38, 58, 255))
    for i, p in enumerate(ps):
        k = (i + 1) / n
        line = tuple(int(a + b * k) for a, b in ((90, 120), (80, 90), (150, 90)))
        back = [SIDE.at(*p.body(0, 0, z)) for z in (0, 6, 13, 20)]
        d.line([at(q) for q in [SIDE.at(*q) for q in p.tail_at(12)][::-1] + back], fill=line, width=7)
        for s in (-1, 1):
            d.line([at(SIDE.at(*q)) for q in p.arm(s)], fill=line, width=4)
        if p.flag:
            d.line([at(SIDE.at(*q)) for q in staff_of(p)[:2]], fill=(200, 190, 180, int(60 + 150 * k)), width=3)
        x, z = SIDE.at(*p.head().o)
        d.ellipse([*at((x - 8, z + 9)), *at((x + 8, z - 9))], outline=(120, 220, 200, int(40 + 180 * k)), width=2)
    for _, c, of in PATHS:
        dots = [of(p) for p in ps]
        if len(dots) > 2:
            d.line([at(q) for q in curve([(*q, False) for q in dots], closed=loop)], fill=(*c, 255), width=3)
        for i, q in enumerate(dots):
            x, y = at(q)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=c)
            d.text((x + 7, y - 14), str(i), fill=c, font=font(11))
    hit = {'beat': ', the note on 3', 'slap': ', the hit on 1'}.get(action, '')
    d.text((8, 6), f'{action}: {n} drawings, {round(1000 / FPS * beats)} ms each{hit}', fill=(243, 237, 224), font=font(14))
    return im


def sheet(path, cols=4):
    cells = [panel(a) for a in ACTIONS]
    w, h = cells[0].size
    im = Image.new('RGB', (cols * (w + 6) - 6, -(-(len(cells) + 1) // cols) * (h + 6) - 6), (60, 52, 70))
    for i, c in enumerate(cells):
        im.paste(c, (i % cols * (w + 6), i // cols * (h + 6)))
    d = ImageDraw.Draw(im)                          # what the colours are, in the last cell
    x, y = (len(cells) % cols) * (w + 6) + 24, (len(cells) // cols) * (h + 6) + 40
    for i, (name, c, _) in enumerate(PATHS):
        d.ellipse([x, y + i * 34, x + 14, y + 14 + i * 34], fill=c)
        d.text((x + 26, y - 2 + i * 34), name, fill=c, font=font(16))
    im.save(path)
