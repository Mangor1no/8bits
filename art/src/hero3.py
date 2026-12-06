"""The hero at the reference scale and body ratio (24 x 32), pixel by pixel.

Skeleton (copied from the reference sheet, row by row):
  rows 0-14  head (hair top to chin), eyes on rows 10-12
  rows 15-17 scarf / collar
  rows 18-24 torso; arms split from the body on row 19, widest on 21-22,
             hands on row 23
  row 25     hips
  rows 26-28 legs (2 px each, 2 px gap)
  rows 29-31 shoes
Rows are written as {column: pixels}; everything else is transparent.
"""
from px import Sprite

BASE = {
    'o': '#2B2230', 'l': '#3E2C30',
    's': '#FFD2B6', 'k': '#F2AA8E', 'x': '#F7948A', 'f': '#D98A6A',
    'w': '#FFFFFF', 'W': '#FCE6E0', 'd': '#22304E', 'E': '#62B4F0', 'e': '#2E64B4',
    'H': '#B8804E', 'h': '#8C5634', 'j': '#5E3624', 'b': '#6E4028',
    'R': '#EE6A58', 'r': '#C23A34', 'q': '#7E2228',
    'L': '#4E4656', 'y': '#FFD966', 'Y': '#FFF8D0', 'z': '#F29A3A',
    'B': '#8E5E3C', 'N': '#5A3826',
}


def R(d):
    row = ['.'] * 24
    for x0, px in d.items():
        for i, ch in enumerate(px):
            if ch != '_':
                row[x0 + i] = ch
    return ''.join(row)


def grid(rows, pal, glows=()):
    s = Sprite(24, 32)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != '.':
                s.px(x, y, pal[ch], pid=1)
    for g in glows:
        s.add_glow(*g)
    return s


# ---------------------------------------------------------------------------
# Heads (rows 0-14)
# ---------------------------------------------------------------------------

HEAD_M = [
    # short tousled hair with a cowlick, ears showing, sideburns, thick brows
    R({9: 'oo', 13: 'ooo'}),
    R({8: 'oHHooHHHo'}),
    R({7: 'ohHHhhHHHhjo'}),
    R({5: 'ohHhhhHhhhhhjo'}),
    R({4: 'ohHhhhhhhhHhhhjo'}),
    R({4: 'ohhHhhhhhHhhhhjo'}),
    R({4: 'ohhhjhhhhhjhhhjo'}),
    R({4: 'ohhjsjhjsjhjsjho'}),
    R({4: 'ohjsbbbssbbbsjho'}),
    R({4: 'ohjssssssssssjho'}),
    R({3: 'okjsslllsslllssjko'}),
    R({3: 'osksswddssddwsskso'}),
    R({3: 'okssxWEesseEWxssko'}),
    R({4: 'okssssssssssssko'}),
    R({5: 'ookssssssssk' + 'oo'}),
]

HEAD_F = [
    R({9: 'oooooo', 18: 'ooo'}),
    R({8: 'ohhHHhho', 17: 'ohHjo'}),
    R({7: 'ohHHhhhhrr', 17: 'hhjo'}),
    R({6: 'ohHHhhhHhhrrhjo'}),
    R({5: 'ohHhhhHhhhhhjohjo'}),
    R({4: 'ohhhhHhhhhjhhhjohjo'}),
    R({4: 'ohhhhhhhhjsshhjo', 20: 'ohjo'}),
    R({4: 'ohhhhhhjssssshjo', 20: 'oo'}),
    R({3: 'ohhhhhjbbssbbbsjhho'}),
    R({3: 'ohhhjssssssssssjhho'}),
    R({2: 'ohhhhjlllsslllsjhhho'}),
    R({1: 'ohhhhhjwddssddwjhhhhho'}),
    R({1: 'ohhhhjsWEesseEWsjhhhho'}),
    R({1: 'ohhhhjxsfssfsxsjhhhho'}),
    R({2: 'ohhhjokssssssskojhhho'}),
]

