"""The Ember Mines: the dwarves. Thane Brokk, a miner and a lamp-keeper on the same skeleton as
npc.py (64 x 56, anchor (32, 46); idle 10, walk 8, talk 6 in 4 directions); Captain Dagny rides
her armoured beetle (a beasts.Rider: the beetle's legs step when she moves).

Shared wardrobe: beards on everyone, soot, leather aprons, riveted plate, brass, lanterns.
"""
from hero import figure
from hero.figure import _grid, _limb, Canvas
from cast.companions import _sym, _edit
from cast import npc
from cast import beasts
from cast.npc import _char, _with_mouth, side_head, back_head, empty_hand, _out, _upright, pole, BALD, EYES
from cast.beasts import Beast, Rider, AX, AY

BRASS = ['#FFD66B', '#E8B04B', '#A8742A', '#6E4C30']
LAMP = {'k': '#3A3440', 'Y': '#FFE08A', 'y': '#E8B04B', 'r': '#E8783A'}


def _check(rows, w=12):
    for r in rows:
        assert len(r) == w, (len(r), r)
    return rows


# ---------------------------------------------------------------------------
# Props
# ---------------------------------------------------------------------------
def magnifier(ch, c, hand, d, n):
    """Brokk's magnifying glass, held up: a gold ring, a pale lens, a dark handle."""
    hx, hy = hand
    c.part({(hx, hy): '#5A3A24', (hx, hy - 1): '#5A3A24', (hx, hy - 2): BRASS[2]})
    ring = [".yy.", "yLly", "yllY", ".yy."]
    c.part(_grid(ring, {'y': BRASS[1], 'Y': BRASS[0], 'L': '#F0FAFF', 'l': '#A8D8E8'}, hx - 2, hy - 6))


def quill(ch, c, view, hand, p):
    """A white quill in his other hand."""
    hx, hy = hand
    c.part({(hx, hy - 1): '#F4F6FA', (hx - 1, hy - 2): '#F4F6FA', (hx - 1, hy - 3): '#C8CED8',
            (hx - 2, hy - 4): '#F4F6FA', (hx, hy): '#2B2230'})


@pole(12)
def pickaxe(ch, c, hand, d, n):
    """The miner's pick, held upright: an ash haft and an iron head."""
    hand = (hand[0] + _out(ch), hand[1])
    side = getattr(ch, 'view', '') not in ('down', 'up')                            # (there its long arm points away from the face)
    cells = _upright(hand, 3, 12, '#A07850', '#6E4C30')
    hx, ty = hand[0], hand[1] - 12
    for dx in range(-3, 6) if side else range(-5, 4):
        y = ty - 1 + (abs(dx) >= 3) + (abs(dx) >= 5)
        cells[(hx + dx, y)] = '#C8D0DA'
        if abs(dx) <= 2:
            cells[(hx + dx, y + 1)] = '#6E7686'
    cells[(hx, ty - 1)] = '#5A3A24'
    c.part(cells)


def hand_lantern(ch, c, hand, d, n):
    """A brass lantern swinging from the hand, warm red-gold light."""
    hx, hy = hand
    sw = (ch.pose.wave or 0) % 2
    c.part(_grid([".kk.", "kYYk", "yYYy", "yrry", "kkkk"], LAMP, hx - 1 + sw, hy - 1))


def side_lantern(ch, c, view, hand, p):
    hand_lantern(ch, c, hand, None, None)


def crossbow(ch, c, hand, d, n):
    """Dagny's crossbow, carried upright: a wooden stock, a steel prod and a string."""
    hand = (hand[0] + _out(ch), hand[1])
    cells = _upright(hand, 2, 8, '#8A5A34', '#5A3A24')
    hx, ty = hand[0], hand[1] - 8
    for dx in range(-3, 4):
        cells[(hx + dx, ty + (abs(dx) == 3))] = '#C8D0DA' if dx <= 0 else '#7E8A98'
    c.part(cells)
    c.raw({(hx - 3, ty + 2): '#E6E8EC', (hx + 3, ty + 2): '#E6E8EC', (hx - 2, ty + 3): '#E6E8EC',
           (hx + 2, ty + 3): '#E6E8EC', (hx - 1, ty + 3): '#E6E8EC', (hx + 1, ty + 3): '#E6E8EC'})


