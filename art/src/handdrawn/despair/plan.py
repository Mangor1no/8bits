"""The plan of their animations: the two of them as a few simple shapes, one over the other from the first drawing (dim) to the last (bright), and the paths their parts travel, a dot for every
drawing. Close dots are slow, far ones fast; a good path is an arc, winds up the other way first and swings past its mark."""
from PIL import Image, ImageDraw

from lib.pen import curve
from lib.px import font

from .poses import ACTIONS, FPS, poses
from .views import VIEWS

Z, W, H, CX, GY, SIDE = 4, 150, 116, 74, 94, VIEWS['down-side']
PATHS = [('her head', (170, 130, 255), lambda p: p.head().o), ('her left hand', (120, 245, 170), lambda p: p.arm(-1)[2]), ('her right hand', (90, 200, 255), lambda p: p.arm(1)[2]),
         ('the end of her scarf', (255, 110, 80), lambda p: tuple(a + 14 * b for a, b in zip(p.chest()(-5.6, -3.2, 12), (p.stream[0], p.stream[1], p.stream[2])))), ('little Mae', (255, 200, 90), lambda p: p.mae_head().o)]


def panel(action):
    ps, (_, n, beats, loop, _) = poses(action), ACTIONS[action]
    im = Image.new('RGB', (W * Z, H * Z), (22, 32, 44))
    d = ImageDraw.Draw(im, 'RGBA')

    def at(p):
        return (CX + p[0]) * Z, (GY - p[1]) * Z

    def seen(*q):
        return at(SIDE.at(*q))
    d.line([at((-60, 0)), at((60, 0))], fill=(120, 130, 150, 90), width=2)
    for i, p in enumerate(ps):
        if p.sink > 60:
            continue
        k = (i + 1) / n
        line = tuple(int(a + b * k) for a, b in ((80, 100), (90, 90), (130, 110)))
        h, c, m, g = p.hips(), p.chest(), p.mae(), p.ground()
        foot = g(p.at[0] * .35 + p.sway[0], p.at[1] * .35 + p.sway[1], 0)
        d.polygon([seen(*h(0, -5, 0)), seen(*h(0, 5, 0)), seen(foot[0], foot[1] + 11, 0), seen(foot[0], foot[1] - 11, 0)], outline=(*line, 200))
        d.line([seen(*h.o), seen(*c(0, 0, 15))], fill=(*line, 160), width=36)
        for f, r in ((p.head(), 26), (p.mae_head(), 21)):
            x, y = seen(*f.o)
            d.ellipse([x - r, y - r, x + r, y + r], outline=line, fill=(110, 90, 190, int(6 + 18 * k)))
        d.polygon([seen(*m(0, 0, 22)), seen(*m(0, 7, 6)), seen(*m(0, -7, 6))], outline=(*line, 200))
        for side in (-1, 1):
            d.line([seen(*q) for q in p.arm(side)], fill=line, width=6)
            d.line([seen(*q) for q in p.mae_arm(side)], fill=line, width=4)
    for _, c, of in PATHS:
        dots = [SIDE.at(*of(p)) for p in ps if p.sink <= 60]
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
