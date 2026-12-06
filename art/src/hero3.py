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
    'w': '#FFFFFF', 'W': '#FCE6E0', 'd': '#4A2E2C', 'E': '#C8884C', 'e': '#8A5434',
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
