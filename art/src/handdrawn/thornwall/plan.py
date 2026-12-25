"""The plan of the Thornwall Sentinel's animations: its body as a few simple shapes, one over the other from the first drawing (dim) to the last (bright), and the paths its parts travel, a dot for every
drawing. Close dots are slow, far ones fast; a good path is an arc, winds up the other way first and swings past its mark."""
from PIL import Image, ImageDraw

from lib.pen import curve
from lib.px import font

from .drawing import LONG, ROWS, horn_path
from .poses import ACTIONS, FPS, poses
from .views import VIEWS

Z, W, H, CX, GY, SIDE = 4, 200, 156, 100, 128, VIEWS['side']
PATHS = [('its right hand', (255, 214, 120), lambda p: p.arm(1)[2]), ('its left hand', (255, 150, 90), lambda p: p.arm(-1)[2]), ('its head', (190, 150, 255), lambda p: p.head()(0, 0, 4)),
         ('the nest', (120, 200, 255), lambda p: p.chest()(9, 0, 17)), ('its right foot', (120, 245, 170), lambda p: p.leg(1)[2])]


def panel(action):
    ps, (_, n, beats, loop, _) = poses(action), ACTIONS[action]
    im = Image.new('RGB', (W * Z, H * Z), (34, 26, 38))
    d = ImageDraw.Draw(im, 'RGBA')

    def at(p):
        return (CX + p[0]) * Z, (GY - p[1]) * Z
    d.line([at((-CX, 0)), at((W - CX, 0))], fill=(100, 80, 96, 255), width=2)
    for i, p in enumerate(ps):
        k = (i + 1) / n
        line = tuple(int(a + b * k) for a, b in ((90, 100), (80, 90), (120, 110)))

        def seen(*q):
            return at(SIDE.at(*q))
        c, m = p.chest(), p.head()
        d.polygon([seen(*c(f, 0, t)) for t, f, _, _ in ROWS] + [seen(*c(-b, 0, t)) for t, _, b, _ in ROWS[::-1]], outline=line, fill=(110, 90, 190, int(6 + 18 * k)))
        d.polygon([seen(*m(f, 0, z)) for f, z in ((8, 0), (8, 5), (2, 13), (-6, 8), (-8, 0), (0, -8))], outline=line, fill=(110, 90, 190, int(6 + 18 * k)))
        for side in (-1, 1):
            d.line([seen(*q) for q in p.arm(side)], fill=line, width=6)
            d.line([seen(*q) for q in p.leg(side)[:3]], fill=(*line, 160), width=6)
            d.line([seen(*q) for q, _ in horn_path(p, side)], fill=(*line, 190), width=8)
            f = p.wing(side)
            d.line([seen(*f(6, 0, -6)), seen(*f(6, 0, LONG - 6))], fill=(170, 200, 200, int(50 + 120 * k)), width=7)
    for _, c, of in PATHS:
        dots = [SIDE.at(*of(p)) for p in ps]
        if len(dots) > 2:
            d.line([at(q) for q in curve([(*q, False) for q in dots], closed=loop)], fill=(*c, 255), width=3)
        for i, q in enumerate(dots):
            x, y = at(q)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=c)
            d.text((x + 7, y - 14), str(i), fill=c, font=font(11))
    d.text((8, 6), f'{action}: {n} drawings, {round(1000 / FPS * beats)} ms each', fill=(243, 237, 224), font=font(14))
    return im


def sheet(path, cols=6):
    cells = [panel(a) for a in ACTIONS]
    w, h = cells[0].size
    im = Image.new('RGB', (cols * (w + 6) - 6, -(-(len(cells) + 1) // cols) * (h + 6) - 6), (66, 52, 62))
    for i, c in enumerate(cells):
        im.paste(c, (i % cols * (w + 6), i // cols * (h + 6)))
    d = ImageDraw.Draw(im)                          # what the colours are, in the last cell
    x, y = (len(cells) % cols) * (w + 6) + 24, (len(cells) // cols) * (h + 6) + 40
    for i, (name, c, _) in enumerate(PATHS):
        d.ellipse([x, y + i * 34, x + 14, y + 14 + i * 34], fill=c)
        d.text((x + 26, y - 2 + i * 34), name, fill=c, font=font(16))
    im.save(path)
