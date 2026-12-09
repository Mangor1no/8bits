"""The Mage's rune circles, drawn here as pixel art (no pack has one that fits: class-paths.md, Mage).

A rune is a circle painted on the floor, seen from above (squashed to 0.6): an outer ring with a dark edge, a band
of glyphs, an inner ring, a hexagram turning the other way and a bright heart. Two sizes:
  rune     2 tiles across the middle (rx 32): Storm Rune, the Art
  rune-s   1.4 tiles (rx 22): Blink's rune and Rune Burst's flash
and for each the moments the game plays one after another:
  <name>-draw   it traces itself on (rings sweep round from the top, then the glyphs light up), 0.33 s
  <name>        it turns: the nodes go round, the hexagram the other way, a light runs along the glyphs; loops
  <name>-hot    (rune only) every glyph white and flickering: it is about to go off; loops
  <name>-fire   it goes off: white, then the rings spread and fade and the glyphs float up out of it
  <name>-out    it fades away without going off (Blink's rune running out)

Written to sprites/fx/runes/ and sprites/fx/runes.json in vfx.json's format, on the `back` layer (on the floor,
under everyone) with a `light` layer (a soft violet glow the page adds on top).
"""
import json
import math
import os

from PIL import Image, ImageFilter

from builders.common import out

INK = (0x2B, 0x12, 0x52)
DARK = (0x48, 0x1C, 0x88)
DEEP = (0x6B, 0x2C, 0xC0)
MID = (0x9A, 0x48, 0xEC)
BRIGHT = (0xC6, 0x84, 0xFF)
PALE = (0xEC, 0xC8, 0xFF)
WHITE = (0xFF, 0xFF, 0xFF)
SQUASH = 0.6                      # floor ellipses in the arena are 0.6 as tall as wide (index.html: inArea)

# glyphs: a few rune shapes, 3 wide (the big circle's are 4 tall, the small one's 3)
GLYPHS = [
    ['X.X', 'XXX', '.X.', '.X.'],      # a fork
    ['.X.', 'XXX', '.X.', '.X.'],      # a dagger
    ['XX.', 'X.X', 'XX.', 'X.X'],      # an R
    ['X..', 'XX.', 'X.X', 'X..'],      # a flag
    ['.X.', 'X.X', 'X.X', '.X.'],      # a diamond
    ['X.X', '.X.', 'X.X', '.X.'],      # a cross over a stem
]
MINI = [
    ['X.X', '.X.', 'X.X'],
    ['.X.', 'XXX', '.X.'],
    ['XX.', 'X.X', 'XX.'],
    ['X..', 'XX.', 'X.X'],
    ['.X.', 'X.X', '.X.'],
]
SIZES = {
    'rune': dict(rx=32, glyphs=GLYPHS, n=12, inner=0.74, spin=True),
    'rune-s': dict(rx=22, glyphs=MINI, n=8, inner=0.70, spin=False),
}
PAD_TOP = 14                       # room above the circle for the glyphs floating up when it goes off


def _path(cx, cy, rx, ry, start=-90.0, sweep=360.0):
    """The pixels of an ellipse in order round from `start` degrees, one wide, with no L-shaped doubled corners."""
    pts = []
    n = max(16, int(abs(sweep) / 360 * 2 * math.pi * max(rx, ry) * 3))
    for i in range(n + 1):
        t = math.radians(start + sweep * i / n)
        p = (round(cx + rx * math.cos(t)), round(cy + ry * math.sin(t)))
        if not pts or p != pts[-1]:
            pts.append(p)
    k = 1
    while k < len(pts) - 1:                        # pixel-perfect: drop the corner of an L
        a, b, c = pts[k - 1], pts[k], pts[k + 1]
        if abs(a[0] - c[0]) == 1 and abs(a[1] - c[1]) == 1 and (a[0] == b[0] or a[1] == b[1]):
            del pts[k]
        else:
            k += 1
    return pts


def _line(a, b):
    (x0, y0), (x1, y1) = a, b
    dx, dy, sx, sy = abs(x1 - x0), -abs(y1 - y0), 1 if x0 < x1 else -1, 1 if y0 < y1 else -1
    err, pts = dx + dy, []
    while True:
        pts.append((x0, y0))
        if (x0, y0) == (x1, y1):
            return pts
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


