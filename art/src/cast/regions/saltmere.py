"""Saltmere and the Coral Court: Harbormaster Dunn, Teacher Maris, Queen Nerissa and the
caravan crew. Same skeleton and actions as npc.py (idle 10, walk 8, talk 6, 4 directions), but for the
whole caravan as Lio frees it, which is drawn by hand and seen from the front alone.

Older merfolk can't shift to legs, so Maris and the caravan's merfolk ride in water-barrel
carts and the Queen in a scallop-shell water carriage: they are beasts.Rider sprites (the upper
body from npc.frames, set into the vehicle; the wheels turn when they move).
"""
from hero import figure
from hero.figure import _grid, _limb, Canvas
from cast.companions import _sym, _edit
from cast import npc
from cast import beasts
from cast.npc import _char, _with_mouth, side_head, back_head, empty_hand, SKIN, EYES
from cast.beasts import Beast, Rider, AX, AY, _barrel_front, _wheel, _post

# ---------------------------------------------------------------------------
# Props
# ---------------------------------------------------------------------------
def spyglass(ch, c, hand, d, n):
    """Dunn's brass spyglass, held at his side."""
    hx, hy = hand
    c.part({(hx + 1, hy - 1): '#B8742A', (hx + 1, hy): '#E8B04B', (hx + 1, hy + 1): '#E8B04B',
            (hx + 1, hy + 2): '#B8742A', (hx + 1, hy + 3): '#E8B04B', (hx + 1, hy + 4): '#8A5428',
            (hx + 2, hy + 3): '#B8742A', (hx + 2, hy + 4): '#8A5428', (hx + 2, hy + 5): '#3A2A20'})


@npc.pole(11)
def lantern_pole(ch, c, hand, d, n):
    """The caravan driver's pole with a little lantern swinging from the hook."""
    hand = (hand[0] + npc._out(ch), hand[1])
    cells = npc._upright(hand, 5, 11, '#8A6440', '#5A3A24')
    hx, ty = hand[0], hand[1] - 11
    cells[(hx + 1, ty)] = '#5A3A24'
    cells[(hx + 2, ty)] = '#5A3A24'
    c.part(cells)
    sw = (ch.pose.wave or 0) % 2
    c.part(_grid([".k.", "kYk", "yYy", "kkk"], {'k': '#3A3440', 'Y': '#FFE08A', 'y': '#E8B04B'},
                 hx + 1 + sw, ty + 1))