def brokk_cloak(ch, c, view, ox, oy, p):
    """The velvet cloak behind him, showing past his sides; it reaches his heels."""
    C, cc = '#5C1A1A', '#3E1010'
    if view == 'side':
        c.part({(ox + x, oy + y): (C if (x + y) % 4 else cc) for x in range(3, 7) for y in range(18, 30 - (x < 4))})
    elif view == 'down':
        c.part({(ox + x, oy + y): C for x in (5, 6, 17, 18) for y in range(19, 29)})


# ---------------------------------------------------------------------------
# Thane Brokk
# ---------------------------------------------------------------------------
def _brokk():
    """Short and very wide: a magnificent white beard to the floor in three plaits with gold
    rings, bald under a thin iron crown, ornate red-and-gold plate, a velvet cloak, a magnifying
    glass and a quill."""
    front = _sym(_check([
        "............",   # 0
        "............",   # 1
        "........oooo",   # 2
        "......oossvs",   # 3  bald, a shine
        ".....oIssIsv",   # 4  crown points
        "....oIIiIIiI",   # 5  thin iron crown
        "...oksssssss",   # 6
        "...oksssssss",   # 7
        "...okbbbbsss",   # 8  bushy white brows
        "...oksssbsss",   # 9
        "..okksslllss",   # 10
        "..okxssWEdss",   # 11
        "..okxxsssnnn",   # 12 ruddy cheeks, a big nose
        "...oGGsGGGGG",   # 13 moustache
        "...oGgGGGGGm",   # 14
        "..oGGgGGGgGG",   # 15 the beard spreads
        "..oGgGGgGGGg",   # 16
        "..oGGGgGGgGG",   # 17
        "...oGgGGGGgG",   # 18
        "....oGGgGGgG",   # 19
        ".....oGgGoGg",   # 20 three plaits
        ".....oYYYoYY",   # 21 gold rings
        ".....ogGgoGg",   # 22
        ".....oGgGogG",   # 23
        ".....ogGgoGg",   # 24
        ".....oYYYoYY",   # 25
        ".....oGgGoGg",   # 26
        "......ooo.oo",   # 27
    ]))
    pal = dict(EYES)
    pal.update({'s': '#C08860', 'k': '#A06A48', 'x': '#D87A60', 'n': '#A86A50', 'v': '#E0B090',
                'I': '#7E8696', 'i': '#4A505C', 'G': '#E6E2DA', 'g': '#B8B2A6', 'Y': '#E8B04B',
                'b': '#F4F2EC', 'm': '#5A3A30', 'E': '#5A3A2A', 'e': '#5A3A2A',
                # red-and-gold plate, velvet cloak
                'T': '#9C2A2A', 't': '#6E1C1C', 'A': '#D9A15A', 'a': '#A8742A', 'C': '#5C1A1A',
                'c': '#3E1010'})
    side = side_head([(3, 3, "IIiIIiIIiII"), (5, 2, "I"), (9, 2, "I"), (13, 2, "I"), (9, 7, "bbbbb"),
                      (8, 11, "GGgGGGG"), (7, 12, "GGGgGGGGG"), (7, 13, "GgGGGgGGG"), (7, 14, "GGGgGGGG"),
                      (8, 15, "GgGGgGG"), (8, 16, "GGYYGG"), (9, 17, "GgGGg"), (9, 18, "GGgG"),
                      (10, 19, "GYG"), (10, 20, "Gg"), (10, 21, "G")], remap=(0, 14, BALD), extra=8)
    back = back_head([(1, 3, "IIiIIiIIiIIiII"), (2, 2, "I"), (7, 2, "I"), (12, 2, "I"),
                      (0, 12, "G"), (15, 12, "G"), (0, 13, "G"), (15, 13, "G")], remap=(0, 14, BALD))
    slots = dict(A='#9C2A2A', a='#6E1C1C', g='#C08860', P='#5A3A2A', p='#3E2618', B='#D9A15A', N='#A8742A')
    torso_front = [
        "CAaTTTTTTaAC",     # gold pauldrons, the cloak at his shoulders
        "CAATTTTTTAAC",
        "CTTATTTTATTC",
        "CTTTATTATTTC",
        "CTtTTAATTtTC",
        "CTTTTTTTTTTC",
        "CaAaAaAaAaAC",     # gold belt
        "CTTtTTTTtTTC",
        "CTTTTTTTTTTC",
        ".CTT....TTC.",
    ]
    torso_side = [
        "..AaAAT.....",
        ".CAAAATTT...",
        "CCTTTATTTT..",
        "CCTTTTATTTT.",
        "CCTtTTTTATT.",
        "CCTTTTTTTTT.",
        "CCaAaAaAaAa.",
        "CCTTtTTTTTT.",
        ".CTTTTTTTT..",
        "..TTTT......",
    ]
    torso_back = [
        "AaCCCCCCCCaA",     # the velvet cloak, gold clasps at the shoulders
        "CCCcCCCCcCCC",
        "CCCCCCCCCCCC",
        "CcCCCCCCCCcC",
        "CCCCcCCcCCCC",
        "CCCCCCCCCCCC",
        "CcCCCCCCCCcC",
        "CCCCCcCCCCCC",
        "CCcCCCCCCcCC",
        ".CC......CC.",
    ]
    ch = _char('Thane Brokk', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=magnifier, offhand=quill, back_item=brokk_cloak, height=-2, boots=4, torso_dx=1)
    return _with_mouth(ch, [(10, 14, "mmmm"), (11, 15, "mm")], [(13, 11, "m")])


