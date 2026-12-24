"""The plan of the Avalanche Troll's animations: him as a few simple lines, one over the other from the first drawing (dim) to the last (bright), and the paths
his parts travel, a dot for every drawing. Close dots are slow, far ones fast; a good path is an arc, winds up the other way first and swings past its mark."""
from PIL import Image, ImageDraw

from lib.pen import curve
from lib.px import font

from .drawing import cap_line
from .poses import ACTIONS, FPS, poses
from .views import VIEWS

Z, W, H, CX, GY, SIDE, ABOVE = 4, 160, 150, 74, 122, VIEWS['side'], VIEWS['down']
PATHS = [('his right fist', (255, 210, 90), lambda p: SIDE.at(*p.arm(1)[2])), ('his left fist', (255, 150, 120), lambda p: SIDE.at(*p.arm(-1)[2])), ('his nose', (120, 215, 255), lambda p: SIDE.at(*p.skull()(16, 0, -1))),
         ('the top of his hump', (225, 110, 240), lambda p: SIDE.at(*p.back(44, 0, 0))), ('the bobble of his nightcap', (120, 245, 170), lambda p: SIDE.at(*cap_line(p)[-1]))]
HITS = {'shovel': ', the hit on 1', 'backhand': ', the hit on 2', 'pound': ', the hit on 1', 'curl': ', then he is a ball', 'leap': ', then he is gone'}


def panel(action):
    ps, (_, n, beats, loop, _) = poses(action), ACTIONS[action]
    im = Image.new('RGB', (W * Z, H * Z), (28, 23, 34))
    d = ImageDraw.Draw(im, 'RGBA')

    def at(p):
        return (CX + p[0]) * Z, (GY - p[1]) * Z
    d.line([at((-CX, 0)), at((W - CX, 0))], fill=(90, 80, 100, 255), width=2)
    for i, p in enumerate(ps):
        k = (i + 1) / n
        line = tuple(int(a + b * k) for a, b in ((90, 90), (70, 80), (130, 100)))
        d.line([at(SIDE.at(*p.back(u, 0, 0))) for u in range(-8, 50, 4)], fill=line, width=9)
        for side in (1, -1):
            d.line([at(SIDE.at(*q)) for q in p.arm(side)], fill=(200, 170, 220, int(60 + 150 * k)), width=4)
            d.line([at(SIDE.at(*q)) for q in p.leg(side)[:3]], fill=(120, 110, 180, int(60 + 150 * k)), width=4)
        d.line([at(SIDE.at(*q)) for q in cap_line(p)], fill=(220, 90, 90, int(40 + 150 * k)), width=3)
    for _, c, of in PATHS:
        dots = [of(p) for p in ps]
        if len(dots) > 2:
            d.line([at(q) for q in curve([(*q, False) for q in dots], closed=loop)], fill=(*c, 255), width=3)
        for i, q in enumerate(dots):
            x, y = at(q)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=c)
            d.text((x + 7, y - 14), str(i), fill=c, font=font(11))
    d.text((8, 6), f'{action}: {n} drawings, {round(1000 / FPS * beats)} ms each{HITS.get(action, "")}', fill=(243, 237, 224), font=font(14))
    return im


def sheet(path, cols=4):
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
