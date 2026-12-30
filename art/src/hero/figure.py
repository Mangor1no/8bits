"""The hero's field and battle sprites: top-down RPG chibi, 4 directions.

Layout follows the classic 4-direction character sheet: for every action, row 1 faces down
(toward the camera), row 2 faces left, row 3 faces right, row 4 faces up.

  * down : the approved front sprite (outfits.py), animated by moving its parts;
  * right: side view drawn here in the same style; left is right mirrored;
  * up   : back view drawn here.

Frames are 64 x 56 with the ground under the hero at (32, 46), the same anchor as the aura.
Every part gets its own plum outline, drawn back to front, so overlaps keep an inside line.
"""
import math

from hero.outfits import _ranked_parts, BASE as H3BASE
from hero.hair import BALD_SIDE, BALD_BACK, HAIR, COLOURS, look_parts
from hero import diag

W, H = 64, 56
AX, AY = 32, 46
GX, GY = AX - 12, AY - 31          # the 24 x 32 sprite box
OUT = '#2B2230'
DIRS = ['down', 'left', 'right', 'up']
DIAGONALS = ['down-left', 'down-right', 'up-left', 'up-right']
DIRS8 = DIRS + DIAGONALS
# each hair style's three-quarter layers: its own when drawn, else the nearest view it has
for _st, _h in HAIR.items():
    _h.setdefault('dr', diag.HAIR_DIAG.get(_st, {}).get('dr', _h['side']))
    _h.setdefault('ur', diag.HAIR_DIAG.get(_st, {}).get('ur', _h['back']))
    if 'side_at' in _h and _st not in diag.HAIR_DIAG:
        _h.setdefault('dr_at', _h['side_at'])
    if 'back_at' in _h and _st not in diag.HAIR_DIAG:
        _h.setdefault('ur_at', _h['back_at'])

# ---------------------------------------------------------------------------
# Rank colours for the side and back views (picked from each front outfit)
# T t u body, D trim, L belt, l buckle, A a sleeve, g hand, P p trousers, B N boots
# ---------------------------------------------------------------------------
SLOTS = {
    'Wick':       dict(T='#F2C450', t='#D4A030', u='#A87A24', D='#8A5A3A', L='#5A3A24', l='#F8DC8A',
                       A='#F2C450', a='#D4A030', g='#FFD2B6', P='#5E8A50', p='#43663C',
                       B='#8E5E3C', N='#5A3826'),
    'Spark':      dict(T='#F08A40', t='#B4542A', u='#8E3E22', D='#FFF0D8', L='#7A5236', l='#F8B060',
                       A='#A87A50', a='#7A5236', g='#FFD2B6', P='#7A5A3E', p='#5A4030',
                       B='#8E5E3C', N='#5A3826'),
    'Flame':      dict(T='#46C0B0', t='#2A8A82', u='#1E625C', D='#F6F2EA', L='#6AA04A', l='#F6F2EA',
                       A='#8EE0D0', a='#46C0B0', g='#FFD2B6', P='#F6F2EA', p='#D4CCC0',
                       B='#8E5E3C', N='#5A3826'),
    'Blaze':      dict(T='#A8DCF4', t='#6AB0DC', u='#3E74A8', D='#FBFAF6', L='#7A5236', l='#A87A50',
                       A='#FBFAF6', a='#D6D2DE', g='#FFD2B6', P='#4E5A78', p='#363F58',
                       B='#D6D2DE', N='#9E9AAE', F='#FBFAF6', f='#D6D2DE', C='#6AB0DC', c='#3E74A8'),
    'Torch':      dict(T='#A07048', t='#7A5236', u='#5A3A24', D='#D4502E', L='#5A3A24', l='#F2C450',
                       A='#D4502E', a='#8E2E24', g='#5A3A24', P='#6A564A', p='#4A3C34',
                       B='#B4BCC8', N='#6E7686', S='#B4BCC8', s2='#6E7686', S3='#F2F4F8'),
    'Flickering': dict(T='#54447A', t='#3A2E52', u='#2A2240', D='#6A4AA8', L='#2E2444', l='#FF8A3D',
                       A='#6A4AA8', a='#3E2A6A', g='#2E2444', P='#4A3E6A', p='#33294C',
                       B='#9A90C8', N='#54497A', S='#9A90C8', s2='#54497A', S3='#D8CEFF',
                       y='#C8A0FF', Y='#F4E8FF', z='#9A6AE0'),
    'Beacon':     dict(T='#FFFCF4', t='#DCD4C4', u='#B4AA98', D='#FFD45A', L='#C8962A', l='#FFD45A',
                       A='#FFFCF4', a='#DCD4C4', g='#FFD2B6', P='#C9D3DC', p='#8C95A3',
                       B='#C8962A', N='#8A6420', C='#FFFCF4', c='#DCD4C4', h='#FFD45A'),
    'Keeper':     dict(T='#FFFCF4', t='#DCD4C4', u='#B4AA98', D='#FFD45A', L='#C8962A', l='#FFD45A',
                       A='#FFFCF4', a='#DCD4C4', g='#FFD2B6', P='#C9D3DC', p='#8C95A3',
                       B='#C8962A', N='#8A6420', C='#FFFCF4', c='#DCD4C4', h='six',
                       K='#FFFCF4', k2='#DCD4C4', S='#FFD45A', s2='#C8962A', S3='#FFF2B0'),
}
SIX = ['#FFD45A', '#E07A3A', '#3FA7A0', '#7FC8E8', '#D4502E', '#C9D3DC']

SWORD = {'W': '#F4F7FA', 'V': '#A9B4C2', 'G': '#E8B848', 'n': '#6E4028'}


def _side_pal(rank):
    pal = dict(H3BASE)
    s = SLOTS[rank]
    # head letters keep outfits.py's; outfit slots use upper-case-safe keys prefixed '_'
    for k, v in s.items():
        pal['_' + k] = v
    if rank == 'Flickering':
        pal.update({'y': s['y'], 'Y': s['Y'], 'z': s['z']})
    return pal


# ---------------------------------------------------------------------------
# Heads for the side (facing right) and back views. Interior only (the outline is added);
# 16 wide, placed at box (4, 1) like the front head.
# ---------------------------------------------------------------------------
HEAD_SIDE = [
    "......HH.HHH....",
    "....hHHhhHHHh...",
    "..hHHhhhHhhhhh..",
    ".hHhhhhhhhHhhhj.",
    ".hhHhhhhhhhhHhhj",
    "hhhhhjhhhhhhhjhj",
    "hhhhjhhhhjhjsjhj",
    "hhhjjhhhhjsbbbsj",
    "hhjjhhhhjsssssss",
    "hhjjhhhkjsslllss",
    ".hjjhhkkjssddwss",
    ".hhjjhkkssseEWxs",
    "..hjjjkkssssssk.",
    "....jkkkssssk...",
]
HEAD_BACK = [
    "......HH.HHH....",
    "....hHHhhHHHhh..",
    "..hhHHhhhHHhhhh.",
    ".hhHHhhhhhHHhhhh",
    ".hhHhhhjhhhHhhhj",
    "hhhhhhjhhhhhhhjj",
    "hhhhhjhhhjhhhhjj",
    "hHhhjhhhhjhhhhjj",
    "hhhjhhhhjhhhhjjj",
    "khhjhhhjhhhhjjjk",
    "khhjjhhjjhhjjjjk",
    ".hjjjhjjjjhjjjj.",
    "..jjjjjjjjjjjj..",
    "....jkksskkj....",
]
# The hero's own heads are in hair.py: a bald head per view and the hair styles drawn over it.
# HEAD_SIDE and HEAD_BACK above stay the bases the companions and villagers edit.


def _edit_rows(rows, edits):
    """edits: [(x, y, 'text')]; a space keeps the cell, '.' clears it."""
    g = [list(r) for r in rows]
    for x0, y0, txt in edits:
        for i, ch in enumerate(txt):
            if ch != ' ':
                g[y0][x0 + i] = ch
    return [''.join(r) for r in g]


def _female_head(rows, extra):
    r = [list(x) + ['.'] * 2 for x in rows] + [list('.' * 18) for _ in range(5)]
    for x0, y0, s in extra:
        for i, ch in enumerate(s):
            r[y0][x0 + i] = ch
    return [''.join(x) for x in r]


def _eyes(rows, kind, side):
    """The eye of a side head, facing right (the front uses outfits.py's own rows). Open it is Lio's (handdrawn/lio/heads.py, TURNED): a lash right across, the white behind,
    the iris looking where they go. With the white in front they looked back out of the corner of the eye. It lies over beard, brow and freckles; whoever has a lash
    of another kind (glasses, a tortoise's lid) keeps the eye of their own head."""
    r = [list(x) for x in rows]
    if side:
        if kind not in ('blink', 'squeeze') and (rows[9][11:14] == 'lll' or rows[10][11:14] == 'ddw'):
            r[10][11:14] = 'wdd'; r[11][11:14] = 'WeE'
        if kind == 'blink':
            r[9][11:14] = 'sss'; r[10][11:14] = 'sss'; r[11][11:14] = 'lll'
        elif kind == 'squeeze':
            r[9][11:14] = 'sss'; r[10][11:14] = 'lls'; r[11][11:14] = 'sll'
    return [''.join(x) for x in r]


# ---------------------------------------------------------------------------
# Torsos (interior). Side: 8 x 7 at box (8, 18). Back: 10 x 7 at box (7, 18).
# Letters prefixed in the palette with '_' (T t u D L l and rank extras).
# ---------------------------------------------------------------------------
TORSO_SIDE = {
    'default': [".TTTTTT.", "TTTTtTTD", "TTTTtTTD", "TTTTtTTD", "LLLLLLlL", "TTTTtTTT", ".uuuuuu."],
    'Spark':   [".TTTTTT.", "TTTTTTTT", "TTtTTTtT", "TTTTTTTT", "DTDTDTDT", "D.D.D.D.", "........"],
    'Flame':   [".TTTTTT.", "TTTTtTTD", "TTTTtTTD", "TTTTtTTD", "LLLLLLlL", "TDTDTDTD", ".uuuuuu."],
    'Blaze':   ["FFFFFFFF", "FfFFfFFf", "TTTTtTTT", "TTTTtTTT", "LLLLLLlL", "TTTTtTTT", "TuuuuuuT"],
    'Torch':   [".TTTTTT.", "TTTTtTTT", "TDDDDDDT", "TTTTtTlT", "LLLLLLlL", "DDDDDDDD", ".uuuuuu."],
    'Beacon':  [".TTTTTT.", "TTTTtTDT", "TTTTtTDT", "TTTTtTDT", "LLLLLLlL", "TTTTtTDT", "TTTTtTDT"],
}
TORSO_SIDE = {k: [r[:4] + r[3:5] + r[4:] for r in v] for k, v in TORSO_SIDE.items()}
TORSO_SIDE['Flickering'] = TORSO_SIDE['Torch']
TORSO_SIDE['Keeper'] = TORSO_SIDE['Beacon']
TORSO_SIDE['Wick'] = TORSO_SIDE['default']

TORSO_BACK = {
    'default': [".TTTTTTTT.", "TTTtTTtTTT", "TTTtTTtTTT", "TTTtTTtTTT", "LLLLLLLLLL", "TTTtTTtTTT",
                ".uuuuuuuu."],
    'Spark':   [".TTTTTTTT.", "TTTTTTTTTT", "TTtTTTTtTT", "TTTTTTTTTT", "DTDTDTDTDT", "D.D.D.D.D.",
                ".........."],
    'Flame':   [".TTTTTTTT.", "TTTtTTtTTT", "TTTtTTtTTT", "TTTtTTtTTT", "LLLLLLLLLL", "DTDTDTDTDT",
                ".uuuuuuuu."],
    'Blaze':   ["FFFFFFFFFF", "FfFFfFFfFF", "TTTtTTtTTT", "TTTtTTtTTT", "LLLLLLLLLL", "TTTtTTtTTT",
                "TuuuuuuuuT"],
    'Torch':   [".TTTTTTTT.", "TTTtTTtTTT", "DDDDDDDDDD", "TTTtTTtTTT", "LLLLLLLLLL", "DDDDDDDDDD",
                ".uuuuuuuu."],
    'Beacon':  [".TTTTTTTT.", "TTTtTTtTTT", "TTTtTTtTTT", "TTTtTTtTTT", "TTTtLLtTTT", "TTTtTTtTTT",
                "TTTtTTtTTT"],
}
TORSO_BACK['Flickering'] = TORSO_BACK['Torch']
TORSO_BACK['Keeper'] = TORSO_BACK['Beacon']
TORSO_BACK['Wick'] = TORSO_BACK['default']

