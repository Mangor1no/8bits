"""The plan of the Cinder Golem's animations: its body as a few simple shapes, one over the other from the first drawing (dim) to the last (bright), and the paths its parts
travel, a dot for every drawing. Close dots are slow, far ones fast; a good path is an arc, winds up the other way first and swings past its mark."""
from PIL import Image, ImageDraw

from lib.pen import curve
from lib.px import font

from .poses import ACTIONS, FPS, poses
from .skeleton import STACK
from .views import VIEWS

Z, W, H, CX, GY, SIDE = 4, 200, 156, 100, 128, VIEWS['side']
PATHS = [('its hammer', (200, 210, 235), lambda p: p.arm(1)[2]), ('its hand', (255, 170, 90), lambda p: p.arm(-1)[2]), ('its helmet', (170, 130, 255), lambda p: p.helm()(0, 0, 8)),
         ('its belly', (255, 110, 80), lambda p: p.chest()(0, 0, 10)), ('its right foot', (120, 245, 170), lambda p: p.leg(1)[2])]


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
        c, m = p.chest(), p.helm()
        d.polygon([seen(*c(f, 0, z)) for f, z in ((9, 0), (15, 11), (12, 22), (16, 32), (6, 40), (-10, 40), (-15, 30), (-12, 20), (-15, 11), (-8, 0))], outline=line, fill=(110, 90, 190, int(6 + 18 * k)))
        d.polygon([seen(*m(f, 0, z)) for f, z in ((8, 0), (9, 8), (4, 15), (-5, 14), (-8, 0))], outline=line, fill=(110, 90, 190, int(6 + 18 * k)))
        d.line([seen(*c(*q)) for q in STACK], fill=(*line, 160), width=8)
        for side in (-1, 1):
            d.line([seen(*q) for q in p.arm(side)], fill=line, width=6)
            d.line([seen(*q) for q in p.leg(side)[:3]], fill=(*line, 160), width=6)
        t = p.tool(1)
        d.line([seen(*t(0, 0, -14)), seen(*t(0, 0, 14))], fill=(215, 220, 240, int(50 + 150 * k)), width=9)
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