# ---------------------------------------------------------------------------
# Harbormaster Dunn
# ---------------------------------------------------------------------------
def _dunn():
    """Stocky sailor, red-faced, a grizzled ginger beard, a red knit sailor's cap, a heavy navy
    pea coat with brass buttons, a rope belt, a brass spyglass. Loud."""
    front = _sym([
        "............",   # 0
        ".......ooooo",   # 1  red knit cap
        ".....ooCcCcC",   # 2
        "....oCcCcCcC",   # 3
        "....oCcCcCcC",   # 4
        "...occcccccc",   # 5  folded brim
        "...ohhssssss",   # 6
        "...ohsbbbsss",   # 7  bushy brows
        "...ohsssssss",   # 8
        "...ohslllsss",   # 9
        "..okhsWEdsss",   # 10
        "..okxxxsssss",   # 11 red face
        "...ogxxssnss",   # 12
        "...oggssmmmm",   # 13
        "...ogGgggggg",   # 14 grizzled ginger beard
        "....ogggGggg",   # 15
        ".....oogggGg",   # 16
        ".......ooooo",   # 17
    ], [(11, 0, "oo"), (10, 1, "oCCo")])                    # the bobble
    pal = dict(SKIN, **EYES)
    pal.update({'s': '#E4A080', 'k': '#C07A5C', 'x': '#E07468', 'n': '#C86A58', 'C': '#C23A3A',
                'c': '#9C2A2A', 'h': '#B8742A', 'H': '#D8944A', 'j': '#8A5428', 'g': '#B8742A',
                'G': '#C8C0B4', 'b': '#8A5428', 'E': '#3E6A9A', 'e': '#3E6A9A', 'm': '#7A3030', 'M': '#4A1A1A',
                # navy pea coat, brass buttons, rope belt
                'T': '#1E2A3D', 't': '#2E3E58', 'u': '#141C2A', 'B': '#E8B04B', 'R': '#C8B080',
                'r': '#9A8458', 'W': '#FFFFFF'})
    side = side_head([(4, 0, "CcCcC"), (3, 1, "CcCcCcC"), (2, 2, "CcCcCcCcC"), (2, 3, "ccccccccccc"),
                      (7, 0, "C"), (9, 11, "gggg"), (8, 12, "gGgggg"), (9, 13, "gggg"), (12, 10, "x"),
                      (11, 7, "bbb")], remap=(4, 14, {'H': 'h', 'h': 'h', 'j': 'j'}))
    back = back_head([(4, 0, "CcCcCcCc"), (2, 1, "CcCcCcCcCcCc"), (1, 2, "CcCcCcCcCcCcCc"),
                      (1, 3, "cccccccccccccc"), (7, 0, "CC")], remap=(4, 14, {'H': 'h', 'h': 'h', 'j': 'j'}))
    slots = dict(A='#1E2A3D', a='#141C2A', g='#E4A080', P='#2E3E58', p='#1E2A3D', B='#2A1E18', N='#160F0B')
    torso_front = [
        ".TTTTTTTTTT.",
        "TTttTTTTttTT",     # wide lapels
        "TTTtTTTTtTTT",
        "TTBTtTTtTBTT",     # two rows of brass buttons
        "TTTTTTTTTTTT",
        "TTBTTTTTTBTT",
        "RrRrRrRrRrRr",     # rope belt
        "TTBTTTTTTBTT",
        "TTTTTTTTTTTT",
        ".TT......TT.",
    ]
    torso_side = [
        "..TTTTT....",
        ".TTTTTTtT..",
        ".TTTTTtTTT.",
        "TTTTTTTTBTT",
        "TTTTTTTTTTT",
        "TTTTTTTTBTT",
        "RrRrRrRrRrR",
        "TTTTTTTTBTT",
        ".TTTTTTTTT.",
        "..TTTT.....",
    ]
    torso_back = [
        ".TTTTTTTTTT.",
        "TTTTTTTTTTTT",
        "TTtTTTTTTtTT",
        "TTTTTTTTTTTT",
        "TTTtTTTTtTTT",
        "TTTTTTTTTTTT",
        "RrRrRrRrRrRr",
        "TTTTTtTTTTTT",
        "TTTTTtTTTTTT",
        ".TT......TT.",
    ]
    ch = _char('Dunn', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=spyglass, boots=4, torso_dx=1)
    return _with_mouth(ch, [(9, 13, "mmmmmm"), (10, 14, "MMMM")], [(14, 12, "l")])


# ---------------------------------------------------------------------------
# Caravan driver
# ---------------------------------------------------------------------------
def _driver():
    """Caravan crew (human): a weathered driver in the patched blue company jacket, a brown felt
    cap, a mustard scarf, the caravan's lantern on a pole."""
    front = _sym([
        "............",   # 0
        "............",   # 1
        "........oooo",   # 2  felt cap
        "......ooCCCC",   # 3
        ".....oCCcCCC",   # 4
        "..oooccccccc",   # 5  the peak
        ".oCCCChhhhss",   # 6
        "..ooohsbbsss",   # 7
        "....ohssssss",   # 8
        "....ohslllss",   # 9
        "...okhsWEdss",   # 10
        "...okssssssx",   # 11 weathered cheeks
        "....okssssss",   # 12
        "....okkssmmm",   # 13
        ".....okkkkkk",   # 14
        "......oooooo",   # 15
    ], [(1, 6, "o")])
    pal = dict(SKIN, **EYES)
    pal.update({'s': '#C8906A', 'k': '#A0704E', 'x': '#C87A60', 'C': '#7A5A3E', 'c': '#5A4028',
                'h': '#3A2A20', 'H': '#5A4030', 'j': '#2A1E16', 'b': '#3A2A20', 'E': '#6A5038',
                'e': '#6A5038', 'm': '#7A4A3A',
                # patched blue company jacket, mustard scarf
                'T': '#4B6A94', 't': '#3A5478', 'u': '#2A3E5A', 'Y': '#D8A040', 'y': '#B07E2A',
                'P': '#8A9AB8', 'B': '#C8B080', 'W': '#FFFFFF'})
    side = side_head([(3, 0, "CCCCCC"), (2, 1, "CCCCcCCC"), (2, 2, "cccccccccccc"), (11, 3, "ccccc")],
                     remap=(4, 14, {'H': 'h', 'h': 'h', 'j': 'j'}))
    back = back_head([(3, 0, "CCCCCCCCCC"), (1, 1, "CCCCCCcCCCCCCC"), (1, 2, "cccccccccccccc")],
                     remap=(3, 14, {'H': 'h', 'h': 'h', 'j': 'j'}))
    slots = dict(A='#4B6A94', a='#3A5478', g='#C8906A', P='#5A4A3E', p='#3E3228', B='#3A2A20', N='#22160F')
    torso_front = [
        "YyYYyYYyYY",     # mustard scarf
        "yYYyYYyYYy",
        "TTTYyTTTTT",
        "TTtYyTtTTT",
        "TPPTTTTTtT",     # patches
        "TPPTTTTBTT",
        "uuuuuuuuuu",
        "TTTTTTPPTT",
        "TTtTTTPPTT",
        ".TT....TT.",
    ]
    torso_side = [
        "..YyYyY...",
        ".YyYYyYY..",
        ".TTTTTYyT.",
        "TTTTTTYyTT",
        "TTPPTTTTTT",
        "TTPPTTTTBT",
        "uuuuuuuuuu",
        "TTTTTTTTTT",
        ".TTTTTTTT.",
        "..TTTT....",
    ]
    torso_back = [
        "YyYYyYYyYY",
        "TYyTTTTTTT",
        "TTYyTTTTTT",
        "TTTTTTPPTT",
        "TtTTTTPPtT",
        "TTTTTTTTTT",
        "uuuuuuuuuu",
        "TTPPTTTTTT",
        "TTPPTTTtTT",
        ".TT....TT.",
    ]
    ch = _char('Caravan Driver', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=lantern_pole, boots=4, height=1)
    return _with_mouth(ch, [(10, 13, "mmmm")], [(14, 12, "l")])


