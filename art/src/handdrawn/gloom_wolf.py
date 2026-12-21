"""The gloom wolf, reworked from a hand-drawn base: CraftPix's hunt-animals fox (the style bar), turned into a
violet shadow wolf. The fox keeps its drawing, shading and motion; on top of it, by hand:
  - its colours moved onto the gloom wolf's palette by role: the coat by brightness onto the violet ramp, the
    white fur onto pale smoke (a smoke mask, ruff and a tail breaking into smoke), the dark socks onto the
    wolf's, the maroon outline onto plum and the white fur's slate outline onto slate;
  - ember eyes where the fox has its slate eye dots, a glint on the side view;
  - a dark saddle along the back (side and back views);
  - an attack the pack doesn't have: a crouch held, a lunge with the jaws open (drawn below, per view), the
    snap held, the recovery.

The raw pack is git-ignored (art/vendor/craftpix; its licence forbids handing on the raw files). This file is
the first pass: it writes the Pixelorama project art/handdrawn/gloom-wolf.pxo (layers: "fox base", the
recoloured fox, and "wolf", every mark and edit drawn over it; tags "<anim> <view>" for the views down, up
and side, the side facing right). That project is the master from then on: fix and redraw in Pixelorama;
`python3 build.py handdrawn` exports it to the game. Re-running this file overwrites it, so it refuses unless
given --force.
"""
import colorsys
import os

from PIL import Image

from builders.common import ROOT
from builders.craftpix_shadows import find_eyes

SRC = os.path.join(ROOT, 'vendor', 'craftpix', 'hunt-animals', 'PNG', 'Without_shadow', 'Fox')
FW = 32                                     # the pack's frame
CELL, PAD = 44, (6, 8)                      # the game's cell (the feet on row 35, the anchor 22, 35) and where the pack's frame sits in it
PALETTE = {
    'o': (52, 22, 50), 'O': (40, 40, 74),   # outlines: plum on the coat, slate on the smoke
    '1': (40, 24, 66), '2': (58, 36, 94), '3': (80, 50, 124), '4': (104, 68, 156), '5': (132, 92, 186),
    '6': (164, 124, 212), '7': (202, 164, 232),     # coat: blue-violet in shade to pink in the light
    's': (50, 34, 84), 'S': (70, 48, 112),  # the saddle and its lit edge
    'a': (86, 88, 132), 'b': (126, 130, 172), 'c': (170, 174, 210), 'd': (214, 218, 240), 'f': (248, 248, 255),
    'k': (30, 26, 46), 'K': (52, 46, 76), 'x': (72, 64, 100),       # socks and paws
    'E': (255, 134, 48), 'Y': (255, 230, 150),      # ember eye, its glint
    'w': (236, 230, 220), 'm': (122, 30, 56), 'i': (150, 74, 120), 'j': (190, 120, 170),  # fangs, mouth, ears
}
RAMPS = {
    'coat': [PALETTE[k] for k in '1234567'],
    'white': [PALETTE[k] for k in 'abcdf'],
    'sock': [PALETTE[k] for k in 'kKx'],
    'tan': [PALETTE['i'], PALETTE['j']],
}
# (pack sheet, ms per frame) per action; the attack is made below
ACTIONS = {'idle': ('Idle', 180), 'run': ('Run', 80), 'hurt': ('Hurt', 90), 'death': ('Death', 110)}
ATTACK_MS = 75
VIEWS = ['down', 'up', 'side']


def _hsv(c):
    return colorsys.rgb_to_hsv(*(v / 255 for v in c[:3]))


def _lum(c):
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]


def role(c):
    """What a fox colour is: its outline, the white fur's slate outline, white fur, a sock, the tan of the ears and
    face, or coat (the reds of the hurt and death flashes included: the game flashes on its own)."""
    if c == (78, 32, 37):
        return 'outline'
    if c == (46, 61, 78):
        return 'slate'
    h, s, v = _hsv(c)
    if 0.5 < h < 0.75:
        return 'white' if v > 0.4 else 'sock'
    if (h < 0.1 or h > 0.97) and s < 0.4:
        return 'tan'
    return 'coat'