# ---------------------------------------------------------------------------
# Dwarf miner
# ---------------------------------------------------------------------------
def _miner():
    """A sooty miner: a leather cap with a brass lamp, a bushy brown beard, a grey shirt under a
    leather apron, a pickaxe and a lantern."""
    front = _sym(_check([
        "............",   # 0
        "........oooo",   # 1
        "......ooCCCC",   # 2  leather cap
        ".....oCCcCoo",   # 3
        "....oCCCCoYY",   # 4  a brass lamp on the cap
        "....oCcCCoYL",   # 5
        "...occcccooo",   # 6  brim
        "...ohhssssss",   # 7
        "...ohsQsssss",   # 8  a soot smudge
        "...ohsbbbsss",   # 9
        "..okhslllsss",   # 10
        "..okhsWEdsss",   # 11
        "..okhsxQsssn",   # 12 soot on the cheek
        "...ohZsZZZZZ",   # 13 moustache
        "...oZZzZZZzZ",   # 14 bushy brown beard
        "...ozZZzZZzZ",   # 15
        "....ozZZzZZZ",   # 16
        ".....ozZZzZZ",   # 17
        "......oozZZz",   # 18
        "........oooo",   # 19
    ]))
    pal = dict(EYES)
    pal.update({'s': '#D89C74', 'k': '#B07A56', 'x': '#E08A6A', 'n': '#B87858', 'Q': '#7A6A64',
                'C': '#7A5236', 'c': '#56382A', 'Y': '#E8B04B', 'L': '#FFF0A8', 'h': '#6A4228',
                'H': '#8A5A34', 'j': '#4A2C1A', 'b': '#5A3820', 'Z': '#8A5A34', 'z': '#5E3C22',
                'E': '#3A4A5A', 'e': '#3A4A5A', 'm': '#4A2A20',
                # grey shirt, leather apron, suspenders
                'T': '#7E8592', 't': '#5E6470', 'P': '#7A4E30', 'p': '#5A3820', 'q': BRASS[1],
                'u': '#3A2618', 'K': '#5A5A60'})
    cap = {'H': 'C', 'h': 'C', 'j': 'c'}
    side = side_head([(12, 2, "YY"), (13, 3, "YL"), (2, 5, "ccccccccccccc"), (9, 11, "ZZZZZZ"),
                      (8, 12, "zZZZZZZ"), (8, 13, "zZZzZZz"), (9, 14, "zZZz"), (10, 15, "zz"),
                      (12, 10, "Q"), (14, 9, "Q")], remap=(0, 5, cap))
    back = back_head([(1, 5, "cccccccccccccc"), (0, 10, "z"), (15, 10, "z"), (0, 11, "Z"), (15, 11, "Z")],
                     remap=(0, 5, cap))
    slots = dict(A='#7E8592', a='#5E6470', g='#D89C74', P='#4A3C34', p='#33291F', B='#5A3820', N='#3A2618')
    torso_front = [
        ".tTTTTTTt.",
        "tTpPPPPpTt",     # apron bib
        "TTpPKKPpTT",     # soot
        "TTpPPPPPTT",
        "TTPPqPPqPT",
        "TTPPPPPPPT",
        "uuuuquuuuu",
        "TPPPPPPPPT",
        "tPPKPPPPPt",
        ".PPPpPPPP.",
    ]
    torso_side = [
        "..tTTTT...",
        ".tTTTTTT..",
        ".TTtTTTPPP",
        "TTtTTTTPqP",
        "TTtTTTTPPP",
        "TTtTTTPPKP",
        "uuuuuuuuuu",
        "TTtTTTPPPP",
        ".uuuuuPPKP",
        "..uuuuPPP.",
    ]
    torso_back = [
        ".tTTTTTTt.",
        "tTTpTTpTTt",     # suspenders
        "TTtpTTptTT",
        "TTTpTTpTTT",
        "TTTpTTpTTT",
        "TtTpTTpTtT",
        "uuuuuuuuuu",
        "TTtTTTTtTT",
        "PPPPPPPPPP",
        ".PP....PP.",
    ]
    ch = _char('Dwarf Miner', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=pickaxe, offhand=side_lantern, height=-2, boots=4)
    return _with_mouth(ch, [(10, 14, "mmmm"), (11, 15, "mm")], [(14, 12, "l")])