# ---------------------------------------------------------------------------
# Merfolk (upper bodies; they ride)
# ---------------------------------------------------------------------------
MER_SIDE_FINS = [(5, 8, "FF"), (4, 9, "FfF"), (5, 10, "Ff")]


def _maris():
    """Slim older merfolk scholar: grey hair in a long braid with pearls, pale blue-green skin,
    little round sea-glass spectacles, a kelp shawl with the white flag of peace folded in it."""
    front = _sym([
        "............",   # 0
        "........oooo",   # 1
        "......ooHHHH",   # 2
        ".....oHHhHHH",   # 3
        "....ohHhhhHh",   # 4
        "....ohhhhhhh",   # 5
        "...ohhhhhsss",   # 6
        "...ohhhsssss",   # 7
        "..oohhsbbsss",   # 8
        "..oFohsYYYss",   # 9  sea-glass spectacles
        ".oFFoYslllYY",   # 10
        "..oFoYWEdYss",   # 11
        "...ohhYYYsss",   # 12
        "...ohkcssmss",   # 13 scales on the cheek, a calm smile
        "....okscssmm",   # 14
        ".....okkkkkk",   # 15
        "......oooooo",   # 16
    ], [(17, 12, "ho"), (17, 13, "Hho"), (17, 14, "hPo"), (17, 15, "Hho"), (17, 16, "hPo"),
        (17, 17, "Hho"), (17, 18, "Mo"), (18, 19, "o")])
    pal = dict(EYES)
    pal.update({'s': '#9ACAC4', 'k': '#7AA8A2', 'c': '#82B4AE', 'H': '#E2E6EA', 'h': '#C2C8D1',
                'j': '#8C95A3', 'F': '#6ED4C8', 'f': '#2E9A94', 'Y': '#7FC8B0', 'b': '#A6AFBC',
                'E': '#2E7A7A', 'e': '#2E7A7A', 'm': '#6A5A6A', 'P': '#F6F0E8', 'M': '#F3EDE0',
                # scholar's kelp shawl, the white flag folded in it
                'K': '#3B6B5A', 'q': '#2A5040', 'T': '#5A8A7A', 't': '#46706A', 'u': '#34544E',
                'W': '#FFFFFF'})
    side = figure._female_head(figure.HEAD_SIDE, [(0, 12, "hHh"), (0, 13, "Phj"), (0, 14, "hHj"), (1, 15, "Pj")])
    side = figure._edit_rows(side, MER_SIDE_FINS + [(10, 9, "YYYY"), (10, 10, "Y"), (13, 10, "Y"),
                                                 (10, 11, "YYYY"), (11, 12, "c"), (14, 12, "m")])
    back = figure._female_head(figure.HEAD_BACK, [(6, 12, "hHhj"), (6, 13, "HPjh"), (6, 14, "hHhj"),
                                            (7, 15, "HPj"), (7, 16, "hj")])
    back = figure._edit_rows(back, [(0, 8, "F"), (0, 9, "f"), (15, 8, "F"), (15, 9, "f")])
    slots = dict(A='#5A8A7A', a='#46706A', g='#9ACAC4', P='#46706A', p='#34544E', B='#46706A', N='#34544E')
    torso_front = [
        "KqKKqKKqKK",     # kelp shawl
        "qKKqKKqKKq",
        "KKTTTTMMKK",     # the folded white flag
        "KTTtTTMMTK",
        "KTTTTTTTTK",
        "TTTTTTTTTT",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
    ]
    torso_side = [
        "..KqKqK...",
        ".KqKKqKK..",
        "KqKKqKMMT.",
        "KKqKKqMMTT",
        "KqKKqKTTTT",
        "TTTTTTTTTT",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
    ]
    torso_back = [
        "KqKKqKKqKK",
        "qKKqKKqKKq",
        "KKqKKqKKqK",
        "qKKqKKqKKq",
        ".qKqKKqKq.",
        "TTTTTTTTTT",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
    ]
    ch = _char('Maris', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=empty_hand, boots=3)
    return _with_mouth(ch, [(11, 14, "oo")], [(14, 12, "l")])