def colour_map(cols, ref):
    """Each colour onto its role's ramp by brightness. The brightness range of each role comes from `ref`, the
    clean sheets (idle, run), so every sheet maps alike and a flash colour only clamps to the ends."""
    span = {}
    for c in ref:
        lo, hi = span.get(role(c), (999, -1))
        span[role(c)] = (min(lo, _lum(c)), max(hi, _lum(c)))
    m = {}
    for c in cols:
        r = role(c)
        if r in ('outline', 'slate'):
            m[c] = PALETTE['o' if r == 'outline' else 'O']
            continue
        ramp = RAMPS[r]
        lo, hi = span.get(r, (0, 255))
        t = min(1, max(0, (_lum(c) - lo) / max(1, hi - lo)))
        m[c] = ramp[min(len(ramp) - 1, int(t * len(ramp)))]
    return m


def _sheet(name):
    return Image.open(os.path.join(SRC, f'Fox_{name}.png')).convert('RGBA')


def _row_of(im, view):
    """The pack's rows: down 0, up 1, and the two sides in an order that differs between sheets (Run has them
    swapped), so the side facing right is found by where its eye is."""
    if view != 'side':
        return {'down': 0, 'up': 1}[view]
    for r in (2, 3):
        f = im.crop((0, r * FW, FW, (r + 1) * FW))
        eyes, bb = find_eyes(f, 0), f.getbbox()
        if eyes and sum(q[0] for q in eyes) / len(eyes) > (bb[0] + bb[2]) / 2:
            return r
    return 3


def source_frames():
    """{action: {view: [pack frames]}} for the pack's own actions."""
    out = {}
    for a, (name, _) in ACTIONS.items():
        im = _sheet(name)
        n = im.width // FW
        out[a] = {}
        for v in VIEWS:
            r = _row_of(im, v)
            out[a][v] = [_pad(im.crop((i * FW, r * FW, (i + 1) * FW, (r + 1) * FW))) for i in range(n)]
    return out


def _pad(f):
    out = Image.new('RGBA', (CELL, CELL))
    out.paste(f, PAD)
    return out


def recolour(f, cmap):
    out = f.copy()
    px = out.load()
    for y in range(f.height):
        for x in range(f.width):
            c = px[x, y]
            if c[3]:
                px[x, y] = cmap[c[:3]] + (255,)
    return out


