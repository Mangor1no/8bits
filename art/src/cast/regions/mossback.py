"""Mossback Hills NPCs: the beastkin tribes (wolf-, fox-, bear- and tortoise-folk), on the same
skeleton as the townsfolk in npc.py (64 x 56, anchor (32, 46); idle 10, walk 8, talk 6 in 4
directions).

Each species has its own front, side and back head (ears, muzzle, mane, snout in profile);
every character recolours and edits one: Ashfang's torn ear and beaded braids, the elder's
knitted cap. Tails are worn like a back item: they peek out beside the legs from the front,
stream behind in profile and hang over the back from behind, and they swing as they walk.
Shared wardrobe: grass weave, hide, beads, hearth-orange accents.
"""
import math

from hero import figure
from hero.figure import _grid, _limb
from cast.companions import _sym, _edit, BRAMBLE_HEADS
from cast import npc
from cast.npc import _char, _with_mouth, skirt, empty_hand, _out, _upright, pole, EYES


def _mirror(half):
    return [r + r[::-1] for r in half]


def _check(rows, w):
    assert all(len(r) == w for r in rows), [(i, len(r)) for i, r in enumerate(rows) if len(r) != w]
    return rows


# ---------------------------------------------------------------------------
# Species heads. Letters: H h j mane / head fur (light, mid, dark), i inner ear, s face fur,
# k fur shade, M muzzle / cheeks, n nose, m mouth, b brow, l lashes, W E d eye, o outline.
# Front eyes on rows 10-11 and side eyes on rows 9-11, cols 11-13, so the shared blink works.
# ---------------------------------------------------------------------------
WOLF_FRONT = _check([
    ".oo.........",   # 0  tall ears, set wide
    ".oHo........",   # 1
    ".oHHo.......",   # 2
    ".oHiHo..oooo",   # 3
    ".oHiiHoohHHH",   # 4
    "..oHiiHhHHHH",   # 5
    "..ohHHhHhHHH",   # 6  a dark saddle over the crown
    "..ohhhHHsssH",   # 7  and a widow's peak down the brow
    "..ohhsssssHH",   # 8
    "..ohsMMsssss",   # 9  pale brow spots
    "..ohsslllsss",   # 10
    "..ohssWEdsss",   # 11
    ".ohhksssssss",   # 12
    "ohMhkksMMMMn",   # 13 spiky cheek ruff, a long muzzle
    ".oMMhksMMMMm",   # 14
    "ohMMhkMMMmMM",   # 15
    ".ooMMkkMMMMM",   # 16
    "...ooooooooo",   # 17
], 12)
WOLF_SIDE = _check([
    ".....hH.............",
    "....hHiH............",
    "...hHHiiH...........",
    "..hhHHHHHhhh........",
    ".hhHhhhhhhsss.......",
    "hhHhhhhhssssss......",
    "hhhhhhhsssssssss....",
    "hhHhhhssssbbbsss....",
    "hhhhhksssssssssss...",
    "hhhhkkssssslllsss...",
    "hhhhkksssssdWdsMMMM.",
    "hhhhkksssssEEdsMMMMn",
    "hhhhkkksssssssMMMMMn",
    "hhhhkkkksssssMMMmmm.",
    ".hhhkkkkkssssMMMM...",
    "..hh.kkkkkkkkkk.....",
], 20)
WOLF_BACK = _mirror(_check([
    "..hH....",
    ".hHHh...",
    ".hHHHhhh",
    "hhHhhhhh",
    "hHhhhhHh",
    "hhhhhhhh",
    "hhhHhhhh",
    "hhhhhhhh",
    "hhHhhhhH",
    "khhhhhhh",
    "khhhhHhh",
    ".khhhhhh",
    "..kkhhhh",
    "....kkkk",
], 8))

FOX_FRONT = _check([
    ".oo.........",   # 0  big ears with dark tips
    ".ojjo.......",   # 1
    ".ojHHo......",   # 2
    ".oHiHHo.....",   # 3
    ".oHiiHHooooo",   # 4
    "..oHiiHHHHHH",   # 5
    "..ohHHHHHhHH",   # 6
    "..ohhHHsssss",   # 7
    "..ohssssssss",   # 8
    "..ohsbssssss",   # 9
    "..ohsslllsss",   # 10
    "..ohssWEdsss",   # 11
    ".oMhssssssss",   # 12 white cheek fluff
    "oMMMssssMMMn",   # 13
    ".oMMMsMMMMMm",   # 14
    "..oMMMMMMmMM",   # 15
    "...ooMMMMMMM",   # 16
    ".....ooooooo",   # 17
], 12)
FOX_SIDE = _check([
    "....jj..............",
    "...jHHj.............",
    "...HiiH.............",
    "..hHiiHH............",
    ".hhHHHHHHss.........",
    "hhHHHHsssssss.......",
    "hhhHHssssssssss.....",
    "hhhhsssssbbbsss.....",
    "hhhhksssssssssss....",
    "hhhhkksssssllls.....",
    "hhhhkksssssdWdssss..",
    "hhhhkksssssEEdsssssn",
    "hhhkkMMsssssMMMMMMm.",
    "hhhkMMMMMMMMMMMmm...",
    ".hhkkMMMMMMMMM......",
    "..hh.kkkkkkk........",
], 20)
FOX_BACK = _mirror(_check([
    ".jj.....",
    ".jHh....",
    ".HHHh...",
    "hHHHhhhh",
    "hHhhhhHh",
    "hhhhhhhh",
    "hhHhhhhh",
    "hhhhhhHh",
    "hhhhhhhh",
    "khhhhhhh",
    "kMhhhhhh",
    ".kMhhhhh",
    "..kkhhhh",
    "....kkkk",
], 8))