# coat back panel (Blaze, Beacon) over the top of the legs facing up; no tail in the side view
COAT_BACK = ["CCCcCCCcCC", "CCcCCCcCCC", "hhhhhhhhhh"]   # short, so the legs and boots show
# Keeper's cape, behind everything
CAPE_SIDE = ["..KK", ".KKk", "KKKk", "KKkk", "KKkk", "KKkk", "KKkk", "Kkkk", "hhhh"]
CAPE_BACK = ["KKKKKKKKKKKK", "KKKkKKKKkKKK", "KKKkKKKKkKKK", "KKKkKKKKkKKK", "KKkKKKKKKkKK",
             "KKkKKKKKKkKK", "KKkKKKKKKkKK", "KKkKKKKKKkKK", "hhhhhhhhhhhh"]

# the family lantern, hanging from the belt (3 x 4; the front view uses its own, from outfits.py)
LANTERN = [".L.", "LyL", "yYy", "zzz"]

# scarf wrap and the tail that sways
SCARF_SIDE = ["RRRRRRRRr", "rRRRrrrrq"]
SCARF_BACK = ["RRRRRRRRRR", "rrRRRrrrrq"]
TAILS = {
    'side': [["Rq", "Rr", ".Rq", ".rq"], ["Rq", "Rr", "Rq", ".rq"], ["RRq", "Rr.", ".Rq", "..q"]],
    'side_flow': [["RRRRq", "rrqq."], ["RRRq.", "rrrqq"], ["RRRRq", ".rrqq"]],
    'back': [["RR", "Rr", "Rr", "rq", "q."], ["RR", "Rr", "rR", "rq", ".q"], ["RR", "rR", "Rr", "qr", "q."]],
}


SCARF_COL = ('#EE6A58', '#C23A34', '#7E2228')


def _ribbon(pts, w0=3, w1=2):
    """A scarf tail along the path `pts` (frame coords), w0 px wide at the knot tapering to w1,
    lit on its upper/left edge. Returns cells (outline them with Canvas.part)."""
    segs = list(zip(pts, pts[1:]))
    total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs) or 1
    cells, done = {}, 0.0
    for (ax, ay), (bx, by) in segs:
        L = math.hypot(bx - ax, by - ay) or 1
        nx, ny = -(by - ay) / L, (bx - ax) / L          # normal
        if ny < 0 or (ny == 0 and nx < 0):
            nx, ny = -nx, -ny                           # point the normal down / right
        steps = int(L * 3) + 1
        for k in range(steps + 1):
            t = k / steps
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            w = w0 + (w1 - w0) * (done + L * t) / total
            n = max(1, int(round(w)))
            for j in range(n):
                q = (int(round(x + nx * (j - (n - 1) / 2))), int(round(y + ny * (j - (n - 1) / 2))))
                col = SCARF_COL[0] if j == 0 else SCARF_COL[2] if j == n - 1 and n > 2 else SCARF_COL[1]
                if cells.get(q) != SCARF_COL[0]:
                    cells[q] = col
        done += L
    return cells


def _scarf_tail(view, bob, wave, flow):
    """The long end of the red scarf, tied at his left shoulder: it hangs over the capelet on that
    side (viewer's right facing down, viewer's left facing up) and trails behind him facing right.
    It sways when standing (wave) and streams out when running (flow)."""
    w = (0, 1, 0, -1)[wave % 4]
    x, y = GX, GY + bob
    if view == 'right':
        if flow:
            pts = [(x + 8, y + 16), (x + 3, y + 16 + w), (x - 1, y + 17 - w), (x - 5, y + 17 + w)]
        else:
            pts = [(x + 8, y + 16), (x + 5, y + 18), (x + 4 + w, y + 22), (x + 4, y + 26 + (w > 0))]
        return _ribbon(pts, 3, 2)
    if view == 'up':
        # from behind: over his left shoulder and down that side, as the front shows (drawn on the
        # right here: the back view is mirrored afterwards, so it lands on the viewer's left)
        if flow:
            pts = [(x + 15, y + 16), (x + 18, y + 18), (x + 21 + w, y + 21), (x + 24, y + 23 - w)]
        else:
            pts = [(x + 15, y + 16), (x + 18, y + 18), (x + 19 - w, y + 21), (x + 20, y + 24 + (w > 0))]
        return _ribbon(pts, 2, 2)
    # facing down: it falls from the knot over the capelet and out to the side (viewer's right)
    if flow:
        pts = [(x + 17, y + 17), (x + 20, y + 18 + w), (x + 23, y + 18 - w), (x + 26, y + 19 + w)]
    else:
        pts = [(x + 17, y + 17), (x + 19, y + 19), (x + 20 + w, y + 21), (x + 21, y + 24 + (w > 0))]
    return _ribbon(pts, 2, 2)


# The hero's hooded capelet, worn over every rank's outfit and under the red scarf: no one else
# wears one. Light / mid / dark cloth, trim, trim shade, hood lining.
CAPELET = {
    'default':    ('#5468A8', '#3A4A80', '#283458', '#E8B848', '#B8862A', '#1C2440'),
    'Blaze':      ('#5468A8', '#3A4A80', '#283458', '#FBFAF6', '#D6D2DE', '#1C2440'),
    'Flickering': ('#4A3C6E', '#33294C', '#241C38', '#FF8A3D', '#C8542A', '#18122A'),
    'Beacon':     ('#FFFCF4', '#E6DECE', '#C4B8A2', '#FFD45A', '#C8962A', '#B4AA98'),
}
CAPELET['Keeper'] = CAPELET['Beacon']


def _capelet_cols(rank):
    return CAPELET.get(rank, CAPELET['default'])


def _shape(rows, cols, x0, y0):
    """rows of letters: C c k (cloth light/mid/dark), G g (trim), n (lining)."""
    C, c, k, G, g, n = cols
    pal = {'C': C, 'c': c, 'k': k, 'G': G, 'g': g, 'n': n}
    return {(x0 + i, y0 + j): pal[ch] for j, r in enumerate(rows) for i, ch in enumerate(r) if ch != '.'}


# facing down (24-wide grid, rows 16-20): open at the front so the tunic and scarf end show
CAPELET_FRONT = [
    "....CCCCCCCCCCCCCCcc....",
    "...CCCcCCCCCCCCCCcCcc...",
    "..CCCcCCCC....CCCcCcck..",
    "..CCcCCCc......cCCcCck..",
    "..GgGgGG........GgGgGg..",
]
HOOD_FRONT = ["...kk..............kk...", "..kck..............kck.."]   # rows 14-15, behind the head
CAPELET_SIDE = [                # rows 16-20, x 5-15: open at the chest, like the front one
    "..CCCCCcc..",
    ".CCCcCCCcck",
    "CCCcCCCcck.",
    "CCcCCCcck..",
    "GgGgGgGg...",
]
HOOD_SIDE = [                   # rows 14-18, x 4-8: the hood lies flat at the nape
    ".CCc.",
    "CCcnk",
    "Ccnnk",
    "Cccck",
    ".kkk.",
]
CAPELET_BACK = [                # rows 16-21, x 2-21
    "..CCCCCCCCCCCCCCcc..",
    ".CCCCcCCCCCCCCcCCcc.",
    "CCCCcCCCCCCCCCCcCcck",
    "CCCcCCCCCCCCCCCCcCck",
    "CCcCCCCCCCCCCCCCCcck",
    "GgGgGgGgGgGgGgGgGgGg",
]
HOOD_BACK = [                   # rows 18-23, x 7-16: hanging on the back below the scarf wrap
    "CnnnnnnnnC",
    "CCnnnnnncc",
    "CCCcCCcCck",
    ".CCcCCcck.",
    "..cCCcck..",
    "...kkkk...",
]

# ---------------------------------------------------------------------------
# Canvas with per-part outlines
# ---------------------------------------------------------------------------
class Canvas:
    def __init__(self, layers=False):
        self.px = {}
        # the hero's weapon is drawn on its own layers, behind (wb) and in front of (wf) the body,
        # so the game can put any weapon in his hands: weapon back, body, hair, weapon front
        self.wb = Canvas() if layers else self
        self.wf = Canvas() if layers else self

    def part(self, cells, outline=True):
        """cells: {(x, y): '#RRGGBB'}. Outline around the part, over what is behind it."""
        if outline:
            for (x, y) in cells:
                for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if q not in cells:
                        self.px[q] = OUT
        self.px.update(cells)

    def raw(self, cells):
        self.px.update(cells)


def _grid(rows, pal, x0, y0, prefix=''):
    out = {}
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == '.' or ch == ' ':
                continue
            key = prefix + ch if prefix and (prefix + ch) in pal else ch
            out[(x0 + i, y0 + j)] = pal[key]
    return out


def _hero_head(c, look, view, rows, pal, x0, y0):
    """The hero's bald head, then his hair over it. The hair is outlined only where it is not
    against the head, so the two read as one head: the same pixels the old one-piece head had."""
    _, style, colour = look_parts(look)
    pal = dict(pal, **COLOURS[colour])
    head = _grid(rows, pal, x0, y0)
    c.part(head)
    if not style:
        return
    dx, dy = HAIR[style].get(view + '_at', (0, 0))
    hair = _grid(HAIR[style][view], pal, x0 + dx, y0 + dy)
    c.raw(hair)
    for (x, y) in hair:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q not in hair and q not in head:
                c.px[q] = OUT


def _line(p0, p1):
    x0, y0 = p0
    x1, y1 = p1
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    return [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]


def _limb(p0, p1, light, dark, w=2, end=None, end_col=None):
    """A short 2 px limb; `end` draws a 2 x 2 hand / a 3 x 2 boot at p1."""
    cells = {}
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    off = (1, 0) if abs(dy) >= abs(dx) else (0, 1)
    for (x, y) in _line(p0, p1):
        cells[(x, y)] = light
        if w > 1:
            cells[(x + off[0], y + off[1])] = dark
    if end == 'hand':
        x, y = p1
        for q in ((x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)):
            cells[q] = end_col
    return cells


def _sword(c, hand, d, length, guard_w=1):
    """Sword in the hand pointing along pixel step d: one straight line from pommel to tip, so
    the hilt always lines up with the blade at every angle. Outlined so it reads on any ground."""
    dx, dy = d
    m = max(abs(dx), abs(dy))
    ux, uy = dx / m, dy / m
    hx, hy = hand
    # every pixel step the same (math.floor(v + 0.5), not round(), which rounds .5 to even and
    # makes a 2:1 blade step 2-1-3-1: a kink), so the blade is one straight line at any angle
    pts = [(math.floor(hx + ux * i + 0.5), math.floor(hy + uy * i + 0.5)) for i in range(-1, length + 2)]
    pommel, grip, guard, blade = pts[0], pts[1], pts[2], pts[3:]
    cells = {}
    for k, q in enumerate(blade):
        cells[q] = SWORD['W'] if k < len(blade) - 1 else SWORD['V']
    # shade one edge of the blade
    edge = (1, 0) if abs(uy) >= abs(ux) else (0, 1)
    for (bx, by) in blade[:-1]:
        q = (bx + edge[0], by + edge[1])
        if q not in cells and q not in pts:
            cells[q] = SWORD['V']
    # cross guard square to the blade
    gx, gy = guard
    px, py = int(round(-uy)), int(round(ux))
    for k in range(-guard_w, guard_w + 1):
        if k:
            cells[(gx + px * k, gy + py * k)] = SWORD['G'] if abs(k) < guard_w or guard_w == 1 else SWORD['n']
    cells[guard] = SWORD['G']
    cells[grip] = SWORD['n']
    cells[pommel] = SWORD['G']
    c.part(cells)
    return cells


