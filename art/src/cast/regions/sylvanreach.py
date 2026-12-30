"""Sylvanreach: the elves. Lady Sereth and two of her townsfolk (a gardener and a harpist), on
the same skeleton as npc.py (64 x 56, anchor (32, 46); idle 10, walk 8, talk 6 in 4
directions). Built from Ithiel's head: long pointed ears, a parting, long straight hair.

Tall, thin, quiet; grey and moss robes; silver details.
"""
from hero import figure
from hero.figure import _grid
from cast.companions import _edit
from cast import npc
from cast.npc import _char, _with_mouth, skirt, _out, _upright, pole, EYES

SILVER = ['#F4F8FC', '#C9D3DC', '#8C95A3', '#5E6673']


def _check(rows, w=12):
    for r in rows:
        assert len(r) == w, (len(r), r)
    return rows


def _mirror(half, edits=()):
    rows = [r + r[::-1] for r in _check(half)]
    return _edit(rows, list(edits))


def elf_half(length=4, circlet=False, mouth='s'):
    """Ithiel's half head: hair S/Q/q, ears, lashes; `length` rows of hair below the chin."""
    rows = [
        "........oooo",   # 0
        "......ooSSSS",   # 1
        ".....oSSSSQQ",   # 2
        "....oSSQQQQq",   # 3  centre parting
        "....oSQQQQQq",   # 4
        "...oSQQQQQqs",   # 5
        "...oSQQQQqss",   # 6
        "o..oSQQQqsss",   # 7  ear tip
        "oo.oSQQqsbbs",   # 8  brows
        "okooSQqsssss",   # 9
        "okkoSQqsllls",   # 10 lashes
        ".okoSQqsWEds",   # 11
        "..ooSQQsEEds",   # 12
        "...oSQqsxsss",   # 13
        "...oSQQoks" + mouth * 2,   # 14
        "...oSQqqoooo",   # 15
    ]
    if circlet:
        rows[4] = "....oCcCcCcC"
    hair = ["...oSQQo....", "...oSQqo....", "...oSQQo....", "...oSQqo....", "....oSQo....", "....oSqo...."]
    rows += hair[:length] + ["....ooo....." if length < 5 else ".....oo....."]
    return rows


def elf_side(edits=(), length=6):
    side = figure._female_head(figure.HEAD_SIDE, [(0, 12 + k, "hhj" if k < 4 else "hj") for k in range(length)])
    return figure._edit_rows(side, [(3, 3, "o"), (3, 4, "oso"), (3, 5, "osso"), (4, 6, "osso"), (5, 7, "osks"),
                                 (6, 8, "okss"), (7, 9, "oks"), (7, 10, "ok")] + list(edits))


def elf_back(length=19, edits=()):
    rows = [
        "......HHHH......",
        "....hHHHHHHh....",
        "..hhHHHhhHHHhh..",
        ".hhHHhhhhhhHHhh.",
        ".hhHhhhhhhhhHhh.",
        "shhHhhjhhjhhHhhs",   # the ear tips poke through
        "shhHhhjhhjhhhHhs",
        "khhhhjhhhhjhhhhk",
        "khhhhjhhhhjhhhhk",
        ".hhhhjhhhhjhhhh.",
        ".hhhjhhhhhhjhhh.",
        ".hhhjhhhhhhjhhh.",
        ".hhhjhhhhhhjhhh.",
        "..hhjhhhhhhjhh..",
        "..hhjhhhhhhjhh..",
        "..hhhjhhhhjhhh..",
        "..hhhjhhhhjhhh..",
        "...hhjhhhhjhh...",
        "...hhjhhhhjhh...",
        "...hjhh..hhjh...",
        "....j......j....",
    ]
    rows = rows[:length - 2] + rows[-2:]
    return figure._edit_rows([r + ".." for r in rows], list(edits))


ELF_SKIN = {'s': '#ECE4DE', 'k': '#CDBFB8', 'x': '#E8BCB4', 'l': '#2B2230', 'W': '#FFFFFF', 'w': '#FFFFFF'}


# ---------------------------------------------------------------------------
# Props
# ---------------------------------------------------------------------------
@pole(17)
def white_staff(ch, c, hand, d, n):
    """A thin staff of living white wood, a silver bud at the tip (it blooms only when the Star
    Beacon is lit), two tiny leaves."""
    hand = (hand[0] + _out(ch), hand[1])
    cells = _upright(hand, 6, 17, '#F0ECE2', '#B8B0A0')
    hx, ty = hand[0], hand[1] - 17
    cells[(hx - 1, ty + 3)] = '#86A06A'
    cells[(hx + 1, ty + 6)] = '#86A06A'
    c.part(cells)
    c.part({(hx, ty - 1): SILVER[1], (hx, ty - 2): SILVER[0], (hx - 1, ty - 1): SILVER[2],
            (hx + 1, ty - 1): SILVER[1], (hx, ty - 3): SILVER[1]})
    if (ch.pose.wave or 0) % 4 == 1:
        c.raw({(hx + 2, ty - 4): '#FFFFFF'})