# Rows 15-17: scarf wrap with the end flying out to the right; the long-haired
# look keeps hair falling beside the scarf.
SCARF = [
    R({5: 'oRRrrrrrrrrqqo', 19: 'ooo'}),
    R({5: 'oRrqrrrrrqrrq', 18: 'rRRqo'}),
    R({5: 'oRrrrrrrrrrqqr', 19: 'rrRqo'}),
]
SCARF_F = [
    R({1: 'ohhh', 5: 'oRRrrrrrrrrqqo', 19: 'ooo'}),
    R({1: 'ohHh', 5: 'oRrqrrrrrqrrq', 18: 'rRRqo'}),
    R({1: 'ohHh', 5: 'oRrrrrrrrrrqqr', 19: 'rrRqo'}),
]

# ---------------------------------------------------------------------------
# Bodies (rows 18-31)
# ---------------------------------------------------------------------------

LEGS = [
    R({2: 'oLLLo', 7: 'opPoooopPo'}),
    R({2: 'oyYyo', 7: 'opPo', 13: 'opPo'}),
    R({2: 'oYzyo', 7: 'opPo', 13: 'opPo'}),
    R({2: 'ozzzo', 7: 'opPo', 13: 'opPo'}),
    R({3: 'oLo', 7: 'oooo', 13: 'oooo'}),
    R({7: 'oBNo', 13: 'oBNo'}),
    R({8: 'oo', 14: 'oo'}),
]

BODIES = {}

# A — Oversized coat
BODIES['A'] = ([
    R({5: 'oCccRqtTcccvvo', 19: 'rqqo'}),
    R({5: 'oCcoRqtTcvocvo', 20: 'oqo'}),
    R({4: 'oCccoRqtTcvoccvo', 21: 'qo'}),
    R({3: 'oCccoCcggggcvoccvo'}),
    R({3: 'ouuuoCcpppPcvouuuo'}),
    R({4: 'ossoCcppPPcvosso'}),
    R({5: 'oLo', 8: 'ovvpPvvoooo'}),
] + LEGS, {'C': '#7AB4DA', 'c': '#4F86B8', 'v': '#30588C', 'u': '#A6D2EA',
           't': '#F6EEDA', 'T': '#D6C6A6', 'g': '#DDAA5E', 'p': '#8A6446', 'P': '#634632'})

# B — Lamplighter: mustard tunic, leather jerkin, satchel strap, striped socks
BODIES['B'] = ([
    R({5: 'oMmmRqMMgvmTTo', 19: 'rqqo'}),
    R({5: 'oMmoRqMgMvomTo', 20: 'oqo'}),
    R({4: 'oMmmoRqgMMvommTo', 21: 'qo'}),
    R({3: 'oMmmovRgMMMMvommTo'}),
    R({3: 'ouuuovMMMMMvvouuuo'}),
    R({4: 'ossoMMMMmmTTosso'}),
    R({5: 'oLo', 8: 'oTTTTTToooo'}),
] + [LEGS[0], LEGS[1], LEGS[2],
     R({2: 'ozzzo', 7: 'oiIo', 13: 'oiIo'})] + LEGS[4:],
    {'M': '#F2C450', 'm': '#D4A030', 'T': '#A87A24', 'u': '#F8DC8A', 'v': '#8A5A3A',
     'g': '#5A3A24', 'p': '#5E8A50', 'P': '#43663C', 'i': '#F6EEDA', 'I': '#C23A34'})

