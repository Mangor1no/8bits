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
    '%': '#A8484A',                     # mouth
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
    # short tousled hair with a cowlick, ears showing, sideburns, thick brows; freckles and a
    # small mouth above the scarf
    '.........oo..ooo........',   # 0
    '........oHHooHHHo.......',   # 1
    '.......ohHHhhHHHhjo.....',   # 2
    '.....ohHhhhHhhhhhjo.....',   # 3
    '....ohHhhhhhhhHhhhjo....',   # 4
    '....ohhHhhhhhHhhhhjo....',   # 5
    '....ohhhjhhhhhjhhhjo....',   # 6
    '....ohhjsjhjsjhjsjho....',   # 7
    '....ohjsbbbssbbbsjho....',   # 8
    '....ohjssssssssssjho....',   # 9
    '...okjsslllsslllssjko...',   # 10
    '...osksswddssddwsskso...',   # 11
    '...okssxWEesseEWxssko...',   # 12
    '....okssfss%%ssfssko....',   # 13
    '.....ooksssssssskoo.....',   # 14
]

HEAD_F = [
    # long hair, side-swept bangs, a tuft tied with a red band; freckles, a small mouth
    '.........oooooo...ooo...',   # 0
    '........ohhHHhho.ohHjo..',   # 1
    '.......ohHHhhhhrrhhjo...',   # 2
    '......ohHHhhhHhhrrhjo...',   # 3
    '.....ohHhhhHhhhhhjohjo..',   # 4
    '....ohhhhHhhhhjhhhjohjo.',   # 5
    '....ohhhhhhhhjsshhjoohjo',   # 6
    '....ohhhhhhjssssshjooo..',   # 7
    '...ohhhhhjbbssbbbsjhho..',   # 8
    '...ohhhjssssssssssjhho..',   # 9
    '..ohhhhjlllsslllsjhhho..',   # 10
    '.ohhhhhjwddssddwjhhhhho.',   # 11
    '.ohhhhjsWEesseEWsjhhhho.',   # 12
    '.ohhhhjxsfs%%sxsjhhhho..',   # 13
    '..ohhhjokssssssskojhhho.',   # 14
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
# Rank outfits. Each rank is a whole new outfit from the race that taught it,
# with its own silhouette and main color. The red scarf and the lantern stay.
# Rows 18-31 of the 24 x 32 skeleton; heads and scarf are shared.
# ---------------------------------------------------------------------------

def paint(rows, layer, mode='over'):
    """Layer {row: {col: pixels}}. 'under' only fills transparent pixels."""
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


OUTFITS = {}

# Spark — beastkin: a woven hearth-orange poncho with a zigzag band and a
# tasselled point, wrapped leggings, fur-cuffed boots.
OUTFITS['Spark'] = ([
    R({5: 'ocCCRqCCCCCcco', 19: 'rqqo'}),
    R({4: 'occCCRqCCCCCCcco', 20: 'oqo'}),
    R({3: 'oc9cc9Rq9cc9cc9cco', 21: 'qo'}),
    R({3: 'o9c99c99c99c99c99o'}),
    R({3: 'oVvocnnnnnnnncoVvo'}),
    R({4: 'ossoonnnnnnoosso'}),
    R({5: 'oLo', 9: 'o9nn9o'}),
    R({2: 'oLLLo', 7: 'opPoooopPo'}),
    R({2: 'oyYyo', 7: 'o9Po', 13: 'o9Po'}),
    R({2: 'oYzyo', 7: 'opPo', 13: 'opPo'}),
    R({2: 'ozzzo', 7: 'o9Po', 13: 'o9Po'}),
    R({3: 'oLo', 7: 'oFGo', 13: 'oGFo'}),
    R({7: 'oBNo', 13: 'oBNo'}),
    R({8: 'oo', 14: 'oo'}),
], {'c': '#F08A40', 'C': '#F8B060', 'n': '#B4542A', '9': '#FFF0D8', 'V': '#A87A50',
    'v': '#7A5236', 'p': '#7A5A3E', 'P': '#5A4030', 'F': '#FBFAF6', 'G': '#D6D2DE'})

# Flame — merfolk: a sea-teal sailor tunic with white wave trim, short sleeves,
# a kelp sash with a shell clasp, white trousers rolled to the shin, sandals.
OUTFITS['Flame'] = ([
    R({5: 'oTTtRqttttttUo', 19: 'rqqo'}),
    R({5: 'oTtoRqttttotUo', 20: 'oqo'}),
    R({4: 'o999oRqtttto999o', 21: 'qo'}),
    R({3: 'osskottttttttoksso'}),
    R({3: 'osskogggSKgggoksso'}),
    R({4: 'ossot9t99t9tosso'}),
    R({5: 'oLo', 8: 'UUUUUUUUo'}),
    R({2: 'oLLLo', 7: 'o99oooo99o'}),
    R({2: 'oyYyo', 7: 'o99o', 13: 'o99o'}),
    R({2: 'oYzyo', 7: 'otTo', 13: 'otTo'}),
    R({2: 'ozzzo', 7: 'osko', 13: 'osko'}),
    R({3: 'oLo', 7: 'oBBo', 13: 'oBBo'}),
    R({7: 'osBo', 13: 'osBo'}),
    R({8: 'oo', 14: 'oo'}),
], {'T': '#8EE0D0', 't': '#46C0B0', 'U': '#2A8A82', '9': '#F6F2EA', 'g': '#6AA04A',
    'S': '#FFD8CC', 'K': '#EE8E8A'})

# Blaze — orcs: a white wolf-fur mantle over an ice-blue quilted coat,
# leather bracers, a fur-trimmed hem, big fur boots.
OUTFITS['Blaze'] = ([
    R({3: 'oFFGFF', 9: 'Rq', 11: 'FFFFGFFG', 19: 'rqqo'}),
    R({2: 'oFGFFGF', 9: 'Rq', 11: 'iii', 14: 'FGFFGF', 20: 'oqo'}),
    R({2: 'oJFJFo', 8: 'iRqiIii', 15: 'oFJFJo', 21: 'qo'}),
    R({3: 'oIIDo', 8: 'iiiDDiii', 16: 'oDIIo'}),
    R({3: 'oVvVo', 8: 'iDiiiiDi', 16: 'oVvVo'}),
    R({4: 'osso', 8: 'iiiDDiii', 16: 'osso'}),
    R({5: 'oL', 7: 'oFGFFFFGFo'}),
    R({2: 'oLLLo', 7: 'opPoooopPo'}),
    R({2: 'oyYyo', 7: 'opPo', 13: 'opPo'}),
    R({2: 'oYzyo', 6: 'oFGFFo', 12: 'oFFGFo'}),
    R({2: 'ozzzo', 6: 'oGFGFo', 12: 'oFGFGo'}),
    R({3: 'oLo', 6: 'oJJJJo', 12: 'oJJJJo'}),
    R({6: 'ovVVvo', 12: 'ovVVvo'}),
    R({7: 'oooo', 13: 'oooo'}),
], {'F': '#FBFAF6', 'G': '#D6D2DE', 'J': '#9E9AAE', 'i': '#A8DCF4', 'I': '#6AB0DC',
    'D': '#3E74A8', 'V': '#A87A50', 'v': '#7A5236', 'p': '#4E5A78', 'P': '#363F58'})

# Torch — dwarves: an ember-red tunic under a riveted leather breastplate,
# iron pauldrons on both shoulders, a brass buckle, gloves, iron-capped boots, soot.
OUTFITS['Torch'] = ([
    R({2: 'oAQAAo', 8: 'v', 9: 'Rq', 11: 'VV1V', 15: 'oAQAAo', 19: 'rqqo'}),
    R({1: 'oAAaAAo', 8: 'v', 9: 'Rq', 11: 'VVVv', 15: 'oAaAAAo', 20: 'oqo'}),
    R({1: 'oaaaaao', 8: 'v', 9: 'Rq', 11: 'VVVv', 15: 'oaaaaao', 21: 'qo'}),
    R({3: 'oMmmo', 8: 'V1VVVV1V', 16: 'omMmo'}),
    R({3: 'omnDo', 8: 'vvv12vvv', 16: 'oDmno'}),
    R({4: 'oggo', 8: 'mMmmmmMm', 16: 'oggo'}),
    R({5: 'oLo', 8: 'nnnnnnnno'}),
    R({2: 'oLLLo', 7: 'opPoooopPo'}),
    R({2: 'oyYyo', 7: 'opPo', 13: 'opPo'}),
    R({2: 'oYzyo', 7: 'opPo', 13: 'opPo'}),
    R({2: 'ozzzo', 6: 'ovVvVo', 12: 'oVvVvo'}),
    R({3: 'oLo', 6: 'ovVVvo', 12: 'ovVVvo'}),
    R({6: 'oAQAAo', 12: 'oAAQAo'}),
    R({7: 'oooo', 13: 'oooo'}),
], {'m': '#D4502E', 'M': '#F07A50', 'n': '#8E2E24', 'v': '#7A5236', 'V': '#A07048',
    '1': '#F2C450', '2': '#B88A2A', 'A': '#B4BCC8', 'a': '#6E7686', 'Q': '#F2F4F8',
    'g': '#5A3A24', 'D': '#4A4048', 'p': '#6A564A', 'P': '#4A3C34'})

# Flickering — the Torch outfit, shadow-touched: cloth and metal turn violet,
# brass and soot become ember-orange cracks, the lantern burns violet like the
# Hollow Keeper's. Skin, eyes, hair and the red scarf stay true: they read
# clearly against any stage.
FLICKER_PAL = {'m': '#6A4AA8', 'M': '#8E6AD0', 'n': '#3E2A6A', 'v': '#3A2E52', 'V': '#54447A',
               '1': '#FF8A3D', '2': '#C8542A', 'A': '#9A90C8', 'a': '#54497A', 'Q': '#D8CEFF',
               'g': '#2E2444', 'D': '#FF8A3D', 'p': '#4A3E6A', 'P': '#33294C',
               'L': '#3A3050', 'y': '#C8A0FF', 'Y': '#F4E8FF', 'z': '#9A6AE0'}
FLICKER_CRACKS = {21: {5: '1'}, 23: {10: '1', 11: '1'}, 24: {13: '1'}, 28: {8: '1'}, 19: {17: '1'}}
SOOT_CHEEK = {13: {6: 'D'}}

# Beacon and Keeper: the white-and-gold Keeper's coat and a white cape.
CAPE = {
    17: {3: 'oOO', 19: 'OOo'},
    18: {2: 'oOOO', 19: 'OOOo'},
    19: {1: 'oOOOO', 19: 'OOOOo'},
    20: {1: 'oOOO', 19: 'OOOOo'},
    21: {1: 'oOO', 21: 'OOo'},
    22: {1: 'oO1', 21: '1Oo'},
    23: {1: 'oO11', 19: '11Oo'},
    24: {1: 'o1111', 18: '1111o'},
    25: {1: 'oo', 18: 'ooooo'},
}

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
COAT_PAL = {'O': '#FFFCF4', 'X': '#DCD4C4', '1': '#FFD45A', '2': '#C8962A', '3': '#E6EEF6',
            '4': '#E07A3A', '5': '#3FA7A0', '6': '#7FC8E8', '7': '#D4502E', '8': '#C9D3DC',
            'p': '#C9D3DC', 'P': '#8C95A3', 'B': '#C8962A', 'N': '#8A6420'}

# Keeper: the front trim and the hem cycle through all six Beacon colors.
KEEPER_TRIM = {
    18: {12: '1'}, 19: {12: '4'}, 20: {12: '5'}, 21: {12: '6'},
    22: {4: '456', 12: '7', 17: '678'}, 23: {12: '8'}, 24: {12: '1'}, 25: {12: '4'},
    26: {7: '4567', 13: '5678'},
}

RANKS = ['Wick', 'Spark', 'Flame', 'Blaze', 'Torch', 'Flickering', 'Beacon', 'Keeper']
GLOW = {'Wick': 5, 'Spark': 5.5, 'Flame': 6, 'Blaze': 6.5, 'Torch': 7,
        'Flickering': 5, 'Beacon': 8.5, 'Keeper': 10}


def ranked(look='male', rank='Wick'):
    """The hero in the rank's outfit."""
    rows, pal, glow = _ranked_parts(look, rank)
    return grid(rows, pal, glows=[glow])


def _ranked_parts(look, rank):
    head = (HEAD_F + SCARF_F) if look == 'female' else (HEAD_M + SCARF)
    pal = dict(BASE)
    if rank == 'Wick':
        body, opal = BODIES['B']
    elif rank in ('Beacon', 'Keeper'):
        body, opal = COAT, COAT_PAL
    else:
        body, opal = OUTFITS['Torch' if rank == 'Flickering' else rank]
    pal.update(opal)
    rows = list(head) + list(body)
    for r in rows:
        assert len(r) == 24, (rank, r)
    if look == 'female':
        rows = long_hair(rows)
    if rank in ('Torch', 'Flickering'):
        rows = paint(rows, SOOT_CHEEK)
    if rank == 'Flickering':
        rows = paint(rows, FLICKER_CRACKS)
        pal.update(FLICKER_PAL)
    if rank in ('Beacon', 'Keeper'):
        rows = paint(rows, CAPE, 'under')
    if rank == 'Keeper':
        rows = paint(rows, KEEPER_TRIM)
    glow_col, glow_a = ('#B48CFF', 0.3) if rank == 'Flickering' else ('#FFB84A', 0.3)
    return rows, pal, (4.5, 27, GLOW[rank] + 4, glow_col, glow_a)
