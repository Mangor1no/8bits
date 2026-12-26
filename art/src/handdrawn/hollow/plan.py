"""The plan of their animations: each of them as a few simple shapes, one over the other from the first drawing (dim) to the last (bright), and the paths his parts travel, a dot for every drawing. Close dots are slow, far
ones fast; a good path is an arc, winds up the other way first and swings past its mark."""
from PIL import Image, ImageDraw

from lib.pen import curve
from lib.px import font

from .drawing import level, trails
from .poses import ACTIONS, FPS, poses
from .views import VIEWS

Z, W, H, CX, GY, SIDE = 4, 148, 132, 66, 118, VIEWS['side']
PATHS = [('the fire of his Beacon', (255, 170, 80), lambda p: p.top()), ('his head', (240, 230, 210), lambda p: p.head().o), ('his left hand', (90, 200, 255), lambda p: p.arm(-1)[2]),
         ('his right foot', (150, 220, 120), lambda p: p.foot(1)[:3]), ('the hem of his robe', (170, 130, 255), lambda p: trails(p, level(p.hips(), .3), -6, 0, p.b.hem - p.b.waist, p.b.waist - p.b.hem))]


def panel(action):
    ps, (_, _, n, beats, loop, _) = poses(action), ACTIONS[action]
    im = Image.new('RGB', (W * Z, H * Z), (22, 32, 44))
    d = ImageDraw.Draw(im, 'RGBA')

    def at(p):
        return (CX + p[0]) * Z, (GY - p[1]) * Z
    d.line([at((-60, 0)), at((78, 0))], fill=(120, 130, 150, 90), width=2)
    for i, p in enumerate(ps):
        seen = lambda *q, p=p: at(SIDE.at(*q))
        k = (i + 1) / n
        line = tuple(int(a + b * k) for a, b in ((80, 100), (90, 90), (130, 110)))
        h, c, f, t = p.hips(), p.chest(), p.head(), p.rod()
        d.line([seen(*trails(p, level(h, .3), 0, 0, p.b.hem - p.b.waist, p.b.waist - p.b.hem)), seen(*h.o), seen(*c(0, 0, p.b.tall))], fill=(*line, 150), width=round(4.6 * p.b.wide))
        x, y = seen(*f.o)
        d.ellipse([x - 30, y - 34, x + 30, y + 34], outline=line, fill=(236, 226, 200, int(6 + 18 * k)))
        for side in (-1, 1):
            d.line([seen(*q) for q in p.arm(side)], fill=line, width=6)
        d.line([seen(*t(0, 0, 0)), seen(*t(0, 0, p.b.long))], fill=(*line, 220), width=5)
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


def sheet(path, cols=9):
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
    im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(path)