# C — Hooded courier: green hood-cape over a cream tunic, leg wraps
BODIES['C'] = ([
    R({4: 'oGgggRqggggggvo', 19: 'rqqo'}),
    R({3: 'oGggggRqgggggggvo', 20: 'oqo'}),
    R({3: 'ovvvvvRqvvvvvvvvo', 21: 'qo'}),
    R({3: 'otttotttttTTTotTTo'}),
    R({3: 'otttoccccccccotTTo'}),
    R({4: 'ossottttTTTTosso'}),
    R({5: 'oLo', 8: 'otttTTToooo'}),
] + [LEGS[0], LEGS[1],
     R({2: 'oYzyo', 7: 'owWo', 13: 'owWo'}),
     R({2: 'ozzzo', 7: 'opPo', 13: 'opPo'})] + LEGS[4:],
    {'G': '#7CC06A', 'g': '#4C9050', 'v': '#30603A', 't': '#F6EAD0', 'T': '#D2BE98',
     'c': '#9A6A3A', 'p': '#6A564A', 'P': '#4A3C34', 'w': '#ECDCC0', 'W': '#C4AE8E'})

# D — Bakery apprentice: rolled sleeves, flour-dusted apron, oven mitt
BODIES['D'] = ([
    R({5: 'otTtRqttttttTo', 19: 'rqqo'}),
    R({5: 'oskoRqAAAAoTso', 20: 'oqo'}),
    R({4: 'osskoRqAAaAoskko', 21: 'qo'}),
    R({3: 'osskoggggggggoskko'}),
    R({3: 'osskoAAAAaAAAoskko'}),
    R({4: 'ossoAaAAAAAaoMMo'}),
    R({5: 'oLo', 8: 'oaAAAAaoMmo'}),
] + LEGS,
    {'t': '#F6EAD0', 'T': '#D2BE98', 'A': '#FFFCF4', 'a': '#DCD4C8', 'g': '#C8603C',
     'M': '#F08A44', 'm': '#B85A28', 'p': '#7A6890', 'P': '#564870'})


# Long hair falls behind the shoulders and arms down to row 22. Only
# transparent pixels are painted, so it always stays behind the body.
HAIR_BACK = {
    18: {1: 'ohhh', 19: '____', },
    19: {1: 'ohhjo', 19: 'ohho'},
    20: {1: 'ohjo', 19: 'ohjho'},
    21: {1: 'oho', 19: 'ohjo'},
    22: {1: 'oo', 20: 'oo'},
}


def long_hair(rows):
    out = list(rows)
    for y, d in HAIR_BACK.items():
        r = list(out[y])
        for x0, px in d.items():
            for i, ch in enumerate(px):
                if ch != '_' and r[x0 + i] == '.':
                    r[x0 + i] = ch
        out[y] = ''.join(r)
    return out


def hero(look='male', outfit='A'):
    body, opal = BODIES[outfit]
    pal = dict(BASE)
    pal.update(opal)
    if look == 'female':
        rows = HEAD_F + SCARF_F + body
    else:
        rows = HEAD_M + SCARF + body
    rows = list(rows)
    if look == 'female':
        rows = long_hair(rows)
    if outfit == 'D':
        r = list(rows[13])
        r[16] = 'w'                     # flour on the cheek
        rows[13] = ''.join(r)
    return grid(rows, pal, glows=[(4.5, 27, 6, '#FFC850', 0.45)])


# ---------------------------------------------------------------------------
# Rank outfits. Lamplighter (outfit B) is the base; each race adds one piece.
# A layer is {row: {col: pixels}}. 'under' only paints transparent pixels
# (it sits behind the body); 'over' paints on top. '_' skips a pixel.
# ---------------------------------------------------------------------------

def paint(rows, layer, mode='over'):
    out = list(rows)
    for y, d in layer.items():
        r = list(out[y])
        for x0, px in d.items():
            for i, ch in enumerate(px):
                x = x0 + i
                if ch == '_' or not 0 <= x < 24:
                    continue
                if mode == 'over' or r[x] == '.':
                    r[x] = ch
        out[y] = ''.join(r)
    return out


