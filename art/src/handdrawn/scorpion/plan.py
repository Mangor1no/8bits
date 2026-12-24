"""The plan of the Sandshade Scorpion's animations: its body as a few simple shapes, one over the other from the first drawing (dim) to the last (bright), and the paths
its parts travel, a dot for every drawing. Close dots are slow, far ones fast; a good path is an arc, winds up the other way first and swings past its mark."""
from PIL import Image, ImageDraw

from lib.pen import curve
from lib.px import font

from .poses import ACTIONS, FPS, poses
from .skeleton import BACK
from .views import VIEWS

Z, W, H, CX, GY, SIDE = 4, 200, 156, 100, 118, VIEWS['side']
PATHS = [('the tip of its sting', (255, 196, 90), lambda p: p.hook()[-1]), ('its right pincer', (255, 120, 90), lambda p: p.claw(1)(24, 0, 0)), ('its left pincer', (170, 130, 255), lambda p: p.claw(-1)(24, 0, 0)),
         ('its shield', (120, 200, 255), lambda p: p.shield()(16, 0, 4)), ('its right hind foot', (120, 245, 170), lambda p: p.leg(3, 1)[2])]


def panel(action):
    ps, (_, n, beats, loop, _) = poses(action), ACTIONS[action]
    im = Image.new('RGB', (W * Z, H * Z), (34, 24, 28))
    d = ImageDraw.Draw(im, 'RGBA')

    def at(p):
        return (CX + p[0]) * Z, (GY - p[1]) * Z
    d.line([at((-CX, 0)), at((W - CX, 0))], fill=(100, 78, 80, 255), width=2)
    for i, p in enumerate(ps):
        k = (i + 1) / n
        line = tuple(int(a + b * k) for a, b in ((90, 100), (80, 90), (120, 110)))

        def seen(*q):
            return at(SIDE.at(*q))
        s, b = p.shield(), p.back()
        d.polygon([seen(*s(f, 0, z)) for f, z in ((0, 9), (10, 7), (19, 1), (19, -3), (0, -6))], outline=line, fill=(110, 90, 190, int(6 + 18 * k)))
        d.polygon([seen(*b(f, 0, z)) for f, z in ((0, 9), (-BACK * .5, 10), (-BACK, 5), (-BACK, -4), (0, -6))], outline=line, fill=(110, 90, 190, int(6 + 14 * k)))
        for side in (-1, 1):
            d.line([seen(*q) for q in p.arm(side)] + [seen(*p.claw(side)(24, 0, 0))], fill=line, width=5)
            for j in range(4):
                d.line([seen(*q) for q in p.leg(j, side)], fill=(*line, 120), width=3)
        d.line([seen(*q) for q in p.bits()[:6]], fill=(255, 170, 80, int(50 + 150 * k)), width=7)
        d.line([seen(*q) for q in p.hook()], fill=(255, 220, 140, int(50 + 150 * k)), width=5)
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
    im = Image.new('RGB', (cols * (w + 6) - 6, -(-(len(cells) + 1) // cols) * (h + 6) - 6), (66, 50, 54))
    for i, c in enumerate(cells):
        im.paste(c, (i % cols * (w + 6), i // cols * (h + 6)))
    d = ImageDraw.Draw(im)                          # what the colours are, in the last cell
    x, y = (len(cells) % cols) * (w + 6) + 24, (len(cells) // cols) * (h + 6) + 40
    for i, (name, c, _) in enumerate(PATHS):
        d.ellipse([x, y + i * 34, x + 14, y + 14 + i * 34], fill=c)
        d.text((x + 26, y - 2 + i * 34), name, fill=c, font=font(16))
    im.save(path)