def _nerissa():
    """Queen of the Coral Court: tall and still, deep-teal scales, long dark green hair falling
    like kelp, a tall coral crown, a gown of layered kelp silk and pearls."""
    front = _sym([
        ".......o..oo",   # 0  the coral crown
        "......oRo.oR",   # 1
        "...o..oRooRr",   # 2
        "..oRooRrRRRr",   # 3
        "..oRRRrRRrRR",   # 4
        "...orrrrrrrr",   # 5
        "...ohhhhhhhP",   # 6  a pearl on the brow
        "..ohhhhsssss",   # 7
        "..ohhhsbbsss",   # 8
        ".oFohhssssss",   # 9
        ".oFFohslllss",   # 10
        "..oFohsWEdss",   # 11
        "..ohhhcsssss",   # 12
        "..ohHhkcssss",   # 13
        "..ohhHokssmm",   # 14 a small, careful mouth
        "..ohhhhokkkk",   # 15
        "..ohHhhhoooo",   # 16 kelp-long hair
        "..ohhhho....",   # 17
        "..ohHhho....",   # 18
        "...ohhjo....",   # 19
        "....ohho....",   # 20
        ".....oo.....",   # 21
    ])
    pal = dict(EYES)
    pal.update({'s': '#4F8A88', 'k': '#3F7A78', 'c': '#3A6E6C', 'H': '#2E5A44', 'h': '#1F3A2C',
                'j': '#142820', 'F': '#3FA7A0', 'f': '#1E6A66', 'R': '#E8807A', 'r': '#C25A58',
                'P': '#F3EDE0', 'b': '#142820', 'E': '#7FE0D8', 'e': '#7FE0D8', 'd': '#143A3A',
                'm': '#8A3A4A', 'l': '#0E1A18',
                # gown of kelp silk and pearls
                'T': '#3FA7A0', 't': '#2F5A58', 'u': '#24484A', 'M': '#F3EDE0', 'K': '#2F7A5A',
                'W': '#FFFFFF'})
    side = figure._female_head(figure.HEAD_SIDE, [(0, 12, "hHh"), (0, 13, "Hhj"), (0, 14, "hHj"), (0, 15, "hhj"),
                                            (0, 16, "hHj"), (0, 17, "hj"), (1, 18, "j")])
    side = figure._edit_rows(side, MER_SIDE_FINS + [(5, 0, "R.R.R"), (4, 1, "RrRrRR"), (3, 2, "rrrrrrrr"),
                                                 (13, 3, "P"), (11, 12, "c"), (14, 12, "m")])
    back = figure._female_head(figure.HEAD_BACK, [(1, 12, "hHhhHhhHhhHhhH"), (1, 13, "HhjHhjHhjHhjHh"),
                                            (2, 14, "hHhHhjhHhHhj"), (2, 15, "jhHjhHjhHjhH"),
                                            (3, 16, "hjhHjhHjhj"), (4, 17, "jhjhjhjh")])
    back = figure._edit_rows(back, [(4, 0, "R.R..R.R"), (3, 1, "RrRRrRRrRR"), (2, 2, "rrrrrrrrrrrr"),
                                 (0, 8, "F"), (0, 9, "f"), (15, 8, "F"), (15, 9, "f")])
    slots = dict(A='#3FA7A0', a='#2F5A58', g='#4F8A88', P='#2F5A58', p='#24484A', B='#2F5A58', N='#24484A')
    torso_front = [
        "TMTMTMTMTM",     # pearl collar
        "MTTtTTtTTM",
        "TTKTTTTKTT",     # kelp silk layers
        "TKTTMMTTKT",
        "KTTtMMtTTK",
        "TTKTTTTKTT",
        "tttMtMtttt",
        "tttttttttt",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
    ]
    torso_side = [
        "..TMTMT...",
        ".MTTtTTM..",
        "TTKTTTTKT.",
        "TKTTTMMTKT",
        "KTTtTMMTTK",
        "TTKTTTTKTT",
        "tttMtMtttt",
        "tttttttttt",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
    ]
    torso_back = [
        "TMTMTMTMTM",
        "TTKTTTTKTT",
        "TKTTTTTTKT",
        "KTTtTTtTTK",
        "TTKTTTTKTT",
        "TKTTTTTTKT",
        "tttttttttt",
        "tttttttttt",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
    ]
    ch = _char('Nerissa', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=empty_hand, boots=3)
    return _with_mouth(ch, [(11, 14, "oo")], [(14, 12, "l")])