RANK_PAL = {
    # travel cloak, hearth orange (beastkin)
    'c': '#F08A40', 'C': '#F8B060', 'n': '#B4542A',
    # sea-teal sash and shell clasp (merfolk)
    't': '#46C0B0', 'U': '#2A8A82', 'S': '#FFD8CC', 'K': '#EE8E8A',
    # white wolf fur (orcs)
    'F': '#FBFAF6', 'G': '#D6D2DE', 'J': '#9E9AAE',
    # riveted iron and soot (dwarves)
    'A': '#B4BCC8', 'a': '#6E7686', 'Q': '#F2F4F8', 'D': '#4A4048',
    # Keeper's coat
    'O': '#FFFCF4', 'X': '#DCD4C4', '1': '#FFD45A', '2': '#C8962A', '3': '#E6EEF6',
    # the six Beacon colors for the Keeper trim
    '4': '#E07A3A', '5': '#3FA7A0', '6': '#7FC8E8', '7': '#D4502E', '8': '#C9D3DC',
}

CLOAK = {
    17: {3: 'ocC', 19: 'Cco'},
    18: {2: 'ocCc', 19: 'cCco'},
    19: {1: 'ocCcc', 19: 'ccCco'},
    20: {1: 'occc', 19: 'cccco'},
    21: {1: 'occ', 21: 'cco'},
    22: {1: 'ocn', 21: 'nco'},
    23: {1: 'ocnn', 19: 'nnco'},
    24: {1: 'onnnn', 18: 'nnnno'},
    25: {1: 'oo', 18: 'ooooo'},
}
SCARF_BEAD = {18: {22: 'C'}}

SHELL_SASH = {
    18: {6: 'SK'},
    22: {8: 'ttttUtt'},
    23: {13: 'tU'},
    24: {13: 'Uo'},
}

FUR_MANTLE = {
    18: {3: 'oFFGF', 15: 'FGFF'},
    19: {2: 'oFGFFGo', 14: 'oGFFGo'},
    20: {2: 'oGFGo', 17: 'oGFGo'},
}

PAULDRON = {
    18: {2: 'oaAAQo'},
    19: {1: 'oAQAAAo'},
    20: {1: 'oaaaaao'},
    21: {2: 'ooooo'},
}
SOOT = {21: {18: 'D'}, 22: {17: 'D', 19: 'D'}, 23: {5: 'D'}, 13: {6: 'D'}}

COAT = [
    R({5: 'oOOORqX1O3OOXo', 19: 'rqqo'}),
    R({5: 'oOOoRqX1OOoOXo', 20: 'oqo'}),
    R({4: 'oOOXoRqX1OOoOOXo', 21: 'qo'}),
    R({3: 'oOOXoOOOX1OOOoOOXo'}),
    R({3: 'o111oXOOX1OOXo111o'}),
    R({4: 'ossoOOOX1OOOosso'}),
    R({5: 'oL', 7: 'oOOOX1OOOo'}),
    R({2: 'oLLLo', 6: 'oOOOOX1OOOOo'}),
    R({2: 'oyYyo', 6: 'o1111oo1111o'}),
    R({2: 'oYzyo', 6: 'oooooo', 12: 'oooooo'}),
    R({2: 'ozzzo', 7: 'opPo', 13: 'opPo'}),
    R({3: 'oLo', 7: 'oooo', 13: 'oooo'}),
    R({7: 'oBNo', 13: 'oBNo'}),
    R({8: 'oo', 14: 'oo'}),
]
COAT_PAL = {'p': '#C9D3DC', 'P': '#8C95A3', 'B': '#C8962A', 'N': '#8A6420'}

# Keeper: the front trim and the hem cycle through all six Beacon colors.
KEEPER_TRIM = {
    18: {12: '1'}, 19: {12: '4'}, 20: {12: '5'}, 21: {12: '6'},
    22: {4: '456', 12: '7', 17: '678'}, 23: {12: '8'}, 24: {12: '1'}, 25: {12: '4'},
    26: {7: '4567', 13: '5678'},
}

RANKS = ['Wick', 'Spark', 'Flame', 'Blaze', 'Torch', 'Flickering', 'Beacon', 'Keeper']
GLOW = {'Wick': 5, 'Spark': 5.5, 'Flame': 6, 'Blaze': 6.5, 'Torch': 7,
        'Flickering': 3, 'Beacon': 8.5, 'Keeper': 10}