BEAR_FRONT = _check([
    "............",   # 0
    "..ooo.......",   # 1  round ears
    ".oHHHo......",   # 2
    ".oHiiHo.oooo",   # 3
    ".oHiiHooHHHH",   # 4
    "..oHHHHHHhHH",   # 5
    "..ohHHHHHHHH",   # 6
    ".ohhHHHHHHHH",   # 7
    ".ohhssssssss",   # 8
    ".ohssbbsssss",   # 9
    ".ohssssllsss",   # 10 small eyes
    ".ohssssWdsss",   # 11
    ".ohhksssssss",   # 12
    ".ohhksssMMMM",   # 13 a round muzzle
    ".ohkksssMMnn",   # 14
    "..okkssMMMMm",   # 15
    "..okkkssMmMM",   # 16
    "...okkksMMMM",   # 17
    "....oooooooo",   # 18
], 12)
BEAR_SIDE = _check([
    "....HH..............",
    "...HiiH.............",
    "...HiiHhhh..........",
    "..hHHHhhhhhh........",
    ".hhhhhhhhhsss.......",
    "hhhhhhhhsssssss.....",
    "hhhhhhhssssssssss...",
    "hhhhhhssssssssss....",
    "hhhhhksssssssssss...",
    "hhhhkkssssslllsss...",
    "hhhhkksssssdWsMMMMM.",
    "hhhhkksssssddsMMMMnn",
    "hhhhkkksssssssMMMMm.",
    ".hhhkkkksssssMMMmm..",
    "..hhkkkkkksssss.....",
    "....kkkkkkkkk.......",
], 20)
BEAR_BACK = _mirror(_check([
    "........",
    ".HH.....",
    "HhhHhhhh",
    "hHHhhhhh",
    "hhhhhhHh",
    "hhHhhhhh",
    "hhhhhhhh",
    "hhhhhHhh",
    "hhhhhhhh",
    "khhhhhhh",
    "khhhhhhh",
    ".khhhhhh",
    "..kkhhhh",
    "....kkkk",
], 8))


# ---------------------------------------------------------------------------
# Tails (worn as the back item) and other gear on the back
# ---------------------------------------------------------------------------
def _stamp(cells, x, y, r, col):
    for dy in range(-int(r) - 1, int(r) + 2):
        for dx in range(-int(r) - 1, int(r) + 2):
            if dx * dx + dy * dy <= r * r + 0.3:
                cells[(round(x + dx), round(y + dy))] = col


def _tail_cells(path, radius, cols):
    """A bushy tail along `path` (points from root to tip): shade under, fur over, tip colour."""
    main, shade, tip = cols
    cells = {}
    n = len(path)
    for k, (x, y) in enumerate(path):
        t = k / max(1, n - 1)
        r = radius(t)
        _stamp(cells, x, y + 0.6, r, shade)
    for k, (x, y) in enumerate(path):
        t = k / max(1, n - 1)
        r = radius(t)
        _stamp(cells, x - 0.3, y - 0.3, max(0.5, r - 0.8), tip if t > 0.72 else main)
    return cells


def _bezier(p0, p1, p2, n=10):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
            for t in (k / (n - 1) for k in range(n))]


def tail(cols, size=1.0, curl=0, also=None, front=True):
    """A bushy tail: cols (fur, shade, tip). size scales it, curl lifts the tip (fox)."""
    def radius(t):
        return size * (1.3 + 1.6 * math.sin(math.pi * min(1, t * 1.1)))

    def item(ch, c, view, ox, oy, p):
        if also:
            also(ch, c, view, ox, oy, p)
        w = (p.wave or 0) % 4
        swing = [0, 1, 0, -1][w] + (p.swing or 0) // 2
        if view == 'side':
            root = (ox + 8, oy + 24)
            path = _bezier(root, (ox + 3, oy + 26 - curl), (ox + 1 - swing, oy + 23 - 2 * curl - size * 2))
            c.part(_tail_cells(path, radius, cols))
        elif view == 'up':
            root = (ox + 12, oy + 24)
            path = _bezier(root, (ox + 15 + swing, oy + 27), (ox + 17 + 2 * swing, oy + 30 - curl))
            c.part(_tail_cells(path, radius, cols))
        elif front:
            # from the front only the bushy end shows, beside the legs, behind the body
            root = (ox + 16, oy + 27)
            path = _bezier(root, (ox + 18, oy + 28), (ox + 19 + swing, oy + 27 - curl), n=6)
            c.part(_tail_cells(path, lambda t: max(0.8, radius(t) * 0.5), cols))
    return item