# ---------------------------------------------------------------------------
# Slash arcs: a thin white-blue circle around the hero plus a gold crescent at the blade
# ---------------------------------------------------------------------------
ARC_W, ARC_B, ARC_G, ARC_G2 = '#FFFFFF', '#B8D8F4', '#F2D27A', '#FFF2C0'


def _arc(c, cx, cy, rx, ry, a0, a1, kind):
    """kind: 'thin' (2 px white-blue), 'gold' (thick gold crescent fading into the thin arc),
    'dots' (fading, every other pixel)."""
    cells = {}
    steps = int(abs(a1 - a0) * max(rx, ry) / 20) + 8
    for i in range(steps + 1):
        t = i / steps
        a = math.radians(a0 + (a1 - a0) * t)
        ca, sa = math.cos(a), math.sin(a)
        if kind == 'dots' and (i // 2) % 2:
            continue
        th = 1
        if kind == 'gold':
            th = 1 + int(round(3 * t ** 1.5))
        for k in range(th + 1):
            x = round(cx + ca * (rx - k))
            y = round(cy + sa * (ry - k * ry / rx))
            if kind == 'gold' and t > 0.45:
                col = ARC_W if k == 0 else (ARC_G2 if k < th - 1 else ARC_G)
            else:
                col = ARC_W if k == 0 else ARC_B
            cells[(x, y)] = col
    c.raw(cells)


def _sparkle(c, x, y):
    cells = {(x, y): '#FFFFFF'}
    for d in (1, 2):
        for q in ((x + d, y), (x - d, y), (x, y + d), (x, y - d)):
            cells[q] = '#FFFFFF' if d == 1 else ARC_B
    c.raw(cells)


# ---------------------------------------------------------------------------
# Poses. Values are shared by every direction; each view reads what it needs.
# ---------------------------------------------------------------------------
class Pose(dict):
    def __getattr__(self, k):
        return self.get(k, DEFAULT.get(k))


DEFAULT = dict(bob=0, lean=0, legs=((0, 0), (0, 0)), swing=0, sword='ready', eyes='open', wave=0,
               flow=False, arc=None, tint=None, fall=0, push=0, sparkle=None, hop=0, prev=None, off=None, side=None,
               kit=None, oh=None, fx=None, cast=None)

# sword poses: (hand dx, dy from the shoulder, blade step, length) per view
SWORD_POSES = {
    'right': {
        'ready': ((1, 4), (1, 1), 6), 'carry': ((-1, 4), (-2, 1), 7), 'windup': ((-2, 2), (-2, -1), 7),
        'raised': ((-3, -1), (-1, -1), 8), 'cut1': ((3, -2), (1, -1), 8), 'cut2': ((4, 1), (1, 0), 8),
        'cut3': ((3, 4), (1, 1), 8), 'follow': ((1, 5), (0, 1), 7), 'down': ((1, 4), (1, 2), 7),
        # side run attack, top to bottom: drawn back, raised behind the head, over the top,
        # cutting through level in front, down in front, finishing low by the ground
        'r_back': ((-3, 1), (-1, 0), 8), 'r_raised': ((-3, -2), (-1, -1), 9), 'r_low': ((3, -3), (2, -1), 8),
        'r_rise': ((5, 0), (1, 0), 8), 'r_high': ((4, 3), (1, 1), 8), 'r_follow': ((3, 5), (1, 2), 7),
    },
    'down': {
        'ready': ((1, 4), (1, 1), 7), 'carry': ((1, 4), (1, 2), 7), 'windup': ((2, 0), (1, -1), 7),
        'raised': ((2, -5), (1, -1), 8), 'cut1': ((3, -1), (1, 0), 8), 'cut2': ((0, 5), (-1, 1), 8),
        'cut3': ((-4, 5), (-1, 0), 8), 'follow': ((-6, 4), (-1, 1), 7), 'down': ((1, 4), (0, 1), 7),
        'r_back': ((4, -1), (1, 0), 7), 'r_raised': ((2, -5), (1, -1), 8), 'r_low': ((0, 5), (-1, 1), 8),
        'r_rise': ((-7, 4), (-1, 0), 8), 'r_high': ((-8, 2), (-2, -1), 8), 'r_follow': ((-5, 4), (-1, 1), 7),
    },
}
# facing up the swing goes away from the camera: wound back on the left (in view), then across
# the front of the hero (hidden by the body), ending low on the right behind the body.
SWORD_POSES['up'] = {
    'ready': ((-1, 4), (-1, 1), 7), 'carry': ((-1, 4), (-1, 2), 7), 'down': ((-1, 4), (0, 1), 7),
    'windup': ((-3, 0), (-1, -1), 7), 'raised': ((-3, -2), (-1, -2), 8), 'cut1': ((-1, -3), (1, -2), 5),
    'cut2': ((5, 0), (1, 0), 9), 'cut3': ((8, 2), (1, 1), 8), 'follow': ((9, 4), (1, 2), 7),
    'r_back': ((-3, 3), (-2, 1), 8), 'r_raised': ((-4, 0), (-2, -1), 8), 'r_low': ((-1, -4), (1, -1), 5),
    'r_rise': ((8, -3), (1, -1), 8), 'r_high': ((10, 1), (1, 1), 8), 'r_follow': ((10, 2), (1, 0), 8),
}
SWORD_POSES['down']['ready'] = ((1, 4), (1, 1), 8)
for _v, _rest in SWORD_POSES.items():
    _h, _d, _n = _rest['ready']
    SWORD_POSES[_v]['run'] = (_h, _d, _n) if _v == 'down' else (_h, (0, 1) if abs(_d[0]) == abs(_d[1]) and False else
                              ((1, 2) if _d[0] > 0 else (-1, 2)), _n)
# casters (staff, wand, quill): after raising it, the weapon is pointed at the target and held
# while the magic bursts at its tip
SWORD_POSES['right'].update({'c_point': ((5, 0), (1, 0), 8), 'c_hold': ((4, 1), (2, -1), 8)})
SWORD_POSES['down'].update({'c_point': ((-1, 5), (1, 2), 8), 'c_hold': ((0, 4), (1, 1), 8)})
# facing away the caster raises the weapon (or the open hand) at the side, out past the head, so
# the spell starts from it in view
SWORD_POSES['up'].update({'c_point': ((-5, -7), (0, -1), 7), 'c_hold': ((-5, -6), (0, -1), 7)})
CAST = {'cut1': 'c_point', 'cut2': 'c_point', 'cut3': 'c_point', 'follow': 'c_hold',
        'r_low': 'c_point', 'r_rise': 'c_point', 'r_high': 'c_point', 'r_follow': 'c_hold'}
BACK_HIDDEN = ('cut2', 'cut3', 'follow', 'r_rise', 'r_high', 'r_follow')  # arm reaches away: behind the body
BEHIND_HEAD = ('cut1', 'r_low')      # arm up in view, blade away behind the head

# the hero from behind, arm up in view: (hand from the capelet's edge, blade direction, length)
HERO_BACK_RAISE = {
    'windup': ((-2, 0), (-1, -1), 7), 'r_back': ((-2, 2), (-2, 1), 8),
    # raised in front of him: arm and hand hidden by the capelet and head, the blade rising past
    # his shoulder beside the head
    'raised': ((-1, 0), (-1, -2), 9), 'r_raised': ((-1, 0), (-1, -2), 9),
    'cut1': ((0, 0), (0, -1), 10), 'r_low': ((0, 0), (0, -1), 10),
}
HERO_BACK_TUCKED = ('raised', 'r_raised', 'cut1', 'r_low')

# slash arcs are drawn through the blade tip (see _swing_arc)


# ---------------------------------------------------------------------------
# Views
# ---------------------------------------------------------------------------
def _no_hand_lantern(rows):
    """outfits.py's front sprite carries the lantern in the right hand; take it out (it hangs from the
    belt in the field and in battle, so both hands are free) and re-outline what was behind it."""
    g = [list(r) for r in rows]
    for y in range(24, 32):
        for x in range(0, 7):
            if g[y][x] in 'LyYzo':
                g[y][x] = '.'
    for y in range(24, 32):
        for x in range(0, 8):
            if g[y][x] == '.' and any(0 <= x + a < 24 and 0 <= y + b < 32 and g[y + b][x + a] not in '.o'
                                      for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                g[y][x] = 'o'
    return [''.join(r) for r in g]


# blade directions in order of angle, to tilt the sword with the arm swing while running
TILT = [(1, 0), (2, 1), (1, 1), (1, 2), (0, 1), (-1, 2), (-1, 1), (-2, 1), (-1, 0)]


def _tilted(d, t):
    """Turn blade step d by t notches (positive = clockwise on screen)."""
    if not t:
        return d
    m = max(abs(d[0]), abs(d[1]))
    a = math.atan2(d[1] / m, d[0] / m)
    k = min(range(len(TILT)), key=lambda q: abs(math.atan2(TILT[q][1], TILT[q][0]) - a))
    return TILT[max(0, min(len(TILT) - 1, k + t))]


def _arm3(sh, hand, sleeve, hand_col, side):
    """A 3 px front-view arm: light sleeve, a shaded inner edge, the hand at the end."""
    cells = _limb(sh, hand, sleeve, _darken(sleeve))
    # the third sleeve column follows the same line as the other two (a line to a different end
    # point steps at other rows and left a 1 px gap that the outline filled in black)
    for (x, y) in _line(sh, hand):
        if y < hand[1]:
            cells.setdefault((x + (-1 if side < 0 else 2), y), sleeve)
    for q in ((hand[0], hand[1]), (hand[0] + 1, hand[1]), (hand[0], hand[1] + 1), (hand[0] + 1, hand[1] + 1)):
        cells[q] = hand_col
    return cells


def _blade_tilt(p):
    """Running, the sword turns a notch with the arm swing: forward, then back."""
    return (p.swing > 0) - (p.swing < 0)


def _swing_sign(p):
    return (p.swing > 0) - (p.swing < 0)


FRONT_AXIS = 2 * GX + 23       # mirror about the body's centre line (x' = FRONT_AXIS - x)


class _Mirror:
    """Draws onto a canvas mirrored left to right."""
    def __init__(self, c, axis):
        self.c, self.axis = c, axis

    def part(self, cells, outline=True):
        self.c.part({(self.axis - x, y): v for (x, y), v in cells.items()}, outline)

    def raw(self, cells):
        self.c.raw({(self.axis - x, y): v for (x, y), v in cells.items()})


def _front(look, rank, p):
    """Facing down. Head, torso and outfit come from outfits.py's front sprite; both arms are redrawn
    as limbs and each leg moves as its own piece, so they swing and stride freely."""
    rows, pal, _ = _ranked_parts(look, rank)
    rows = _no_hand_lantern(rows)
    face, style, _ = look_parts(look)
    plain = _ranked_parts(face + '/none', rank)[0] if style else rows     # the outfit with no hair
    g = [list(r) for r in rows]
    if p.eyes in ('blink', 'squeeze'):
        for y in (10, 11, 12):
            for x in range(24):
                if g[y][x] in 'lwdWEe':
                    g[y][x] = 's'
        for x in (8, 9, 10, 13, 14, 15):
            g[12][x] = 'l'
        if p.eyes == 'squeeze':
            g[11][8] = g[11][15] = 'l'
            g[12][8] = g[12][15] = 's'
    # sleeve colour, before the arms are taken out
    sleeve = None
    for ch in ('M', 'm', 'A', 'O', 'c', 't', 'i', 'F'):
        if ch in pal and any(ch in rows[y][17:20] for y in range(19, 23)):
            sleeve = pal[ch]
            break
    sleeve = sleeve or '#F2C450'
    # take both arms out (the scarf tail stays); the torso edge gets its outline back
    lo = 0
    for y in range(18, 25):
        for x in list(range(lo, 7)) + list(range(17, 22)):
            if g[y][x] not in 'Rrq':
                g[y][x] = '.'
        for x in (7, 16):
            if g[y][x] not in '.Rrq':
                g[y][x] = 'o'
    c = Canvas(layers=True)
    bob = p.bob
    cape = _capelet_cols(rank)
    c.part(_shape(HOOD_FRONT, cape, GX, GY + 14 + bob))     # the hood's rim, behind his head
    # legs: each one moves as a piece. Facing down, the leg in front comes toward the camera
    # (lower on screen), the one behind goes away (higher), and a long stride spreads them.
    def leg_shift(dx, lift, side):
        spread = 1 if abs(dx) >= 3 else 0
        return (side * spread, -lift + (1 if dx >= 2 else -1 if dx <= -2 else 0))
    shifts = {'L': leg_shift(p.legs[0][0], p.legs[0][1], -1), 'R': leg_shift(p.legs[1][0], p.legs[1][1], 1)}
    cells, top = {}, {}
    legs = {'L': {}, 'R': {}}
    for y, row in enumerate(g):
        for x, ch in enumerate(row):
            if ch == '.':
                continue
            if y >= 25 and 6 <= x <= 17:
                legs['L' if x <= 11 else 'R'][(x, y)] = pal[ch]
                continue
            if 15 <= y <= 21 and x >= 19 and plain[y][x] in 'Rrqo' and ch in 'Rrqo':
                continue        # the old short scarf end: the long tail (_scarf_tail) replaces it
            dy = bob if y < 25 else 0
            cells[(GX + x, GY + y + dy)] = pal[ch]
            if y <= 17:
                top[(GX + x, GY + y + dy)] = pal[ch]
    above = HAIR[style].get('above', []) if style else []      # hair rising over the head's box
    for j, row in enumerate(above):
        for x, ch in enumerate(row):
            if ch != '.':
                cells[(GX + x, GY + j - len(above) + bob)] = top[(GX + x, GY + j - len(above) + bob)] = pal[ch]
    for k, piece in legs.items():
        sx, sy = shifts[k]
        out = {(GX + x + sx, GY + y + sy): col for (x, y), col in piece.items()}
        if sy > 0:      # stretch the top row down so the leg stays joined to the hip
            for (x, y), col in piece.items():
                if y == 25:
                    for f in range(sy):
                        out.setdefault((GX + x + sx, GY + 25 + f), col)
        c.raw(out)
    hand_col = pal.get('s')
    # arms, sword and lantern are laid out with the sword on the viewer's right, then mirrored:
    # the hero holds his weapon in his RIGHT hand (viewer's left facing down), the lantern hangs
    # on his left hip
    m = _Mirror(c, FRONT_AXIS)
    sh = (GX + 17, GY + 19 + bob)
    sw = _swing_sign(p)
    (hdx, hdy), d, n = _main_pose('down', p, 'down')
    if p.sword in _rest(p) or p.sword is None:
        hdy += sw                           # arm forward: hand comes toward the camera
        d = _tilted(d, max(0, -_blade_tilt(p)))   # 45 degrees, steeper on the back swing; never flat
    hand = (sh[0] + hdx, sh[1] + hdy)
    osh = (GX + 6, GY + 19 + bob)
    ohand = p.kit.stance.off_hand('down', p, osh, hand, d) if p.kit is not None else None
    if ohand:
        pass
    elif p.off:
        ohand = (osh[0] + (-3 if p.off[0] < 0 else 1), osh[1] + (1 if p.off[0] < 0 else 5) + min(0, p.off[1]))
    else:
        ohand = (osh[0] - 1 + (1 if sw > 0 else 0), osh[1] + 4 - sw)
    _note(p, 'down', hand, d, n, ohand)
    behind = p.kit.stance.behind('down', p) if p.kit is not None else p.sword in ('raised', 'r_raised')
    if behind:
        _front_wpn(c, hand, d, n, p, 'back')
    c.raw(cells)
    # the lantern on his left hip, swaying a little as he moves
    m.part(_grid(LANTERN, pal, GX + 7 - sw, GY + 23 + bob))
    # off arm (viewer's left): swings against the sword arm; in attacks it reaches or is thrown back
    if p.kit is not None and p.kit.stance.main_first('down', p):
        m.part(_arm3(sh, hand, sleeve, hand_col, 1))
        m.part(_arm3(osh, ohand, sleeve, hand_col, -1))
    else:
        m.part(_arm3(osh, ohand, sleeve, hand_col, -1))
        m.part(_arm3(sh, hand, sleeve, hand_col, 1))
    _off_item(c, 'down', ohand, p, mirror=True)
    # the capelet over the shoulders, then the head and scarf wrap back on top of it
    c.part(_shape(CAPELET_FRONT, cape, GX, GY + 16 + bob))
    c.raw(top)
    c.part(_scarf_tail('down', bob, p.wave, p.flow))        # the long scarf end, over the capelet
    if not behind:
        _front_wpn(c, hand, d, n, p, 'front')
    _kit_extra(c, 'down', p)
    return c


def _darken(col, t=0.25):
    r, g, b = (int(col[i:i + 2], 16) for i in (1, 3, 5))
    o = (0x2B, 0x22, 0x30)
    return '#%02X%02X%02X' % tuple(int(v * (1 - t) + w * t) for v, w in zip((r, g, b), o))


# ---------------------------------------------------------------------------
# The side and three-quarter views take their torso, trousers and boots from the front outfit
# (outfits.py), so every rank keeps its breastplate, buckle, sash and boots from every side
# ---------------------------------------------------------------------------
_FRONT_CACHE = {}


def _lum(col):
    return sum(int(col[i:i + 2], 16) * w for i, w in ((1, 0.3), (3, 0.59), (5, 0.11)))


def _front_outfit(look, rank):
    """(torso, legs) read off the front sprite. torso: 7 rows (18-24) of the chest's 8 colours,
    the scarf end and inner lines filled from beside them. legs: for rows 25-30 a (light, dark) pair."""
    face = look.split('/')[0]
    key = (face, rank)
    if key not in _FRONT_CACHE:
        rows, pal, _ = _ranked_parts(face + '/none', rank)
        torso = []
        for y in range(18, 25):
            row = []
            for x in range(8, 16):
                ch = rows[y][x]
                if ch in 'Rrqo.':           # the scarf end / an inner line: the nearest cloth beside it
                    for dx in (1, -1, 2, -2, 3, -3, 4):
                        c2 = rows[y][x + dx] if 8 <= x + dx < 16 else 'o'
                        if c2 not in 'Rrqo.':
                            ch = c2
                            break
                row.append(pal.get(ch, pal.get('o')))
            torso.append(row)
        legs, last = {}, None
        for y in range(25, 31):
            cols = [pal[ch] for ch in rows[y][7:11] if ch not in 'o.']
            if cols:
                last = (max(cols, key=_lum), min(cols, key=_lum))
            legs[y] = last
        _FRONT_CACHE[key] = (torso, legs)
    return _FRONT_CACHE[key]


def _torso_from_front(look, rank, x0, y0, view):
    """The chest turned: 'side' shows his right side with the middle of the chest (the buckle) at the
    front edge, the far half gone and a shaded back; 'dr' shows most of the front, his right side
    in shade at the left."""
    torso, _ = _front_outfit(look, rank)
    pick = [-1, 0, 0, 1, 1, 2, 3, 4, 5] if view == 'side' else [-1, 0, 1, 2, 3, 4, 5, 6, 7]
    cells = {}
    for j, row in enumerate(torso):
        for i, k in enumerate(pick):
            col = _darken(row[0], 0.35) if k < 0 else row[k]
            if view == 'side' and i <= 2:
                col = _darken(col, 0.2)     # the back, turned from the light
            if (j == 0 or j == len(torso) - 1) and i in (0, len(pick) - 1):
                continue                    # round the corners
            cells[(x0 + i, y0 + j)] = col
    return cells


def _hero_leg(look, rank, hip, ank, foot, far=False):
    """One of the hero's legs, coloured row by row like the front outfit's: trousers, boot shaft,
    boot cap. foot: the boot's cells (dx, dy) from the ankle (dy 0 = the cap row, 1 = the sole)."""
    span = max(1, ank[1] - hip[1])
    cells = {}
    for (x, y) in _line(hip, ank):
        fy = 25 + round((y - hip[1]) / span * 3.4)
        for dx, light in ((0, True), (1, True), (2, False)):
            cells[(x + dx, y)] = _leg_cols(look, rank, fy, light)
    bx, by = ank
    for (fx, fy) in foot:
        cells[(bx + fx, by + fy)] = _leg_cols(look, rank, 29 + fy, fy == 0 or fx == 0)
    if far:
        cells = {q: _darken(v, 0.22) for q, v in cells.items()}
    return cells


def _leg_cols(look, rank, y, light):
    """A leg pixel's colour on row y (25 hip .. 30 boot), from the front outfit's legs."""
    _, legs = _front_outfit(look, rank)
    pair = legs[max(25, min(30, y))]
    return pair[0] if light else pair[1]


def _hem(cells_rows, rank):
    """Paint the hem row 'h' of a coat: gold, or the six Beacon colours for the Keeper."""
    h = SLOTS[rank].get('h')
    out = []
    for row in cells_rows:
        if 'h' in row and h == 'six':
            row = ''.join(str(i % 6) if ch == 'h' else ch for i, ch in enumerate(row))
        out.append(row)
    return out


def _side_parts_pal(rank):
    pal = _side_pal(rank)
    s = SLOTS[rank]
    for i, col in enumerate(SIX):
        pal['_' + str(i)] = col
    pal['_h'] = s.get('h', s.get('D')) if s.get('h') != 'six' else SIX[0]
    pal['_k'] = s.get('k2', s.get('c', s['t']))
    pal['_K'] = s.get('K', s['T'])
    return pal


def _is_char(look):
    """A companion (companions.py) passes itself as `look`; the hero passes a string: 'male' / 'female',
    or with a hair style and colour, 'female/short/black' (see hair.look_parts)."""
    return not isinstance(look, str)


def _kit(look, rank):
    """(palette, outfit slots) for the side and back views."""
    if _is_char(look):
        pal = dict(look.pal)
        for k, v in look.slots.items():
            pal['_' + k] = v
        pal.setdefault('_h', look.slots.get('D', '#E8B04B'))
        return pal, look.slots
    return _side_parts_pal(rank), SLOTS[rank]


REST_POSES = ('ready', 'carry', 'down', 'run')


def _main_pose(view, p, default):
    """(hand offset from the shoulder, weapon direction, length) of the main hand: the class
    stance's own pose (armory.py), or the sword's."""
    name = p.sword or default
    if p.kit is not None and name in p.kit.stance.poses.get(view, {}):
        return p.kit.stance.poses[view][name]
    return SWORD_POSES[view][name]


def _rest(p):
    """Poses where the weapon hand swings with the stride."""
    return p.kit.stance.rest if p.kit is not None else REST_POSES


def _layer(c, layer):
    return c.wb if layer == 'back' else c.wf


def _put(c, layer, draw, mirror=False):
    """Draw a weapon piece on its layer (mirrored into the right hand facing down)."""
    t = Canvas()
    draw(_Mirror(t, FRONT_AXIS) if mirror else t)
    _layer(c, layer).px.update(t.px)
    return t.px


def _front_wpn(c, hand, d, n, p, layer):
    if p.kit is not None:
        _put(c, layer, lambda t: p.kit.draw(t, 'down', hand, d, n, p), mirror=True)
    else:
        _put(c, layer, lambda t: _sword(t, hand, d, n, guard_w=2), mirror=True)


def _kit_extra(c, view, p):
    """What the weapon kit adds besides the weapon in hand (the bow's quiver on his back)."""
    if p.kit is not None and getattr(p.kit, 'extra', None):
        p.kit.extra(c, view, p)


def _note(p, view, hand, d, n, off):
    """Remember where the hands are for the class's effects and the off-hand item (screen
    coordinates of the view as drawn: facing down, already mirrored into the right hand)."""
    if p.kit is None:
        return
    m = (lambda q: (FRONT_AXIS - q[0], q[1])) if view == 'down' else (lambda q: q)
    p['_hand'], p['_off'], p['_d'], p['_n'] = m(hand), m(off) if off else None, d, n
    p['_lay'] = (hand, off)                 # the same in the layout the view draws in


def _off_item(c, view, hand, p, mirror=False):
    """The class's off-hand item (shield, second dagger, the bow) on the layer the stance picks."""
    k = p.kit
    if k is not None and k.draw_off is not None:
        _put(c, k.stance.off_layer(view, p), lambda t: k.draw_off(t, view, hand, p), mirror)


def _wpn(look, c, hand, d, n, guard_w=1, fist=None, layer='front', view='right', p=None):
    """The main weapon: the hero's sword (or class weapon), or a companion's own weapon. `fist`
    (a skin colour): the hero's hand closes over the grip and is seen holding it. The hero's
    weapon goes on its own layer (behind or in front of the body); the fist is his own (body)."""
    if not _is_char(look):
        t = Canvas()
        if p is not None and p.kit is not None:
            p.kit.draw(t, view, hand, d, n, p)
        else:
            _sword(t, hand, d, n, guard_w)
        cells = t.px
        if fist:
            hx, hy = hand
            sh = _darken(fist, 0.2)
            f = {(hx, hy): fist, (hx + 1, hy): fist, (hx, hy + 1): sh, (hx + 1, hy + 1): sh}
            c.part(f)
            if layer == 'front':        # the weapon goes round the fist, the guard and pommel
                cells = {q: v for q, v in cells.items() if q not in f}     # either side of it
        _layer(c, layer).px.update(cells)
        return
    if look.weapon:
        look.weapon(look, c, hand, d, n)
    else:
        blade = _sword(c, hand, d, n, guard_w)
        if fist and not _is_char(look):
            # a fist wrapped round the grip, 3 px across it, outlined; then the guard, pommel and
            # blade back over the fist's outline so the sword still reads through the hand
            hx, hy = hand
            sh = _darken(fist, 0.2)
            f = {(hx, hy): fist, (hx + 1, hy): fist, (hx, hy + 1): sh, (hx + 1, hy + 1): sh}
            c.part(f)
            # the guard and pommel stick out either side of the fist; the blade over its outline
            c.raw({q: v for q, v in blade.items() if q not in f})


def _lean(c, weapon, look, hand, d, n):
    """A pole held upright, drawn leaning forward: only its shaft is put aslant, row by row; the head on it, and what hangs from it (a pennant, a lantern), move as one."""
    t = Canvas()
    weapon(look, t, hand, d, n)
    (hx, hy), top = hand, hand[1] - weapon.pole
    by = lambda y: round((hy - max(y, top)) * 0.34)
    wood = [t.px.get((hx + i, hy + 2)) for i in (0, 1)]
    hangs = {q for q, v in t.px.items() if q[0] > hx and q[1] > top and v != OUT and v not in wood}
    hangs = hangs if len(hangs) > 4 else set()          # (a leaf or a ring sits on the shaft)
    rim = {(x + i, y + j) for x, y in hangs for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))}
    out, over = {}, {}
    for (x, y), v in t.px.items():
        if (x, y) in hangs:
            if x <= hx + 2:                             # (the shaft behind it)
                out[(x + by(y), y)] = OUT if x > hx + 1 else wood[1]
        elif v == OUT and (x, y) in rim and x > hx + 2:
            out[(x + by(top), y)] = OUT
        else:
            (out if v == OUT else over)[(x + by(y), y)] = v
    over.update({(x + by(top), y): t.px[(x, y)] for x, y in hangs})
    c.raw(out)
    c.raw(over)


