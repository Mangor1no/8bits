"""The hero at the reference scale (24 x 32), drawn pixel by pixel.

Every row is the full 24-pixel width. '.' is transparent; 'o' is the outline.
"""
from px import Sprite

BASE = {
    '.': None,
    'o': '#2B2230',          # outline (near-black plum)
    'l': '#3E2C30',          # lashes
    # skin
    's': '#FFD2B6', 'k': '#F2AA8E', 'x': '#F7948A', 'f': '#D98A6A',
    # eyes
    'w': '#FFFFFF', 'W': '#FCE6E0', 'd': '#4A2E2C', 'E': '#C8884C', 'e': '#8A5434',
    # hair (chestnut)
    'H': '#B8804E', 'h': '#8C5634', 'j': '#5E3624', 'b': '#6E4028',
    # scarf
    'R': '#EE6A58', 'r': '#C23A34', 'q': '#7E2228',
    # lantern
    'L': '#4E4656', 'y': '#FFD966', 'Y': '#FFF8D0', 'z': '#F29A3A',
    # boots
    'B': '#8E5E3C', 'N': '#5A3826',
}


def grid(rows, pal, glows=()):
    s = Sprite(24, 32)
    for y, row in enumerate(rows):
        assert len(row) == 24, (y, len(row), row)
        for x, ch in enumerate(row):
            c = pal[ch]
            if c:
                s.px(x, y, c, pid=1)
    for g in glows:
        s.add_glow(*g)
    return s


HEAD_M = [
    ".............oo.........",
    "........oooooHjo........",
    "......oohhhHHhhhoo......",
    ".....ohHHhhHhhhjhjo.....",
    "....ohHhhhHhhhjhhhjo....",
    "....ohhhhHhhhjhhhjjo....",
    "....ohhjhhhhjhhhhjjo....",
    "....ohhjssjhjsssjhjo....",
    "....ohjssbbssbbssjho....",
    "....ohsslllsslllssho....",
    "....ohsswddssddwssho....",
    "....ohssWEesseEWssho....",
    "....ohssxxfssfxxssho....",
    ".....okssssssssssko.....",
    "......okksssssskko......",
]

HEAD_F = [
    "........oooooooo.ooo....",
    "......oohhhHHhhhoorjo...",
    ".....ohhHHHHhhhhhorhjo..",
    "....ohhHHHhhhhhhhhjohjo.",
    "...ohhHHHhhhhhhhhhhjohjo",
    "...ohHHhhhhhhhhhhhhjohjo",
    "...ohhhhhhhhhhjhhhhjojo.",
    "...ohhhhhhhhjsjjhhjjojo.",
    "...ohhhhhjssbbsssjhho.o.",
    "...ohhjjlllsslllsjhho...",
    "...ohhsswddssddwsshho...",
    "...ohhssWEesseEWssjho...",
    "...ohhssxxfssfxxssjho...",
    "...ohjokssssssssskojho..",
    "....ooo.okssssskko.oo...",
]

# Bodies: rows 15..31 (17 rows). Scarf wrap, body, legs, scarf tail and lantern
# are all in these rows so overlaps are drawn by hand.
BODIES = {}

# A — Oversized coat
BODIES['A'] = ([
    "......oRRrrrrrrrqo.oo...",
    ".....oRRrrrrrrrrqqrRroo.",
    ".....oRrqrrrrrqrrqrrrRqo",
    ".....oCcoRqttcvocvooqrqo",
    ".....oCcoRqttcvocvo.oqqo",
    "....oCccoRqTtcvoccvo.oqo",
    "....oCccoRqggcvoccvo..qo",
    "...ouuo.oCcttcvo.ouuo...",
    "...osso.oCcpPcvo.osso...",
    "...oLoo.oCcpPcvo.oooo...",
    "..oLLLooCccpPccvo.......",
    "..oyYyoovvvpPvvvo.......",
    "..oYzyooooooooooo.......",
    "..ozzzoopPo..opPo.......",
    "...oLo.opPo..opPo.......",
    "......oBBNo..oBBNo......",
    "......ooooo..ooooo......",
], {'C': '#7AB4DA', 'c': '#4F86B8', 'v': '#30588C', 'u': '#A6D2EA',
    't': '#F6EEDA', 'T': '#D6C6A6', 'g': '#DDAA5E', 'p': '#8A6446', 'P': '#634632'})