# ---------------------------------------------------------------------------
# Dwarf lamp-keeper (woman)
# ---------------------------------------------------------------------------
def _lampkeeper():
    """A dwarf woman who keeps the hall lanterns: a green kerchief over chestnut hair, a short
    braided beard with a brass bead, a moss-green dress, a leather apron, a lantern."""
    front = _sym(_check([
        "............",   # 0
        "........oooo",   # 1
        "......ooKKKK",   # 2  green kerchief
        ".....oKKkKKK",   # 3
        "....oKKkKKKK",   # 4
        "....oKkKKKKK",   # 5
        "...okkkkkkkk",   # 6  its folded edge
        "...ohhHhhsss",   # 7  chestnut hair
        "...ohhssssss",   # 8
        "...ohsbbbsss",   # 9
        "..okhslllsss",   # 10
        "..okhsWEdsss",   # 11
        "..okhsxssssn",   # 12 rosy cheeks
        "...ohssssmmm",   # 13 a smile
        "...oZZsZZZZZ",   # 14 short beard
        "....oZZzZZzZ",   # 15
        ".....ooZZzZZ",   # 16
        ".........oZY",   # 17 braided, a brass bead
        ".........oZz",   # 18
        "..........oo",   # 19
    ]), [(9, 0, "oo"), (13, 0, "oo"), (9, 1, "Ko"), (13, 1, "oK")])
    pal = dict(EYES)
    pal.update({'s': '#E0A47C', 'k': '#B87A56', 'x': '#E88A70', 'n': '#C07A5C',
                'K': '#4E7A4A', 'h': '#7A3E22', 'H': '#A0562E', 'j': '#5A2A16', 'b': '#7A3E22',
                'Z': '#A0562E', 'z': '#7A3E22', 'Y': BRASS[1], 'E': '#3E6A4A', 'e': '#3E6A4A',
                'm': '#8A3A34', 'M': '#5A2420',
                # moss-green dress, leather apron
                'T': '#5A7A4E', 't': '#46623C', 'P': '#8A5A34', 'p': '#6A4228', 'q': BRASS[1],
                'u': '#3A2618'})
    kerchief = {'H': 'K', 'h': 'K', 'j': 'k'}
    side = side_head([(2, 6, "kkkkkkkkk"), (0, 7, "kK"), (0, 8, "K"), (10, 12, "ZZZZZ"), (10, 13, "ZZZz"),
                      (11, 14, "ZY"), (11, 15, "z"), (12, 7, "h")], remap=(0, 6, kerchief))
    back = back_head([(1, 6, "kkkkkkkkkkkkkk"), (7, 7, "kK"), (6, 8, "K..K"), (5, 9, "k....k")],
                     remap=(0, 6, kerchief))
    slots = dict(A='#5A7A4E', a='#46623C', g='#E0A47C', P='#46623C', p='#33482C', B='#5A3820', N='#3A2618')
    torso_front = [
        ".tTTTTTTt.",
        "tTTPPPPTTt",     # leather apron
        "TTPPqqPPTT",
        "TTPPPPPPTT",
        "TTPPPPPPTT",
        "TTPPqPPPTT",
        "uuuuuuuuuu",
        "TTPPPPPPTT",
        "TTPPPPPPTT",
        ".TTPPPPTT.",
    ]
    torso_side = [
        "..tTTTT...",
        ".tTTTTTT..",
        ".TTtTTTPP.",
        "TTtTTTTPPP",
        "TTtTTTTPqP",
        "TTtTTTPPPP",
        "uuuuuuuuuu",
        "TTtTTTPPPP",
        ".TTTTTPPPP",
        "..TTTTPPP.",
    ]
    torso_back = [
        ".tTTTTTTt.",
        "tTTTuuTTTt",     # the apron's bow
        "TTTuTTuTTT",
        "TTTTTTTTTT",
        "TtTTTTTTtT",
        "TTTTTTTTTT",
        "uuuuuuuuuu",
        "TTtTuuTtTT",
        "TTTTuuTTTT",
        ".TT....TT.",
    ]
    ch = _char('Dwarf Lamp-keeper', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=hand_lantern, height=-2, boots=3,
               extras=npc.skirt(('#5A7A4E', '#46623C', '#33482C'), rows=2))
    return _with_mouth(ch, [(9, 13, "MMMMMM"), (10, 14, "MMMM")], [(14, 12, "l")])