def _side(look, rank, p):
    """Facing right."""
    pal, s = _kit(look, rank)
    c = Canvas(layers=not _is_char(look))
    bob, lean = p.bob, p.lean
    ox, oy = GX + p.push, GY

    def g(rows, x, y, outline=True):
        c.part(_grid(rows, pal, ox + x, oy + y, prefix='_'), outline)

    if p.fall:
        return c
    # cape (Keeper) and coat tail, furthest back
    if rank == 'Keeper':
        g(_hem(CAPE_SIDE, rank), 5 + lean, 18 + bob)
    if not _is_char(look):
        c.part({(x + lean + p.push, y): v for (x, y), v in _scarf_tail('right', bob, p.wave, p.flow).items()})
    # far arm (sleeve shade) and far leg
    sh = (ox + 13 + lean, oy + 19 + bob)
    (hdx, hdy), d, n = _main_pose('right', p, 'ready')
    if p.sword in _rest(p):
        hdx += p.swing
        d = _tilted(d, -_blade_tilt(p))     # the sword turns with the arm swing
        if not _is_char(look) and (p.kit is None or p.kit.stance.hold_out):
            hdx += 2                        # the hand held out in front of him, clear of the body
        if _is_char(look) and getattr(look.weapon, 'pole', False):
            hdx, hdy = 4, 4                 # a hand on a pole (below)
    hand = (sh[0] + hdx, sh[1] + hdy)
    sh_far = (ox + 10 + lean, oy + 19 + bob)
    far_hand = p.kit.stance.off_hand('right', p, sh_far, hand, d) if p.kit is not None else None
    if not far_hand:
        far_hand = (sh_far[0] + p.off[0], sh_far[1] + p.off[1]) if p.off else (sh_far[0] - p.swing, sh_far[1] + 4)
    _note(p, 'right', hand, d, n, far_hand)
    c.part(_limb(sh_far, far_hand, s['a'], _darken(s['a']),
                 end='hand', end_col=_darken(s['g'], 0.15)))
    if _is_char(look) and look.offhand:
        look.offhand(c, 'side', far_hand, p)
    _off_item(c, 'side', far_hand, p)
    (fdx, flift), (ndx, nlift) = p.legs

    def leg(hipx, dx, lift, light, dark, boot, boot_d):
        hip = (ox + hipx, oy + 25)
        ank = (ox + hipx + dx, oy + 29 - lift)
        if not _is_char(look):
            c.part(_hero_leg(look, rank, hip, ank, ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (3, 1)),
                             far=light == s['p']))
            return
        cells = _limb(hip, ank, light, light)
        cells.update({(x + 2, y): dark for (x, y) in _line(hip, ank)})
        bx, by = ank
        for q in ((bx, by), (bx + 1, by), (bx + 2, by), (bx, by + 1), (bx + 1, by + 1), (bx + 2, by + 1),
                  (bx + 3, by + 1)):
            cells[q] = boot if q[1] == by else boot_d
        c.part(cells)

    leg(9, fdx, flift, s['p'], _darken(s['p']), s['N'], _darken(s['N']))
    leg(12, ndx, nlift, s['P'], s['p'], s['B'], s['N'])
    behind = p.kit.stance.behind('right', p) if p.kit is not None else p.sword in ('windup',)
    if behind:
        _wpn(look, c, hand, d, n, fist=s['g'], layer='back', p=p)  # wound back: behind the body and head
    # torso, scarf, head
    if _is_char(look):
        if look.back_item:
            look.back_item(look, c, 'side', ox + lean, oy + bob, p)
        g(look.torso_side, 7 + lean, 18 - look.collar + bob)
        if look.extras:
            look.extras(look, c, 'side', ox + lean, oy + bob, p)
    else:
        c.part(_torso_from_front(look, rank, ox + 7 + lean, oy + 18 + bob, 'side'))
    # the lantern hangs on the far hip: hidden by the body in this view
    if not _is_char(look):
        g(SCARF_SIDE, 7 + lean, 15 + bob)
    if _is_char(look):
        head = _eyes(look.head_side, p.eyes, True)
    else:
        head = BALD_SIDE
        if p.eyes in ('blink', 'squeeze'):          # closed: a line through the middle of the eye,
            head = [list(r) for r in head]          # well clear of the blush and mouth below
            for y in (9, 10, 11):
                head[y][11:14] = 'sss'
            head[10][11:14] = 'lll' if p.eyes == 'blink' else 'lls'
            if p.eyes == 'squeeze':
                head[9][13] = head[11][13] = 'l'
            head = [''.join(r) for r in head]
    hb = bob if p.eyes != 'squeeze' else bob
    pole = _is_char(look) and getattr(look.weapon, 'pole', False)
    if pole:                                        # it leans forward out of the hand and passes behind the head: the face is free, the arm no longer than any other
        _lean(c, look.weapon, look, hand, d, n)
    if not _is_char(look):
        c.part(_shape(HOOD_SIDE, _capelet_cols(rank), ox + 4 + lean, oy + 14 + bob))
    if _is_char(look):
        c.part(_grid(head, pal, ox + 4 + lean, oy + 1 + hb))
    else:                               # the hero's taller head, set 2 px back and 1 px higher
        _hero_head(c, look, 'side', head, pal, ox + 2 + lean, oy + hb)
    # near arm + sword: the hero's is a full sleeve and hand, as in the front view
    arm = _limb(sh, hand, s['A'], s['a'], end='hand', end_col=s['g']) if _is_char(look) else \
        _arm3(sh, hand, s['A'], s['g'], 1)
    if s.get('S'):
        arm.update({(sh[0] - 1, sh[1] - 1): s['S'], (sh[0], sh[1] - 1): s['S3'],
                    (sh[0] + 1, sh[1] - 1): s['S'], (sh[0] - 1, sh[1]): s['s2'],
                    (sh[0], sh[1]): s['S'], (sh[0] + 1, sh[1]): s['S'], (sh[0] + 2, sh[1]): s['s2']})
    c.part(arm)
    if not _is_char(look):
        # the capelet over the near shoulder, the scarf wrap back on top of it
        c.part(_shape(CAPELET_SIDE, _capelet_cols(rank), ox + 5 + lean, oy + 16 + bob))
        g(SCARF_SIDE, 7 + lean, 15 + bob, outline=False)
        if p.sword in _rest(p):
            below = {q: v for q, v in arm.items() if q[1] > oy + 20 + bob}   # the forearm and hand
            if below:                                                         # come out from under it
                c.part(below)
        else:
            c.part(arm)         # swinging: the whole arm comes out over the capelet
    if pole:                                        # the hand closes round it
        c.part({(hand[0] + i, hand[1] + j): s['g'] if j < 1 else _darken(s['g'], 0.2) for i in range(0, 3) for j in (0, 1)})
    elif not behind:
        _wpn(look, c, hand, d, n, fist=s['g'], p=p)
    _kit_extra(c, 'right', p)
    return c


