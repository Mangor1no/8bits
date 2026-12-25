"""The plan of his animations: he as a few simple shapes, one over the other from the first drawing (dim) to the last (bright), and the paths his parts travel, a dot for every drawing. Close dots are slow, far
ones fast; a good path is an arc, winds up the other way first and swings past its mark."""
from PIL import Image, ImageDraw

from lib.pen import curve
from lib.px import font

from .drawing import rope
from .poses import ACTIONS, FPS, poses
from .views import VIEWS

Z, W, H, CX, GY, SIDE = 4, 170, 120, 80, 100, VIEWS['down-side']
PATHS = [('his head', (170, 130, 255), lambda p: p.head().o), ('his left hand, the cake on it', (255, 170, 70), lambda p: p.arm(-1)[2]), ('his right hand', (90, 200, 255), lambda p: p.arm(1)[2]),
         ('the twigs of his broom', (190, 150, 110), lambda p: p.stick()[2] if p.broom else p.arm(1)[2]), ('the end of his scarf', (255, 90, 90), lambda p: rope(p)[-1])]
SHOWN = [a for a in ACTIONS if not a.startswith('mid_') or a == 'mid_shrink']                 # (his middle size does what his big one does)


def panel(action):
    ps, (_, n, beats, loop, _) = poses(action), ACTIONS[action]
    im = Image.new('RGB', (W * Z, H * Z), (22, 32, 44))
    d = ImageDraw.Draw(im, 'RGBA')

    def at(p):
        return (CX + p[0]) * Z, (GY - p[1]) * Z
    d.line([at((-70, 0)), at((70, 0))], fill=(120, 130, 150, 90), width=2)
    for i, p in enumerate(ps):
        seen = lambda *q, p=p: at(SIDE.at(*(p.k * c for c in q)))
        k = (i + 1) / n
        line = tuple(int(a + b * k) for a, b in ((80, 100), (90, 90), (130, 110)))
        h, c, f = p.hips(), p.chest(), p.head()
        d.line([seen(*h.o), seen(*c(0, 0, 16))], fill=(*line, 160), width=int(46 * p.k))
        x, y = seen(*f.o)
        r = 11 * Z * p.k * p.hk
        d.ellipse([x - r, y - r, x + r, y + r], outline=line, fill=(110, 90, 190, int(6 + 18 * k)))
        for side in (-1, 1):
            d.line([seen(*q) for q in p.arm(side)], fill=line, width=6)
            d.line([seen(*q) for q in p.leg(side)[:3]], fill=line, width=8)
        if p.broom:
            d.line([seen(*q) for q in p.stick()], fill=(*line, 200), width=4)
    for _, c, of in PATHS:
        dots = [SIDE.at(*(p.k * q for q in of(p))) for p in ps]
        if len(dots) > 2:
            d.line([at(q) for q in curve([(*q, False) for q in dots], closed=loop)], fill=(*c, 255), width=3)
        for i, q in enumerate(dots):
            x, y = at(q)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=c)
            d.text((x + 7, y - 14), str(i), fill=c, font=font(11))
    d.text((8, 6), f'{action}: {n} drawings, {round(1000 / FPS * beats)} ms each', fill=(243, 237, 224), font=font(14))
    return im


def sheet(path, cols=5):
    cells = [panel(a) for a in SHOWN]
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
