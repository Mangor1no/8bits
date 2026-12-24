"""The plan of the Echo's animations: its body as a few simple shapes, one over the other from the first drawing (dim) to the last (bright), and the paths its parts travel, a dot
for every drawing. Close dots are slow, far ones fast; a good path is an arc, winds up the other way first and swings past its mark."""
from PIL import Image, ImageDraw

from lib.pen import curve
from lib.px import font

from .poses import ACTIONS, FPS, poses
from .skeleton import ROUND, TOP
from .views import VIEWS

Z, W, H, CX, GY, SIDE = 4, 200, 156, 100, 132, VIEWS['down-side']
PATHS = [('its right fist', (255, 170, 90), lambda p: p.arm(1)[2]), ('its left hand', (120, 245, 170), lambda p: p.arm(-1)[2]), ('its head', (170, 130, 255), lambda p: p.head().o),
         ('its chest', (255, 110, 80), lambda p: p.chest().o)]


def panel(action):
    ps, (_, n, beats, loop, _) = poses(action), ACTIONS[action]
    im = Image.new('RGB', (W * Z, H * Z), (22, 32, 44))
    d = ImageDraw.Draw(im, 'RGBA')

    def at(p):
        return (CX + p[0]) * Z, (GY - p[1]) * Z
    for z in (0, TOP):
        (a, b), (c, e) = at((-ROUND, z + ROUND / 2)), at((ROUND, z - ROUND / 2))
        d.ellipse([a, b, c, e], outline=(120, 130, 150, 255), width=2)
    for i, p in enumerate(ps):
        if 'it' in p.gone:
            continue
        k = (i + 1) / n
        line = tuple(int(a + b * k) for a, b in ((80, 100), (90, 90), (130, 110)))

        def seen(*q):
            return at(SIDE.at(*q))
        c, m = p.chest(), p.head()
        d.polygon([seen(*c(0, r, z)) for r, z in ((-24, -10), (-28, -2), (-20, 9), (0, 14), (20, 9), (28, -2), (24, -10))], outline=line, fill=(110, 90, 190, int(6 + 18 * k)))
        d.line([seen(*p.root()), seen(*c.o)], fill=(*line, 160), width=8)
        x, y = seen(*m.o)
        d.ellipse([x - 40, y - 40, x + 40, y + 40], outline=line, fill=(110, 90, 190, int(6 + 18 * k)))
        for side in (-1, 1):
            d.line([seen(*q) for q in p.arm(side)], fill=line, width=6)
    for _, c, of in PATHS:
        dots = [SIDE.at(*of(p)) for p in ps if 'it' not in p.gone]
        if len(dots) > 2:
            d.line([at(q) for q in curve([(*q, False) for q in dots], closed=loop)], fill=(*c, 255), width=3)
        for i, q in enumerate(dots):
            x, y = at(q)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=c)
            d.text((x + 7, y - 14), str(i), fill=c, font=font(11))
    d.text((8, 6), f'{action}: {n} drawings, {round(1000 / FPS * beats)} ms each', fill=(243, 237, 224), font=font(14))
    return im


def sheet(path, cols=5):
    cells = [panel(a) for a in ACTIONS]
    w, h = cells[0].size
    im = Image.new('RGB', (cols * (w + 6) - 6, -(-(len(cells) + 1) // cols) * (h + 6) - 6), (46, 58, 72))
    for i, c in enumerate(cells):
        im.paste(c, (i % cols * (w + 6), i // cols * (h + 6)))
    d = ImageDraw.Draw(im)                          # what the colours are, in the last cell
    x, y = (len(cells) % cols) * (w + 6) + 24, (len(cells) // cols) * (h + 6) + 40
    for i, (name, c, _) in enumerate(PATHS):
        d.ellipse([x, y + i * 34, x + 14, y + 14 + i * 34], fill=c)
        d.text((x + 26, y - 2 + i * 34), name, fill=c, font=font(16))
    im.save(path)