def _back(look, rank, p):
    """Facing up (away from the camera)."""
    pal, s = _kit(look, rank)
    c = Canvas(layers=not _is_char(look))
    bob = p.bob
    ox, oy = GX, GY + p.push
    kit = p.kit

    def g(rows, x, y, outline=True):
        c.part(_grid(rows, pal, ox + x, oy + y, prefix='_'), outline)

    (hdx, hdy), d, n = _main_pose('up', p, 'ready')
    if p.sword in _rest(p):
        hdy -= _swing_sign(p)               # arm forward: hand goes away from the camera
        d = _tilted(d, _blade_tilt(p))
    sh_l = (ox + 6, oy + 19 + bob)
    sh_r = (ox + 17, oy + 19 + bob)
    hand_s = (sh_l[0] + hdx, sh_l[1] + hdy)
    arm_l = sh_l                # where the swinging arm starts
    if kit is not None:
        if p.sword in kit.stance.up_raise:
            arm_l = (ox + 3, oy + 18 + bob)         # out at the capelet's edge
            hand_s = (arm_l[0] + hdx, arm_l[1] + hdy)
    elif not _is_char(look) and p.sword in HERO_BACK_RAISE:
        # the capelet hides the shoulder: the arm comes out at its edge, out and up past it
        arm_l = (ox + 3, oy + 18 + bob)
        (hdx, hdy), d, n = HERO_BACK_RAISE[p.sword]
        hand_s = (arm_l[0] + hdx, arm_l[1] + hdy)
    kit_off = kit.stance.off_hand('up', p, sh_r, hand_s, d) if kit is not None else None
    if kit is not None:
        hidden = p.sword in kit.stance.up_hidden
    else:
        hidden = p.sword in BACK_HIDDEN or (not _is_char(look) and p.sword in HERO_BACK_TUCKED)
    if kit is not None:
        _note(p, 'up', hand_s, d, n, kit_off)
    if hidden:
        # the arm reaches across the front: arm and sword sit behind the body. The hero's hand
        # stays up under the capelet, so only the blade comes out below it
        if not _is_char(look) and (kit is None or kit.stance.tuck):
            hand_s = (hand_s[0], min(hand_s[1], oy + 19 + bob))
        c.part(_limb(sh_l, hand_s, s['a'], _darken(s['a']), end='hand', end_col=_darken(s['g'], 0.15)))
        _wpn(look, c, hand_s, d, n, fist=_darken(s['g'], 0.15), layer='back', view='up', p=p)
    # legs
    (llx, llift), (rlx, rlift) = p.legs
    for hipx, lift in ((9, llift), (13, rlift)):
        hip = (ox + hipx, oy + 25)
        ank = (ox + hipx, oy + 29 - lift)
        if not _is_char(look):
            c.part(_hero_leg(look, rank, hip, ank, ((0, 0), (1, 0), (0, 1), (1, 1))))
            continue
        cells = _limb(hip, ank, s['P'], s['p'])
        for q in ((ank[0], ank[1]), (ank[0] + 1, ank[1]), (ank[0], ank[1] + 1), (ank[0] + 1, ank[1] + 1)):
            cells[q] = s['B'] if q[1] == ank[1] else s['N']
        c.part(cells)
    # free hand on the right (shield / bow / off-hand dagger go here)
    off_hand = kit_off
    if off_hand:
        pass
    elif p.off:
        off_hand = (sh_r[0] + (3 if p.off[0] < 0 else 2), sh_r[1] + max(1, 3 + p.off[1]))
        if not _is_char(look):              # the hero's free hand stays under the capelet
            off_hand = (off_hand[0], min(off_hand[1], oy + 19 + bob))
    else:
        off_hand = (sh_r[0] + (1 if p.swing < 0 else 0), sh_r[1] + 4 - (1 if p.swing < 0 else 0))
    hang = []                   # the hero's arms that hang free: drawn again below the capelet's hem
    if kit is not None and kit.stance.off_hidden('up', p):
        c.part(_limb(sh_r, off_hand, s['a'], _darken(s['a']), end='hand', end_col=_darken(s['g'], 0.15)))
    else:
        c.part(_limb(sh_r, off_hand, s['A'], s['a'], end='hand', end_col=s['g']))
        if not _is_char(look) and not p.off and not kit_off:
            hang.append(_arm3(sh_r, off_hand, s['A'], s['g'], 1))
    _off_item(c, 'up', off_hand, p)
    if kit is not None and p.sword in _rest(p) and not hidden:
        c.part(_limb(sh_l, hand_s, s['A'], s['a'], end='hand', end_col=s['g']))
        if not _is_char(look):
            hang.append(_arm3(sh_l, hand_s, s['A'], s['g'], -1))
    elif kit is None and (not p.sword or p.sword in ('ready', 'carry', 'down', 'run')):
        c.part(_limb(sh_l, (sh_l[0] - 1, sh_l[1] + 4 - (1 if p.swing > 0 else 0)), s['A'], s['a'],
                     end='hand', end_col=s['g']))
    if rank == 'Keeper':
        g(_hem(CAPE_BACK, rank), 6, 17 + bob)
    if _is_char(look):
        g(look.torso_back, 7 - look.torso_dx, 18 - look.collar + bob)
        if look.extras:
            look.extras(look, c, 'up', ox, oy + bob, p)
    else:
        g(TORSO_BACK[rank], 7, 18 + bob)
    if _is_char(look) and look.offhand:
        # from behind, the arm carrying an item hangs outside the body: draw it over the torso edge
        look.offhand(c, 'up', off_hand, p)       # the item is in front of the arm: behind it here
        c.part(_limb(sh_r, off_hand, s['A'], s['a'], end='hand', end_col=s['g']))
    if _is_char(look) and look.back_item:
        look.back_item(look, c, 'up', ox, oy + bob, p)
    if rank in ('Blaze', 'Beacon'):
        g(_hem(COAT_BACK, rank), 7, 24 + bob)
    # lantern on the right hip, hanging from the belt
    if rank != 'Keeper' and not _is_char(look):
        c.part(_grid(LANTERN, pal, ox + 14 + (1 if p.swing < 0 else 0), oy + 23 + bob))
    if not _is_char(look):
        cape = _capelet_cols(rank)
        c.part(_shape(CAPELET_BACK, cape, ox + 2, oy + 16 + bob))
        g(SCARF_BACK, 7, 16 + bob)
        c.part(_shape(HOOD_BACK, cape, ox + 7, oy + 18 + bob))     # the hood, hanging below the wrap
        g(SCARF_BACK, 7, 16 + bob, outline=False)
        for arm in hang:
            below = {q: v for q, v in arm.items() if q[1] > oy + 21 + bob}
            if below:
                c.part(below)
    if p.sword in BEHIND_HEAD and not hidden and kit is None:
        _wpn(look, c, hand_s, d, n, fist=s['g'], layer='back', view='up', p=p)   # behind the head
    if _is_char(look):
        c.part(_grid(look.head_back, pal, ox + 4, oy + 1 + bob))
    else:
        _hero_head(c, look, 'back', BALD_BACK, pal, ox + 4, oy + 1 + bob)
    if not _is_char(look):
        c.part(_scarf_tail('up', bob, p.wave, p.flow))
    if rank == 'Keeper':
        c.part(_grid(LANTERN, pal, ox + 15 + (1 if p.swing < 0 else 0), oy + 23 + bob))
    if not hidden:
        if p.sword and p.sword not in _rest(p):
            c.part(_limb(arm_l, hand_s, s['A'], s['a'], end='hand', end_col=s['g']))
        if kit is not None:
            _wpn(look, c, hand_s, d, n, fist=s['g'], view='up', p=p,
                 layer='back' if kit.stance.behind('up', p) else 'front')
        elif p.sword not in BEHIND_HEAD:
            if not p.sword:
                hand_s, d, n = (ox + 5, oy + 23 + bob), (-1, 1), 7
            _wpn(look, c, hand_s, d, n, fist=s['g'], view='up', p=p)
    _kit_extra(c, 'up', p)
    return c