def _crew_mer():
    """Caravan crew (merfolk): a broad-shouldered merman in the patched blue company jacket, a
    knotted red bandana, short sea-green hair, fin-ears, a rope over his shoulder."""
    front = _sym([
        "............",   # 0
        "........oooo",   # 1
        "......ooRRRR",   # 2  knotted bandana
        ".....oRRrRRR",   # 3
        "....oRrRRRrR",   # 4
        "....orrrrrrr",   # 5
        "...ohhHhhhhh",   # 6
        "...ohhhsssss",   # 7
        "..oohsbbbsss",   # 8
        ".oFohsssssss",   # 9
        ".oFFohslllss",   # 10
        "..oFohsWEdss",   # 11
        "...ohhcsssss",   # 12
        "...okcssssmm",   # 13 a grin
        "....oksssmmm",   # 14
        ".....okkkkkk",   # 15
        "......oooooo",   # 16
    ], [(17, 3, "rro"), (18, 4, "ro"), (19, 5, "o")])       # the knot's tails
    pal = dict(EYES)
    pal.update({'s': '#6EA8B0', 'k': '#4E8890', 'c': '#5A969E', 'H': '#4E9A6A', 'h': '#357A50',
                'j': '#245A3A', 'F': '#4FB8C8', 'f': '#2E8494', 'R': '#D84A44', 'r': '#A82E30',
                'b': '#245A3A', 'E': '#1E5A6A', 'e': '#1E5A6A', 'm': '#5A3A44',
                'T': '#4B6A94', 't': '#3A5478', 'u': '#2A3E5A', 'P': '#8A9AB8', 'Q': '#C8B080',
                'q': '#9A8458', 'W': '#FFFFFF'})
    side = side_head(MER_SIDE_FINS + [(4, 0, "RRRRR"), (3, 1, "RrRRrRR"), (2, 2, "rrrrrrrrrr"),
                                      (1, 3, "rr"), (11, 12, "c"), (14, 12, "m")],
                     remap=(3, 14, {'H': 'h', 'h': 'h', 'j': 'j'}))
    back = back_head([(4, 0, "RRRRRRRR"), (2, 1, "RRrRRRRrRRRR"), (1, 2, "rrrrrrrrrrrrrr"),
                      (7, 3, "rr"), (8, 4, "r"), (0, 8, "F"), (0, 9, "f"), (15, 8, "F"), (15, 9, "f")],
                     remap=(3, 14, {'H': 'h', 'h': 'h', 'j': 'j'}))
    slots = dict(A='#4B6A94', a='#3A5478', g='#6EA8B0', P='#3A5478', p='#2A3E5A', B='#3A5478', N='#2A3E5A')
    torso_front = [
        "TTTTTTTTTT",
        "TQTTtTTtTT",     # a coil of rope over his shoulder
        "TTQTTTTPPT",
        "TTTQTTTPPT",
        "TtTTQTTTtT",
        "TTTTTQTTTT",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
    ]
    torso_side = [
        "..TTTTT...",
        ".TTTTTQT..",
        "TTTTTQTTT.",
        "TTPPQTTTTT",
        "TTPPTTTTTT",
        "TtTTTTTTTT",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
    ]
    torso_back = [
        "TTTTTTTTTT",
        "TTTTTTTTQT",
        "TTPPTTTQTT",
        "TTPPTTQTTT",
        "TtTTTQTTtT",
        "TTTTQTTTTT",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
    ]
    ch = _char('Caravan Merfolk', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=empty_hand, boots=3, torso_dx=0)
    return _with_mouth(ch, [(10, 14, "mmmm")], [(14, 12, "l")])