class _Canvas:
    def __init__(self, w, h):
        self.im = Image.new('RGBA', (w, h))
        self.px = self.im.load()
        self.w, self.h = w, h

    def put(self, x, y, c, a=255):
        if 0 <= x < self.w and 0 <= y < self.h and a > 0:
            self.px[x, y] = (*c, a)

    def under(self, x, y, c, a):
        """Only where nothing is drawn yet."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.put(x, y, c, a)


def _frame(size, *, rings=1.0, inner_ring=1.0, glyphs=1.0, star=True, nodes=True, heart=True, turn=0.0,
           lit=None, all_lit=False, white=False, grow=1.0, fade=1.0, rise=0, fill=1.0):
    """One frame of a rune. rings / inner_ring / glyphs: how much of each is drawn (0..1, swept round from the top);
    turn: 0..1 round the loop; lit: which glyph the running light is on; white: all of it flashed white;
    grow: the rings' scale; fade: alpha; rise: px the glyphs have floated up."""
    S = SIZES[size]
    rx = S['rx']
    ry = round(rx * SQUASH)
    W, H = 2 * rx + 10, 2 * ry + 10 + PAD_TOP
    cx, cy = W // 2, PAD_TOP + ry + 5
    cv = _Canvas(W, H)
    A = lambda a: round(255 * fade * a)
    col = lambda c: WHITE if white else c
    inner = S['inner']
    # the floor inside it, faintly tinted, and the glyph band a little darker
    if fill > 0:
        for y in range(H):
            for x in range(W):
                r = math.hypot((x - cx) / (rx * grow), (y - cy) / (ry * grow))
                if r < inner * rings:
                    cv.put(x, y, PALE if white else DEEP, A(0.12 * fill * (2.8 if white else 1)))
                elif r < 1.0 and rings >= 1:
                    cv.put(x, y, PALE if white else DARK, A(0.62 * fill * (1.0 if white else 1)))
    # the hexagram, turning the other way
    if star:
        sr = inner - 0.1
        spin = turn if S['spin'] else 0              # too small to turn cleanly: it holds still
        for tri in (0, 1):
            pts = []
            for k in range(3):
                t = math.radians(-90 - spin * 60 + tri * 60 + k * 120)
                pts.append((round(cx + sr * rx * grow * math.cos(t)), round(cy + sr * ry * grow * math.sin(t))))
            for k in range(3):
                for p in _line(pts[k], pts[(k + 1) % 3]):
                    cv.put(*p, col(MID), A(0.9 * star))
    # the rings
    outer = _path(cx, cy, rx * grow, ry * grow, sweep=360 * rings) if rings > 0 else []
    inn = _path(cx, cy, rx * inner * grow, ry * inner * grow, sweep=360 * inner_ring) if inner_ring > 0 else []
    for p in inn:
        cv.put(*p, col(MID), A(1))
    for p in outer:
        cv.put(*p, col(BRIGHT), A(1))
    for path in (outer, inn):                     # the tip of a ring still tracing itself on is white-hot
        if path and (path is outer and rings < 1 or path is inn and inner_ring < 1):
            for j, p in enumerate(path[-3:]):
                cv.put(*p, WHITE if j == 2 else PALE, A(1))
    # a dark edge round the outside, so it reads on the pale floor
    if outer:
        for (x, y) in outer:
            for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                if math.hypot((x + dx - cx) / (rx * grow), (y + dy - cy) / (ry * grow)) > 1.0:
                    cv.under(x + dx, y + dy, INK, A(0.85))
    # the nodes on the outer ring, going round
    if nodes and rings >= 1:
        for k in range(4):
            t = math.radians(-90 + turn * 90 + k * 90)
            x, y = round(cx + rx * grow * math.cos(t)), round(cy + ry * grow * math.sin(t))
            for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0), (0, -2), (0, 2), (-2, 0), (2, 0)):
                cv.put(x + dx, y + dy, INK, A(0.9))
            for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                cv.put(x + dx, y + dy, col(BRIGHT), A(1))
            cv.put(x, y, WHITE, A(1))
    # the glyphs in the band, a light running along them
    n, gl = S['n'], S['glyphs']
    band = (1 + inner) / 2
    shown = int(round(n * glyphs))
    for i in range(shown):
        t = math.radians(-90 + i * 360 / n)
        gx = round(cx + band * rx * grow * math.cos(t)) - 1
        gy = round(cy + band * ry * grow * math.sin(t)) - len(gl[0]) // 2 - rise
        d = min((i - lit) % n, (lit - i) % n) if lit is not None else 9
        c = WHITE if (white or all_lit or d == 0) else PALE if d == 1 else BRIGHT
        for yy, row in enumerate(gl[i % len(gl)]):
            for xx, ch in enumerate(row):
                if ch == 'X':
                    cv.put(gx + xx, gy + yy, c, A(1))
    # the heart
    if heart:
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            cv.put(cx + dx, cy + dy, col(BRIGHT), A(1))
        cv.put(cx, cy, WHITE, A(1))
    return cv.im, (cx, cy)