def sapling_pot(ch, c, hand, d, n):
    """A clay pot with a silver-leaved sapling."""
    hx, hy = hand
    pot = ["..sLs.", ".LsLsL", "..LsL.", ".cccc.", ".cCCc.", "..cc.."]
    c.part(_grid(pot, {'s': SILVER[1], 'L': '#86A06A', 'c': '#A0603A', 'C': '#C8805A'}, hx - 2, hy - 4))


def harp(ch, c, view, hand, p):
    """A small silver harp under the arm, strings catching the light."""
    hx, hy = hand
    rows = ["s...", "ss..", "sws.", "swws", "swws", "ssss"]
    c.part(_grid(rows, {'s': SILVER[1], 'w': '#F4F8FC'}, hx - 1, hy - 5))


def sereth_robes(ch, c, view, ox, oy, p):
    """A floor-length grey gown, and the long silver mantle that trails on the ground."""
    M, m, D = SILVER[1], SILVER[2], SILVER[3]
    gown = skirt(('#8C95A3', '#6E7686', '#86A06A'), rows=5, x0=7, x1=16)
    gown(ch, c, view, ox, oy, p)
    if view == 'up':
        cells = {}
        for k in range(15):
            a, b = ox + 6 - k // 4, ox + 17 + k // 4
            for x in range(a, b + 1):
                cells[(x, oy + 18 + k)] = D if x in (a, b) else (m if (x - ox) % 4 == 0 else M)
        c.part(cells)
    elif view == 'side':
        cells = {}
        for k in range(14):
            a = ox + 5 - k // 3
            for x in range(a, ox + 9):
                cells[(x, oy + 18 + k)] = D if x == a else (m if (x + k) % 4 == 0 else M)
        c.part(cells)
    else:
        c.part({(ox + x, oy + y): (M if x in (5, 18) else m) for x in (5, 6, 17, 18) for y in range(19, 32)})


# ---------------------------------------------------------------------------
# Lady Sereth
# ---------------------------------------------------------------------------
def _sereth():
    """Very tall and very still: silver-white hair to her waist under a circlet of silver leaves,
    grey eyes; a layered gown of grey and pale moss, a long silver mantle; a white-wood staff."""
    front = _mirror(elf_half(6, circlet=True), [(11, 3, "YY"), (11, 14, "mm")])
    pal = dict(ELF_SKIN)
    pal.update({'S': '#F4F6FA', 'Q': '#DCE2EA', 'q': '#A6AEC0', 'b': '#B8C0CC', 'E': '#8C95A3',
                'd': '#3A4250', 'e': '#5E6673', 'm': '#B08A90', 'C': SILVER[1], 'c': SILVER[3],
                'Y': '#FFFFFF', 'H': '#F0F4F8', 'h': '#CCD4DE', 'j': '#8E98AA',
                # grey gown, a moss panel, the silver mantle, a silver girdle
                'T': '#8C95A3', 't': '#6E7686', 'G': '#86A06A', 'g': '#6A8452', 'M': SILVER[1],
                'N': SILVER[2]})
    side = elf_side([(4, 4, "cCcCcCcCcC"), (14, 4, "c")], length=7)
    back = elf_back(21, [(1, 4, "cCcCcCcCcCcCcC")])
    slots = dict(A='#8C95A3', a='#6E7686', g='#ECE4DE', P='#6E7686', p='#5E6673', B='#C9D3DC', N='#8C95A3')
    torso_front = [
        "MNMTTTTMNM",     # the mantle on her shoulders
        "MMTTGGTTMM",
        "MNTGGGGTNM",
        "MMTTGGTTMM",
        "MNTTGGTTNM",
        "MMTTGGTTMM",
        "MNCcCCcCNM",     # silver girdle
        "MMTGGGGTMM",
        "MNTGgGGTNM",
        "MMTGGGGTMM",
    ]
    torso_side = [
        "..MNMMM...",
        ".MMTTTTT..",
        "MNTTTTGGT.",
        "MMTTTTGGTT",
        "MNTTTTTGGT",
        "MMTTTTTGGT",
        "MNcCCcCCcC",
        "MMTTTTTGGT",
        ".MTTTTTGGT",
        "..TTTTTGG.",
    ]
    torso_back = [
        "MNMMMMMMNM",
        "MMMNMMNMMM",
        "MMMMMMMMMM",
        "MNMMMMMMNM",
        "MMMMNNMMMM",
        "MMMMMMMMMM",
        "MNMMMMMMNM",
        "MMMMNNMMMM",
        "MMMMMMMMMM",
        "MNMMMMMMNM",
    ]
    ch = _char('Lady Sereth', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=white_staff, height=4, boots=3, extras=sereth_robes)
    return _with_mouth(ch, [(11, 14, "mm"), (11, 15, "mm")], [(14, 12, "m")])