def _diag(look, rank, p, front):
    """Facing down-right (front=True) or up-right: the side view's limbs and weapon (see diag.py),
    with the head, hair, torso and capelet in three-quarter."""
    pal, s = _kit(look, rank)
    c = Canvas(layers=True)
    bob, lean = p.bob, p.lean
    ox, oy = GX + p.push, GY
    cape = _capelet_cols(rank)

    def g(rows, x, y, outline=True):
        c.part(_grid(rows, pal, ox + x, oy + y, prefix='_'), outline)

    if p.fall:
        return c
    if rank == 'Keeper':
        g(_hem(CAPE_SIDE if front else CAPE_BACK, rank), (5 if front else 3) + lean, (18 if front else 17) + bob)
    c.part({(x + lean + p.push, y): v for (x, y), v in _scarf_tail('right', bob, p.wave, p.flow).items()})
    sh = (ox + 13 + lean, oy + 19 + bob)
    (hdx, hdy), d, n = _main_pose('right', p, 'ready')
    if p.sword in _rest(p):
        hdx += p.swing
        d = _tilted(d, -_blade_tilt(p))
        if p.kit is None or p.kit.stance.hold_out:
            hdx += 2
    hand = (sh[0] + hdx, sh[1] + hdy)
    sh_far = (ox + 9 + lean, oy + 19 + bob)
    far_hand = p.kit.stance.off_hand('right', p, sh_far, hand, d) if p.kit is not None else None
    if not far_hand:
        far_hand = (sh_far[0] + p.off[0], sh_far[1] + p.off[1]) if p.off else (sh_far[0] - p.swing - 1, sh_far[1] + 4)
    _note(p, 'right', hand, d, n, far_hand)
    c.part(_limb(sh_far, far_hand, s['a'] if front else s['A'], _darken(s['a']),
                 end='hand', end_col=_darken(s['g'], 0.15) if not front else s['g']))
    _off_item(c, 'side', far_hand, p)
    (fdx, flift), (ndx, nlift) = p.legs

    def leg(hipx, dx, lift, light, dark, boot, boot_d):
        hip = (ox + hipx, oy + 25)
        ank = (ox + hipx + dx, oy + 29 - lift)
        cells = _limb(hip, ank, light, light)
        cells.update({(x + 2, y): dark for (x, y) in _line(hip, ank)})
        bx, by = ank
        foot = ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (3, 1)) if front else ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1))
        if True:
            c.part(_hero_leg(look, rank, hip, ank, foot, far=light == s['p']))
            return
        for (fx, fy) in foot:
            cells[(bx + fx, by + fy)] = boot if fy == 0 else boot_d
        c.part(cells)

    # the stride is shorter turned three-quarter on: some of it goes into and out of the screen
    k = 0.7
    leg(8 if front else 12, round(fdx * k), flift, s['p'], _darken(s['p']), s['N'], _darken(s['N']))
    leg(12 if front else 8, round(ndx * k), nlift, s['P'], s['p'], s['B'], s['N'])
    behind = p.kit.stance.behind('right', p) if p.kit is not None else p.sword in ('windup',)
    if behind:
        _wpn(look, c, hand, d, n, fist=s['g'], layer='back', p=p)
    if front:
        c.part(_shape(diag.HOOD_DR, cape, ox + 3 + lean, oy + 14 + bob))
        c.part(_torso_from_front(look, rank, ox + 7 + lean, oy + 18 + bob, 'dr'))
        if rank != 'Keeper':        # the lantern on his far (left) hip, just showing past the body
            c.part(_grid(LANTERN, pal, ox + 16 + lean - (1 if p.swing > 0 else 0), oy + 23 + bob))
    else:
        g(TORSO_BACK[rank], 7 + lean, 18 + bob)
        if rank in ('Blaze', 'Beacon'):
            g(_hem(COAT_BACK, rank), 7 + lean, 24 + bob)
    face = look.split('/')[0]
    if front:
        head = [list(r) for r in diag.BALD_DR[face]]
        if p.eyes in ('blink', 'squeeze'):
            for y in (9, 10, 11):
                for x in range(17):
                    if head[y][x] in 'lwdWEe':
                        head[y][x] = 's'
            for x in (7, 8, 9, 13, 14):
                head[10][x] = 'l'
        head = [''.join(r) for r in head]
        c.part(_shape(diag.CAPELET_DR, cape, ox + 3 + lean, oy + 16 + bob))
        _hero_head(c, look, 'dr', head, pal, ox + 3 + lean, oy + bob)
        g(diag.SCARF_DR, 5 + lean, 16 + bob)           # below the chin, so the mouth and chin show
    else:
        c.part(_shape(diag.CAPELET_UR, cape, ox + 3 + lean, oy + 16 + bob))
        g(diag.SCARF_UR, 7 + lean, 16 + bob)
        c.part(_shape(diag.HOOD_UR, cape, ox + 6 + lean, oy + 18 + bob))
        g(diag.SCARF_UR, 7 + lean, 16 + bob, outline=False)
        _hero_head(c, look, 'ur', diag.BALD_UR, pal, ox + 4 + lean, oy + 1 + bob)
    arm = _arm3(sh, hand, s['A'], s['g'], 1)
    if s.get('S'):
        arm.update({(sh[0] - 1, sh[1] - 1): s['S'], (sh[0], sh[1] - 1): s['S3'],
                    (sh[0] + 1, sh[1] - 1): s['S'], (sh[0] - 1, sh[1]): s['s2'],
                    (sh[0], sh[1]): s['S'], (sh[0] + 1, sh[1]): s['S'], (sh[0] + 2, sh[1]): s['s2']})
    if p.sword in _rest(p):
        below = {q: v for q, v in arm.items() if q[1] > oy + 20 + bob}
        c.part(below or arm)
    else:
        c.part(arm)
    if not behind:
        _wpn(look, c, hand, d, n, fist=s['g'], p=p)
    _kit_extra(c, 'right', p)
    return c


# ---------------------------------------------------------------------------
# Post effects: shadow, tint, fall
# ---------------------------------------------------------------------------
SHADOW = (0x1C, 0x17, 0x22, 92)
# Ground shadows are not baked into the sheets: the game and the preview page draw them under each
# character as a multiply (skill sprite-shadows), so they can lift, follow a light and keep the ground's
# colours. Turn this on only for a quick look at frames on their own.
BAKE_SHADOW = False