# ---------------------------------------------------------------------------
# Vehicles
# ---------------------------------------------------------------------------
LIFT, CUT = beasts.SAL_LIFT, beasts.SAL_CUT
SEA_BARREL = {'O': '#4E8A8A', 'o': '#3A6E70', 'D': '#2A5052', 'b': '#E8DCC0', 'B': '#B8A888',
              'r': '#F6F0E0', 'w': '#4E8AB0', 'W': '#8EC8E0'}
BLUE_BARREL = {'O': '#4B6A94', 'o': '#3A5478', 'D': '#2A3E5A', 'b': '#D89A48', 'B': '#B8742A',
               'r': '#E8C070', 'w': '#4E8AB0', 'W': '#8EC8E0'}


def barrel_cart(pal, sign=None):
    """A water-barrel cart with two wheels: painted staves, rope or brass bands."""
    def layers(view, action, i, top, bob):
        slosh = i % 4
        back, front = Canvas(), Canvas()
        if view in ('down', 'up'):
            back.part({(x, top - 1): (pal['W'] if (x + slosh) % 5 == 0 else pal['w'])
                       for x in range(AX - 10, AX + 10)})
            _barrel_front(front, AX - 11, AX + 10, top, AY - 2 - bob, slosh, view, pal)
            if sign and view == 'down':
                sign(front, top)
            for x in (AX - 13, AX + 12):
                side = 1 if x > AX else -1
                front.part({(x, y): beasts.OAK_['h'] for y in range(AY - 9 - bob, AY + 1)} |
                           {(x - side, y): beasts.OAK_['H'] for y in range(AY - 8 - bob, AY)})
        else:
            back.part({(x, top - 1): (pal['W'] if (x + slosh) % 5 == 0 else pal['w'])
                       for x in range(AX - 9, AX + 9)})
            _barrel_front(front, AX - 10, AX + 9, top, AY - 2 - bob, slosh, view, pal)
            _wheel(front, AX - 1, AY - 5, 5, i if action == 'walk' else 0)
            # the shaft the cart is pulled by
            front.part({(x, AY - 6 - bob): beasts.OAK_['H'] for x in range(AX + 10, AX + 16)})
        return back.px, front.px
    return layers


def _company_sign(c, top):
    """The caravan company's painted wave on the barrel."""
    c.raw({(AX - 3 + k, top + 6 + (0 if k % 4 < 2 else 1)): '#F3EDE0' for k in range(7)})


SHELL = {'S': '#F6E6DA', 's': '#E8C8BC', 'q': '#C89A94', 'Q': '#A07070', 'G': '#E8C060', 'g': '#B8902A',
         'P': '#FFFFFF', 'w': '#4E8AB0', 'W': '#8EC8E0'}


