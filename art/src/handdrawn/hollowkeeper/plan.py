"""The plan of the Hollow Keeper's animations: his body as a few simple shapes and the Night as a bar on it, one over the other from the first drawing (dim) to the last (bright), and the paths his
parts travel, a dot for every drawing. Close dots are slow, far ones fast; a good path is an arc, winds up the other way first and swings past its mark."""
from PIL import Image, ImageDraw

from lib.pen import curve
from lib.px import font

from .poses import ACTIONS, FPS, poses
from .skeleton import BLADE, GUARD, POMMEL
from .views import VIEWS

Z, W, H, CX, GY, SIDE = 4, 190, 160, 96, 136, VIEWS['side']


def tip(p):
    at, way = p.sword()
    return tuple(a + (GUARD + BLADE) * q for a, q in zip(at, way))


PATHS = [('his head', (255, 120, 90), lambda p: p.head()(0, 0, 8)), ('his right hand', (255, 210, 90), lambda p: p.arm(1)[2]), ('the point of his sword', (170, 130, 255), tip),
         ('the Night', (110, 150, 255), lambda p: p.slab().o if p.load else p.chest()(0, 0, 26)), ('his left foot', (120, 245, 170), lambda p: p.leg(-1)[3][:3])]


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
        c, h = p.chest(), p.head()
        d.polygon([seen(*c(f, 0, z)) for f, z in ((-7, -3), (-9, 8), (-9, 18), (-5, 22), (5, 22), (11, 17), (11, 8), (8, -3))], outline=line, fill=(90, 120, 200, int(6 + 18 * k)))
        d.polygon([seen(*h(f, 0, z)) for f, z in ((-3, -3), (-9, 5), (-9, 11), (-5, 18), (5, 17), (10, 10), (11, 1), (5, -3))], outline=line)
        for s in (-1, 1):
            d.line([seen(*q) for q in p.arm(s)], fill=line, width=5)
            d.line([seen(*q) for q in p.leg(s)[:3]], fill=line, width=6)
        if p.load:
            d.line([seen(*p.slab()(f, 0, 0)) for f in (10, -40)], fill=(130, 110, 220, int(50 + 150 * k)), width=9)
        at_, way = p.sword()
        d.line([seen(*(a + t * q for a, q in zip(at_, way))) for t in (-POMMEL, GUARD + BLADE)], fill=(150, 200, 255, int(50 + 150 * k)), width=4)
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
    im = Image.new('RGB', (cols * (w + 6) - 6, -(-(len(cells) + 1) // cols) * (h + 6) - 6), (60, 52, 70))
    for i, c in enumerate(cells):
        im.paste(c, (i % cols * (w + 6), i // cols * (h + 6)))
    d = ImageDraw.Draw(im)                          # what the colours are, in the last cell
    x, y = (len(cells) % cols) * (w + 6) + 24, (len(cells) // cols) * (h + 6) + 40
    for i, (name, c, _) in enumerate(PATHS):
        d.ellipse([x, y + i * 34, x + 14, y + 14 + i * 34], fill=c)
        d.text((x + 26, y - 2 + i * 34), name, fill=c, font=font(16))
    im.save(path)