def stub_tail(cols):
    """A bear's round little tail: only seen from behind."""
    def item(ch, c, view, ox, oy, p):
        if view == 'up':
            c.part(_grid(["Hh", "hk"], {'H': cols[0], 'h': cols[1], 'k': cols[2]}, ox + 11, oy + 25))
    return item


TORT = {'S': '#7A6440', 's': '#5E4A2E', 'm': '#557043', 'M': '#86A06A', 'f': '#E8DCC0', 'u': '#3E5230'}


def small_shell(ch, c, view, ox, oy, p):
    """The elder's shell: smaller and mossier than Bramble's, a sprig of clover on top."""
    if view == 'side':
        rows = ["..mMm..", ".SmMmS.", "SSsSSsS", "SsSSsSS", "SSsSSsS", "SsSSsSS", ".SsSSs.", "..SSS.."]
        c.part(_grid(rows, TORT, ox + 2, oy + 15))
    elif view == 'up':
        rows = ["..mMfMm...", ".mMmMmMum.", "mSSmSSmSSm", "SSsSSsSSsS", "SsSSsSSsSS", "SSsSSsSSsS",
                ".SsSSsSSs.", "..SSsSS..."]
        c.part(_grid(rows, TORT, ox + 7, oy + 16))
    else:
        rows = ["mM..........Mm", "SSs........sSS", "Ss..........sS", "S............S"]
        c.part(_grid(rows, TORT, ox + 5, oy + 16))


# ---------------------------------------------------------------------------
# Props
# ---------------------------------------------------------------------------
@pole(15)
def ash_spear(ch, c, hand, d, n):
    """Ashfang's long ash-wood spear: a knapped stone head, a bone collar, beads and a feather."""
    hand = (hand[0] + _out(ch), hand[1])
    cells = _upright(hand, 6, 15, '#D8C8A0', '#A89870')
    hx, ty = hand[0], hand[1] - 15
    for k, w in enumerate((0, 1, 1, 1, 0)):
        for dx in range(-w, w + 1):
            cells[(hx + dx, ty - k - 1)] = '#A8AEB8' if dx <= 0 else '#6E7684'
    cells[(hx, ty - 6)] = '#C8CED6'
    cells[(hx, ty)] = '#E8DCC0'
    cells[(hx + 1, ty)] = '#E8DCC0'
    c.part(cells)
    sway = (ch.pose.wave or 0) % 2
    c.part({(hx - 1, ty + 1): '#7A4A2A', (hx - 2, ty + 2): '#E07A3A', (hx - 2, ty + 3 + sway): '#E8DCC0',
            (hx - 3, ty + 4 + sway): '#F6F0E0', (hx - 3, ty + 5 + sway): '#C8BCA8'})


def short_bow(ch, c, hand, d, n):
    """The fox scout's short bow, held low at the side."""
    hx, hy = hand
    cells = {}
    for k in range(-6, 7):
        bx = hx + round(2.2 * (1 - (k / 6) ** 2))
        cells[(bx, hy + k)] = '#8A5A34' if abs(k) < 5 else '#6A4024'
    for k in range(-5, 6):
        cells[(hx - 1, hy + k)] = '#E8DCC0'
    for q in ((hx, hy), (hx + 1, hy), (hx, hy + 1), (hx + 1, hy + 1)):
        cells[q] = '#E07A3A'
    c.part(cells)


def twig(ch, c, hand, d, n):
    """The fox kit's drawing stick."""
    hx, hy = hand
    c.part({(hx + 1, hy + 2): '#8A5A34', (hx + 2, hy + 3): '#8A5A34', (hx + 2, hy + 4): '#6A4024',
            (hx + 3, hy + 5): '#6A4024', (hx + 3, hy + 3): '#86A06A'})


@pole(17)
def hoe(ch, c, hand, d, n):
    """The bear farmer's hoe, upright beside him."""
    hand = (hand[0] + _out(ch), hand[1])
    side = getattr(ch, 'view', '') not in ('down', 'up')                            # (there it is held lower down: its blade stands over his snout, and points away)
    above = 17 if side else 9
    cells = _upright(hand, 6, above, '#A07850', '#6E4C30')
    hx, ty = hand[0], hand[1] - above
    out = 1 if side else -1
    for dx in range(-1, 4):
        cells[(hx + out * dx, ty)] = '#8C95A3'
        cells[(hx + out * dx, ty + 1)] = '#6E7684' if dx < 3 else '#8C95A3'
    c.part(cells)


def walking_stick(ch, c, hand, d, n):
    """The tortoise elder's crooked walking stick, a sprig of moss on the crook."""
    hx, hy = hand
    cells = {}
    for k in range(-3, 10):
        cells[(hx + (1 if 2 < k < 6 else 0), hy + k)] = '#7A5434' if k % 3 else '#5A3C24'
    cells.update({(hx - 1, hy - 4): '#7A5434', (hx - 2, hy - 3): '#7A5434', (hx - 2, hy - 2): '#5A3C24'})
    c.part(cells)
    c.raw({(hx - 1, hy - 5): '#86A06A', (hx, hy - 5): '#557043'})


