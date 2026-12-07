"""Village NPCs: Grandma Mae and the people of Wickhaven, on the hero's skeleton (64 x 56
frames, ground anchor (32, 46), 4 directions). NPCs don't fight: their sheets have
idle (10), walk (8) and talk (6), each 4 rows (down, left, right, up).

Every NPC is a companions.Char: a hand-drawn front head (explicit outline), side and back heads from
the hero's shapes with their own hair, hats and faces, torso grids, a prop in the right hand
(teacup, pitchfork, spear...) and sometimes an item under the left arm (June's hen, Rusk's
helmet). Talking swaps in a head with the mouth open. The non-human characters (Flick, Biscuit,
Truffle, Sal, Old Mother Oak) are in beasts.py.
"""
import copy
import math

from hero import figure
from hero.figure import GX, GY, Pose, _grid, _limb, _walk_legs
from cast.companions import Char, _sym, _char, _edit, _put, _unit, REST

# ---------------------------------------------------------------------------
# Actions
# ---------------------------------------------------------------------------
WALK_BOB = [0, 1, 1, 0, 0, 1, 1, 0]


def _walk(i):
    legs = _walk_legs(i, 8, 2, 1)
    return Pose(legs=legs, bob=WALK_BOB[i], swing=legs[1][0] // 2, wave=i, sword='ready')


TALK = [dict(), dict(off=(1, -3), mouth=True), dict(off=(1, -3)), dict(mouth=True),
        dict(off=(-1, -1), mouth=True, bob=1), dict(bob=1)]


def _talk(i):
    return Pose(dict(TALK[i], wave=i, sword='ready'))


NPC_ACTIONS = [('idle', 10, figure._idle), ('walk', 8, _walk), ('talk', 6, _talk)]


def frames(ch, action, direction):
    n, fn = {a: (n, f) for a, n, f in NPC_ACTIONS}[action]
    out = []
    for i in range(n):
        p = fn(i)
        look = ch.talking if p.mouth else ch
        out.append(figure.render(look, ch.name, direction, p))
    return out


def _with_mouth(ch, front_edits, side_edits):
    """The same character with the mouth open (for the talk frames)."""
    t = copy.copy(ch)
    t.head_front = _edit(ch.head_front, front_edits)
    t.head_side = figure._edit_rows(ch.head_side, side_edits)
    ch.talking = t
    return ch


# ---------------------------------------------------------------------------
# Head helpers: side / back heads from the hero's, with hats and hair recoloured
# ---------------------------------------------------------------------------
def _pad(rows, w=18, extra=0):
    rows = [r + '.' * (w - len(r)) for r in rows]
    return rows + ['.' * w] * extra


def _remap(rows, y0, y1, table):
    tr = str.maketrans(table)
    return [r.translate(tr) if y0 <= y < y1 else r for y, r in enumerate(rows)]


def side_head(edits=(), remap=None, extra=4):
    rows = _pad(figure.HEAD_SIDE, 18, extra)
    if remap:
        rows = _remap(rows, *remap)
    return figure._edit_rows(rows, list(edits))


def back_head(edits=(), remap=None, extra=4):
    rows = _pad(figure.HEAD_BACK, 18, extra)
    if remap:
        rows = _remap(rows, *remap)
    return figure._edit_rows(rows, list(edits))


# the hero's side head with his hair taken off, for bald heads (s skin, k skin shade)
BALD = {'H': 's', 'h': 's', 'j': 'k'}

# ---------------------------------------------------------------------------
# Long skirts and robes (extras): a panel below the hips that sways with the stride
# ---------------------------------------------------------------------------
def skirt(cols, rows=3, x0=7, x1=16, hem_dots=None, split=False, more=None):
    """cols: (body, edge, hem). Returns an extras function."""
    body, edge, hem = cols

    def panel(x0_, x1_, y0, shift, sp):
        cells = {}
        for k in range(rows):
            dx = round(shift * k / rows)
            last = k == rows - 1
            a, b = x0_ - last + dx, x1_ + last + dx
            for x in range(a, b + 1):
                col = hem if last else edge if x in (a, b) or (sp is not None and x - dx in (sp, sp + 1)) else body
                if last and hem_dots and (x - a) % 3 == 1:
                    col = hem_dots
                cells[(x, y0 + k)] = col
        return cells

    def extras(ch, c, view, ox, oy, p):
        (l0, _), (l1, _) = p.legs
        if view == 'down':
            c.part(panel(ox + x0, ox + x1, oy + 26, -(l0 + l1) / 2, ox + 11 if split else None))
        elif view == 'up':
            c.part(panel(ox + x0, ox + x1, oy + 26, 0, None))
        else:
            c.part(panel(ox + x0, ox + x1, oy + 26, (l0 + l1) / 2, None))
        if more:
            more(ch, c, view, ox, oy, p)
    return extras


# ---------------------------------------------------------------------------
# Props (right hand) and items (left hand)
# ---------------------------------------------------------------------------
def _at_rest(ch):
    return getattr(ch, 'pose', None) is None or ch.pose.sword in REST


def empty_hand(ch, c, hand, d, n):
    pass


def teacup(ch, c, hand, d, n):
    """Mae's teacup: white with a blue band, tea inside, a wisp of steam."""
    hx, hy = hand
    c.part(_grid(["wtw", "bbbw", "www."], {'w': '#F6F2EA', 't': '#9A6A3A', 'b': '#6A8EC8'}, hx - 1, hy - 2))
    if (ch.pose.wave or 0) % 2 == 0:
        c.raw({(hx, hy - 4): '#E8ECF0', (hx + 1, hy - 5): '#E8ECF0'})


def _out(ch):
    """Upright props stand a little out from the body, clear of the face."""
    return {'down': 2, 'up': -2}.get(getattr(ch, 'view', None), 0)


def _upright(hand, below, above, light, dark):
    return _limb((hand[0], hand[1] + below), (hand[0], hand[1] - above), light, dark)


def pitchfork(ch, c, hand, d, n):
    """Henderson's pitchfork, stood upright beside him."""
    hand = (hand[0] + _out(ch), hand[1])
    c.part(_limb((hand[0] - _out(ch), hand[1]), hand, '#A07850', '#6E4C30'))
    cells = _upright(hand, 6, 11, '#A07850', '#6E4C30')
    hx, ty = hand[0], hand[1] - 11
    for dx in (-2, 0, 2):
        for k in range(4):
            cells[(hx + dx, ty - k)] = '#9AA4B0' if k else '#6E7686'
    for dx in (-2, -1, 0, 1, 2):
        cells[(hx + dx, ty)] = '#6E7686'
    c.part(cells)


def spear(ch, c, hand, d, n):
    """Captain Rusk's long guard spear, upright, a leaf blade and a blue pennant."""
    hand = (hand[0] + _out(ch), hand[1])
    cells = _upright(hand, 6, 14, '#8E6440', '#5A3A24')
    hx, ty = hand[0], hand[1] - 14
    for k, w in enumerate((0, 1, 1, 0)):
        for dx in range(-w, w + 1):
            cells[(hx + dx, ty - k - 1)] = '#DDE3EA' if dx <= 0 else '#9AA4B0'
    cells[(hx, ty - 5)] = '#DDE3EA'
    flag = (ch.pose.wave or 0) % 2
    for dx in (1, 2, 3):
        for dy in (0, 1):
            cells[(hx + dx, ty + 1 + dy + (flag if dx == 3 else 0))] = '#2F4566' if dy else '#4B6A94'
    c.part(cells)


def key_ring(ch, c, hand, d, n):
    """Mayor Hollis's huge ring of gate keys."""
    hx, hy = hand
    cells = {}
    for a in range(10):
        t = 2 * math.pi * a / 10
        cells[(round(hx + 2 * math.cos(t)), round(hy + 2 + 2 * math.sin(t)))] = '#C8A040'
    for kx, ln in ((-1, 4), (1, 3), (0, 5)):
        for k in range(ln):
            cells[(hx + kx, hy + 4 + k)] = '#E8C860' if k < ln - 1 else '#A8742A'
    c.part(cells)


def toy_guard(ch, c, hand, d, n):
    """Pip's wooden toy guard, painted to look like Wren."""
    hx, hy = hand
    c.part(_grid([".h.", "hsh", "bBb", ".b.", "w.w"],
                 {'h': '#3B2A20', 's': '#E2B48C', 'b': '#4B6A94', 'B': '#E8B04B', 'w': '#8A5A3A'},
                 hx - 1, hy - 4))


def whittle_knife(ch, c, hand, d, n):
    """Hob always has a whittling knife and a bit of wood."""
    hx, hy = hand
    c.part({(hx + 1, hy - 1): '#C8D0DA', (hx + 2, hy - 2): '#E6EAF0', (hx - 1, hy + 1): '#C49A6C',
            (hx - 2, hy + 1): '#C49A6C'})


def hen(ch, c, view, hand, p):
    """June's hen, tucked under her left arm."""
    hx, hy = hand
    pal = {'w': '#F6F0E2', 'W': '#D8CCB4', 'r': '#D23A2E', 'y': '#F0A030', 'e': '#2B2230'}
    if view == 'up':
        c.part(_grid(["wW", "Ww", ".W"], pal, hx + 1, hy - 3))
    elif view == 'side':
        c.part(_grid([".r.", "ew.", "wWW"], pal, hx, hy - 3))
    else:
        c.part(_grid([".r..", "rwwW", "ywWW", ".WWW"], pal, hx - 2, hy - 3))
        c.raw({(hx - 1, hy - 2): '#2B2230'})


def kettle_helm(ch, c, view, hand, p):
    """Rusk's dented kettle helmet, carried under his arm."""
    hx, hy = hand
    pal = {'m': '#9AA4B0', 'M': '#C8D0DA', 'd': '#6E7686'}
    if view == 'up':
        c.part(_grid(["mM", "dm"], pal, hx + 1, hy - 2))
    elif view == 'side':
        c.part(_grid(["Mm", "dd"], pal, hx, hy - 2))
    else:
        c.part(_grid([".MMm.", "dmmmd", ".ddd."], pal, hx - 2, hy - 2))


# ---------------------------------------------------------------------------
# The people
# ---------------------------------------------------------------------------
SKIN = {'s': '#F0C8A4', 'k': '#D69E7C', 'x': '#F0A08C', 'n': '#D89070'}
EYES = {'l': '#2B2230', 'W': '#FFFFFF', 'w': '#FFFFFF', 'd': '#2B2230'}


def _mae():
    """Tiny, a little stooped: white hair in a tight bun with a wooden pin, round wire spectacles,
    sharp grey eyes, laugh lines. Lavender dress, cream knitted shawl, flour-dusted apron, slippers.
    Always a teacup."""
    front = _sym([
        "..........oo",   # 0  the bun
        ".........oHH",   # 1
        "........ohHh",   # 2
        "......oooohh",   # 3
        ".....ohHHHHH",   # 4
        "....ohHhHHhH",   # 5
        "....ohhhhhhh",   # 6
        "....ohhsssss",   # 7
        "....ohsbbsss",   # 8
        "....ohsYYYss",   # 9  round wire spectacles
        "....oYslllYY",   # 10
        "....oYWEdYss",   # 11 sharp grey eyes
        "....ohYYYsss",   # 12
        "....okxsssss",   # 13 laugh lines
        ".....oksssss",   # 14
        "......okkkmm",   # 15
        ".......ooooo",   # 16
    ], [(7, 2, "PP"), (14, 2, "PPP")])                                    # wooden pin through the bun
    pal = dict(SKIN, **EYES)
    pal.update({'H': '#F6F2EA', 'h': '#D8D2C6', 'j': '#B0A898', 'P': '#9A6A3A', 'Y': '#A8B0BC',
                'b': '#B0A898', 'E': '#7A8494', 'e': '#7A8494', 'm': '#B86A6A',
                # lavender dress, cream knitted shawl, flour-dusted apron
                'T': '#8A78A4', 't': '#6A5A84', 'u': '#54466C', 'K': '#F0E6CC', 'q': '#D2C6A6',
                'A': '#D8DEE6', 'a': '#B4BCC8', 'f': '#FFFFFF'})
    side = side_head([(5, 0, "HH"), (4, 1, "HHhH"), (5, 2, "PPP"), (10, 9, "YYYY"), (10, 10, "Y"),
                      (13, 10, "Y"), (10, 11, "YYYY"), (14, 12, "m")])
    back = back_head([(6, 0, "HHHH"), (5, 1, "HhhhhH"), (4, 2, "PPhHhPP")])
    slots = dict(A='#8A78A4', a='#6A5A84', g='#F0C8A4', P='#54466C', p='#3E3450', B='#C8A0B4', N='#9A7A8C')
    torso_front = [
        "qKqKKqKqKq",     # the knitted shawl
        "KqKKqKKqKK",
        "qKKATTAKKq",
        "TTAAfAAATT",     # the apron, dusted with flour
        "TTAfAAAfTT",
        "TTAAAAfATT",
        "TtAaaaaAtT",
        "TTAAfAAATT",
        "TTAAAAAATT",
        "TTTTTTTTTT",
    ]
    torso_side = [
        "..qKqKq...",
        ".KqKKqKK..",
        "qKKqKKqKAA",
        "TTtTTTTTAf",
        "TTtTTTTTAA",
        "TTtTTTTTfA",
        "TtTTTTTTaA",
        "TTtTTTTTAA",
        "TTtTTTTTAf",
        "TTTTTTTTTT",
    ]
    torso_back = [
        "qKqKKqKqKq",
        "KqKKqKKqKK",
        "qKKqKKqKKq",
        "KqKKqKKqKK",
        "TTtTTTTtTT",
        "TTtTTTTtTT",
        "TaaaaaaaaT",     # apron strings
        "TTtTTTTtTT",
        "TTtTTTTtTT",
        "TTTTTTTTTT",
    ]
    ch = _char('Mae', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=teacup, height=-2, boots=3, extras=skirt(('#8A78A4', '#6A5A84', '#54466C')))
    return _with_mouth(ch, [(10, 15, "oo")], [(14, 12, "l")])


def _hollis():
    """Round belly on thin legs, balding with combed side hair, big grey mutton-chop whiskers,
    small eyes, red nose. Burgundy doublet a size too small, fur-trimmed mayoral robe, the huge
    gold chain of office with its lantern medallion. A ring of gate keys."""
    front = _sym([
        "............",   # 0
        "........oooo",   # 1
        "......oossss",   # 2  bald, shiny
        ".....osSSsss",   # 3
        "....osssssss",   # 4
        "....ohssssss",   # 5  combed side hair
        "...ohhssssss",   # 6
        "...ohhssssss",   # 7
        "...ohhsbbbss",   # 8
        "...ohhssssss",   # 9
        "...ohhssllss",   # 10 small eyes
        "..okhhssEdss",   # 11
        "..okwwwssssr",   # 12 mutton chops, red nose
        "...owWwwsssm",   # 13
        "...owwWwwsss",   # 14
        "....owwwokkk",   # 15
        ".....ooooooo",   # 16
    ])
    pal = dict(SKIN, **EYES)
    pal.update({'S': '#FFE4C8', 'h': '#9AA2AE', 'H': '#B8C0CA', 'j': '#7A8290', 'w': '#B8C0CA',
                'W': '#E6EAF0', 'b': '#8C95A3', 'r': '#E0605A', 'E': '#5A4A3A', 'e': '#5A4A3A',
                'm': '#8A4A3A',
                # burgundy doublet, fur trim, the gold chain
                'T': '#7A2228', 't': '#5C1A1A', 'u': '#40121A', 'F': '#E6E8EC', 'f': '#B8C0CA',
                'Y': '#E8B04B', 'y': '#B8742A', 'L': '#FFE08A', 'c': '#C8A040'})
    pal['W'] = '#FFFFFF'
    side = side_head([(9, 11, "wwww"), (10, 12, "www"), (15, 10, "r"), (14, 12, "m")],
                     remap=(0, 9, {'H': 's', 'h': 's', 'j': 'k'}))
    side = figure._edit_rows(side, [(1, 6, "hhh"), (1, 7, "hhhh"), (1, 8, "hhhh"), (1, 9, "hhh")])
    back = back_head([(1, 6, "hhhhhhhhhhhhhh"), (1, 7, "hhhhhhhhhhhhhh")],
                     remap=(0, 6, {'H': 's', 'h': 's', 'j': 'k'}))
    slots = dict(A='#7A2228', a='#5C1A1A', g='#F0C8A4', P='#40303A', p='#2E2028', B='#3A2A20', N='#22160F')
    torso_front = [
        "FfYTTTTTTYfF",   # fur-trimmed robe, the chain over the shoulders
        "FfTYTTTTYTfF",
        "FfTTYTTYTTfF",
        "FfTTTYYTTTfF",
        "FTTTTLLTTTTF",   # the lantern medallion
        "FTTTTyyTTTTF",
        "FTtcTTTTctTF",   # buttons straining
        "FTTTTTTTTTTF",
        "FuuuuuuuuuuF",
        ".FF......FF.",
    ]
    torso_side = [
        "..FTTTT....",
        ".FTTTTTY...",
        "FFTTTTYTT..",
        "FFTTTTYTTT.",
        "FFTTTTTLTTT",
        "FFTTTTTyTTT",
        "FFTtTTTTcTT",
        "FFTTTTTTTT.",
        ".FuuuuuuuT.",
        "..FFFF.....",
    ]
    torso_back = [
        "FFFFFFFFFFFF",
        "FfTTTTTTTTfF",
        "FfTTTTTTTTfF",
        "FfTTTTTTTTfF",
        "FfTTTTTTTTfF",
        "FfTTTTTTTTfF",
        "FfTTTTTTTTfF",
        "FfTTTTTTTTfF",
        "FfuuuuuuuufF",
        ".FF......FF.",
    ]
    ch = _char('Hollis', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=key_ring, boots=3, torso_dx=1)
    return _with_mouth(ch, [(11, 13, "oo"), (11, 14, "o")], [(14, 12, "l")])


def _henderson():
    """Tall, stooped, sun-leathered, white stubble. Straw hat, patched smock, braces, muddy
    boots, pitchfork."""
    front = _sym([
        "........oooo",   # 0  straw hat
        "......ooHHHH",   # 1
        ".....oHHhHHH",   # 2
        ".....ohHHHhH",   # 3
        ".....obbbbbb",   # 4  hat band
        ".oooohHHHHHH",   # 5  brim
        "oHHhHHHhHHHH",   # 6
        ".ooojjjjjjjj",   # 7
        "....ogssssss",   # 8
        "....ogsbbsss",   # 9
        "....ogslllss",   # 10
        "...okgsWEdss",   # 11
        "...okksssssn",   # 12 leathered cheeks
        "....oswswsss",   # 13 white stubble
        ".....oswswsm",   # 14
        "......owswsw",   # 15
        ".......ooooo",   # 16
    ])
    pal = dict(SKIN, **EYES)
    pal.update({'s': '#D69A6C', 'k': '#B47A52', 'n': '#B47A52', 'H': '#E6C47E', 'h': '#C49A6C',
                'j': '#8A6440', 'b': '#7A4A2A', 'g': '#D8DCE2', 'w': '#E6EAF0', 'E': '#5E7A94',
                'e': '#5E7A94', 'm': '#7A4A3A', 'G': '#A8B0BA', 'J': '#7A828E',
                # patched smock, braces
                'T': '#9A7048', 't': '#7A5434', 'u': '#5A3C24', 'B': '#4A3222', 'c': '#B8925E',
                'C': '#6E8A9A'})
    pal['W'] = '#FFFFFF'
    hat = {'H': 'H', 'h': 'h', 'j': 'j'}
    side = side_head([(0, 5, "jjjjjjjjjjjjjjjjj"), (1, 6, "hhh"), (1, 7, "ggg"), (1, 8, "gggg"),
                      (1, 9, "ggg"), (10, 12, "ww"), (12, 13, "w")], remap=(6, 14, {'H': 'g', 'h': 'G', 'j': 'J'}))
    side = figure._edit_rows(side, [(3, 4, "bbbbbbbbbbb")])
    back = back_head([(0, 5, "jjjjjjjjjjjjjjjj"), (3, 4, "bbbbbbbbbb")],
                     remap=(6, 14, {'H': 'g', 'h': 'G', 'j': 'J'}))
    slots = dict(A='#9A7048', a='#7A5434', g='#D69A6C', P='#5E5248', p='#43392F', B='#5A3C26', N='#3A2618')
    torso_front = [
        ".tTTTTTTt.",
        "tBTTTTTTBt",     # braces
        "TBTTcTTTBT",
        "TBTTTTTTBT",
        "TBTTTCCTBT",     # patches
        "TBTTTCCTBT",
        "TTTTTTTTTT",
        "TTtTTTTtTT",
        "uuuuuuuuuu",
        ".uu....uu.",
    ]
    torso_side = [
        "..tTTTT...",
        ".tTTTBTT..",
        ".TTTTBTTTT",
        "TTcTTBTTTT",
        "TTTTTBTTTT",
        "TTTTTBTCCT",
        "TTTTTTTTTT",
        "TTtTTTTtTT",
        ".uuuuuuuuu",
        "..uuuu....",
    ]
    torso_back = [
        ".tTTTTTTt.",
        "tTBTTTTBTt",
        "TTTBTTBTTT",
        "TTTTBBTTTT",
        "TTTBTTBTTT",
        "TTBTTcTBTT",
        "TTTTTTTTTT",
        "TTtTTTTtTT",
        "uuuuuuuuuu",
        ".uu....uu.",
    ]
    ch = _char('Henderson', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=pitchfork, height=3, boots=4)
    return _with_mouth(ch, [(11, 14, "oo")], [(14, 12, "l")])


def _june():
    """Twelve: freckles, copper hair in two stubby braids, her grandpa's straw hat (far too big),
    patched overalls, one boot untied, a hen under her arm."""
    front = _sym([
        "........oooo",   # 0
        "......ooHHHH",   # 1
        ".....oHHhHHH",   # 2
        "....oHhHHHHh",   # 3
        "....obbbbbbb",   # 4
        "oooohHHHHHHH",   # 5
        "oHHhHHHhHHHh",   # 6
        ".oojjjjjjjjj",   # 7
        "...occCcccCc",   # 8  copper fringe
        "...ocssssscs",   # 9
        "...ocslllsss",   # 10
        "..ocCsWEdsss",   # 11
        "..ocCsfxfsss",   # 12 freckles
        "..ocCossssmm",   # 13 a big grin
        "....okssssmm",   # 14
        ".....okkkkkk",   # 15
        "......oooooo",   # 16
    ], [(0, 12, "oCo"), (0, 13, "oco"), (0, 14, "oRo"), (0, 15, ".o."),       # stubby braids, ribbons
        (21, 12, "oCo"), (21, 13, "oco"), (21, 14, "oRo"), (21, 15, ".o.")])
    pal = dict(SKIN, **EYES)
    pal.update({'H': '#E6C47E', 'h': '#C49A6C', 'j': '#8A6440', 'b': '#7A4A2A', 'c': '#C06A2A',
                'C': '#E8904A', 'R': '#5EA0D8', 'f': '#B8742A', 'E': '#4A8A4A', 'e': '#4A8A4A',
                'm': '#A04848',
                # patched overalls over a cream shirt
                'T': '#5E6E8C', 't': '#46546E', 'u': '#343E52', 'K': '#F0E6CC', 'p': '#C46A3A',
                'y': '#E8B04B'})
    pal['W'] = '#FFFFFF'
    side = side_head([(0, 5, "jjjjjjjjjjjjjjjjj"), (2, 4, "bbbbbbbbbbb"), (1, 7, "cCc"), (1, 8, "cCc"),
                      (11, 11, "f"), (13, 11, "f"), (0, 12, "cC"), (0, 13, "Rc"), (14, 12, "m")],
                     remap=(6, 14, {'H': 'C', 'h': 'c', 'j': 'c'}))
    back = back_head([(0, 5, "jjjjjjjjjjjjjjjj"), (3, 4, "bbbbbbbbbb"), (0, 12, "cC"), (0, 13, "Rc"),
                      (14, 12, "Cc"), (14, 13, "cR")], remap=(6, 14, {'H': 'C', 'h': 'c', 'j': 'c'}))
    slots = dict(A='#F0E6CC', a='#D2C6A6', g='#F0C8A4', P='#5E6E8C', p='#46546E', B='#7A4A2A', N='#5A3420')
    torso_front = [
        ".KKKKKKKK.",
        "KTKKKKKKTK",     # overall straps
        "KTTTTTTTTK",
        "KTTyTTyTTK",     # bib buttons
        "KTTTppTTTK",     # a patch
        "KTTTppTTTK",
        "TTTTTTTTTT",
        "TTtTTTTtTT",
        "TTTTTTTTTT",
        ".TT....TT.",
    ]
    torso_side = [
        "..KKKKK...",
        ".KKKKTKK..",
        ".KKKKTTTTT",
        "KKKKKTTyTT",
        "KKKKKTTTTT",
        "KKKKKTTppT",
        "TTTTTTTTTT",
        "TTtTTTTtTT",
        ".TTTTTTTTT",
        "..TTTT....",
    ]
    torso_back = [
        ".KKKKKKKK.",
        "KKTKKKKTKK",
        "KKKTKKTKKK",     # straps crossing
        "KKKKTTKKKK",
        "KKKTTTTKKK",
        "KTTTTTTTTK",
        "TTTTTTTTTT",
        "TTtTTppTTT",
        "TTTTTTTTTT",
        ".TT....TT.",
    ]
    ch = _char('June', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=empty_hand, offhand=hen, height=-2, boots=3)
    return _with_mouth(ch, [(10, 14, "oooo")], [(14, 12, "l")])


def _rusk():
    """Barrel-chested, bald, a scarred scalp, an enormous grey handlebar mustache. Chainmail under
    a faded blue-grey guard tabard, the dented kettle helmet under his arm, a long spear."""
    front = _sym([
        "............",   # 0
        "........oooo",   # 1
        "......oossss",   # 2
        ".....osSSsss",   # 3
        "....ossssfss",   # 4  the scar
        "....osssfsss",   # 5
        "....ossssfss",   # 6
        "...ohsssssss",   # 7
        "...ohsbbbsss",   # 8  heavy grey brows
        "...ohsssssss",   # 9
        "...ohslllsss",   # 10
        "..okhsWEdsss",   # 11
        "owokssssssn.",   # 12 handlebar tips
        "owwwwwWwwwww",   # 13 the mustache
        ".ooowwkwwwww",   # 14
        "....okssssss",   # 15
        ".....okkkkkk",   # 16
        "......oooooo",   # 17
    ], [(11, 12, "nn")])
    pal = dict(SKIN, **EYES)
    pal.update({'s': '#C88A62', 'k': '#A06A48', 'n': '#A06A48', 'S': '#E8B08A', 'f': '#E8A890',
                'h': '#8C95A3', 'H': '#B8C0CA', 'j': '#6E7686', 'b': '#B8C0CA', 'w': '#C8D0DA',
                'E': '#5E7A94', 'e': '#5E7A94', 'm': '#6A3A2A',
                # chainmail, the guard tabard
                'M': '#9AA4B0', 'q': '#6E7686', 'T': '#3E5678', 't': '#2F4566', 'u': '#22324C',
                'Y': '#E8B04B', 'L': '#5A3A24'})
    pal['W'] = '#FFFFFF'
    side = side_head([(8, 12, "wwwwwww"), (8, 11, "w"), (14, 11, "w"), (3, 6, "f"), (4, 7, "f")],
                     remap=(0, 14, BALD))
    side = figure._edit_rows(side, [(1, 9, "hhh"), (1, 10, "hhhh"), (8, 9, "bbb")])
    back = back_head([(1, 9, "hhhhhhhhhhhhhh"), (1, 10, "hhhhhhhhhhhhhh"), (6, 4, "f"), (7, 5, "f")],
                     remap=(0, 9, BALD))
    slots = dict(A='#9AA4B0', a='#6E7686', g='#C88A62', P='#4A4038', p='#33291F', B='#5A3C26', N='#3A2618')
    torso_front = [
        "MqMTTTTTTMqM",   # mail at the shoulders
        "MMqTTTTTTqMM",
        "MqMTTYYTTMqM",   # the tabard's lantern badge
        "MMqTTYYTTqMM",
        "MqMTTTTTTMqM",
        "MMqTTTTTTqMM",
        "LLLLLYLLLLLL",
        "MqMTTTTTTMqM",
        "MMMTTTTTTMMM",
        ".MM......MM.",
    ]
    torso_side = [
        "..MqMqM....",
        ".MqMqMqM...",
        ".MqMqTTTTT.",
        "MqMqMTTYTTT",
        "MqMqMTTTTTT",
        "MqMqMTTTTTT",
        "LLLLLLLLLYL",
        "MqMqMTTTTT.",
        ".MqMqTTTTT.",
        "..MMMM.....",
    ]
    torso_back = [
        "MqMqMqMqMqMq",
        "qMqTTTTTTqMq",
        "MqMTTTTTTMqM",
        "qMqTTTTTTqMq",
        "MqMTTTTTTMqM",
        "qMqTTTTTTqMq",
        "LLLLLLLLLLLL",
        "MqMTTTTTTMqM",
        "MMMTTTTTTMMM",
        ".MM......MM.",
    ]
    ch = _char('Rusk', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=spear, offhand=kettle_helm, boots=4, torso_dx=1)
    return _with_mouth(ch, [(11, 15, "oo")], [(13, 13, "l")])


def _tom():
    """Big, soft and rosy, flour everywhere, a ginger beard, a tall floppy baker's cap. White apron
    over a brown shirt, a rolling pin in his belt."""
    front = _sym([
        ".......ooooo",   # 0  the floppy cap
        ".....ooCCCCC",   # 1
        "....oCCcCCCC",   # 2
        "....oCCCCcCC",   # 3
        "....oCcCCCCC",   # 4
        "....ocCCCCCC",   # 5
        "...occcccccc",   # 6  cap band
        "...ohhssssss",   # 7
        "...ohsbbssss",   # 8
        "...ohsssssss",   # 9
        "...ohslllsss",   # 10
        "..okhsWEdsss",   # 11
        "..okhxxFssss",   # 12 rosy, floury cheeks
        "...ogsxssmmm",   # 13 a wide smile
        "...ogggggggg",   # 14 ginger beard
        "....oggGgggg",   # 15
        ".....ooggggg",   # 16
        ".......ooooo",   # 17
    ], [(17, 0, "ooo"), (17, 1, "CCCo"), (18, 2, "CCo"), (19, 3, "o")])   # the cap flops over
    pal = dict(SKIN, **EYES)
    pal.update({'s': '#F2C4A2', 'C': '#FAF6EC', 'c': '#DCD4C2', 'h': '#C8702E', 'H': '#E89048',
                'j': '#9A4A1E', 'g': '#D07A34', 'G': '#F0A050', 'b': '#A0501E', 'x': '#F08A80',
                'F': '#FFFFFF', 'E': '#5A7A3A', 'e': '#5A7A3A', 'm': '#A03A3A',
                # brown shirt, white apron with flour
                'T': '#7A5236', 't': '#5A3C26', 'u': '#3E2818', 'A': '#F2ECDC', 'a': '#D2C8B0',
                'f': '#FFFFFF', 'L': '#5A3C26'})
    pal['W'] = '#FFFFFF'
    side = side_head([(3, 0, "CCCCCCC"), (2, 1, "CCCCcCCCC"), (2, 2, "CCCCCCCCCC"), (2, 3, "ccccccccccc"),
                      (9, 11, "gggg"), (8, 12, "gggggg"), (9, 13, "gggg"), (12, 10, "x")],
                     remap=(4, 14, {'H': 'h', 'h': 'h', 'j': 'j'}))
    back = back_head([(3, 0, "CCCCCCCCCC"), (1, 1, "CCCCCCcCCCCCCC"), (1, 2, "CCCCCCCCCCCCCC"),
                      (1, 3, "cccccccccccccc")], remap=(4, 14, {'H': 'h', 'h': 'h', 'j': 'j'}))
    slots = dict(A='#7A5236', a='#5A3C26', g='#F2C4A2', P='#5A4A3E', p='#3E3228', B='#3A2A20', N='#22160F')
    torso_front = [
        ".TTTTTTTTTT.",
        "TTAAAAAAAATT",     # apron bib
        "TTAAfAAAAATT",
        "TTAAAAAAfATT",
        "TTAfAAAAAATT",
        "TTAAAAAfAATT",
        "LLLLLLLLLLLL",
        "TAAAAfAAAAAT",
        "TAAAAAAAfAAT",
        ".AA......AA.",
    ]
    torso_side = [
        "..TTTTT....",
        ".TTTTTTAA..",
        ".TTTTTTAfA.",
        "TTTTTTTAAAA",
        "TTTTTTTAAfA",
        "TTTTTTTAAAA",
        "LLLLLLLLLLL",
        "TTTTTTTAAfA",
        ".TTTTTTAAA.",
        "..TTTT.....",
    ]
    torso_back = [
        ".TTTTTTTTTT.",
        "TTtTTTTTTtTT",
        "TTTaTTTTaTTT",     # apron straps
        "TTTTaTTaTTTT",
        "TTTTTaaTTTTT",
        "TTTTTTTTTTTT",
        "aaaaaaaaaaaa",
        "TTtTTTTTTtTT",
        "TTTTTTTTTTTT",
        ".TT......TT.",
    ]

    def rolling_pin(ch, c, view, ox, oy, p):
        if view == 'down':
            _put(c, ["kCCCCk"], {'k': '#8E6440', 'C': '#D8B07A'}, ox + 2, oy + 24)
        elif view == 'up':
            _put(c, ["kCCCCk"], {'k': '#8E6440', 'C': '#D8B07A'}, ox + 16, oy + 24)
        else:
            _put(c, ["kCCCk"], {'k': '#8E6440', 'C': '#D8B07A'}, ox + 6, oy + 24)
    ch = _char('Tom', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=empty_hand, height=1, boots=4, torso_dx=1, extras=rolling_pin)
    return _with_mouth(ch, [(10, 13, "oooo")], [(14, 12, "l")])


def _pip():
    """Eight: small and gap-toothed, the same uneven self-cut hair as Wren (she cuts it), a
    patched tunic, bare feet, a wooden toy guard painted to look like Wren."""
    front = _sym([
        "..........oo",   # 0
        "........ooHH",   # 1
        "......oohHHh",   # 2
        ".....ohHhhhH",   # 3
        "....ohhHhhhh",   # 4
        "....ohhhhhHh",   # 5
        "...ohhhhhhhh",   # 6
        "...ohhjjhhjh",   # 7  uneven fringe
        "...ohhsjssjs",   # 8
        "...ohsssssss",   # 9
        "...ohsllssss",   # 10
        "..okhsWEdsss",   # 11
        "..okhsxsssss",   # 12
        "...okssmwwww",   # 13 a gap-toothed grin
        "....okssmmmm",   # 14
        ".....okkkkkk",   # 15
        "......oooooo",   # 16
    ], [(12, 13, "m"), (16, 2, "oo"), (17, 3, "ho")])                      # the gap; a cowlick
    pal = dict(SKIN, **EYES)
    pal.update({'H': '#5A4232', 'h': '#3B2A20', 'j': '#24180F', 'b': '#24180F', 'E': '#6A4A30',
                'e': '#6A4A30', 'm': '#8A3A3A', 'w': '#FFFFFF',
                # patched green tunic, rope belt
                'T': '#6E8A4A', 't': '#52703A', 'u': '#3E562C', 'c': '#C49A6C', 'L': '#B8925E'})
    pal['W'] = '#FFFFFF'
    side = side_head([(14, 12, "m")])
    back = back_head()
    slots = dict(A='#6E8A4A', a='#52703A', g='#F0C8A4', P='#F0C8A4', p='#D69E7C', B='#F0C8A4', N='#D69E7C')
    torso_front = [
        ".tTTTTTTt.",
        "tTTTTTTTTt",
        "TTtTTTTtTT",
        "TTtTccTtTT",     # a patch
        "TTtTccTtTT",
        "TTtTTTTtTT",
        "LLLLLLLLLL",
        "TTtTTTTtTT",
        "uuuuuuuuuu",
        ".ss....ss.",
    ]
    torso_side = [
        "..tTTTT...",
        ".tTTTTTT..",
        ".TTtTTTTTT",
        "TTtTTTTccT",
        "TTtTTTTccT",
        "TTtTTTTTTT",
        "LLLLLLLLLL",
        "TTtTTTTtTT",
        ".uuuuuuuuu",
        "..ssss....",
    ]
    torso_back = [
        ".tTTTTTTt.",
        "tTTTTTTTTt",
        "TtTTtTTtTT",
        "TTtTTtTTtT",
        "TtTTcctTTT",
        "TTtTcctTtT",
        "LLLLLLLLLL",
        "TTtTTtTTtT",
        "uuuuuuuuuu",
        ".ss....ss.",
    ]
    ch = _char('Pip', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=toy_guard, height=-2, boots=3)
    return _with_mouth(ch, [(9, 14, "oooooo")], [(14, 12, "l"), (13, 12, "w")])


def _hob():
    """Big and slow, bald, a grey beard in one long braid, burn-scarred forearms, a leather apron
    over a sleeveless wool shirt, a whittling knife always somewhere."""
    front = _sym([
        "............",   # 0
        "........oooo",   # 1
        "......oossss",   # 2
        ".....osSSsss",   # 3
        "....osssssss",   # 4
        "....osssssss",   # 5
        "...ohsssssss",   # 6
        "...ohsssssss",   # 7
        "...ohsbbbsss",   # 8
        "...ohsssssss",   # 9
        "...ohslllsss",   # 10 sleepy eyes
        "..okhsWEdsss",   # 11
        "..okhssssssn",   # 12
        "...oggggggmm",   # 13 grey beard
        "...ogGgggGgg",   # 14
        "....oggggGgg",   # 15
        ".....oogggGg",   # 16
        ".........ogG",   # 17 one long braid
        ".........oYY",   # 18 a brass ring
        "..........og",   # 19
        "...........o",   # 20
    ])
    pal = dict(SKIN, **EYES)
    pal.update({'s': '#C88A62', 'k': '#A06A48', 'n': '#A06A48', 'S': '#E8B08A', 'h': '#9AA2AE',
                'H': '#B8C0CA', 'j': '#6E7686', 'b': '#9AA2AE', 'g': '#B8C0CA', 'G': '#E6EAF0',
                'Y': '#D9A15A', 'E': '#5A4A3A', 'e': '#5A4A3A', 'm': '#8A9098',
                # leather apron, grey wool shirt (sleeveless)
                'T': '#5E6673', 't': '#474E59', 'u': '#3B4049', 'A': '#6E4C30', 'a': '#4A3222',
                'r': '#D9A15A'})
    pal['W'] = '#FFFFFF'
    side = side_head([(9, 11, "gggg"), (8, 12, "gggggg"), (9, 13, "gggg"), (10, 14, "gg"), (10, 15, "gY"),
                      (10, 16, "g")], remap=(0, 14, BALD))
    side = figure._edit_rows(side, [(1, 9, "hhh"), (1, 10, "hhhh")])
    back = back_head([(1, 9, "hhhhhhhhhhhhhh"), (1, 10, "hhhhhhhhhhhhhh")], remap=(0, 9, BALD))
    slots = dict(A='#C88A62', a='#A06A48', g='#C88A62', P='#4A4038', p='#33291F', B='#3A2A20', N='#22160F')
    torso_front = [
        ".TTTTTTTTTT.",
        "TTTaTTTTaTTT",     # apron straps
        "TTTAAAAAATTT",
        "TTTAAAAAATTT",
        "TTTAArAAATTT",     # a rivet
        "TTTAAAAAATTT",
        "aaaAAAAAAaaa",
        "TTAAAAAAAATT",
        "TTAAAAAAAATT",
        ".AA......AA.",
    ]
    torso_side = [
        "..TTTTT....",
        ".TTTTTTa...",
        ".TTTTTTAAA.",
        "TTTTTTAAAAA",
        "TTTTTTAArAA",
        "TTTTTTAAAAA",
        "aaaaaaaaaAA",
        "TTTTTTAAAAA",
        ".TTTTTAAAA.",
        "..TTTT.....",
    ]
    torso_back = [
        ".TTTTTTTTTT.",
        "TTtTTTTTTtTT",
        "TTTaTTTTaTTT",
        "TTTTaTTaTTTT",
        "TTTTTaaTTTTT",
        "TTTTTTTTTTTT",
        "aaaaaaaaaaaa",
        "TTtTTTTTTtTT",
        "TTTTTTTTTTTT",
        ".TT......TT.",
    ]
    ch = _char('Hob', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=whittle_knife, height=1, boots=4, torso_dx=1, fore='#D89A7A')
    return _with_mouth(ch, [(11, 13, "oo")], [(14, 12, "l")])


def _marlo():
    """Lanky and sunburnt: a wide straw hat stuck with glittering pins, a patchwork coat with too
    many pockets, a monocle he only uses to look at diamonds."""
    front = _sym([
        "........oooo",   # 0
        "......ooHHHH",   # 1
        ".....oHHpHHH",   # 2  glittering pins
        ".....ohHHHpH",   # 3
        ".....orrrrrr",   # 4  hat band
        "..ooohHHHHHH",   # 5
        ".oHHhHHpHHHH",   # 6
        "..ooojjjjjjj",   # 7
        "....oassssss",   # 8  sandy hair
        "....oasbbsss",   # 9
        "....oaslllss",   # 10
        "...okasWEdss",   # 11
        "...okxxsssss",   # 12 sunburnt
        "....ossssmmm",   # 13
        ".....oksssss",   # 14
        "......okkkkk",   # 15
        ".......ooooo",   # 16
    ], [(13, 10, "MMM"), (12, 11, "M"), (16, 11, "M"), (13, 12, "MMM"), (16, 13, "M"), (17, 14, "M")])
    pal = dict(SKIN, **EYES)
    pal.update({'s': '#E0A47C', 'k': '#C07E58', 'x': '#F07A64', 'H': '#E8CC86', 'h': '#C8A460',
                'j': '#8A6A3A', 'p': '#7FE0F0', 'r': '#C46A3A', 'a': '#D8B070', 'b': '#A8844A',
                'M': '#E8B04B', 'E': '#5A8AA8', 'e': '#5A8AA8', 'm': '#9A4A3A',
                # patchwork coat: blue with orange and green patches, pockets
                'T': '#5A6E8C', 't': '#46587A', 'u': '#34425E', 'O': '#C46A3A', 'G': '#6FAF5A',
                'q': '#2E3A52', 'K': '#E8DCC0'})
    pal['W'] = '#FFFFFF'
    side = side_head([(0, 5, "jjjjjjjjjjjjjjjjj"), (3, 4, "rrrrrrrrrrr"), (6, 2, "p"), (9, 1, "p"),
                      (14, 9, "MM"), (14, 11, "M"), (12, 11, "x")],
                     remap=(6, 14, {'H': 'a', 'h': 'a', 'j': 'j'}))
    back = back_head([(0, 5, "jjjjjjjjjjjjjjjj"), (3, 4, "rrrrrrrrrr"), (5, 1, "p"), (10, 2, "p")],
                     remap=(6, 14, {'H': 'a', 'h': 'a', 'j': 'j'}))
    slots = dict(A='#5A6E8C', a='#46587A', g='#E0A47C', P='#7A6A50', p='#5A4C38', B='#6E4C30', N='#4A3222')
    torso_front = [
        ".tTKKKKTt.",
        "tTTtKKtTTt",
        "TOOtTTtTGG",     # patches
        "TOOtTTtTGG",
        "TqqtTTtqqT",     # too many pockets
        "TTTtTTtTTT",
        "TqqtTTtqqT",
        "TGGtTTtOOT",
        "TTTtTTtTTT",
        ".TT....TT.",
    ]
    torso_side = [
        "..tTTTT...",
        ".tTTTTTTK.",
        ".TTOOTTtTT",
        "TTTOOTTtTT",
        "TTqqTTTtqq",
        "TTTTTGGtTT",
        "TTqqTGGtqq",
        "TTTTTTTtTT",
        ".TTTTTTtTT",
        "..TTTT....",
    ]
    torso_back = [
        ".tTTTTTTt.",
        "tTTTTTTTTt",
        "TTGGTTTTTT",
        "TTGGTTOOTT",
        "TTTTTTOOTT",
        "TTTTTTTTTT",
        "TOOTTTTTGT",
        "TOOTTTTTGT",
        "TTTTTTTTTT",
        ".TT....TT.",
    ]
    ch = _char('Marlo', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=empty_hand, height=3, boots=3)
    return _with_mouth(ch, [(10, 13, "oooo")], [(14, 12, "l")])


def _elise():
    """(Memory) Aldric's wife, about 28: freckles, auburn hair in a loose braid over her shoulder,
    a simple green wool dress, a work apron, and the red scarf, new and bright, wrapped once."""
    front = _sym([
        "........oooo",   # 0
        "......ooHHHh",   # 1
        ".....oHHhHHh",   # 2
        "....ohHhhhHh",   # 3
        "....ohhhhhhh",   # 4
        "...ohhHhhhhh",   # 5
        "...ohhhhhhss",   # 6
        "...ohhhsssss",   # 7
        "...ohhsbbsss",   # 8
        "...ohsssssss",   # 9
        "...ohslllsss",   # 10
        "..okhsWEdsss",   # 11
        "..okhsfxfsss",   # 12 freckles
        "...ohssssssm",   # 13
        "....okssssmm",   # 14
        ".....okkkkkk",   # 15
        "......oooooo",   # 16
    ], [(17, 12, "ho"), (17, 13, "Hho"), (17, 14, "hjo"), (17, 15, "Hho"), (17, 16, "hjo"),     # braid
        (17, 17, "Rho"), (18, 18, "oo")])
    pal = dict(SKIN, **EYES)
    pal.update({'H': '#B0623A', 'h': '#8A4A2A', 'j': '#5E2E1A', 'b': '#6E3A22', 'f': '#C07A50',
                'E': '#4A7A5A', 'e': '#4A7A5A', 'm': '#B05050', 'R': '#C23A3A',
                # the red scarf, green wool dress, apron
                'S': '#D84A44', 'Z': '#A82E30', 'T': '#557043', 't': '#40582F', 'u': '#2F4222',
                'A': '#E8DCC0', 'a': '#C8BC9C'})
    pal['W'] = '#FFFFFF'
    side = side_head([(0, 12, "hHj"), (0, 13, "Hhj"), (0, 14, "hHj"), (1, 15, "hR"), (11, 11, "f"),
                      (14, 12, "m")])
    back = back_head([(6, 12, "hHhj"), (6, 13, "Hhjh"), (6, 14, "hHhj"), (7, 15, "Hhj"), (7, 16, "hRj")])
    slots = dict(A='#557043', a='#40582F', g='#F0C8A4', P='#40582F', p='#2F4222', B='#6E4C30', N='#4A3222')
    torso_front = [
        "SZSSZSSZSS",     # the red scarf, wrapped once
        "ZSSZSSZSSZ",
        "TTTSZTTTTT",
        "TTAAAAAATT",     # the apron
        "TTAAAAAATT",
        "TTAAAAAATT",
        "TtAaaaaAtT",
        "TTAAAAAATT",
        "TTAAAAAATT",
        "TTTTTTTTTT",
    ]
    torso_side = [
        "..SZSSZ...",
        ".ZSSZSSZ..",
        ".TTTSZTTAA",
        "TTtTSZTTAA",
        "TTtTTTTTAA",
        "TTtTTTTTAA",
        "TtTTTTTTaA",
        "TTtTTTTTAA",
        "TTtTTTTTAA",
        "TTTTTTTTTT",
    ]
    torso_back = [
        "SZSSZSSZSS",
        "ZSSZSSZSSZ",
        "TTSZTTTTtT",     # the scarf's tail
        "TTSZTTtTTT",
        "TTtTTTTtTT",
        "TTtTTTTtTT",
        "TaaaaaaaaT",
        "TTtTTTTtTT",
        "TTtTTTTtTT",
        "TTTTTTTTTT",
    ]
    ch = _char('Elise', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=empty_hand, height=1, boots=3, extras=skirt(('#557043', '#40582F', '#2F4222')))
    return _with_mouth(ch, [(10, 14, "oooo")], [(14, 12, "l")])


def _king():
    """(Memory) The King of Aurel: tall, thin, sharp-nosed and cold. A heavy gold crown, an
    ermine-trimmed cloak of human gold, rings on every finger. Never looks at anyone."""
    front = _sym([
        ".....o..o..o",   # 0  crown points
        "....oYooYooY",   # 1
        "....oYYYYYYY",   # 2
        "....oyRyyByy",   # 3  gems
        "...ohhhhhhhh",   # 4
        "...ohhhhhhhs",   # 5
        "...ohhssssss",   # 6
        "...ohsssssss",   # 7
        "...ohbbsssss",   # 8  sloped brows
        "...ohssbbsss",   # 9
        "...ohskkksss",   # 10 heavy lids
        "..okhsWEdssn",   # 11 cold eyes, a long nose
        "..okhssssssn",   # 12
        "...ohsssssss",   # 13
        "....okssssmm",   # 14 a thin mouth
        ".....okkkkkk",   # 15
        "......oooooo",   # 16
    ])
    pal = dict(SKIN, **EYES)
    pal.update({'s': '#EAD2BC', 'k': '#C8A890', 'n': '#C8A890', 'Y': '#E8B04B', 'y': '#B8742A',
                'R': '#D23A3A', 'B': '#4A7AD0', 'h': '#6E6A74', 'H': '#8E8A94', 'j': '#4A4652',
                'b': '#4A4652', 'E': '#6E8AA8', 'e': '#6E8AA8', 'm': '#9A6A6A',
                # gold cloak, ermine, deep red under-robe
                'C': '#E8B04B', 'c': '#B8742A', 'F': '#F6F2EA', 'K': '#2B2230', 'T': '#9C2A2A',
                't': '#6E1E1E', 'u': '#4A1414', 'g': '#E8C860'})
    pal['W'] = '#FFFFFF'
    side = side_head([(5, 0, "o.o.o"), (4, 1, "YYYYYYY"), (4, 2, "yRyyBy"), (8, 10, "kk"), (15, 10, "n"),
                      (15, 11, "n")])
    back = back_head([(4, 0, "o..o..o"), (3, 1, "YYYYYYYYYY"), (3, 2, "yyRyyByyyy")])
    slots = dict(A='#E8B04B', a='#B8742A', g='#EAD2BC', P='#4A1414', p='#2E0C0C', B='#5A3A24', N='#3A2418')
    torso_front = [
        "FKFFFFFFKF",     # ermine collar
        "FFKFFFFKFF",
        "CFFTTTTFFC",
        "CFKTggTKFC",     # a gold clasp; ermine down the front
        "CFFTTTTFFC",
        "CFKTTTTKFC",
        "CFFTggTFFC",
        "CFKTTTTKFC",
        "CFFTTTTFFC",
        "CCCTTTTCCC",
    ]
    torso_side = [
        "..FKFFF...",
        ".FFKFFFF..",
        "CCCCCFFTTT",
        "CCCCCFKTTT",
        "CCCCCFFTgT",
        "CCcCCFKTTT",
        "CCCCCFFTTT",
        "CCcCCFKTTT",
        "CCCCCFFTTT",
        "CCCCCCCTTT",
    ]
    torso_back = [
        "FKFFFFFFKF",
        "FFKFFFFKFF",
        "CCCCCCCCCC",
        "CCcCCCCcCC",
        "CCCCCCCCCC",
        "CCcCCCCcCC",
        "CCCCCCCCCC",
        "CCcCCCCcCC",
        "CCCCCCCCCC",
        "CCCCCCCCCC",
    ]
    ch = _char('King', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=empty_hand, height=3, boots=3,
               extras=skirt(('#E8B04B', '#B8742A', '#F6F2EA'), hem_dots='#2B2230', x0=6, x1=17))
    return _with_mouth(ch, [(11, 14, "oo")], [(14, 12, "l")])


MAE, HOLLIS, HENDERSON, JUNE, RUSK, TOM, PIP, HOB, MARLO, ELISE, KING = (
    _mae(), _hollis(), _henderson(), _june(), _rusk(), _tom(), _pip(), _hob(), _marlo(), _elise(), _king())
PEOPLE = [MAE, HOLLIS, HENDERSON, JUNE, RUSK, TOM, PIP, HOB, MARLO, ELISE, KING]