def _light(im, strength=1.0):
    """The glow: the frame's own colours, blurred, for the page's additive light layer."""
    a = im.split()[3].point(lambda v: round(v * strength))
    glow = Image.new('RGBA', im.size, (*MID, 0))
    glow.putalpha(a)
    return glow.filter(ImageFilter.GaussianBlur(2.2))


def _sequences(size):
    big = size == 'rune'
    n = SIZES[size]['n']
    seq = {}
    # draw on: outer ring 0-3, inner ring 2-5, glyphs 4-7, the rest from 5; the last frame all lit
    draw = []
    for f in range(8):
        draw.append(_frame(size, rings=min(1, (f + 1) / 4), inner_ring=max(0, min(1, (f - 1) / 4)),
                           glyphs=max(0, min(1, (f - 3) / 4)), star=f >= 5, nodes=f >= 4, heart=f >= 6,
                           all_lit=f == 7, fill=max(0, min(1, (f - 2) / 4))))
    seq['draw'] = (draw, 24, False, 0.8)
    loop = [_frame(size, turn=k / 12, lit=(k * n) // 12) for k in range(12)]
    seq[''] = (loop, 10, True, 0.6)
    if big:
        seq['hot'] = ([_frame(size, turn=k / 12, all_lit=k % 2 == 0, lit=None) for k in range(4)], 14, True, 1.0)
    fire = [_frame(size, white=True)]
    for f in range(1, 9):
        k = f / 8
        fire.append(_frame(size, grow=1 + 0.16 * k, fade=1 - k * 0.92, rise=round(10 * k), star=f < 5, nodes=f < 4,
                           heart=f < 3, white=f == 1, all_lit=True, fill=1 - k))
    seq['fire'] = (fire, 20, False, 1.4)
    seq['out'] = ([_frame(size, fade=1 - (f + 1) / 6, turn=f / 24, star=f < 4, lit=None) for f in range(5)], 14, False, 0.5)
    return seq


def build():
    os.makedirs(out('sprites', 'fx', 'runes'), exist_ok=True)
    effects = {}
    desc = {'draw': 'traces itself on the floor: the rings sweep round from the top, then the glyphs light up',
            '': 'turning on the floor: nodes round the ring, the hexagram the other way, a light along the glyphs; loops',
            'hot': 'about to go off: every glyph white, flickering; loops',
            'fire': 'goes off: white, then the rings spread and fade and the glyphs float up',
            'out': 'fades away without going off'}
    use = {'rune': 'Storm Rune (Mage II)', 'rune-s': "Blink's rune and Rune Burst's flash"}
    for size in SIZES:
        for part, (frames, fps, loop, glow) in _sequences(size).items():
            name = f'{size}-{part}' if part else size
            ims = [f[0] for f in frames]
            anchor = frames[0][1]
            fw, fh = ims[0].size
            sheet, light = Image.new('RGBA', (fw * len(ims), fh)), Image.new('RGBA', (fw * len(ims), fh))
            for k, im in enumerate(ims):
                sheet.alpha_composite(im, (k * fw, 0))
                light.alpha_composite(_light(im, glow), (k * fw, 0))
            sheet.save(out('sprites', 'fx', 'runes', f'{name}.png'))
            light.save(out('sprites', 'fx', 'runes', f'{name}-light.png'))
            effects[name] = {'name': name, 'frame': [fw, fh], 'anchor': list(anchor), 'frames': len(ims), 'fps': fps,
                             'loop': loop, 'duration': len(ims) / fps, 'dirs': None, 'cols': len(ims),
                             'rows_per_dir': 1,
                             'sheets': {'back': f'runes/{name}.png', 'light': f'runes/{name}-light.png'},
                             'light_scale': 1, 'cues': {}, 'place': 'ground',
                             'soft_end': part != 'draw',          # the loop takes over from the draw at full strength
                             'desc': f'{use[size]}: {desc[part]}'}
    with open(out('sprites', 'fx', 'runes.json'), 'w') as fh:
        json.dump({'effects': effects}, fh, indent=1)
    return effects