# ---------------------------------------------------------------------------
# Elf townsfolk
# ---------------------------------------------------------------------------
def _gardener():
    """An elf gardener: ash-gold hair with a leaf pin, a moss-green robe with a grey apron and
    silver stitching, a potted silver sapling."""
    front = _mirror(elf_half(4), [(6, 3, "Lv")])
    pal = dict(ELF_SKIN)
    pal.update({'S': '#F0E4BC', 'Q': '#D4C490', 'q': '#A09060', 'b': '#B8A878', 'E': '#6E9A6A',
                'd': '#2E4A2E', 'e': '#4E7A4E', 'L': '#86A06A', 'v': '#C9D3DC', 'm': '#B07878',
                'H': '#EAD9A8', 'h': '#CDBA84', 'j': '#9A8A5A',
                # moss robe, grey apron, silver stitching
                'T': '#6A8A54', 't': '#527040', 'u': '#3E5630', 'A': '#A6AEBA', 'a': '#8C95A3',
                'Y': SILVER[1]})
    side = elf_side([(8, 3, "Lv")], length=4)
    back = elf_back(17, [(4, 2, "vL")])
    slots = dict(A='#6A8A54', a='#527040', g='#ECE4DE', P='#527040', p='#3E5630', B='#7A5A3A', N='#5A3A24')
    torso_front = [
        ".tTTTTTTt.",
        "TTtTYYTtTT",
        "TTAAAAAATT",     # grey apron
        "TTAaAAaATT",
        "TTAAAAAATT",
        "TTAAYAAATT",
        "uuuuuuuuuu",
        "TTAAAAAATT",
        "TTAaAAaATT",
        "TTAAAAAATT",
    ]
    torso_side = [
        "..tTTTT...",
        ".TTTTTTT..",
        "TTtTTTTAAA",
        "TTtTTTTAaA",
        "TTtTTTTAAA",
        "TTtTTTTAYA",
        "uuuuuuuuuu",
        "TTtTTTTAAA",
        "TTtTTTTAaA",
        "TTtTTTTAAA",
    ]
    torso_back = [
        ".tTTTTTTt.",
        "TTtTTTTtTT",
        "TTTaTTaTTT",     # apron strings
        "TTTTaaTTTT",
        "TTtTTTTtTT",
        "TTTTTTTTTT",
        "uuuuuuuuuu",
        "TTtTTTTtTT",
        "TTTTTTTTTT",
        "TTtTTTTtTT",
    ]
    ch = _char('Elf Gardener', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=sapling_pot, height=3, boots=3,
               extras=skirt(('#6A8A54', '#527040', '#C9D3DC'), rows=3))
    return _with_mouth(ch, [(11, 14, "mm")], [(14, 12, "l")])


def _harpist():
    """An elf harpist: lavender-silver hair to the shoulders, a grey robe with a moss stole edged
    in silver, a small silver harp under the arm."""
    front = _mirror(elf_half(2))
    pal = dict(ELF_SKIN)
    pal.update({'S': '#E8E2F4', 'Q': '#C8BEDC', 'q': '#8E84A8', 'b': '#A89EC0', 'E': '#7E78A8',
                'd': '#2E2A4C', 'e': '#4E4A80', 'H': '#E2DCF0', 'h': '#BEB4D4', 'j': '#857AA0',
                # grey robe, moss stole edged in silver
                'T': '#7A8292', 't': '#5E6676', 'u': '#464C5A', 'G': '#6E9A4E', 'g': '#557A3A',
                'Y': SILVER[0]})
    side = elf_side(length=2)
    back = elf_back(16)
    slots = dict(A='#7A8292', a='#5E6676', g='#ECE4DE', P='#5E6676', p='#464C5A', B='#6E5A4A', N='#4A3A2E')
    torso_front = [
        ".tGTTTTGt.",
        "TTGgTTgGTT",     # the stole
        "TTYGTTGYTT",
        "TTtGTTGtTT",
        "TTTGTTGTTT",
        "TTtGTTGtTT",
        "uuuGuuGuuu",
        "TTtYTTYtTT",
        "TTTTTTTTTT",
        "TTtTTTTtTT",
    ]
    torso_side = [
        "..tTTTT...",
        ".TTTTGGT..",
        "TTtTTGgTT.",
        "TTtTTYGTTT",
        "TTtTTTGTTT",
        "TTtTTTGTTT",
        "uuuuuuGuuu",
        "TTtTTTYTTT",
        "TTtTTTTTTT",
        "TTtTTTTTTT",
    ]
    torso_back = [
        ".tTTTTTTt.",
        "TGGGGGGGGT",     # the stole over the shoulders
        "TTtTTTTtTT",
        "TTTtTTtTTT",
        "TTTTttTTTT",
        "TTtTTTTtTT",
        "uuuuuuuuuu",
        "TTtTTTTtTT",
        "TTTTTTTTTT",
        "TTtTTTTtTT",
    ]
    ch = _char('Elf Harpist', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=npc.empty_hand, offhand=harp, height=3, boots=3,
               extras=skirt(('#7A8292', '#5E6676', '#C9D3DC'), rows=3, split=True))
    return _with_mouth(ch, [(11, 14, "ll")], [(14, 12, "l")])


SERETH = _sereth()
GARDENER = _gardener()
HARPIST = _harpist()
PEOPLE = [SERETH, GARDENER, HARPIST]
RIDERS = []