def shell_carriage(view, action, i, top, bob):
    """The Queen's water carriage: a great scallop shell fanned up behind her, a pearl-studded
    lip of water in front, gilded wheels."""
    back, front = Canvas(), Canvas()
    if view in ('down', 'up'):
        # the fan of the shell, ribbed, rising behind her (in front of her from behind)
        fan = {}
        cx, cy = AX - 0.5, top + 4
        for y in range(top - 22, top + 5):
            for x in range(AX - 15, AX + 15):
                dx, dy = x + 0.5 - cx, y + 0.5 - cy
                r = (dx * dx + dy * dy) ** 0.5
                if r > 20 or dy > 0:
                    continue
                import math
                ang = math.atan2(dy, dx)
                rib = int((ang + math.pi) / (math.pi / 9)) % 2
                edge = r > 18.5
                fan[(x, y)] = SHELL['q'] if edge else (SHELL['S'] if rib else SHELL['s'])
                if r > 19.3 and int((ang + math.pi) / (math.pi / 18)) % 2:
                    fan.pop((x, y))
        (back if view == 'down' else front).part(fan)
        back.part({(x, top - 1): (SHELL['W'] if (x + i) % 5 == 0 else SHELL['w']) for x in range(AX - 11, AX + 11)})
        body = {}
        for y in range(top, AY - 2 - bob + 1):
            k = y - top
            w = 13 - max(0, k - 8)
            for x in range(AX - w, AX + w):
                body[(x, y)] = SHELL['s'] if k % 3 else SHELL['q']
            if k == 0:
                for x in range(AX - w, AX + w):
                    body[(x, y)] = SHELL['P'] if x % 3 == 0 else SHELL['S']
        front.part(body)
        for x in (AX - 14, AX + 13):
            front.part({(x, y): SHELL['G'] for y in range(AY - 8 - bob, AY + 1)} |
                       {(x + (1 if x < AX else -1), y): SHELL['g'] for y in range(AY - 7 - bob, AY)})
    else:
        fan = {}
        for y in range(top - 20, top + 6):
            for x in range(AX - 14, AX - 8):
                if (x - (AX - 14)) * 4 > (y - (top - 20)) + 2 and y < top + 6:
                    fan[(x, y)] = SHELL['S'] if (y // 3) % 2 else SHELL['s']
        back.part(fan)
        back.part({(x, top - 1): (SHELL['W'] if (x + i) % 5 == 0 else SHELL['w']) for x in range(AX - 9, AX + 9)})
        body = {}
        for y in range(top, AY - 2 - bob + 1):
            k = y - top
            for x in range(AX - 11 + max(0, k - 8), AX + 11 - max(0, k - 6)):
                body[(x, y)] = SHELL['s'] if (x // 3) % 2 else SHELL['S']
            if k == 0:
                for x in range(AX - 11, AX + 11):
                    body[(x, y)] = SHELL['P'] if x % 3 == 0 else SHELL['S']
        front.part(body)
        wheel = Canvas()
        _wheel(wheel, AX - 1, AY - 5, 5, i if action == 'walk' else 0)
        front.part({k: (SHELL['G'] if v == beasts.OAK_['h'] else SHELL['g'] if v == beasts.OAK_['H'] else v)
                    for k, v in wheel.px.items() if v != figure.OUT})
    return back.px, front.px


def _splash(view, action, i, top):
    px = {}
    if action == 'idle' and i in (2, 3):
        px[(AX + 4 + i, top - 3 - (i - 2) * 2)] = '#8EC8E0'
    return px


def _rider(name, char_fn, layers, extra=_splash, rx=14):
    b = Beast(name, None, [('idle', 10), ('walk', 8), ('talk', 6)])
    cache = {}

    def char():
        if 'c' not in cache:
            cache['c'] = char_fn()
        return cache['c']
    b.rider = Rider(char, layers, LIFT, CUT, rx=rx, extra=extra)
    return b


DUNN = _dunn()
DRIVER = _driver()
PEOPLE = [DUNN, DRIVER]
MARIS = _rider('Maris', _maris, barrel_cart(SEA_BARREL))
NERISSA = _rider('Nerissa', _nerissa, shell_carriage, rx=15)
CREW_MER = _rider('Caravan Merfolk', _crew_mer, barrel_cart(BLUE_BARREL, _company_sign))
# all of them, as they stand in the road when the shadow has burned off: the wagon, its driver, a hand and a merman (handdrawn/caravan/freed.py)
CREW = Beast('Caravan Crew', beasts.hand_drawn('caravan-crew', (72, 88, 46, 5)), [('idle', 8), ('talk', 6), ('shake', 8)], dirs=('down',), size=(144, 108),
             anchor=(72, 88), ms={'idle': 167, 'talk': 167, 'shake': 167})
# Teacher Maris as she comes to in the shallows, the white flag in her hand (handdrawn/siren/freed.py); MARIS is she in the harbour, in her barrel
TEACHER = Beast('Teacher Maris', beasts.hand_drawn('teacher-maris', (52, 70, 22, 5)), [('idle', 8), ('talk', 6), ('shake', 8)], dirs=('down',), size=(104, 92),
                anchor=(52, 70), ms={'idle': 167, 'talk': 167, 'shake': 167})
RIDERS = [MARIS, NERISSA, CREW_MER, CREW, TEACHER]