# ---------------------------------------------------------------------------
# Captain Dagny and her armoured beetle
# ---------------------------------------------------------------------------
def _dagny():
    """Compact dwarf captain: a riveted helmet with a nose guard, a short black beard in two
    braids, a sand-scarf over brass scale armour, a crossbow."""
    front = _sym(_check([
        "............",   # 0
        "........oooo",   # 1
        "......ooMMMM",   # 2  riveted helmet
        ".....oMMMMmM",   # 3
        "....oMMrMMMM",   # 4
        "....oMMMMMMr",   # 5
        "...ommmmrmmm",   # 6  the rim
        "...ohhsssssm",   # 7  the nose guard
        "..okhssssssm",   # 8
        "..okhsbbbssm",   # 9
        "..okhslllssM",   # 10
        "..okhsWEdssM",   # 11
        "..okhsxsssns",   # 12
        "...ohZZZZZZZ",   # 13 black beard
        "...oZZzZZZqq",   # 14
        "....oZZzZZzZ",   # 15
        ".....oZzZooo",   # 16 two braids
        ".....oZYZo..",   # 17 brass beads
        "......oZo...",   # 18
        ".......o....",   # 19
    ]))
    pal = dict(EYES)
    pal.update({'s': '#D09070', 'k': '#A86E50', 'x': '#D8806A', 'n': '#A86E50',
                'M': '#9AA4B0', 'm': '#6E7686', 'r': '#DDE3EA', 'h': '#2B1D14', 'H': '#3E2C20',
                'j': '#1A110C', 'b': '#2B1D14', 'Z': '#2B1D14', 'z': '#4A3428', 'Y': BRASS[1],
                'E': '#5A3A2A', 'e': '#5A3A2A', 'q': '#5A2A24',
                # sand-scarf, brass scale armour
                'S': '#C49A6C', 'Q': '#A07A50'})
    pal['A'] = '#B8742A'
    pal['a'] = '#8A5428'
    pal['u'] = '#6E4C30'
    helm = {'H': 'M', 'h': 'M', 'j': 'm'}
    side = side_head([(2, 6, "mmmmmmmmmmmmm"), (6, 3, "r"), (10, 4, "r"), (14, 6, "m"), (14, 7, "m"),
                      (14, 8, "m"), (9, 11, "ZZZZZZ"), (8, 12, "ZZZZZZZ"), (9, 13, "ZZZZZ"), (10, 14, "ZY"),
                      (10, 15, "Z")], remap=(0, 6, helm))
    back = back_head([(1, 6, "mmmmmmmmmmmmmm"), (3, 4, "r"), (8, 3, "r"), (12, 4, "r")], remap=(0, 6, helm))
    slots = dict(A='#B8742A', a='#8A5428', g='#D09070', P='#6E4C30', p='#4A3222', B='#4A3222', N='#2A1C12')
    torso_front = [
        "SQSSSSSSQS",     # sand-scarf
        "QSSQSSQSSQ",
        "AaASQSAaAa",     # brass scales
        "aAaQSAaAaA",
        "AaAaAaAaAa",
        "aAaAaAaAaA",
        "uuuuAuuuuu",
        "AaAaAaAaAa",
        "aAaAaAaAaA",
        ".uu....uu.",
    ]
    torso_side = [
        "..SQSSS...",
        ".SQSSQSS..",
        "AaASSQAaA.",
        "aAaAQSAaAa",
        "AaAaAaAaAa",
        "aAaAaAaAaA",
        "uuuuuuuuAu",
        "AaAaAaAaAa",
        ".AaAaAaAa.",
        "..uuuu....",
    ]
    torso_back = [
        "SQSSSSSSQS",
        "AaQSSSSQaA",     # the scarf's ends
        "aAaSQSQaAa",
        "AaAaSQaAaA",
        "aAaAaAaAaA",
        "AaAaAaAaAa",
        "uuuuuuuuuu",
        "AaAaAaAaAa",
        "aAaAaAaAaA",
        ".uu....uu.",
    ]
    ch = _char('Captain Dagny', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=empty_hand, height=-2, boots=4)
    return _with_mouth(ch, [(10, 14, "qqqq"), (11, 15, "qq")], [(14, 12, "l")])


