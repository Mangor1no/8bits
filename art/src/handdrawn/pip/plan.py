"""The plan of Shadowed Pip's animations: the dark and the boy as a few simple shapes, one over the other from the first drawing (dim)
to the last (bright), and the paths their parts travel, a dot for every drawing. Close dots are slow, far ones fast; a good path is an
arc, winds up the other way first and swings past its mark."""
from PIL import Image, ImageDraw

from lib.pen import curve
from lib.px import font

from .drawing import cloth_at, ear_of
from .poses import ACTIONS, FPS, poses
from .views import VIEWS

Z, W, H, CX, GY, SIDE = 4, 150, 124, 75, 104, VIEWS['side']
PATHS = [('the hood', (255, 120, 90), lambda p: cloth_at(p, 0, 61)), ('the tip of an ear', (225, 110, 240), lambda p: ear_of(p, 1)[-1]), ('its right hand', (255, 210, 90), lambda p: p.arm(1)[2]),
         ('its left hand, the candle', (150, 170, 255), lambda p: p.arm(-1)[2]), ('the hem', (120, 215, 255), lambda p: cloth_at(p, 180, 0)),
         ('the toy guard', (120, 245, 170), lambda p: p.boy()(*(p.toy or (7, 0, 8))[:3]))]


def panel(action):
    ps, (_, n, beats, loop, _) = poses(action), ACTIONS[action]
    im = Image.new('RGB', (W * Z, H * Z), (28, 23, 34))
    d = ImageDraw.Draw(im, 'RGBA')

    def at(p):
        return (CX + p[0]) * Z, (GY - p[1]) * Z
    d.line([at((-CX, 0)), at((W - CX, 0))], fill=(90, 80, 100, 255), width=2)
    for i, p in enumerate(ps):
        k = (i + 1) / n
        line = tuple(int(a + b * k) for a, b in ((90, 120), (80, 90), (150, 90)))
        cloth = [SIDE.at(*cloth_at(p, 0, t)) for t in range(0, 63, 6)] + [SIDE.at(*cloth_at(p, 180, t)) for t in range(60, -1, -6)]
        d.polygon([at(q) for q in cloth], outline=line, fill=(110, 90, 190, int(6 + 20 * k)))
        for s in (-1, 1):
            if (p.rh if s > 0 else p.lh) is not None and not p.lump:
                d.line([at(SIDE.at(*q)) for q in p.arm(s)], fill=line, width=4)
        if p.lump < .5:
            x, z = SIDE.at(*p.head()(0, 0, 7))
            d.ellipse([*at((x - 7, z + 7)), *at((x + 7, z - 7))], outline=(230, 170, 120, int(40 + 150 * k)), width=2)
    for _, c, of in PATHS:
        dots = [SIDE.at(*of(p)) for p in ps]
        if len(dots) > 2:
            d.line([at(q) for q in curve([(*q, False) for q in dots], closed=loop)], fill=(*c, 255), width=3)
        for i, q in enumerate(dots):
            x, y = at(q)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=c)
            d.text((x + 7, y - 14), str(i), fill=c, font=font(11))
    hit = f', the hit on {n // 2}' if action in ('pat', 'puppet', 'toy') else ''
    d.text((8, 6), f'{action}: {n} drawings, {round(1000 / FPS * beats)} ms each{hit}', fill=(243, 237, 224), font=font(14))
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
