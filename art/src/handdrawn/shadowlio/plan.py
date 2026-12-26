"""The plan of Shadow Lio's animations: his body as a few simple shapes, one over the other from the first drawing (dim) to the last (bright), and the paths his parts travel, a dot for every drawing. Close dots are slow, far
ones fast; a good path is an arc, winds up the other way first and swings past its mark."""
from PIL import Image, ImageDraw

from lib.pen import curve
from lib.px import font

from .drawing import flame_at
from .poses import ACTIONS, FPS, poses
from .skeleton import BLADE, GUARD, POMMEL
from .views import VIEWS

Z, W, H, CX, GY, SIDE = 4, 190, 150, 92, 126, VIEWS['side']


def tip(p):
    return tuple(a + (GUARD + BLADE) * q for a, q in zip(p.arm(1)[2], p.way()))


PATHS = [('his head', (255, 120, 90), lambda p: p.head()(0, 0, 8)), ('his right hand', (255, 210, 90), lambda p: p.arm(1)[2]), ('the point of his sword', (170, 130, 255), tip),
         ('the black lantern', (220, 120, 255), flame_at), ('his left foot', (120, 245, 170), lambda p: p.leg(-1)[3][:3])]


def panel(action):
    ps, (_, n, beats, loop, _) = poses(action), ACTIONS[action]
    im = Image.new('RGB', (W * Z, H * Z), (28, 23, 34))
    d = ImageDraw.Draw(im, 'RGBA')

    def at(p):
        return (CX + p[0]) * Z, (GY - p[1]) * Z
    d.line([at((-CX, 0)), at((W - CX, 0))], fill=(90, 80, 100, 255), width=2)
    for i, p in enumerate(ps):
        k = (i + 1) / n
        line = tuple(int(a + b * k) for a, b in ((80, 90), (90, 110), (140, 110)))

        def seen(*q):
            return at(SIDE.at(*q))
        c, h, b = p.chest(), p.head(), p.hips()
        d.polygon([seen(*c(f, 0, z)) for f, z in ((-7, -2), (-7, 8), (-6, 17), (-3, 20), (3, 20), (6, 16), (7, 8), (7, -2))], outline=line, fill=(90, 120, 200, int(6 + 18 * k)))
        d.polygon([seen(*b(f, 0, z)) for f, z in ((-7, 0), (7, 0), (10, -26), (-14 - 12 * p.flare, -26 + 8 * p.flare))], outline=line)
        d.polygon([seen(*h(f, 0, z)) for f, z in ((-3, 0), (-8, 5), (-9, 13), (-5, 19), (3, 20), (8, 14), (7, 4), (4, -1))], outline=line)
        for s in (-1, 1):
            d.line([seen(*q) for q in p.arm(s)], fill=line, width=5)
            d.line([seen(*q) for q in p.leg(s)[:3]], fill=line, width=6)
        if 'sword' not in p.gone:
            d.line([seen(*(a + t * q for a, q in zip(p.arm(1)[2], p.way()))) for t in (-POMMEL, GUARD + BLADE)], fill=(150, 200, 255, int(50 + 150 * k)), width=4)
        d.line([seen(*p.arm(-1)[2]), seen(*flame_at(p))], fill=(220, 140, 255, int(50 + 150 * k)), width=3)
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


def sheet(path, cols=5):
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
