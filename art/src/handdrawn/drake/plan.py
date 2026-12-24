"""The plan of the Magma Drake's animations: its body as a few simple shapes, one over the other from the first drawing (dim) to the last (bright), and the paths its parts
travel, a dot for every drawing. Close dots are slow, far ones fast; a good path is an arc, winds up the other way first and swings past its mark."""
from PIL import Image, ImageDraw

from lib.pen import curve
from lib.px import font

from .drawing import MOUNTAIN
from .poses import ACTIONS, FPS, poses
from .views import VIEWS

Z, W, H, CX, GY, SIDE = 4, 200, 156, 100, 116, VIEWS['side']
PATHS = [('its nose', (170, 130, 255), lambda p: p.head()(22, 0, 0)), ('the end of its tail', (255, 170, 90), lambda p: p.bits()[-1]), ('its back', (255, 110, 80), lambda p: p.back()(0, 0, 12)),
         ('its right forefoot', (120, 245, 170), lambda p: p.leg(1, 1)[2]), ('its right hind foot', (120, 200, 255), lambda p: p.leg(-1, 1)[2])]


def panel(action):
    ps, (_, n, beats, loop, _) = poses(action), ACTIONS[action]
    im = Image.new('RGB', (W * Z, H * Z), (34, 26, 38))
    d = ImageDraw.Draw(im, 'RGBA')

    def at(p):
        return (CX + p[0]) * Z, (GY - p[1]) * Z
    d.line([at((-CX, 0)), at((W - CX, 0))], fill=(100, 80, 96, 255), width=2)
    for i, p in enumerate(ps):
        k, u = (i + 1) / n, p.px()
        line = tuple(int(a + b * k) for a, b in ((90, 100), (80, 90), (120, 110)))

        def seen(*q):
            return at(SIDE.at(*(v * u for v in q)))
        h, c, b, m = p.hips(), p.chest(), p.back(), p.head()
        d.polygon([seen(*q) for q in (h(-12, 0, 2), h(-6, 0, 10), b(0, 0, 13), c(6, 0, 11), c(13, 0, 5), c(11, 0, -8), b(0, 0, -13), h(-6, 0, -9))], outline=line, fill=(110, 90, 190, int(6 + 18 * k)))
        d.polygon([seen(*m(f, 0, z)) for f, z in ((-6, -4), (-4, 7), (5, 10), (13, 5), (25, 3), (24, -6), (8, -8))], outline=line, fill=(110, 90, 190, int(6 + 18 * k)))
        if p.coat:
            for f, r, top, thick, on, _ in MOUNTAIN[:4]:
                g = b.turned((f, r, 3), pitch=on)
                d.line([seen(*g(0, 0, 8)), seen(*g(0, 0, top - 3))], fill=(*line, 90), width=int(thick * 6))
        d.line([seen(*q) for q in p.bits()], fill=(*line, 170), width=10)
        for pair in (-1, 1):
            d.line([seen(*q) for q in p.leg(pair, 1)[:3]], fill=line, width=6)
    for _, c, of in PATHS:
        dots = [SIDE.at(*(v * p.px() for v in of(p))) for p in ps]
        if len(dots) > 2:
            d.line([at(q) for q in curve([(*q, False) for q in dots], closed=loop)], fill=(*c, 255), width=3)
        for i, q in enumerate(dots):
            x, y = at(q)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=c)
            d.text((x + 7, y - 14), str(i), fill=c, font=font(11))
    d.text((8, 6), f'{action}: {n} drawing{"s" * (n > 1)}, {round(1000 / FPS * beats)} ms each', fill=(243, 237, 224), font=font(14))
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