# B — Lamplighter: mustard tunic, leather jerkin, satchel strap, striped socks
BODIES['B'] = ([
    "......oRRrrrrrrrqo.oo...",
    ".....oRRrrrrrrrrqqrRroo.",
    ".....oRrqrrrrrqrrqrrrRqo",
    ".....oMmoRqMMgvomTooqrqo",
    ".....oMmoRqMgMvomTo.oqqo",
    "....oMmmoRqgMMvommTo.oqo",
    "....oMmmoRgMMMvommTo..qo",
    "...ouuo.ovMMMMvo.ouuo...",
    "...osso.oMMMMmTo.osso...",
    "...oLoo.oMMMmmTo.oooo...",
    "..oLLLooMMMMmmmTo.......",
    "..oyYyooTTTTTTTTo.......",
    "..oYzyooooooooooo.......",
    "..ozzzoopPo..opPo.......",
    "...oLo.oiIo..oiIo.......",
    "......oBBNo..oBBNo......",
    "......ooooo..ooooo......",
], {'M': '#F2C450', 'm': '#D4A030', 'T': '#A87A24', 'u': '#F8DC8A', 'v': '#8A5A3A',
    'g': '#5A3A24', 'p': '#5E8A50', 'P': '#43663C', 'i': '#F6EEDA', 'I': '#C23A34'})

# C — Hooded courier: green hood-cape over a cream tunic, leg wraps
BODIES['C'] = ([
    "....oGoRRrrrrrrrqoGo.oo.",
    "...oGGRRrrrrrrrrqqrRroo.",
    "...oGGRrqrrrrrqrrqrrrRqo",
    "...oGggggRqggggggvvoqrqo",
    "...oGggggRqggggggvvooqqo",
    "...ovvvvvRqvvvvvvvvo.oqo",
    "....otttotttTTTotTTo..qo",
    "...otto.occcccco.otTo...",
    "...osso.otttttTo.osso...",
    "...oLoo.otttTTTo.oooo...",
    "..oLLLooottttTTTo.......",
    "..oyYyoottttTTTTo.......",
    "..oYzyooooooooooo.......",
    "..ozzzoowWo..owWo.......",
    "...oLo.opPo..opPo.......",
    "......oBBNo..oBBNo......",
    "......ooooo..ooooo......",
], {'G': '#7CC06A', 'g': '#4C9050', 'v': '#30603A', 't': '#F6EAD0', 'T': '#D2BE98',
    'c': '#9A6A3A', 'p': '#6A564A', 'P': '#4A3C34', 'w': '#ECDCC0', 'W': '#C4AE8E'})

# D — Bakery apprentice: rolled sleeves, flour-dusted apron, oven mitt
BODIES['D'] = ([
    "......oRRrrrrrrrqo.oo...",
    ".....oRRrrrrrrrrqqrRroo.",
    ".....oRrqrrrrrqrrqrrrRqo",
    ".....otToRqttttotTooqrqo",
    ".....oskoRqAAAAosko.oqqo",
    "....osskoRqAAaAoskko.oqo",
    "....osskoggggggoskko..qo",
    "...osko.oAAAAaAo.osko...",
    "...osso.oAaAAAAo.oMMo...",
    "...oLoo.oAAAAaAo.oMmo...",
    "..oLLLooAAAaAAAAo.......",
    "..oyYyooaAAAAAAao.......",
    "..oYzyooooooooooo.......",
    "..ozzzoopPo..opPo.......",
    "...oLo.opPo..opPo.......",
    "......oBBNo..oBBNo......",
    "......ooooo..ooooo......",
], {'t': '#F6EAD0', 'T': '#D2BE98', 'A': '#FFFCF4', 'a': '#DCD4C8', 'g': '#C8603C',
    'M': '#F08A44', 'm': '#B85A28', 'p': '#7A6890', 'P': '#564870'})


TAIL = {   # row index in body -> {col: key}
    2: {19: 'R', 20: 'q', 21: 'o'},
    3: {19: 'r', 20: 'q', 21: 'o'},
    4: {19: 'r', 20: 'r', 21: 'q', 22: 'o'},
    5: {19: 'o', 20: 'r', 21: 'q', 22: 'o'},
    6: {19: 'o', 20: 'R', 21: 'q', 22: 'o'},
    7: {20: 'o', 21: 'r', 22: 'q', 23: 'o'},
    8: {20: 'o', 21: 'r', 22: 'q', 23: 'o'},
    9: {21: 'o', 22: 'q', 23: 'o'},
    10: {21: 'o', 23: 'o'},
}


def with_tail(body, start=2):
    rows = [list(r) for r in body]
    for i, r in enumerate(rows):
        lo = 16 if i >= 15 else 19
        for x in range(lo, 24):
            if i >= 2 and not (i < start):
                r[x] = '.'
        if 10 <= i <= 14 and r[17] == '.':
            r[18] = '.'
    for i, cols in TAIL.items():
        if i < start:
            continue
        for x, k in cols.items():
            rows[i][x] = k
    return [''.join(r) for r in rows]


def hero(look='male', outfit='A'):
    body, opal = BODIES[outfit]
    pal = dict(BASE)
    pal.update(opal)
    head = HEAD_F if look == 'female' else HEAD_M
    rows = head + body
    if outfit == 'D':
        rows = list(rows)
        r = list(rows[12])
        r[15] = 'w'          # flour on the cheek
        rows[12] = ''.join(r)
    return grid(rows, pal, glows=[(4.5, 27.5, 6, '#FFC850', 0.45)])