BEETLE = {'S': '#C8843A', 's': '#9A6030', 'h': '#E8B868', 'H': '#FFE0A0', 'd': '#5A3A2A', 'D': '#3A2418',
          'b': '#9A7048', 'e': '#E8C070', 'L': '#6E4C30', 'l': '#4A3222', 'r': '#F0D090', 'm': '#2A1A12'}
BEETLE_LIFT = 10
SADDLE = ['#A04A3A', '#7A3428']


def _saddle_crossbow(cells, x0, y0):
    """Dagny's crossbow hung on the saddle: a stock and a steel prod with its string."""
    for k in range(7):
        cells[(x0 + k, y0)] = '#8A5A34' if k % 3 else '#5A3A24'
    for dy in range(-3, 4):
        cells[(x0 + 7, y0 + dy)] = '#C8D0DA' if dy <= 0 else '#7E8A98'
    cells[(x0 + 6, y0 - 2)] = '#E6E8EC'
    cells[(x0 + 6, y0 + 2)] = '#E6E8EC'


def beetle(view, action, i, top, bob):
    """Dagny's armoured beetle, 32 x 20: a bronze riveted shell, a leather saddle, a dark head
    with amber eyes, mandibles and antennae, six legs that step as it walks."""
    back, front = Canvas(), Canvas()
    B = BEETLE
    step = (i % 4 in (1, 2)) if action == 'walk' else 0
    belly = AY - 4
    if view in ('down', 'up'):
        shell = {}
        for y in range(top - 2, belly + 1):
            t = (y - (top - 2)) / (belly - top + 2)
            half = round(10 + 6 * min(1, t * 2.2))
            for x in range(AX - half, AX + half):
                edge = x in (AX - half, AX + half - 1)
                plate = (x - AX) % 6 == 0
                col = B['s'] if edge or plate else (B['h'] if y < top + 1 else B['S'])
                if y == belly:
                    col = B['d']
                shell[(x, y)] = col
            if (y - top) % 4 == 1:
                shell[(AX - half + 2, y)] = B['r']
                shell[(AX + half - 3, y)] = B['r']
        legs = {}
        for k, x in enumerate((AX - 15, AX - 11, AX + 10, AX + 14)):
            up = step if k % 2 == 0 else (not step and action == 'walk')
            for y in range(belly - 1, AY + 1 - up):
                legs[(x, y)] = B['d'] if y < AY - up else B['D']
        if view == 'down':
            dome = {}
            h = belly - top + 5
            for y in range(top - 5, belly + 1):
                half = round(16 * max(0, 1 - ((belly - y) / h) ** 2) ** 0.5)
                for x in range(AX - half, AX + half):
                    edge = x in (AX - half, AX + half - 1) or y == top - 5
                    plate = (x - AX) % 6 == 0
                    col = B['s'] if edge or plate else (B['h'] if (x - AX) % 6 == 1 else B['S'])
                    dome[(x, y)] = B['d'] if y == belly else col
                if (y - top) % 4 == 1 and half > 4:
                    dome[(AX - half + 2, y)] = B['r']
                    dome[(AX + half - 3, y)] = B['r']
            back.part(dome)
            front.part(legs)
            sad = {(x, y): (SADDLE[0] if y < top + 2 else SADDLE[1]) for x in range(AX - 6, AX + 6)
                   for y in range(top, top + 4)}
            sad.update({(AX - 5, top + 1): B['r'], (AX + 4, top + 1): B['r'], (AX - 1, top + 2): B['r'],
                        (AX, top + 2): B['r']})
            front.part(sad)
            head = {}
            for y in range(AY - 9, AY - 2):
                w = 5 if AY - 8 <= y <= AY - 4 else 4
                for x in range(AX - w, AX + w):
                    head[(x, y)] = B['D'] if y > AY - 6 else B['d']
            head.update({(x, AY - 9): B['b'] for x in range(AX - 3, AX + 3)})
            head.update({(AX - 4, AY - 7): B['e'], (AX - 3, AY - 7): B['H'], (AX + 3, AY - 7): B['e'],
                         (AX + 2, AY - 7): B['H']})
            for dx, dy in ((-4, -2), (-4, -1), (-3, 0), (3, -2), (3, -1), (2, 0)):     # mandibles
                head[(AX + dx, AY + dy)] = B['m']
            front.part(head)
            ant = {(AX - 2, AY - 10): B['D'], (AX - 3, AY - 11): B['D'], (AX - 4, AY - 12): B['D'],
                   (AX - 6, AY - 12): B['D'], (AX - 5, AY - 12): B['D'], (AX + 1, AY - 10): B['D'],
                   (AX + 2, AY - 11): B['D'], (AX + 3, AY - 12): B['D'], (AX + 4, AY - 12): B['D'],
                   (AX + 5, AY - 12): B['D']}
            front.part(ant)
        else:
            back.part(legs)
            shell.update({(AX - 1, y): B['s'] for y in range(top - 1, belly)})        # the seam
            shell.update({(x, top - 2): B['l'] for x in range(AX - 6, AX + 6)})        # the cantle
            front.part(shell)
    else:
        legs = {}
        for k, x in enumerate((AX - 9, AX - 1, AX + 7)):
            fwd = (1 if (k + i) % 2 else -1) * step
            for y in range(belly, AY + 1):
                legs[(x + fwd * (y > AY - 2), y)] = B['d'] if y < AY else B['D']
            legs[(x + 1, belly + 1)] = B['d']
        back.part({(x + 1, y): B['D'] for (x, y) in legs})
        shell = {}
        cx = AX - 2
        for x in range(AX - 16, AX + 12):
            t = (x - cx) / 14
            ytop = top - 1 + round(6 * t * t)
            for y in range(ytop, belly + 1):
                col = B['h'] if y <= ytop + 1 else B['S']
                if (x - cx) % 6 == 0:
                    col = B['s']
                if y >= belly - 1:
                    col = B['d']
                shell[(x, y)] = col
            if (x - cx) % 6 == 3:
                shell[(x, ytop + 3)] = B['r']
        sad = {(x, y): SADDLE[0] if y < top + 2 else SADDLE[1] for x in range(AX - 6, AX + 4) for y in range(top - 1, top + 4)}
        sad[(AX - 5, top)] = B['r']
        sad[(AX + 2, top)] = B['r']
        _saddle_crossbow(sad, AX - 14, top + 5)
        sad.update({(AX, y): B['l'] for y in range(top + 4, top + 7)})            # the stirrup strap
        sad.update({(AX, top + 7): B['D'], (AX + 1, top + 7): B['D'], (AX + 2, top + 7): B['D']})   # her boot
        head = {}
        for x in range(AX + 11, AX + 17):
            for y in range(AY - 11 + (x > AX + 15), AY - 3):
                head[(x, y)] = B['d'] if y > AY - 11 else B['b']
        head.update({(AX + 14, AY - 9): B['e'], (AX + 15, AY - 9): B['e'], (AX + 15, AY - 8): B['D']})
        head.update({(AX + 17, AY - 5): B['m'], (AX + 18, AY - 5): B['m'], (AX + 19, AY - 4): B['m'],
                     (AX + 17, AY - 4): B['m']})
        head.update({(AX + 15, AY - 12): B['D'], (AX + 16, AY - 13): B['D'], (AX + 17, AY - 14): B['D'],
                     (AX + 18, AY - 15): B['D'], (AX + 19, AY - 15): B['D']})
        front.part(legs)
        front.part(shell)
        front.part(head)
        front.part(sad)
    return back.px, front.px


def _dust(view, action, i, top):
    if action != 'walk' or i % 4 != 3:
        return {}
    return {(AX - 17, AY): '#D8C8A0', (AX - 18, AY - 1): '#E8DCC0'} if view == 'right' else {}


DAGNY = Beast('Captain Dagny', None, [('idle', 10), ('walk', 8), ('talk', 6)])
_dagny_cache = {}


def _dagny_char():
    if 'c' not in _dagny_cache:
        _dagny_cache['c'] = _dagny()
    return _dagny_cache['c']


DAGNY.rider = Rider(_dagny_char, beetle, BEETLE_LIFT, beasts.SAL_CUT, rx=17, extra=_dust)

BROKK = _brokk()
MINER = _miner()
LAMPKEEPER = _lampkeeper()
PEOPLE = [BROKK, MINER, LAMPKEEPER]
RIDERS = [DAGNY]
