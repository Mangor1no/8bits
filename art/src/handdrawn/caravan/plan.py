"""The plan of the Lost Caravan's animations: the wagon as a few simple shapes, one over the other from the first drawing (dim) to the last
(bright), and the paths its parts travel, a dot for every drawing. Close dots are slow, far ones fast; a good path is an arc, winds up the
other way first and swings past its mark."""
from PIL import Image, ImageDraw

from lib.pen import curve
from lib.px import font

from .drawing import CX, GY, H, W, arm_of, cloth_at
from .poses import ACTIONS, FPS, poses
from .skeleton import BIG, FRONT, REAR, SMALL, TRACK
from .views import VIEWS

Z, SIDE = 4, VIEWS['side']
PATHS = [('its right hand', (255, 210, 90), lambda p: arm_of(p, 1)[2]), ('its left hand', (150, 170, 255), lambda p: arm_of(p, -1)[2]), ('the peak of its hood', (255, 120, 90), lambda p: p.bed()(*cloth_at(p, 1, 0))),
         ('its tail', (225, 110, 240), lambda p: p.bed()(*cloth_at(p, -1, 0))), ('the front axle', (120, 245, 170), lambda p: p.chassis()(FRONT, TRACK, SMALL)), ('what it throws', (120, 215, 255), lambda p: p.cargo and p.chassis()(*p.cargo))]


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
        b, c = p.bed(), p.chassis()
        roof = [SIDE.at(*b(*cloth_at(p, u / 6, 0))) for u in range(-6, 7)] + [SIDE.at(*b(*cloth_at(p, u / 6, 110))) for u in range(6, -7, -1)]
        d.polygon([at(q) for q in roof], outline=line, fill=(110, 90, 190, int(6 + 20 * k)))
        if not p.fallen:
            for f, r in ((REAR, BIG), (FRONT, SMALL)):
                x, z = SIDE.at(*c(f, TRACK, r))
                d.ellipse([*at((x - r, z + r)), *at((x + r, z - r))], outline=line, width=2)
        for s in (-1, 1):
            if f'{"right" if s > 0 else "left"} arm' not in p.gone:
                d.line([at(SIDE.at(*q)) for q in arm_of(p, s)], fill=line, width=4)
    for _, c, of in PATHS:
        dots = [(i, SIDE.at(*q)) for i, p in enumerate(ps) if (q := of(p)) and not (of in (PATHS[0][2], PATHS[1][2]) and 'right arm' in p.gone)]
        if len(dots) > 2:
            d.line([at(q) for q in curve([(*q, False) for _, q in dots], closed=loop)], fill=(*c, 255), width=3)
        for i, q in dots:
            x, y = at(q)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=c)
            d.text((x + 7, y - 14), str(i), fill=c, font=font(11))
    hit = {'throw': ', it lets go on 1', 'reach': ', its arms are out from 0 to 3'}.get(action, '')
    d.text((8, 6), f'{action}: {n} drawings, {round(1000 / FPS * beats)} ms each{hit}', fill=(243, 237, 224), font=font(14))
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