def purse(ch, c, hand, d, n):
    """The fox trader's coin purse, a bead tassel swinging."""
    hx, hy = hand
    c.part(_grid([".gg.", "PppP", "pPPp", ".pp."], {'g': '#E8B04B', 'P': '#B8742A', 'p': '#8A5428'},
                 hx - 1, hy + 1))
    c.raw({(hx + 2, hy + 5 + (ch.pose.wave or 0) % 2): '#E8DCC0'})


def berry_basket(ch, c, view, hand, p):
    """A woven grass basket of mossberries on the arm."""
    hx, hy = hand
    c.part(_grid([".R.rR.", "RrBRrR", "gGgGgG", "GgGgGg", ".gGgG."],
                 {'R': '#C23A5A', 'r': '#8A2440', 'B': '#3A5A9A', 'g': '#B89A58', 'G': '#D8BC78'},
                 hx - 2, hy - 2))


def trade_pack(ch, c, view, ox, oy, p):
    """The trader's big pack, bundles and a rolled mat strapped on."""
    P = {'P': '#9A7048', 'p': '#7A5434', 'R': '#C8B080', 'r': '#A08858', 'O': '#E07A3A', 'b': '#4A3222'}
    if view == 'side':
        c.part(_grid(["RRrR.", "PPPpP", "PpPPp", "POPPp", "PPpPP", "pPPp."], P, ox + 1, oy + 15))
    elif view == 'up':
        c.part(_grid([".RRRrRRr.", "RrRRRRrRR", "PPPPbPPPp", "PpPPbPPpP", "POOPbPOOp", "PPpPbPPPp",
                      "pPPPbPPpp", ".pPPPPPp."], P, ox + 7, oy + 14))
    else:
        c.part(_grid(["RRr........rRR", "PPp........pPP"], P, ox + 5, oy + 14))


# ---------------------------------------------------------------------------
# Characters
# ---------------------------------------------------------------------------
GREY_WOLF = {'H': '#9AA2B0', 'h': '#7A8290', 'j': '#5E6673', 'i': '#C8A0A8', 's': '#A6AEBA',
             'k': '#7A8290', 'M': '#D8DCE2', 'n': '#2B2230', 'm': '#4A3A44', 'b': '#5E6673'}


def _ashfang():
    """Chief of the wolf-folk: tall grey wolf, torn left ear, grey muzzle, amber eyes, a braided
    mane with bone and wood beads. Hide vest, hearth-orange woven sash, a cloak of layered grass
    and felt, a long ash-wood spear. Speaks short; one slow nod."""
    front = _sym(WOLF_FRONT, [
        (20, 0, "..."), (20, 1, "..."), (19, 2, "o.oo"), (19, 3, "oHHo"),      # the torn left ear
        (2, 16, "oH"), (2, 17, "oBo"), (3, 18, "o"),                         # beaded braids
        (20, 16, "Ho"), (19, 17, "oBo"), (20, 18, "o"),
        (5, 9, "bMM"), (16, 9, "MMb")])                                       # a stern brow
    pal = dict(EYES)
    pal.update(GREY_WOLF)
    pal.update({'E': '#E8A040', 'e': '#E8A040', 'B': '#E8DCC0',
                # hide vest, the woven sash, grass-and-felt cloak, fur chest
                'T': '#9A7048', 't': '#7A5434', 'u': '#5A3C24', 'O': '#E07A3A', 'r': '#B8541E',
                'G': '#A8A060', 'g': '#7E7A44', 'F': '#C2C8D1', 'f': '#9AA2B0', 'L': '#4A3222',
                'Y': '#6A5A52', 'y': '#4E4240'})
    side = figure._edit_rows(WOLF_SIDE, [(0, 11, "B"), (0, 13, "B"), (1, 14, "Bh")])
    back = figure._edit_rows(WOLF_BACK, [(3, 12, "BhB"), (10, 12, "BhB"), (4, 13, "B"), (11, 13, "B"),
                                      (12, 0, "."), (12, 1, "h")])
    slots = dict(A='#9AA2B0', a='#7A8290', g='#6E7684', P='#7A5434', p='#5A3C24', B='#5E6673', N='#3E4250')
    torso_front = [
        "GFfFFFFfFG",     # fur chest, the grass cloak over the shoulders
        "GTFfFFfOOG",
        "GTtFFFOOtG",     # the sash, his right shoulder to his left hip
        "GTTtFOOTTG",
        "gTTTOOtTTg",
        "GTTOOTTTtG",
        "gTOOtTTTTg",
        "GOrTTTTTTG",
        "grLLLLLLLg",
        ".uu....uu.",
    ]
    torso_side = [
        "..GgGgF...",
        ".GgGgGFF..",
        "GgGgTTOOFF",
        "gGgTTOOTTF",
        "GgGTOOTTTT",
        "gGgOOTTtTT",
        "GgGrTTTTTT",
        "gGgrTTTTtT",
        ".gGLLLLLLL",
        "..uuuu....",
    ]
    torso_back = [
        "GGgGGGgGGG",     # layered grass, a felt band between the layers
        "GgGGgGGgGG",
        "gGgGgGgGgG",
        "YyYYyYYyYY",
        "GGgGGGgGGG",
        "GgGGgGGgGG",
        "GgGGgGGgGg",
        "gGgGgGgGgG",
        ".g.g.gg.g.",
        ".uu....uu.",
    ]
    ch = _char('Ashfang', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=ash_spear, height=3, boots=3, back_item=tail(('#9AA2B0', '#6E7684', '#5E6673'), size=0.8, front=False))
    return _with_mouth(ch, [(10, 15, "mmmm"), (11, 16, "nn")], [(15, 13, "mmmm")])