def _tint(px, kind):
    out = {}
    for p, col in px.items():
        r, g, b = (int(col[i:i + 2], 16) for i in (1, 3, 5))
        y = 0.3 * r + 0.59 * g + 0.11 * b
        if kind == 'red':
            nr, ng, nb = 0.55 * r + 0.45 * min(255, y * 1.1 + 70), 0.45 * g + 0.55 * y * 0.25, 0.45 * b + 0.55 * y * 0.3
        elif kind == 'bright':
            nr, ng, nb = min(255, 120 + y * 0.6), 30 + y * 0.12, 44 + y * 0.12
        else:   # 'dark' red
            nr, ng, nb = 60 + y * 0.55, 14 + y * 0.16, 26 + y * 0.18
        out[p] = '#%02X%02X%02X' % tuple(int(max(0, min(255, v))) for v in (nr, ng, nb))
    return out


def _lie(px, forward=False, ref=None):
    """Turn a standing frame onto its side, resting on the ground: head to the left, or to the
    right when falling forward in the side view. `ref`: the frame whose size places it (the
    hero's bald frame, so his hair layer lies exactly over the bald one)."""
    ref = ref or px
    xs = [x for x, _ in ref]; ys = [y for _, y in ref]
    cx, by = (min(xs) + max(xs)) // 2, max(ys)

    def turn(x, y):
        # rotate 90 deg counter-clockwise about the feet: up becomes left
        return (cx + (by - y), by + (x - cx)) if forward else (cx - (by - y), by - (x - cx))
    # drop onto the ground
    moved = [turn(x, y) for (x, y) in ref]
    dy = AY - max(y for _, y in moved)
    dx = AX - (min(x for x, _ in moved) + max(x for x, _ in moved)) // 2
    out = {}
    for (x, y), col in px.items():
        nx, ny = turn(x, y)
        out[(nx + dx, ny + dy)] = col
    return out


def _shoulder(v, p):
    if v == 'down':
        return (GX + 17, GY + 19 + p.bob)
    if v == 'right':
        return (GX + p.push + 13 + p.lean, GY + 19 + p.bob)
    return (GX + 6, GY + p.push + 19 + p.bob)


def _tip(v, name, p):
    """Where the blade tip is for a sword pose: the slash arc is drawn through it."""
    (hdx, hdy), (sx, sy), n = SWORD_POSES[v][name]
    sh = _shoulder(v, p)
    m = max(abs(sx), abs(sy))
    return sh, (sh[0] + hdx + sx / m * (n + 1), sh[1] + hdy + sy / m * (n + 1))


# facing up: the blade sweeps flat in front of him (away from the camera), seen over his head,
# left to right (sword hand on the left)
UP_ARCS = {'start': (185, 235), 'full': (185, 330), 'more': (200, 360), 'fade': (230, 355),
           'r_low': (185, 235), 'r_rise': (185, 330), 'r_high': (190, 360), 'r_fade': (230, 355)}


CHARGE = {'windup': -2, 'r_back': -2, 'raised': -1, 'r_raised': -1}       # casters gather the spell
SPELL_PHASE = {'start': 0, 'r_low': 0, 'full': 1, 'r_rise': 1, 'more': 2, 'r_high': 2, 'fade': 3,
               'r_fade': 3}


def cast_point(look, v, p):
    """Tip of a caster's weapon (its real reach past the hand) and the way it points, in the
    un-mirrored layout of view v (the front is flipped here into the right hand)."""
    (hdx, hdy), (sx, sy), n = SWORD_POSES[v][p.sword]
    sh = _shoulder(v, p)
    m = max(abs(sx), abs(sy))
    ux, uy = sx / m, sy / m
    reach = getattr(look, 'reach', None) or n + 1
    tip = (sh[0] + hdx + ux * reach, sh[1] + hdy + uy * reach - (look.height or 0))
    if v == 'down':
        tip, ux = (FRONT_AXIS - tip[0], tip[1]), -ux
    return (tip[0], tip[1]), (ux, uy)


def spell_phase(p):
    """-2, -1: gathering (wind-up, raised); 0-3: release, travel, hit, fade; None: no magic."""
    if p.arc:
        return SPELL_PHASE[p.arc]
    return CHARGE.get(p.sword)


