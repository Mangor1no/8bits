"""The plan of the Mirror Knight's animations: his body as a few simple shapes, one over the other from the first drawing (dim) to
the last (bright), and the paths his parts travel, a dot for every drawing. Close dots are slow, far ones fast; a good path is an
arc, winds up the other way first and swings past its mark."""
from PIL import Image, ImageDraw

from lib.pen import curve
from lib.px import font

from .drawing import BLADE, GUARD, ROUND, cape_at, grip, shield_frame
from .poses import ACTIONS, FPS, poses
from .views import VIEWS

Z, W, H, CX, GY, SIDE = 4, 170, 136, 85, 112, VIEWS['side']


def tip(p):
    at, way = grip(p)
    return tuple(a + (GUARD + BLADE) * q for a, q in zip(at, way))


PATHS = [('head', (255, 120, 90), lambda p: p.head()(0, 0, 9)), ('sword hand', (255, 210, 90), lambda p: p.fist(-1)),
         ('the blade\'s point', (150, 170, 255), tip), ('the mirror', (120, 215, 255), lambda p: shield_frame(p).o),
         ('the cape\'s hem', (225, 110, 240), lambda p: cape_at(p, 0, .9, 0, p.wind)), ('right foot', (120, 245, 170), lambda p: p.leg(1)[3][:3])]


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

        def seen(*q):
            return at(SIDE.at(*q))
        c, h = p.chest(), p.head()
        d.polygon([seen(*c(f, 0, z)) for f, z in ((-6, 0), (-8, 11), (-5, 18), (5, 18), (9, 11), (6, 0))], outline=line, fill=(110, 120, 190, int(6 + 20 * k)))
        d.polygon([seen(*h(f, 0, z)) for f, z in ((-6, 0), (-9, 9), (-7, 18), (7, 18), (9, 9), (6, 0))], outline=line)
        d.line([seen(*cape_at(p, 0, t / 6, 0, p.wind)) for t in range(7)], fill=(180, 90, 220, int(40 + 120 * k)), width=4)
        for s in (-1, 1):
            d.line([seen(*q) for q in p.arm(s)], fill=line, width=4)
            d.line([seen(*q) for q in p.leg(s)[:3]], fill=line, width=5)
        d.line([seen(*grip(p)[0]), seen(*tip(p))], fill=(150, 170, 255, int(50 + 150 * k)), width=4)
        s = shield_frame(p)
        d.line([seen(*s(0, 0, z)) for z in (-ROUND, ROUND)], fill=(120, 215, 255, int(40 + 120 * k)), width=5)
    for _, c, of in PATHS:
        dots = [SIDE.at(*of(p)) for p in ps]
        if len(dots) > 2:
            d.line([at(q) for q in curve([(*q, False) for q in dots], closed=loop)], fill=(*c, 255), width=3)
        for i, q in enumerate(dots):
            x, y = at(q)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=c)
            d.text((x + 7, y - 14), str(i), fill=c, font=font(11))
    hit = f', the hit on {n // 2}' if action in ('slash', 'back', 'blink', 'reflect') else ''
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