RED_FOX = {'H': '#F08A48', 'h': '#C8642E', 'j': '#3A2A2A', 'i': '#F4C0A8', 's': '#E87A3A',
           'k': '#B85A2A', 'M': '#FFF4E6', 'n': '#2B2230', 'm': '#7A3A2A', 'b': '#A04A20'}


def _scout():
    """Fox scout: quick and lean, nose always down. A green felt hood scarf, a leather jerkin
    with a hearth-orange band, bracers, a short bow and a quiver."""
    front = _sym(FOX_FRONT, [(6, 9, "b"), (17, 9, "b")])
    pal = dict(EYES)
    pal.update(RED_FOX)
    pal.update({'E': '#3E7A3A', 'e': '#3E7A3A',
                # green felt scarf, leather jerkin, orange band, bracers
                'G': '#5E8A3E', 'g': '#41662A', 'T': '#8A5A34', 't': '#6A4024', 'u': '#4A2C18',
                'O': '#E07A3A', 'r': '#B8541E', 'L': '#C8A070', 'F': '#FFF4E6'})
    side = FOX_SIDE
    back = FOX_BACK
    slots = dict(A='#E87A3A', a='#B85A2A', g='#3A2A2A', P='#6A5A3A', p='#4A3E28', B='#3A2A2A', N='#241A18')

    def quiver(ch, c, view, ox, oy, p):
        Q = {'Q': '#8A5A34', 'q': '#6A4024', 'f': '#F6F0E0', 'F': '#E07A3A'}
        if view == 'up':
            c.part(_grid(["fF.", "QqF", "Qq.", "Qq.", "Qq.", "Qq."], Q, ox + 13, oy + 15))
        elif view == 'side':
            c.part(_grid([".fF", "Qq.", "Qq.", "Qq."], Q, ox + 4, oy + 16))
        else:
            c.part(_grid(["fF"], Q, ox + 8, oy + 15))
    torso_front = [
        "GgGGgGGgGG",     # felt hood scarf
        "gGGgGGgGGg",
        "TTGgFFGgTT",
        "TtTFFFFTtT",
        "TTtFFFFtTT",
        "OOOOOOOOOO",     # the orange band
        "TtTTLLTTtT",
        "TTtTTTTtTT",
        "uuuuuuuuuu",
        ".uu....uu.",
    ]
    torso_side = [
        "..GgGgG...",
        ".gGGgGGG..",
        ".TTGgTTFF.",
        "TTtTTTTFFF",
        "TTtTTTTTFF",
        "OOOOOOOOOO",
        "TtTTTTTLTT",
        "TTtTTTTTTT",
        ".uuuuuuuuu",
        "..uuuu....",
    ]
    torso_back = [
        "GgGGgGGgGG",
        "gGGgGGgGGg",
        "TTgGGgGTtT",
        "TtTgGgTTtT",
        "TTtTTTTtTT",
        "OOOOOOOOOO",
        "TtTTTTTTtT",
        "TTtTTTTtTT",
        "uuuuuuuuuu",
        ".uu....uu.",
    ]
    ch = _char('Fox Scout', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=short_bow, boots=3, fore='#C8A070',
               back_item=tail(('#E87A3A', '#B85A2A', '#FFF4E6'), size=0.9, curl=2, also=quiver))
    return _with_mouth(ch, [(10, 15, "mmmm")], [(14, 13, "mmm")])