def _magic_burst(c, v, p, look):
    """A caster's hit: no slash, a burst of magic at the tip of the staff / wand / quill.
    look.magic: (core, bright, mid, dark). Phases grow, peak, scatter and fade like the slash arcs."""
    core, bright, mid, dark = look.magic
    phase = spell_phase(p)
    if phase is None:
        return
    tip = getattr(look, 'at', None) or cast_point(look, v, p)[0]
    tx, ty = round(tip[0]), round(tip[1])
    if phase < 0:                       # the bud glows as he raises the staff
        cells = {(tx, ty): core}
        if phase == -1:
            cells.update({(tx + 1, ty): bright, (tx - 1, ty): bright, (tx, ty - 1): bright, (tx, ty + 1): bright})
        c.raw(cells)
        return
    cells = {}
    def ring(r, col, step=1, gap=0):
        n = max(8, int(6.3 * r))
        for i in range(0, n, step):
            if gap and (i // gap) % 2:
                continue
            a = 2 * math.pi * i / n
            cells[(round(tx + r * math.cos(a)), round(ty + r * 0.8 * math.sin(a)))] = col
    if phase == 0:
        for q in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            cells[(tx + q[0], ty + q[1])] = bright
        cells[(tx, ty)] = core
    elif phase == 1:
        ring(5, mid)
        ring(4, bright)
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if dx * dx + dy * dy <= 5:
                    cells[(tx + dx, ty + dy)] = bright if dx * dx + dy * dy > 1 else core
    elif phase == 2:
        ring(7, mid, gap=2)
        ring(5, bright, step=2)
        for q in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            cells[(tx + q[0], ty + q[1])] = bright
        cells[(tx, ty)] = core
    else:
        ring(8, dark, step=3)
        ring(6, mid, step=4)
    c.raw(cells)
    for k, (dx, dy) in enumerate(((-6, -5), (6, -3), (-4, 6), (7, 5))):
        if phase in (1, 2) and (k + phase) % 2 == 0:
            _sparkle(c, tx + dx, ty + dy)


def _swing_arc(c, v, p):
    """The slash follows the blade: a circle about the shoulder through the blade tip, from where
    the tip was on the previous frame to where it is now, so the smear lies over the sword."""
    if v == 'up':
        a0, a1 = UP_ARCS[p.arc]
        kind = {'start': 'thin', 'full': 'gold', 'more': 'thin', 'fade': 'dots', 'r_low': 'thin',
                'r_rise': 'gold', 'r_high': 'thin', 'r_fade': 'dots'}[p.arc]
        _arc(c, AX, GY + 11 + p.push + p.bob, 16, 11, a0, a1, kind)
        return
    sh, tip = _tip(v, p.sword, p)
    _, ptip = _tip(v, p.prev or 'ready', p)
    if v == 'down':        # the front sword hand is mirrored (right hand, viewer's left)
        sh, tip, ptip = [(FRONT_AXIS - x, y) for (x, y) in (sh, tip, ptip)]
    a1 = math.degrees(math.atan2(tip[1] - sh[1], tip[0] - sh[0]))
    a0 = math.degrees(math.atan2(ptip[1] - sh[1], ptip[0] - sh[0]))
    delta = (a1 - a0 + 180) % 360 - 180
    kind = {'start': 'thin', 'full': 'gold', 'more': 'thin', 'fade': 'dots', 'r_low': 'thin',
            'r_rise': 'gold', 'r_high': 'thin', 'r_fade': 'dots'}[p.arc]
    # the side run attack cuts downward: over the top, then down the front
    if v == 'right' and p.arc in ('r_low', 'r_rise', 'r_high', 'r_fade') and delta < 0:
        delta += 360
    least = 110 if kind == 'gold' else 70        # the gold smear always reads as a sweep
    if abs(delta) < least:
        delta = least if delta >= 0 else -least
    r = math.hypot(tip[0] - sh[0], tip[1] - sh[1]) + 1
    _arc(c, sh[0], sh[1], r, r, a1 - delta, a1, kind)


def _height(px, h):
    """h > 0: taller by h px (legs stretched at the knee); h < 0: shorter (legs squashed)."""
    knee = GY + 27
    out = {}
    if h > 0:
        for (x, y), col in px.items():
            out[(x, y - h if y < knee else y)] = col
        for (x, y), col in px.items():
            if y == knee:
                for f in range(1, h + 1):
                    out.setdefault((x, y - f), col)
    else:
        for (x, y), col in px.items():
            if y >= knee - h or y < knee:
                out[(x, y - h if y < knee else y)] = col
    return out


def render_layers(look, rank, direction, p):
    """The frame as layers: {'back': ..., 'body': ..., 'front': ...}, each {(x, y): (r, g, b, a)}.
    The hero's weapon is on 'back' (behind him) and 'front' (in front of him, with its slash and
    effects); the body (with its ground shadow) holds everything else. A companion is all body."""
    if _is_char(look) and direction in DIAGONALS:
        direction = direction.split('-')[1] if direction.startswith('up') is False else 'up'   # companions: 4 views
    if p.side and direction in ('left', 'right') + tuple(DIAGONALS):
        p = Pose(dict(p, **p.side))
    if _is_char(look) and look.magic and p.sword in CAST:
        p = Pose(dict(p, sword=CAST[p.sword]))
    view = {'down': _front, 'right': _side, 'left': _side, 'up': _back,
            'down-right': lambda lk, rk, pp: _diag(lk, rk, pp, True), 'down-left': lambda lk, rk, pp: _diag(lk, rk, pp, True),
            'up-right': lambda lk, rk, pp: _diag(lk, rk, pp, False), 'up-left': lambda lk, rk, pp: _diag(lk, rk, pp, False)}[direction]
    if _is_char(look):
        look.pose = p                    # weapons can read the pose (a staff rests upright)
        look.view = direction
    if _is_char(look) and direction == 'down':
        view = look.front

    def draw(pp, who=look, rk=rank):
        c = view(who, rk, pp)
        if c.wb is c:
            return {'back': {}, 'body': c.px, 'front': {}}
        return {'back': c.wb.px, 'body': c.px, 'front': c.wf.px}

    if p.fall >= 2:
        rest = None if direction != 'down' and p.kit is None else 'down'
        stand = Pose(dict(p, fall=0, sword=rest, eyes='blink', bob=0, legs=((0, 0), (0, 0))))
        L = draw(stand)
        # the hero lies where the plain bald hero (male, Wick) would: every outfit, hair and
        # weapon layer turns about the same point, so the layers still fit together
        ref = None if _is_char(look) else draw(stand, 'male/none', 'Wick')['body']
        L = {k: _lie(v, forward=direction not in ('down', 'up'), ref=ref or L['body']) for k, v in L.items()}
    elif p.fall == 1:
        L = draw(Pose(dict(p, fall=0)))
        # slump: the upper body sinks onto the knees
        def slump(px):
            out = {}
            for (x, y), col in px.items():
                if y < GY + 26:
                    out[(x, y + 3)] = col
                elif y >= GY + 29:
                    out[(x, y)] = col
            return out
        L = {k: slump(v) for k, v in L.items()}
    else:
        L = draw(p)
    if _is_char(look) and look.height and p.fall < 2:
        L['body'] = _height(L['body'], look.height)
    fx = Canvas()
    fx.px = L['body'] if _is_char(look) else L['front']    # effects go over the hero
    if p.sparkle:
        _sparkle(fx, GX + p.sparkle[0], GY + p.sparkle[1])
    v = 'right' if direction not in ('down', 'up') else direction
    if _is_char(look) and look.magic and p.fall == 0:
        c2 = Canvas()
        c2.px = L['body']
        (getattr(look, 'spell', None) or _magic_burst)(c2, v, p, look)
    elif p.kit is not None and p.fall == 0:
        p.kit.effect(L, v, p)
    elif p.arc:
        _swing_arc(fx, v, p)
    if p.cast is not None and not _is_char(look):
        _cast_light(L, v, p)
    out = {}
    for k, px in L.items():
        if p.tint:
            px = _tint(px, p.tint)
        if p.hop:
            px = {(x, y - p.hop): col for (x, y), col in px.items()}
        if direction in ('left', 'up', 'down-left', 'up-left'):
            # left is right mirrored; the back view is drawn with the sword on the viewer's left
            # and mirrored so it sits in his right hand (viewer's right from behind)
            px = {(2 * AX - 1 - x, y): col for (x, y), col in px.items()}
        layer = {}
        if k == 'body' and BAKE_SHADOW:      # ground shadow
            for y in range(-2, 3):
                for x in range(-9, 10):
                    if (x / 9.5) ** 2 + (y / 2.6) ** 2 <= 1:
                        layer[(AX + x, AY + y)] = SHADOW
        for (x, y), col in px.items():
            if 0 <= x < W and 0 <= y < H:
                layer[(x, y)] = tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
        out[k] = layer
    return out


def render(look, rank, direction, p):
    """Returns {(x, y): (r, g, b, a)} for one frame: the layers put together."""
    L = render_layers(look, rank, direction, p)
    return over(over(L['back'], L['body']), L['front'])


def over(dst, src):
    """src drawn over dst, as the game draws one layer over another (the ground shadow is see-through)."""
    out = dict(dst)
    for q, c in src.items():
        if c[3] < 255 and q in out:
            b = out[q]
            a = c[3] / 255
            c = tuple(int(b[k] * (1 - a) + c[k] * a) for k in range(3)) + (max(b[3], c[3]),)
        out[q] = c
    return out


# ---------------------------------------------------------------------------
# Actions (frame counts from the reference sheet)
# ---------------------------------------------------------------------------
def _walk_legs(i, n, amp, lift):
    """(dx, lift) for the far and near leg over an n-frame cycle."""
    def one(ph):
        a = math.sin(2 * math.pi * ph)
        up = max(0.0, math.sin(2 * math.pi * ph + math.pi / 2)) if a < 0.3 else 0
        return (round(amp * a), round(lift * up) if a < 0 else 0)
    return (one(i / n + 0.5), one(i / n))


def _idle(i):
    return Pose(bob=[0, 0, 0, 0, 1, 1, 1, 1, 1, 0][i], wave=i // 3,
                eyes='blink' if i == 8 else 'open', swing=0)


# run: 8 frames, two strides. contact (legs apart) > low (body sinks) > passing > airborne
RUN_LEGS = [((-3, 0), (3, 0)), ((-2, 1), (2, 0)), ((0, 3), (0, 0)), ((3, 2), (-3, 1)),
            ((3, 0), (-3, 0)), ((2, 0), (-2, 1)), ((0, 0), (0, 3)), ((-3, 1), (3, 2))]
RUN_BOB = [0, 1, 0, 0, 0, 1, 0, 0]
RUN_HOP = [0, 0, 0, 1, 0, 0, 0, 1]


def _run(i):
    legs = RUN_LEGS[i]
    return Pose(bob=RUN_BOB[i], hop=RUN_HOP[i], legs=legs, swing=legs[1][0], lean=2, wave=i, flow=True,
                sword='run')


ATTACK_STEPS = [
    dict(sword='ready'),
    dict(sword='windup', bob=1, legs=((-3, 0), (1, 0)), off=(7, 1)),             # weight back, reach
    dict(sword='raised', legs=((-2, 0), (2, 2)), off=(7, -1)),                    # front knee up
    dict(sword='cut1', arc='start', lean=1, legs=((-3, 0), (3, 0)), off=(-4, 1)),  # step in
    dict(sword='cut2', arc='full', lean=2, bob=2, legs=((-4, 0), (4, 0)), off=(-6, -1)),   # wide lunge
    dict(sword='cut3', arc='more', lean=2, bob=1, legs=((-4, 1), (4, 0)), off=(-5, 1)),
    dict(sword='follow', arc='fade', lean=1, bob=1, legs=((-2, 0), (3, 0)), off=(-3, 3)),  # back foot slides in
    dict(sword='ready'),
]


def _attack(i):
    return Pose(dict(ATTACK_STEPS[i], wave=i, prev=ATTACK_STEPS[i - 1]['sword']))


# run attack (reference sheet): wind back, raise, sweep low, rise through with the gold trail,
# blade high with the wide arc, follow through as the arc fades, back to running
RUN_ATTACK_STEPS = [
    dict(sword='run'),
    dict(sword='r_back', legs=((-2, 0), (3, 0)), off=(7, 1)),                       # step in, reach
    dict(sword='r_raised', legs=((-1, 0), (1, 3)), off=(7, -1), bob=0, hop=1),       # knee up, gather
    # side views cut top to bottom, so there the body stays up while the blade is high and
    # drops into the crouch as it comes down (frames 6-7)
    dict(sword='r_low', arc='r_low', legs=((-4, 0), (4, 0)), off=(-5, 1), bob=2, hop=0,     # wide lunge
         side=dict(bob=0, legs=((-2, 0), (2, 1)), lean=2)),
    dict(sword='r_rise', arc='r_rise', legs=((-4, 1), (4, 0)), off=(-6, -1), bob=1, hop=0, lean=3,
         side=dict(bob=0, legs=((-3, 0), (3, 0)), lean=2)),
    dict(sword='r_high', arc='r_high', legs=((-3, 3), (3, 0)), off=(-5, 2), bob=0, hop=0,   # back foot kicks up
         side=dict(bob=2, legs=((-4, 0), (4, 0)), lean=3)),
    dict(sword='r_follow', arc='r_fade', legs=((-1, 0), (2, 1)), off=(-3, 3), hop=0,
         side=dict(bob=2, legs=((-4, 1), (4, 0)), lean=3)),
    dict(sword='run'),
]


def _run_attack(i):
    return Pose(dict(_run(i), prev=RUN_ATTACK_STEPS[i - 1]['sword'], **RUN_ATTACK_STEPS[i]))


def _hurt(i):
    return Pose([dict(eyes='squeeze', push=-1), dict(eyes='squeeze', push=-2, bob=1),
                 dict(eyes='squeeze', push=-2, tint='red'), dict(eyes='squeeze', push=-1, tint='bright'),
                 dict(eyes='squeeze', push=0, tint='dark')][i])


def _death(i):
    return Pose([dict(eyes='squeeze', push=-1), dict(eyes='squeeze', push=-2, bob=1, sword='down'),
                 dict(eyes='blink', fall=1, sword='down'), dict(fall=2, tint='red'),
                 dict(fall=2, tint='bright'), dict(fall=2, tint='dark'), dict(fall=2)][i])


ACTIONS = [('idle', 10, _idle), ('run', 8, _run), ('attack', 8, _attack), ('run_attack', 8, _run_attack),
           ('hurt', 5, _hurt),
           ('death', 7, _death)]

# cast (Light Arts that are not a weapon move: auras, novas, summons, war cries): he crouches to
# gather, rises onto his toes with the weapon up as a ball of light swells above his head, and
# throws it out on frame 5 (index 4, like the attacks' hit frame) in a flash and a ring of light
# opening on the ground round his feet. The stances put their own weapon poses on this body.
CAST_BODY = [
    dict(),
    dict(bob=1, legs=((-2, 0), (2, 0)), cast=0),
    dict(bob=2, legs=((-3, 0), (3, 0)), cast=1),                 # crouch: gathering
    dict(bob=0, hop=1, legs=((-2, 0), (2, 1)), cast=2),          # rising
    dict(bob=0, hop=2, legs=((-1, 0), (1, 2)), cast=3),          # on his toes: the release
    dict(bob=0, hop=1, legs=((-2, 0), (2, 1)), cast=4),
    dict(bob=1, legs=((-2, 0), (2, 0)), cast=5),                 # landing, the light fading
    dict(),
]
SWORD_CAST = ['ready', 'windup', 'windup', 'raised', 'raised', 'raised', 'windup', 'ready']


def _cast(i):
    return Pose(dict(CAST_BODY[i], sword=SWORD_CAST[i], wave=i, prev=SWORD_CAST[i - 1]))


# the hero's sheets: the shared actions, and the cast (companions keep ACTIONS)
HERO_ACTIONS = ACTIONS + [('cast', 8, _cast)]
LIGHT = ('#FFFFFF', '#FFF3C4', '#FFD45A', '#E8A030')


def _cast_light(L, v, p):
    """The Light Art leaving him: a ball of light above his head (on the front layer) and, on the
    release, a ring on the ground round his feet (its far half behind him, its near half in front)."""
    ph = p.cast
    if ph is None:
        return
    front, back = Canvas(), Canvas()
    front.px, back.px = L['front'], L['back']
    ox, oy = AX - 0.5, 8.5 - p.hop + p.bob

    def at(x, y):                       # nearest pixel, halves rounded up (round() goes to even)
        return (math.floor(x + 0.5), math.floor(y + 0.5))
    r = [0.9, 1.6, 2.6, 3.8, 2.6, 1.4][ph]
    cells = {}
    for y in range(int(oy) - 6, int(oy) + 7):
        for x in range(int(ox) - 6, int(ox) + 7):
            d = math.hypot(x - ox, y - oy)
            if d <= r:
                cells[(x, y)] = LIGHT[0] if d <= r * 0.45 else LIGHT[1] if d <= r * 0.8 else LIGHT[2]
    if ph in (1, 2):                    # motes drawn in to the ball
        for k, (dx, dy) in enumerate(((-6, 3), (6, 2), (-4, -4), (5, -5), (0, 6))):
            f = 1 - 0.35 * (ph - 1)
            cells[at(ox + dx * f, oy + dy * f)] = LIGHT[2] if k % 2 else LIGHT[1]
    if ph == 3:                         # the flash: rays out of the ball
        for k in range(8):
            a = math.pi * k / 4
            for j in range(5, 8 if k % 2 == 0 else 7):
                cells[at(ox + j * math.cos(a), oy + j * math.sin(a))] = LIGHT[1] if j < 6 else LIGHT[2]
    if ph >= 4:                         # sparkles drifting off
        for k, (dx, dy) in enumerate(((-5, -2), (5, 1), (-2, 5), (3, -5))):
            if (k + ph) % 2 == 0:
                cells[at(ox + dx, oy + dy + ph - 4)] = LIGHT[1]
    front.raw(cells)
    if ph >= 3:                         # the ring on the ground
        rx = (9, 13, 16)[ph - 3]
        ry = rx * 0.32
        col = (LIGHT[1], LIGHT[2], LIGHT[3])[ph - 3]
        n = int(rx * 6)
        f_cells, b_cells = {}, {}
        for k in range(n):
            if ph == 5 and k % 2:
                continue
            a = 2 * math.pi * k / n
            q = at(AX - 0.5 + rx * math.cos(a), AY + ry * math.sin(a))
            (f_cells if math.sin(a) >= 0 else b_cells)[q] = col
        front.raw(f_cells)
        back.raw(b_cells)


def _action(action, kit=None):
    if kit is not None:
        return kit.stance.actions[action]
    return {a: (n, f) for a, n, f in HERO_ACTIONS}[action]


def poses(action, kit=None):
    n, fn = _action(action, kit)
    out = []
    for i in range(n):
        p = fn(i)
        if kit is not None:
            p = Pose(dict(p, kit=kit))
        out.append(p)
    return out


def frames(look, rank, action, direction, kit=None):
    return [render(look, rank, direction, p) for p in poses(action, kit)]


def layer_frames(look, rank, action, direction, kit=None):
    return [render_layers(look, rank, direction, p) for p in poses(action, kit)]


def image(cells, scale=1, bg=None):
    from PIL import Image
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0) if bg is None else bg)
    for (x, y), c in cells.items():
        if c[3] < 255:
            base = im.getpixel((x, y))
            a = c[3] / 255
            im.putpixel((x, y), tuple(int(base[k] * (1 - a) + c[k] * a) for k in range(3)) +
                        (max(base[3], c[3]),))
        else:
            im.putpixel((x, y), c)
    return im.resize((W * scale, H * scale), Image.NEAREST) if scale > 1 else im


if __name__ == '__main__':
    import sys
    from PIL import Image
    look, rank = sys.argv[2], sys.argv[3]
    acts = sys.argv[4].split(',')
    sc = int(sys.argv[5]) if len(sys.argv) > 5 else 3
    rows = [(a, d) for a in acts for d in DIRS]
    cols = max(n for a, n, _ in ACTIONS if a in acts)
    sheet = Image.new('RGBA', (W * sc * cols, H * sc * len(rows)), (190, 200, 192, 255))
    for r, (a, d) in enumerate(rows):
        for k, cells in enumerate(frames(look, rank, a, d)):
            sheet.alpha_composite(image(cells, sc), (k * W * sc, r * H * sc))
    sheet.save(sys.argv[1])