def marks(src, base, view, action):
    """The wolf's own marks over the recoloured fox: ember eyes, the saddle."""
    COAT = set(RAMPS['coat'])
    m = Image.new('RGBA', base.size)
    mk, px = m.load(), base.load()
    bb = base.getbbox()
    if view != 'up' and action != 'death':
        eyes = find_eyes(src, 1 if view == 'side' else 0)
        top = min((q[1] for q in eyes), default=0)
        for x, y in eyes:
            mk[x, y] = (PALETTE['Y'] if view == 'side' and y == top else PALETTE['E']) + (255,)
    if view == 'side' and action != 'death':     # the two coat pixels under the back's outline, rump to withers
        for x in range(bb[0] + (bb[2] - bb[0]) * 3 // 10, bb[0] + (bb[2] - bb[0]) * 7 // 10):
            ys = [y for y in range(base.height) if px[x, y][3]]
            if not ys or ys[0] < bb[1] + 6:
                continue
            band = [y for y in ys[1:4] if px[x, y][:3] in COAT][:2]
            for i, y in enumerate(band):
                mk[x, y] = (PALETTE['S'] if i == 0 else PALETTE['s']) + (255,)
    if view == 'up' and action != 'death':       # a stripe down the back, under the head, above the tail
        cx = (bb[0] + bb[2]) // 2
        for y in range(bb[1] + 9, bb[1] + 17):
            for x in range(cx - 2, cx + 2):
                if px[x, y][:3] in COAT:
                    mk[x, y] = (PALETTE['s'] if x in (cx - 1, cx) else PALETTE['S']) + (255,)
    return m


def paint(base, wolf, strokes):
    """Draw on the wolf layer; '.' clears a pixel on both layers. Coordinates are the pack's frame."""
    bp, wp = base.load(), wolf.load()
    for x0, y, s in strokes:
        for i, ch in enumerate(s):
            p = (PAD[0] + x0 + i, PAD[1] + y)
            if ch == '.':
                bp[p] = wp[p] = (0, 0, 0, 0)
            elif ch != ' ':
                wp[p] = PALETTE[ch] + (255,)


# jaws open, drawn over the frames the lunge uses
BITE = {
    'side': [                                # over the run's leap (run 3), facing right
        (27, 14, 'oooo.'),                   # the upper jaw's lip, the nose tip kept
        (25, 15, '3mwmw.'),                  # two fangs hanging, the mouth between
        (25, 16, 'ammmo'),
        (25, 17, 'Owdddo'),                  # the pale lower jaw dropped, a fang up at the back
        (26, 18, 'OOOO'),
    ],
    'down': [                                # over the front idle frame (idle 0)
        (13, 20, 'OwmwO'),
        (13, 21, 'OmmmO'),
        (13, 22, 'odwdo'),
        (14, 23, 'ooo'),
    ],
}


def _shift(im, dx, dy):
    out = Image.new('RGBA', im.size)
    out.paste(im, (dx, dy), im)
    return out


def attack(base, wolf):
    """The attack, per view: [(base, wolf layer)], 8 frames of 75 ms; the game lands the bite on frame 4.
    Side: one bound made of the fox's run, so the feet never pop: it gathers (run 1, run 2 drawn back), leaps
    with the jaws open (run 3), lands on the snap (run 4, the hit, held), plants (run 5) and stands (idle).
    Front and back: the idle frame drawn back, then carried forward, the jaws open before the snap."""
    out = {}
    for v in VIEWS:
        step = {'side': (1, 0), 'down': (0, 1), 'up': (0, -1)}[v]
        run = list(zip(base['run'][v], wolf['run'][v]))
        idle = list(zip(base['idle'][v], wolf['idle'][v]))
        if v == 'side':
            open_ = (run[3][0].copy(), run[3][1].copy())
            paint(*open_, BITE['side'])
            seq = [(run[1], -1), (run[2], -2), (open_, 1), (open_, 3), (run[4], 4), (run[4], 4),
                   (run[5], 2), (idle[0], 1)]
        else:
            open_ = (idle[0][0].copy(), idle[0][1].copy())
            if v in BITE:
                paint(*open_, BITE[v])
            seq = [(idle[0], -1), (idle[0], -2), (open_, 2), (open_, 3), (idle[0], 4), (idle[0], 4),
                   (idle[0], 2), (idle[0], 1)]
        out[v] = [(_shift(b, step[0] * o, step[1] * o), _shift(w, step[0] * o, step[1] * o)) for (b, w), o in seq]
    return out


def frames():
    """{action: {view: [(fox base, wolf layer)]}}, the attack included, and {action: ms}."""
    src = source_frames()
    def cols(*acts):
        return {c[:3] for a in acts for fs in src[a].values() for f in fs for c in f.getdata() if c[3]}
    cmap = colour_map(cols(*src), cols('idle', 'run'))
    base = {a: {v: [recolour(f, cmap) for f in fs] for v, fs in by.items()} for a, by in src.items()}
    wolf = {a: {v: [marks(src[a][v][i], base[a][v][i], v, a) for i in range(len(fs))] for v, fs in by.items()}
            for a, by in base.items()}
    res = {a: {v: list(zip(base[a][v], wolf[a][v])) for v in VIEWS} for a in base}
    res['attack'] = attack(base, wolf)
    ms = {a: t for a, (_, t) in ACTIONS.items()}
    ms['attack'] = ATTACK_MS
    return res, ms


ORDER = ['idle', 'run', 'attack', 'hurt', 'death']


def build(path, force=False):
    from lib import pxo
    if os.path.exists(path) and not force:
        raise SystemExit(f'{path} exists: it is the master now (edit it in Pixelorama); pass --force to redo it')
    fr, ms = frames()
    cels, tags, durations = [], [], []
    for a in ORDER:
        for v in VIEWS:
            tags.append((f'{a} {v}', len(cels), len(cels) + len(fr[a][v]) - 1))
            for b, w in fr[a][v]:
                cels.append({'fox base': b, 'wolf': w})
                durations.append(ms[a] / 10)
    pxo.write(path, (CELL, CELL), [('fox base', pxo.PIXEL, -1), ('wolf', pxo.PIXEL, -1)], cels, tags=tags,
              fps=100.0, durations=durations, current_layer=1)


if __name__ == '__main__':
    import sys
    out = os.path.join(ROOT, 'handdrawn', 'gloom-wolf.pxo')
    build(out, '--force' in sys.argv)
    print('wrote', out)