def _kit():
    """Fox kit: tiny, all ears and tail, big eyes, an oversized patched tunic, a drawing stick."""
    front = _sym(FOX_FRONT, [(6, 10, "lll"), (15, 10, "lll")])
    front = _edit(front, [(6, 11, "WWEd"), (14, 11, "WWEd"), (6, 12, "sEEd"), (14, 12, "sEEd")])
    pal = dict(EYES)
    pal.update(RED_FOX)
    pal.update({'H': '#FF9A58', 's': '#F48A48', 'E': '#5A3A2A', 'e': '#5A3A2A',
                'T': '#D8C88C', 't': '#B8A86A', 'u': '#98884E', 'O': '#E07A3A', 'P': '#7A9ACC'})
    slots = dict(A='#D8C88C', a='#B8A86A', g='#3A2A2A', P='#B8A86A', p='#98884E', B='#3A2A2A', N='#241A18')
    torso_front = [
        "TTTtTTtTTT",
        "TtTTTTTTtT",
        "TTTTOTTTTT",
        "TTtTTTTPPT",     # a blue patch
        "TTTTTTTPPT",
        "TtTTTTTTtT",
        "TTTTTTTTTT",
        "TTtTTTTtTT",
        "tTTtTTtTTt",
        "uTtuTTutTu",
    ]
    torso_side = [
        "..TtTtT...",
        ".TTTTTTT..",
        "TTTtTTTTTT",
        "TTtTTTTTTT",
        "TTTTTTTTtT",
        "TtTTTTTTTT",
        "TTTTTTTTTT",
        "TTtTTTTtTT",
        "tTTtTTtTTt",
        "uTtuTTutTu",
    ]
    torso_back = [
        "TTTtTTtTTT",
        "TtTTTTTTtT",
        "TTPPTTTTTT",
        "TTPPTTTtTT",
        "TTTTTTTTTT",
        "TtTTTTTTtT",
        "TTTTTTTTTT",
        "TTtTTTTtTT",
        "tTTtTTtTTt",
        "uTtuTTutTu",
    ]
    ch = _char('Fox Kit', pal, slots, (front, FOX_SIDE, FOX_BACK), (torso_front, torso_side, torso_back),
               weapon=twig, height=-2, boots=3,
               back_item=tail(('#F48A48', '#C8642E', '#FFF4E6'), size=0.9, curl=3))
    return _with_mouth(ch, [(11, 15, "mm"), (11, 16, "xx")], [(15, 13, "mm")])


BROWN_BEAR = {'H': '#A87448', 'h': '#86583A', 'j': '#5E3C28', 'i': '#C89878', 's': '#9A6842',
              'k': '#6E4630', 'M': '#D8B890', 'n': '#2B2230', 'm': '#4A2C20', 'b': '#5E3C28'}


def _bear():
    """Bear-folk farmer (Truffle's owner): huge, round, brown, gentle, a straw between his teeth.
    A red neckerchief, patched overalls over a cream shirt, a hoe."""
    front = _sym(BEAR_FRONT, [(15, 16, "Y"), (16, 15, "Y"), (17, 14, "y"), (18, 13, "Y")])   # a straw
    pal = dict(EYES)
    pal.update(BROWN_BEAR)
    pal.update({'E': '#2B2230', 'Y': '#D8BC78', 'y': '#B89A58',
                'R': '#D84A44', 'Z': '#A82E30', 'C': '#F0E6CC', 'c': '#D2C6A6',
                'T': '#5A7A9A', 't': '#40587A', 'u': '#2E405A', 'K': '#C8A060', 'L': '#E8B04B'})
    side = figure._edit_rows(BEAR_SIDE, [(18, 12, "Y"), (19, 11, "Y")])
    back = BEAR_BACK
    slots = dict(A='#F0E6CC', a='#D2C6A6', g='#6E4630', P='#5A7A9A', p='#40587A', B='#4A3222', N='#2E2018')
    torso_front = [
        "RZRRZRRZRR",     # red neckerchief
        "CRZRRZRRZC",
        "CTTCCCCTTC",     # overall straps over the cream shirt
        "CTTTTTTTTC",
        "CTTLTTLTTC",     # brass buttons
        "CTTTTTTTTC",
        "CTTKKTTTtC",     # a grass-weave patch
        "TTTKKTTTTT",
        "TTTTTTTTTT",
        ".tt....tt.",
    ]
    torso_side = [
        "..RZRRZ...",
        ".RZRRZRR..",
        "CCCCCTTTTT",
        "CCCCTTTTTT",
        "CCCCTTTTLT",
        "CCCCTTTTTT",
        "CCCTTTTTTT",
        "TTTTTTKKTT",
        "TTTTTTKKTT",
        "..tttt....",
    ]
    torso_back = [
        "RZRRZRRZRR",
        "CCRZCCRZCC",
        "CTTCCCCTTC",
        "CCTTCCTTCC",
        "CCCTTTTCCC",
        "CCCCTTCCCC",
        "TTTTTTTTTT",
        "TTTTTTTKKT",
        "TTTTTTTKKT",
        ".tt....tt.",
    ]
    ch = _char('Bear Farmer', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=hoe, height=2, boots=3, torso_dx=1,
               back_item=stub_tail(('#A87448', '#86583A', '#6E4630')))
    return _with_mouth(ch, [(10, 16, "mmmm")], [(16, 12, "mm")])


BROWN_WOLF = {'H': '#9A7458', 'h': '#7A5840', 'j': '#5A3E2C', 'i': '#D8A8A0', 's': '#A8846A',
              'k': '#7E5E46', 'M': '#E6D6C0', 'n': '#2B2230', 'm': '#5A3A3A', 'b': '#5A3E2C'}


