"""The plan of its animations: it as a few simple lines, one over the other from the first drawing (dim) to the last (bright), and the paths its parts travel, a dot for every drawing. Close dots are slow, far ones fast; a
good path is an arc, winds up the other way first and swings past its mark."""
from PIL import Image, ImageDraw

from lib.pen import curve
from lib.px import font

from .poses import ACTIONS, FPS, poses
from .skeleton import SUN
from .views import VIEWS

Z, W, H, CX, GY, SIDE = 3, 200, 190, 100, 172, VIEWS['down-side']
PATHS = [('the black sun', (255, 236, 190), lambda p: p.sun()), ('its right hand', (90, 200, 255), lambda p: p.arm(1)[2]), ('its left hand', (255, 170, 70), lambda p: p.arm(-1)[2]), ('its right foot', (120, 220, 130), lambda p: p.leg(1)[2]),
         ('its left foot', (255, 100, 110), lambda p: p.leg(-1)[2])]


def panel(action):
    ps, (_, n, beats, loop, _) = poses(action), ACTIONS[action]
    im = Image.new('RGB', (W * Z, H * Z), (22, 32, 44))
    d = ImageDraw.Draw(im, 'RGBA')

    def at(p):
        return (CX + p[0]) * Z, (GY - p[1]) * Z
    d.line([at((-90, 0)), at((90, 0))], fill=(120, 130, 150, 90), width=2)
    for i, p in enumerate(ps):
        seen = lambda *q: at(SIDE.at(*q))
        k = (i + 1) / n
        line = tuple(int(a + b * k) for a, b in ((80, 100), (76, 90), (130, 110)))
        d.line([seen(*p.hips().o), seen(*p.chest()(0, 0, 36))], fill=(*line, 150), width=50)
        for side in (-1, 1):
            d.line([seen(*q) for q in p.arm(side)], fill=(*line, 200), width=16)
            d.line([seen(*q) for q in p.leg(side)], fill=(*line, 200), width=22)
        x, y = seen(*p.sun())
        d.ellipse([x - SUN * Z, y - SUN * Z, x + SUN * Z, y + SUN * Z], outline=line, fill=(10, 8, 22, int(40 + 160 * k)), width=3)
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


def sheet(path, cols=7):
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