def ranked(look='male', rank='Wick'):
    """The hero in the rank's outfit (lamplighter base + one piece per race)."""
    rows, pal, glow = _ranked_parts(look, rank)
    return grid(rows, pal, glows=[glow])


def _ranked_parts(look, rank):
    body, opal = BODIES['B']
    pal = dict(BASE)
    pal.update(opal)
    pal.update(RANK_PAL)
    head = (HEAD_F + SCARF_F) if look == 'female' else (HEAD_M + SCARF)
    i = RANKS.index(rank)
    if rank in ('Beacon', 'Keeper'):
        rows = list(head) + COAT
        pal.update(COAT_PAL)
    else:
        rows = list(head) + list(body)
    if look == 'female':
        rows = long_hair(rows)
    if rank not in ('Beacon', 'Keeper'):
        if i >= 1:
            rows = paint(rows, CLOAK, 'under')
            rows = paint(rows, SCARF_BEAD)
        if i >= 2:
            rows = paint(rows, SHELL_SASH)
        if i >= 3:
            rows = paint(rows, FUR_MANTLE)
        if i >= 4:
            rows = paint(rows, PAULDRON)
            rows = paint(rows, SOOT)
    else:
        cape = {y: {x: px.translate(str.maketrans('cCn', 'OO1')) for x, px in d.items()}
                for y, d in CLOAK.items()}
        rows = paint(rows, cape, 'under')
        if rank == 'Keeper':
            rows = paint(rows, KEEPER_TRIM)
    glow_col, glow_a = '#FFB84A', 0.3
    if rank == 'Flickering':
        from px import desat, mix
        keep = set('skxfwWdEe')         # skin and eyes fade less
        pal = {k: (desat(v, 0.25) if k in keep else desat(mix(v, '#5A5470', 0.25), 0.55))
               for k, v in pal.items()}
        pal['o'] = BASE['o']
        glow_col, glow_a = '#C8A870', 0.15
    return rows, pal, (4.5, 27, GLOW[rank] + 4, glow_col, glow_a)


# ---------------------------------------------------------------------------
# Rank aura: a magic circle on the ground under the hero's feet, from Blaze up.
# The circle is drawn top-down and squashed to an ellipse (ground perspective).
# Angles: 0 = right, 90 = front (nearest the viewer), 180 = left, 270 = back.
# ---------------------------------------------------------------------------

import math

AURA_W, AURA_H = 44, 44
HERO_X, HERO_Y = 10, 4                    # where the 24 x 32 hero sits
CX, CY = 22, 35                           # circle centre, at the soles
SQUASH = 7 / 19                           # ground perspective


def _sx(u):
    """Continuous x offset -> pixel column, mirror-symmetric about CX."""
    return CX + int(math.floor(u)) if u >= 0 else CX - 1 - int(math.floor(-u))


def _sy(v):
    return CY + int(math.floor(v)) if v >= 0 else CY - 1 - int(math.floor(-v))


def _pt(r, ang):
    t = math.radians(ang)
    return _sx(r * math.cos(t)), _sy(r * SQUASH * math.sin(t))


def _quad(rx, ry):
    """Midpoint ellipse, one quadrant, as (x, y) offsets >= 0."""
    pts, x, y = [], 0, ry
    rx2, ry2 = rx * rx, ry * ry
    d1 = ry2 - rx2 * ry + rx2 / 4
    dx, dy = 2 * ry2 * x, 2 * rx2 * y
    while dx < dy:
        pts.append((x, y))
        if d1 < 0:
            x += 1; dx += 2 * ry2; d1 += dx + ry2
        else:
            x += 1; y -= 1; dx += 2 * ry2; dy -= 2 * rx2; d1 += dx - dy + ry2
    d2 = ry2 * (x + 0.5) ** 2 + rx2 * (y - 1) ** 2 - rx2 * ry2
    while y >= 0:
        pts.append((x, y))
        if d2 > 0:
            y -= 1; dy -= 2 * rx2; d2 += rx2 - dy
        else:
            y -= 1; x += 1; dx += 2 * ry2; dy -= 2 * rx2; d2 += dx - dy + rx2
    return pts