def _wolf_villager():
    """Wolf-folk villager: brown wolf, a long mane in two braids tied with orange cord, a bead
    necklace, a woven grass shawl over a hide dress, a basket of mossberries."""
    front = _sym(WOLF_FRONT, [(1, 12, "oH"), (1, 13, "oh"), (1, 14, "oH"), (1, 15, "oO"), (1, 16, "oh"),
                              (1, 17, "oo"), (21, 12, "Ho"), (21, 13, "ho"), (21, 14, "Ho"), (21, 15, "Oo"),
                              (21, 16, "ho"), (21, 17, "oo"), (6, 10, "lll"), (15, 10, "lll")])
    pal = dict(EYES)
    pal.update(BROWN_WOLF)
    pal.update({'E': '#4A7A5A', 'e': '#4A7A5A', 'O': '#E07A3A',
                'G': '#B8A868', 'g': '#8E8048', 'T': '#9A7048', 't': '#7A5434', 'u': '#5A3C24',
                'B': '#E8DCC0', 'Q': '#C23A5A', 'q': '#3A6A9A'})
    side = figure._edit_rows(WOLF_SIDE, [(0, 12, "H"), (0, 13, "h"), (0, 14, "O"), (0, 15, "h")])
    back = figure._edit_rows(WOLF_BACK, [(4, 12, "Hh"), (10, 12, "hH"), (4, 13, "hH"), (10, 13, "Hh")])
    slots = dict(A='#A8846A', a='#7E5E46', g='#6E4E38', P='#7A5434', p='#5A3C24', B='#5A3C24', N='#3E2818')
    torso_front = [
        "GgGGgGGgGG",     # woven grass shawl
        "gGBQBqBQgG",     # bead necklace
        "GgGTTTTgGg",
        "TTTTTTTTTT",
        "TtTTTTTTtT",
        "TTTTTTTTTT",
        "OOOOOOOOOO",     # orange cord belt
        "TTtTTTTtTT",
        "TTTTTTTTTT",
        "TTTTTTTTTT",
    ]
    torso_side = [
        "..GgGgG...",
        ".gGGgGGB..",
        "GgGGgTTQT.",
        "GGgTTTTTTT",
        "gGTTTTTTTT",
        "TTTtTTTTTT",
        "OOOOOOOOOO",
        "TTTTTTTtTT",
        "TTtTTTTTTT",
        "TTTTTTTTTT",
    ]
    torso_back = [
        "GgGGgGGgGG",
        "gGGgGGgGGg",
        "GgGGgGGgGG",
        "gGgGGgGgGg",
        ".gGgGGgGg.",
        "TTTtTTtTTT",
        "OOOOOOOOOO",
        "TTtTTTTtTT",
        "TTTTTTTTTT",
        "TTTTTTTTTT",
    ]
    ch = _char('Wolf Villager', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=empty_hand, offhand=berry_basket, height=1, boots=3,
               extras=skirt(('#9A7048', '#7A5434', '#5A3C24'), hem_dots='#E07A3A'),
               back_item=tail(('#A8846A', '#7E5E46', '#5A3E2C'), size=0.75, front=False))
    return _with_mouth(ch, [(10, 15, "mmmm")], [(15, 13, "mmmm")])


def _trader():
    """Fox-folk trader: an older fox, grey in the muzzle, a wide felt hat with a feather, strings
    of beads, a many-pocketed vest, a huge pack of goods and a coin purse."""
    front = _sym(FOX_FRONT, [(6, 9, "b"), (17, 9, "b")])
    front = _edit(front, [(3, 3, "oooooooooooooooooo"), (1, 4, "oFFfFFfFFFFFFfFFfFFFFo"),
                          (0, 5, "oooooooooooooooooooooooo"), (16, 2, "QQ"), (17, 1, "Q")])
    pal = dict(EYES)
    pal.update(RED_FOX)
    pal.update({'H': '#D87A40', 's': '#D07038', 'M': '#E6E2DA', 'E': '#C88A2A', 'e': '#C88A2A',
                'F': '#6A5A7A', 'f': '#4E4260', 'Q': '#E8DCC0',
                'T': '#4E6A5A', 't': '#3A5044', 'u': '#2A3A30', 'K': '#8A5A34', 'B': '#E8B04B',
                'O': '#E07A3A', 'R': '#C23A5A'})
    side = figure._edit_rows(FOX_SIDE, [(1, 3, "FFFFFFFF"), (0, 4, "fFFFFFFFFFFf"), (7, 2, "Q")])
    back = figure._edit_rows(FOX_BACK, [(1, 3, "FFFFFFFFFFFFFF"), (0, 4, "fFFFFFFFFFFFFFFf")])
    slots = dict(A='#D07038', a='#A85428', g='#3A2A2A', P='#6A5A3A', p='#4A3E28', B='#3A2A2A', N='#241A18')
    torso_front = [
        "OBRBOBRBOB",     # strings of beads
        "TBOBRBOBBT",
        "TTKKMMKKTT",
        "TtKKMMKKtT",     # pockets
        "TTTMMMMTTT",
        "TKKTMMTKKT",
        "TKKtMMtKKT",
        "TTTTMMTTTT",
        "uuuuuuuuuu",
        ".uu....uu.",
    ]
    torso_side = [
        "..BOBRB...",
        ".TBRBOBB..",
        "TTTTTKKMM.",
        "TtTTTKKMMM",
        "TTTTTTTMMM",
        "TTKKTTTTMM",
        "TTKKTTTTTM",
        "TTTTTTTTTT",
        ".uuuuuuuuu",
        "..uuuu....",
    ]
    torso_back = [
        "OBRBOBRBOB",
        "TTTTTTTTTT",
        "TtTTTTTTtT",
        "TTTTTTTTTT",
        "TTtTTTTtTT",
        "TTTTTTTTTT",
        "TtTTTTTTtT",
        "TTTTTTTTTT",
        "uuuuuuuuuu",
        ".uu....uu.",
    ]
    ch = _char('Fox Trader', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=purse, boots=3, height=1,
               back_item=tail(('#D07038', '#A85428', '#E6E2DA'), size=0.85, curl=2, also=trade_pack))
    return _with_mouth(ch, [(10, 15, "mmmm")], [(14, 13, "mmm")])