def _ring(rx, ry):
    """Pixels of a ground ellipse with their angle: [(x, y, angle)]."""
    out = {}
    for x, y in _quad(rx, ry):
        for sx in (1, -1):
            for sy in (1, -1):
                px = CX + x if sx > 0 else CX - 1 - x
                py = CY + y if sy > 0 else CY - 1 - y
                ang = math.degrees(math.atan2(sy * y / max(ry, 1), sx * x / rx)) % 360
                out[(px, py)] = ang
    return [(x, y, a) for (x, y), a in out.items()]


def _in(a, spans):
    return any((lo <= a < hi) if lo < hi else (a >= lo or a < hi) for lo, hi in spans)


def _fill(s, rx, ry, bands):
    """Floor glow inside the circle. bands: [(outer edge as a fraction, color, pattern)]."""
    for y in range(s.h):
        for x in range(s.w):
            d = math.hypot((x + 0.5 - CX) / rx, (y + 0.5 - CY) / ry)
            for edge, col, pat in bands:
                if d < edge:
                    if (pat == 'solid' or (pat == 'check' and (x + y) % 2 == 0)
                            or (pat == 'sparse' and x % 2 == 0 and (x // 2 + y) % 2 == 0)
                            or (pat == 'patchy' and (x + y) % 2 == 0 and (x * 7 + y * 13) % 5 > 1)):
                        s.px(x, y, col, pid=2)
                    break


def _line(s, p0, p1, col):
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        s.px(x0, y0, col, pid=2)
        if (x0, y0) == (x1, y1):
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy


def _stamp(s, x, y, art, pal):
    """Paint a small pixel shape; art rows are anchored with their last row at y."""
    h = len(art)
    w = len(art[0])
    for j, row in enumerate(art):
        for i, ch in enumerate(row):
            if ch != '.':
                s.px(x - w // 2 + i, y - (h - 1) + j, pal[ch], pid=2)


FLAME_HUGE = ['..Y..', '..Y..', '.yYy.', '.yYy.', 'zyYyz', 'zzyzz', '.qzq.']
FLAME_BIG = ['.Y.', '.Y.', 'yYy', 'yYy', 'zyz']
SMOKE = ['.s', 'S.', '.s', 's.']
FLAME_MID = ['.Y.', 'yYy', 'zyz']
FLAME_SMALL = ['Y', 'y']
SPARKLE = ['.w.', 'wWw', '.w.']
SIX = ['#FFD45A', '#E07A3A', '#3FA7A0', '#7FC8E8', '#D4502E', '#C9D3DC']


def _aura(s, rank):
    if rank == 'Blaze':
        # warm floor glow, gleaming ring, dashed inner ring, four diamond nodes, embers
        _fill(s, 18, 6.5, [(0.5, '#5C3328', 'check'), (0.85, '#4A2C2E', 'sparse')])
        for x, y, a in _ring(16, 5):
            if int(a // 12) % 2 == 0:
                s.px(x, y, '#C8602E', pid=2)
        for x, y, a in _ring(19, 7):
            core = _in(a, [(85, 95), (265, 275), (355, 5), (175, 185)])
            gleam = _in(a, [(70, 110), (250, 290), (340, 20), (160, 200)])
            s.px(x, y, '#FFF0C0' if core else '#FFD27A' if gleam else '#F08A40', pid=2)
        for ang in (45, 135, 225, 315):
            x, y = _pt(19, ang)
            _stamp(s, x, y + 1, ['.W.', 'WwW', '.W.'], {'w': '#FFF0C0', 'W': '#F08A40'})
        for r, ang in [(11, 15), (12, 165), (9, 200), (12, 340), (6, 120), (7, 60)]:
            x, y = _pt(r, ang)
            s.px(x, y, '#F8B060', pid=2); s.px(x + 1, y - 1, '#FFD27A', pid=2)
        for x, y in [(5, 26), (39, 24), (8, 20), (36, 19)]:
            s.px(x, y, '#FFD27A', pid=2); s.px(x, y + 1, '#F08A40', pid=2)
    elif rank == 'Torch':
        # ember floor, heavy double ring, flame-notch band, inner ring, a crown of flames
        _fill(s, 18, 6.5, [(0.45, '#6A2C24', 'solid'), (0.7, '#5A2826', 'check'),
                           (0.9, '#48242A', 'sparse')])
        for x, y, a in _ring(20, 8):
            s.px(x, y, '#8E2E24', pid=2)
        for x, y, a in _ring(19, 7):
            s.px(x, y, '#FFC060' if _in(a, [(80, 100), (260, 280), (350, 10), (170, 190)])
                 else '#E8603A', pid=2)
        for x, y, a in _ring(15, 5):
            s.px(x, y, '#FFA040', pid=2)
        for ang in range(0, 360, 30):
            _line(s, _pt(15.6, ang), _pt(18.4, ang), '#FFC060')
        for ang in range(15, 360, 30):
            x, y = _pt(17, ang)
            s.px(x, y, '#FFE8A0', pid=2)
        fp = {'Y': '#FFF0A0', 'y': '#FFC040', 'z': '#E8603A', 'q': '#8E2E24'}
        for ang, art in [(0, FLAME_HUGE), (180, FLAME_HUGE), (40, FLAME_BIG), (140, FLAME_BIG),
                         (90, FLAME_MID), (65, FLAME_SMALL), (115, FLAME_SMALL),
                         (220, FLAME_BIG), (320, FLAME_BIG), (270, FLAME_MID),
                         (245, FLAME_SMALL), (295, FLAME_SMALL), (15, FLAME_SMALL), (165, FLAME_SMALL)]:
            x, y = _pt(20, ang)
            _stamp(s, x, y - 1, art, fp)
        for x, y, big in [(4, 22, 1), (40, 20, 1), (7, 14, 0), (37, 13, 0), (2, 17, 0),
                          (42, 26, 0), (10, 9, 0), (34, 7, 1)]:
            s.px(x, y, '#FFE8A0', pid=2)
            if big:
                for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                    s.px(x + dx, y + dy, '#FFA040', pid=2)
            else:
                s.px(x, y + 1, '#E8603A', pid=2)
    elif rank == 'Flickering':
        # the Torch circle, burnt out: cracked floor, broken rings that sag and slip,
        # dead flames turned to smoke, ash drifting up, two embers still alive
        _fill(s, 18, 6.5, [(0.7, '#3A3244', 'patchy'), (0.9, '#332C3C', 'sparse')])
        for p0, p1 in [((22, 35), (14, 38)), ((14, 38), (9, 37)), ((22, 35), (31, 32)),
                       ((31, 32), (34, 33)), ((21, 34), (17, 30))]:
            _line(s, p0, p1, '#4E4660')
        outer = [(0, 28), (62, 110), (150, 200), (232, 262), (300, 338)]
        for x, y, a in _ring(20, 8):
            if _in(a, outer):
                s.px(x, y, '#4E4660', pid=2)
        inner = [(12, 50), (95, 140), (175, 222), (265, 300), (330, 352)]
        ends = [e for lo, hi in inner for e in (lo, hi)]
        for x, y, a in _ring(19, 7):
            if _in(a, inner):
                end = any(min(abs(a - e), 360 - abs(a - e)) < 5 for e in ends)
                s.px(x, y, '#C0B6D2' if end else '#7E7290', pid=2)
        for x, y, a in _ring(19, 7):                      # a chunk that slipped
            if _in(a, [(55, 75)]):
                s.px(x + 1, y + 2, '#6E6480', pid=2)
            if _in(a, [(228, 246)]):
                s.px(x - 1, y - 2, '#6E6480', pid=2)
        for x, y, a in _ring(15, 5):
            if int(a // 8) % 3 == 0:
                s.px(x, y, '#4E4660', pid=2)
        sp = {'s': '#6E6680', 'S': '#8A82A0'}
        for ang in (0, 180, 40, 140, 220, 320):
            x, y = _pt(20, ang)
            _stamp(s, x, y - 1, SMOKE, sp)
        for x, y in [(6, 24), (38, 22), (11, 16), (33, 15), (3, 19), (41, 27), (16, 11)]:
            s.px(x, y, '#9C92B0', pid=2)
        for r, ang in [(19, 100), (20, 205)]:
            x, y = _pt(r, ang)
            s.px(x, y, '#D07A3A', pid=2)
            s.px(x, y - 1, '#8A4A2E', pid=2)
    elif rank == 'Beacon':
        # double ring with rune ticks and four arrow points (ref: rune circle)
        _fill(s, 14, 4.6, [(0.6, '#5A4A2C', 'check'), (1.0, '#463A2C', 'sparse')])
        for x, y, a in _ring(19, 7):
            s.px(x, y, '#C8962A', pid=2)
        for x, y, a in _ring(15, 5):
            s.px(x, y, '#FFD45A', pid=2)
        for ang in range(15, 360, 30):
            _line(s, _pt(15.6, ang), _pt(18.4, ang), '#FFE890')
        for ang in range(0, 360, 30):
            if ang % 90:
                x, y = _pt(17, ang)
                s.px(x, y, '#FFF3C4', pid=2)
        ap = {'w': '#FFF3C4', 'W': '#FFD45A'}
        x, y = _pt(19, 0);   _stamp(s, x + 2, y + 1, ['W.', 'wW', 'W.'], ap)
        x, y = _pt(19, 180); _stamp(s, x - 2, y + 1, ['.W', 'Ww', '.W'], ap)
        x, y = _pt(19, 90);  _stamp(s, x, y + 2, ['WwW', '.W.'], ap)
        x, y = _pt(19, 270); _stamp(s, x, y - 1, ['.W.', 'WwW'], ap)
    elif rank == 'Keeper':
        # star circle: two rings, a six-point star, one node per Beacon (ref: star seal)
        _fill(s, 17, 6, [(0.5, '#5C5238', 'solid'), (0.75, '#4C4434', 'check'),
                         (1.0, '#3E3832', 'sparse')])
        for x, y, a in _ring(20, 7):
            s.px(x, y, '#E6EEF6', pid=2)
        for x, y, a in _ring(18, 6):
            s.px(x, y, '#FFD45A', pid=2)
        for r, ang in [(8, 30), (10, 140), (6, 230), (11, 300), (4, 100), (13, 200)]:
            x, y = _pt(r, ang)
            s.px(x, y, '#8A7A4A', pid=2)
        verts = [_pt(17, 270 + 60 * k) for k in range(6)]
        for k in range(6):
            _line(s, verts[k], verts[(k + 2) % 6], '#FFE68A')
        for k, (x, y) in enumerate(verts):
            c = SIX[k]
            for dx, dy in [(0, 0), (1, 0), (-1, 0), (0, -1), (0, 1)]:
                s.px(x + dx, y + dy, '#FFFFFF' if (dx, dy) == (0, 0) else c, pid=2)
        for x, y in [(4, 20), (39, 17), (2, 31), (41, 30)]:
            _stamp(s, x, y + 1, SPARKLE, {'w': '#FFE680', 'W': '#FFFFFF'})


def hero_with_aura(look='male', rank='Wick'):
    """The ranked hero on a 44 x 44 canvas, standing in the rank's aura circle."""
    from px import Sprite
    rows, pal, (gx, gy, gr, gc, ga) = _ranked_parts(look, rank)
    s = Sprite(AURA_W, AURA_H)
    _aura(s, rank)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != '.':
                s.px(x + HERO_X, y + HERO_Y, pal[ch], pid=1)
    # Lantern light is an engine light in game; on a dark sheet a baked glow reads as
    # a brown smudge, so this canvas carries none.
    return s