def _elder():
    """Tortoise-folk elder: slow and mossy, a wrinkled olive-brown head, heavy lids, a knitted
    hearth-orange cap with a cream pom, a grass shawl, a small mossy shell, a crooked stick."""
    front = _sym([
        "..........oo",   # 0  pom
        ".........oPP",   # 1
        "......ooooPP",   # 2
        ".....oRrRrRr",   # 3  knitted cap
        "....oRrRrRrR",   # 4
        "....oRRRRRRR",   # 5
        "...orrrrrrrr",   # 6  folded brim
        "...ohHHHHHHH",   # 7
        "...ohHSHHHHH",   # 8  pale scale spots
        "...ohHHHHHxH",   # 9  wrinkles
        "...ohLLLLHHH",   # 10 heavy lids
        "...ohLcEdHHH",   # 11
        "...ohhxHHHHH",   # 12
        "...ohxHHHmHH",   # 13 a little beak smile
        "...okhHHHmmm",   # 14
        "....okhhhhhh",   # 15
        ".....okkkkkk",   # 16
        "......oooooo",   # 17
    ], [(10, 1, "PP"), (12, 1, "PP")])
    pal = {'H': '#9A8A5A', 'h': '#7A6C44', 'k': '#5A4E30', 'S': '#C4C08A', 'x': '#6E6040', 'L': '#6E6040',
           'c': '#E6E8DC', 'd': '#2B2230', 'W': '#FFFFFF', 'm': '#4A3E28', 'E': '#5A6A7A',
           's': '#6E6040', 'l': '#4A3E28', 'e': '#5A6A7A', 'w': '#FFFFFF', 'b': '#5A4E30',
           'P': '#F0E6CC', 'R': '#E07A3A', 'r': '#B8541E',
           'G': '#A8A060', 'g': '#7E7A44', 'T': '#6E7A9A', 't': '#56607E', 'u': '#3E4660', 'Y': '#E8DCC0'}
    remap = str.maketrans({'s': 'H', 'f': 'S', 'g': 'H', 'E': 'd', 'k': 'k'})
    _, bside, bback = BRAMBLE_HEADS
    side = [r.translate(remap) for r in bside]
    side = figure._edit_rows(side, [(4, 0, "PP"), (5, 1, "RrRr"), (3, 2, "RrRrRrR"), (2, 3, "rrrrrrrrr"),
                                 (8, 7, "LLL"), (11, 9, "x")])
    back = [r.translate(remap) for r in bback]
    back = figure._edit_rows(back, [(7, 0, "PP"), (5, 1, "RrRrRr"), (3, 2, "RrRrRrRrRr"), (2, 3, "rrrrrrrrrrrr")])
    slots = dict(A='#6E7A9A', a='#56607E', g='#9A8A5A', P='#7A6C44', p='#5A4E30', B='#7A6C44', N='#5A4E30')
    torso_front = [
        "GgGgGgGgGg",     # grass shawl, a bone toggle
        "gGgGYGgGgG",
        "GgGTTTTgGg",
        "gGTTTTTTGg",
        ".TTtTTtTT.",
        "TTTTTTTTTT",
        "TtTTTTTTtT",
        "TTTTTTTTTT",
        "uuuuuuuuuu",
        ".uu....uu.",
    ]
    torso_side = [
        "..GgGgG...",
        ".GgGgGgG..",
        "GgGgGTTTT.",
        "gGgTTTTTTT",
        "GgTTTTTTTT",
        "TTTTTTTtTT",
        "TtTTTTTTTT",
        "TTTTTTTTTT",
        ".uuuuuuuuu",
        "..uuuu....",
    ]
    torso_back = [
        "GgGgGgGgGg",
        "gGgGgGgGgG",
        "GgGgGgGgGg",
        "TTTTTTTTTT",
        "TtTTTTTTtT",
        "TTTTTTTTTT",
        "TtTTTTTTtT",
        "TTTTTTTTTT",
        "uuuuuuuuuu",
        ".uu....uu.",
    ]
    ch = _char('Tortoise Elder', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=walking_stick, height=-1, boots=3, back_item=small_shell)
    return _with_mouth(ch, [(10, 15, "mmmm")], [(14, 10, "m")])


ASHFANG = _ashfang()
SCOUT = _scout()
KIT = _kit()
BEAR = _bear()
WOLF = _wolf_villager()
TRADER = _trader()
ELDER = _elder()
PEOPLE = [ASHFANG, SCOUT, KIT, BEAR, WOLF, TRADER, ELDER]
