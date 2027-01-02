"""The beastkin of Mossback Hills who have no part in the story: they fill its camp, as wickfolk.py fills Wickhaven's streets. Each is put together from the drawn parts of
regions/mossback.py: the head of their folk, somebody's cut of clothes, and a fur and colours that nobody else has."""
import copy

from cast import npc
from cast.companions import _edit, _sym
from cast.npc import _with_mouth, empty_hand, skirt
from cast.regions import mossback as M
from hero import figure

FUR = {'grey': M.GREY_WOLF, 'brown': M.BROWN_WOLF, 'red': M.RED_FOX, 'bear': M.BROWN_BEAR,
       'black': dict(H='#74728A', h='#524F66', j='#37344A', i='#B88C96', s='#7E7C94', k='#54516A', M='#B8B8C8', b='#37344A'),
       'sand': dict(H='#DCBE90', h='#B59264', j='#8A6C48', i='#E4B4A4', s='#E0C49E', k='#B69468', M='#F6ECD6', b='#8A6C48'),
       'white': dict(H='#ECECF0', h='#C4C8D4', j='#949CB0', i='#E4BCBC', s='#F0F0F4', k='#C6CAD6', M='#FFFFFF', b='#949CB0'),
       'silver': dict(H='#9496A6', h='#6A6C82', j='#2E2C3C', i='#DCBCBC', s='#8C8EA2', k='#62647A', M='#F2F2F6', b='#4C4E62'),
       'cream': dict(H='#F2CC96', h='#CC9C60', j='#6E4A34', i='#F6D0BC', s='#EEC486', k='#BC8C54', M='#FFF8EA', b='#A47444'),
       'dark': dict(H='#8A6454', h='#66483E', j='#44302C', i='#AC7C6C', s='#7C584A', k='#563C34', M='#C09A82', b='#44302C'),
       'honey': dict(H='#D6A868', h='#AE8248', j='#80592E', i='#EAC498', s='#CEA062', k='#9C7642', M='#F2E0B8', b='#80592E')}
SHELL = {'olive': dict(H='#9A8A5A', h='#7A6C44', k='#5A4E30', S='#C4C08A', x='#6E6040', L='#6E6040', s='#6E6040', b='#5A4E30'),
         'moss': dict(H='#93A468', h='#748450', k='#55623A', S='#C2CE92', x='#667644', L='#667644', s='#667644', b='#55623A'),
         'clay': dict(H='#B48E66', h='#92704E', k='#6C5038', S='#DCC29A', x='#82644A', L='#82644A', s='#82644A', b='#6C5038')}
WOLF, FOX, BEAR = (_sym(M.WOLF_FRONT), M.WOLF_SIDE, M.WOLF_BACK), (_sym(M.FOX_FRONT), M.FOX_SIDE, M.FOX_BACK), (_sym(M.BEAR_FRONT), M.BEAR_SIDE, M.BEAR_BACK)
BRAIDS = (M.WOLF.head_front, M.WOLF.head_side, M.WOLF.head_back)
LASHES = lambda front: _edit(front, [(6, 10, 'lll'), (15, 10, 'lll')])                       # hers
BIG_EYES = (M.KIT.head_front, M.FOX_SIDE, M.FOX_BACK)
CAP = (M.ELDER.head_front, M.ELDER.head_side, M.ELDER.head_back)

# ---- three more folks: the hares of the turf row, the badgers who lay the stones, the otters of the river ("Add a few more NPCs for Mossback so it looks less empty comparing to Wickhaven", the user, 2027-01-02)
FUR.update(
    hare=dict(H='#C8A47C', h='#A37E58', j='#6E5038', i='#EEB8AC', s='#D2B08A', k='#A98462', M='#F8EEDC', b='#8A6848'),
    snow=dict(H='#F2F0EC', h='#CCC8CC', j='#8E8A9A', i='#F2BCBC', s='#F4F2EE', k='#CECACE', M='#FFFFFF', b='#A8A4B0'),
    dusk=dict(H='#9C8C96', h='#766A7A', j='#4E4658', i='#E0AEB0', s='#A8989E', k='#7E7082', M='#EEE6EA', b='#5E5468'),
    brock=dict(H='#9A98A2', h='#74727E', j='#4C4A58', i='#D0A4A4', s='#48424E', k='#332E3A', M='#F4F0E6', b='#332E3A'),
    sett=dict(H='#A89484', h='#82705E', j='#56483E', i='#D8AC9C', s='#54423C', k='#3A2C2A', M='#F6EEDC', b='#3A2C2A'),
    river=dict(H='#A0724C', h='#7C5436', j='#533826', i='#C8907C', s='#A87A54', k='#7E583C', M='#EED8B4', b='#533826'),
    reed=dict(H='#8A7464', h='#68564A', j='#463A34', i='#BC9488', s='#927C6A', k='#6A584C', M='#E8DCC8', b='#463A34'))
HARE = (_sym(M._check([
    "............",   # 0  (the ears stand up behind the head: `ears`)
    "............",
    "............",
    "............",
    ".....ooooooo",   # 4
    "...ooHHHHHHH",
    "...oHHHHHhHH",   # 6
    "..ohHHHHHHHH",
    "..ohhHHsssss",   # 8
    "..ohssbsssss",
    "..ohsslllsss",   # 10
    "..ohssWEdsss",
    ".oMhssWEdsss",   # 12 great eyes
    ".oMMMsssssss",   # 13 round cheeks
    ".oMMMMsMMMnn",
    "..oMMMMMMMMm",   # 15
    "...ooMMMMMWW",   # 16 two teeth
    ".....ooooooo",
], 12)), M._check([
    "....................",
    "....................",
    "....hhhhhh..........",
    "..hhHHHHHHhh........",
    ".hhHHHHhhhsss.......",
    ".hhHhhhhssssss......",
    "hhhhhhhssssssss.....",
    "hhhhhhsssssbbss.....",
    "hhhhhsssssssssss....",
    "hhhhkssssssllls.....",
    "hhhhkssssssdWdsMM...",
    "hhhhkssssssEEdsMMMn.",
    "hhhkMMsssssssMMMMMn.",
    "hhkkMMMMssssMMMMmm..",
    ".hhkMMMMMsssMMMW....",
    "..hh.kkkkkkkkk......",
], 20), M._mirror(M._check([
    "........",
    "........",
    "...hhhhh",
    "..hHHhhh",
    ".hHHhhhh",
    ".hHhhhhh",
    "hhhhhhHh",
    "hhhhhhhh",
    "hhHhhhhh",
    "hhhhhhhh",
    "khhhhhhh",
    ".khhhhhh",
    "..kkhhhh",
    "....kkkk",
], 8)))
BADGER = (_sym(M._check([
    "............",   # 0
    "..ooo.......",
    ".oMMMo......",   # 2  ears with white rims
    ".osiiso.oooo",
    ".osiisooMMMM",   # 4  a white crown
    "..osssssMMMM",
    "..oMssssMMMM",   # 6  a dark stripe over each eye
    ".oMMssssMMMM",
    ".oMMssssMMMM",   # 8
    ".oMMssssMMMM",
    ".oMMslllsMMM",   # 10
    ".oMMsWEdsMMM",
    ".oMMMssssMMM",   # 12
    ".oHMMMssMMMM",
    ".oHHMMMMMMnn",   # 14
    "..oHMMMMMMMm",
    "..oHHMMMMmMM",   # 16
    "...oHHMMMMMM",
    "....oooooooo",   # 18
], 12)), M._check([
    "....MM..............",
    "...siis.............",
    "...siisMMM..........",
    "..HssssMMMMMM.......",
    ".HHsssMMMMMMMM......",
    "HHHssssMMMMMMMM.....",
    "HHHsssssMMMMMMMMM...",
    "HHHMssssssMMMMMMM...",
    "hHHMMssssssssMMMM...",
    "hhHMMMssssslllssMM..",
    "hhhMMMMsssssWdsssMM.",
    "hhhMMMMMssssEdsssssn",
    "hhhkMMMMMMMsssMMMMnn",
    ".hhkkMMMMMMMMMMMMm..",
    "..hhkkMMMMMMMmm.....",
    "....kkkkkkkkk.......",
], 20), M._mirror(M._check([
    "........",
    ".MM.....",
    "sMssssMM",
    "sssssMMM",
    "HHssssMM",
    "HHHsssMM",
    "HHHHsssM",
    "hHHHHssH",
    "hhHHHHHH",
    "khhHHHHH",
    "khhhhHHH",
    ".khhhhhh",
    "..kkhhhh",
    "....kkkk",
], 8)))
OTTER = (_sym(M._check([
    "............",   # 0
    "............",
    "............",
    "......oooooo",   # 3  a flat, sleek crown
    "....ooHHHHHH",
    "...oHHHHhHHH",
    ".ooHHHHHHHHH",   # 6  small ears, low at the sides
    "oHihHHHHHHHH",
    "oHihHsssssss",   # 8
    ".oohssssssss",
    "..ohsslllsss",   # 10
    "..ohssWEdsss",
    "..ohssssssss",   # 12
    ".oohsMMMMMnn",   # 13 a broad nose
    "o.oMMMMMMMnn",   # 14 whiskers
    ".ooMMMMMMMMm",
    "o.ooMMMMMmMM",   # 16
    "....oooooooo",
], 12)), M._check([
    "....................",
    "....................",
    "....hhhhhh..........",
    "..hhHHHHHHhh........",
    ".hhHHHHhhhsss.......",
    ".hhHhhhhhsssss......",
    "hhhhhhhhssssssss....",
    "hhiihhhssssssssss...",
    "hHiihhsssssssssss...",
    "hhhhhkssssslllsss...",
    "hhhhkksssssdWdssMM..",
    "hhhhkksssssEEdsMMMnn",
    "hhhkkkMMsssssMMMMMnn",
    ".hhkkMMMMMMMMMMMMm..",
    "..hkkMMMMMMMMMmm....",
    "....kkkkkkkk........",
], 20), M._mirror(M._check([
    "........",
    "........",
    "...hhhhh",
    "..hHHhhh",
    ".hHhhhhh",
    "hhhhhhhh",
    "HihhhhHh",
    "Hihhhhhh",
    "hhhhhhhh",
    "khhhhhhh",
    "khhhhhhh",
    ".khhhhhh",
    "..kkhhhh",
    "....kkkk",
], 8)))


def ears(fur, flop=False, also=None):
    """A hare's ears: as long as its head. They stand behind it, lean apart, lag a little as it hops along; `flop`: one tip has fallen over."""
    c_ = FUR[fur]

    def extra(ch, c, view, ox, oy, p):
        if also:
            also(ch, c, view, ox, oy, p)
        lag = (0, 0, 1, 1)[(p.wave or 0) % 4]
        if view == 'side':
            for x0, near in ((11, False), (8, True)):                                    # the far one first
                cells = {}
                for k in range(15):
                    x = ox + x0 - k * 0.34 - (lag if k > 9 else 0)
                    w = 1 if k in (0, 14) else 2 if k > 11 else 3
                    for i in range(w):
                        col = c_['i'] if near and i == 1 and 2 < k < 12 else c_['H'] if i < 2 and near else c_['h']
                        cells[(round(x) + i, oy + 6 - k)] = col
                c.part(cells)
            return
        for s in (-1, 1):
            cells = {}
            for k in range(15):
                bent = flop and s > 0 and k > 9
                x = 11.5 + s * (4.6 + k * 0.16 + (lag if k > 10 else 0)) + (s * (k - 9) * 0.9 if bent else 0)
                y = oy + 7 - (k if not bent else 9 - (k - 9) * 0.25)
                w = 1 if k in (0, 14) else 1.5
                for i in (-1, 0, 1):
                    if abs(i) <= w:
                        inner = view == 'down' and i == 0 and 1 < k < 12
                        cells[(ox + round(x + i), round(y))] = c_['i'] if inner else c_['H'] if i <= 0 else c_['h']
            c.part(cells)
    return extra


# ---- what they have in their hands
@npc.pole(15)
def lantern_pole(ch, c, hand, d, n):
    """The night watch's lantern of hide, on a pole: it swings as he walks."""
    hand = (hand[0] + npc._out(ch), hand[1])
    c.part(npc._upright(hand, 6, 15, '#C48C46', '#7E4E2C'))
    hx, ty, sway = hand[0], hand[1] - 15, (0, 1, 1, 0)[(ch.pose.wave or 0) % 4]
    c.part({(hx + i, ty): '#C48C46' for i in range(1, 5)})
    c.part(figure._grid([".k.", "kYk", "YWY", "YWY", "kyk"], {'k': '#5C3628', 'Y': '#FFC860', 'W': '#FFF6D0', 'y': '#E0963A'}, hx + 3 + sway, ty + 1))


@npc.pole(12)
def broom(ch, c, hand, d, n):
    """A broom of birch twigs, its brush on the ground."""
    hand = (hand[0] + npc._out(ch), hand[1])
    c.part(npc._upright(hand, 4, 12, '#C48C46', '#7E4E2C'))
    hx, hy = hand
    c.part({(hx + i, hy + 5 + j): ('#E0B44E', '#A8742C')[(i + j) % 2] for j in range(5) for i in range(-1 - (j > 1), 2 + (j > 1))})


def rod(ch, c, hand, d, n):
    """A fishing rod of hazel, held low and far out, and its float on the water."""
    hx, hy = hand
    side = getattr(ch, 'view', '') not in ('down', 'up')
    at = [(hx + round(k * 0.92), hy + 1 - round(k * 0.46)) if side else (hx + round(k * 0.34), hy + 2 - k) for k in range(-2, 17 if side else 15)]
    c.part({q: '#C48C46' if k % 4 else '#7E4E2C' for k, q in enumerate(at)})
    tx, ty = at[-1]
    low = 17 if side else 22
    c.raw({(tx + 1, ty + k): '#E8E4D8' for k in range(1, low) if k % 5})
    c.part({(tx + 1, ty + low): '#D0463C', (tx + 1, ty + low + 1): '#F6F0E0'})


def mallet(ch, c, hand, d, n):
    """The mason's mallet."""
    hx, hy = hand
    c.part({(hx, hy + k): '#A07850' for k in range(-4, 3)})
    c.part({(hx + i, hy - 7 + j): ('#D8AE78', '#B4864E', '#8A5A34')[j if i < 2 else 2] for i in range(-2, 3) for j in range(3)})


def hand_drum(ch, c, view, hand, p):
    """A drum of hide on a hoop, for whoever sits at the fire."""
    hx, hy = hand
    beat = (p.wave or 0) % 2
    c.part(figure._grid([".ooo.", "oWWWo", "oWRWo", "oWWwo", ".ooo."], {'o': '#8A5A34', 'W': '#F4E8CC' if beat else '#E8DCC0', 'w': '#CDBE9C', 'R': '#C2503A'}, hx - 2, hy - 3))


def _bag(rows, pal):
    def item(ch, c, view, hand, p):
        c.part(figure._grid(rows, pal, hand[0] - 2, hand[1] - 2))
    return item


WOOL = _bag([".R.T.", "RrTtY", "gGgGg", "GgGgG", ".gGg."], {'R': '#C2503A', 'r': '#8E3A2E', 'T': '#5F9A94', 't': '#3E706E', 'Y': '#E8B84C', 'g': '#B89A58', 'G': '#D8BC78'})
CAPS = _bag([".R.R.", "RwRRw", "gGgGg", "GgGgG", ".gGg."], {'R': '#C8483C', 'w': '#F6EEDC', 'g': '#B89A58', 'G': '#D8BC78'})
ROOTS = _bag(["l.l.l", "OlOlO", "gOgOg", "GgGgG", ".gGg."], {'l': '#6A9A48', 'O': '#E8863A', 'g': '#B89A58', 'G': '#D8BC78'})
WOODS = _bag(["BbBbB", "bBbBb", ".EBBE", "bBbBb"], {'B': '#A8682E', 'b': '#7E4A24', 'E': '#ECB668'})
FISH = _bag(["..k..", ".SkS.", ".SsS.", ".s.s.", ".S.S."], {'k': '#7A5434', 'S': '#A8BCD0', 's': '#6E86A4'})


def _dark(c, k):
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02x%02x%02x' % (int(r * k), int(g * k), min(255, int(b * (k + 0.06))))


def kin(name, folk, cut, head, fur, cloth, second='#e8dcc0', band='#e07a3a', eyes='#5a4a2a', height=0, hold=None, legs='#6a5440', size=0.85, arm=None, flop=False):
    """`folk`: wolf, fox, bear, tortoise, hare, badger or otter; `cut`: whose clothes; `cloth`: their colour; `second`: scarf, shawl or shirt; `band`: the sash or the cord, hearth-orange with most of them."""
    ch = copy.copy(cut)
    ch.name, ch.height, ch.weapon, ch._offhand, ch.fore = name, height, hold or empty_hand, arm, None                # (`arm`: what hangs on the other arm)
    c = SHELL[fur] if folk == 'tortoise' else FUR[fur]
    pal = {**cut.pal, **c, 'n': '#2B2230', 'E': eyes, 'e': eyes, 'l': '#2B2230', 'm': c.get('k', '#4a3a44')}
    pal.update(T=cloth, t=_dark(cloth, 0.78), u=_dark(cloth, 0.58), O=band, r=_dark(band, 0.8), G=second, g=_dark(second, 0.76), B='#E8DCC0', Q=band, q=second, K=_dark(second, 0.9), R=band, Z=_dark(band, 0.76),
               C=second, c=_dark(second, 0.86), F=c.get('M', '#E8DCC0'), f=c['h'], Y=second, y=_dark(second, 0.7))
    sleeve = cloth if cut in (M.KIT, M.ELDER) else second if cut is M.BEAR else c.get('s' if folk != 'tortoise' else 'H')
    ch.slots = {**cut.slots, 'A': sleeve, 'a': _dark(sleeve, 0.78), 'g': c['j'] if folk == 'fox' else c['k'] if folk != 'tortoise' else c['H'], 'P': legs, 'p': _dark(legs, 0.76)}
    if cut is M.BEAR:
        ch.slots.update(P=cloth, p=_dark(cloth, 0.72))
    if folk == 'tortoise':                                                       # (their letters: a cap with a pom, heavy lids)
        pal.update(P='#F0E6CC', R=band, r=_dark(band, 0.78), d='#2B2230', E='#2B2230', e='#2B2230', c='#E6E8DC', W='#FFFFFF', w='#FFFFFF', m='#4A3E28', l='#4A3E28', Y='#E8DCC0')
        ch.slots.update(P=c['h'], p=c['k'], B=c['h'], N=c['k'])
    elif cut is M.KIT:
        pal['P'] = second                                                        # the patch on the tunic
    if folk == 'hare':
        pal['n'] = '#C06A6C'
    ch.pal = pal
    ch.head_front, ch.head_side, ch.head_back = head
    ch.extras = skirt((cloth, _dark(cloth, 0.78), _dark(cloth, 0.58)), hem_dots=band) if cut is M.WOLF else None
    if cut is M.WOLF:
        ch.slots.update(P=_dark(cloth, 0.78), p=_dark(cloth, 0.58))
    if folk == 'hare':
        ch.extras = ears(fur, flop, ch.extras)
    ch.back_item = M.small_shell if folk == 'tortoise' else M.stub_tail((c['M'], c['M'], c['h'])) if folk == 'hare' else M.stub_tail((c['H'], c['h'], c['k'])) if folk in ('bear', 'badger') else M.tail((c['h'], c['j'], c['j']), size=0.62) if folk == 'otter' else M.tail((c['s'], c['k'], c['M'] if folk == 'fox' else c['j']), size=size, curl=2 * (folk == 'fox'), front=folk == 'fox')
    mouths = {'wolf': ([(10, 15, 'mmmm')], [(15, 13, 'mmmm')]), 'fox': ([(10, 15, 'mmmm')], [(14, 13, 'mmm')]), 'bear': ([(10, 16, 'mmmm')], [(16, 12, 'mm')]), 'tortoise': ([(10, 15, 'mmmm')], [(14, 10, 'm')]),
              'hare': ([(10, 15, 'mmmm')], [(14, 13, 'mmm')]), 'badger': ([(10, 16, 'mmmm')], [(13, 13, 'mmmm')]), 'otter': ([(10, 16, 'mmmm')], [(13, 13, 'mmmm')])}[folk]
    return _with_mouth(ch, *mouths)


J, D, V, T, S, O = M.SCOUT, M.WOLF, M.TRADER, M.KIT, M.ELDER, M.BEAR             # jerkin, dress, vest, tunic, shawl, overalls
PEOPLE = [
    kin('Bracken', 'wolf', J, WOLF, 'black', '#7a5a44', '#a8a060', eyes='#d8a040', height=2, hold=M.ash_spear),            # the guards at the border
    kin('Senna', 'wolf', J, WOLF, 'sand', '#6a7a4e', '#c8b080', eyes='#4a7a5a', height=2, hold=M.ash_spear),
    kin('Rowan', 'wolf', J, WOLF, 'grey', '#8a4a44', '#c0b084', eyes='#d8a040', height=2, hold=M.ash_spear),               # and the one at the western gate
    kin('Nettle', 'wolf', D, (LASHES(BRAIDS[0]),) + BRAIDS[1:], 'grey', '#a8583a', '#efe2c4', '#f0b050', eyes='#4a6a9a', height=1),     # she weaves the felt
    kin('Tarn', 'wolf', S, WOLF, 'white', '#7e6a50', '#8a9a5a', eyes='#5a7a9a', hold=M.walking_stick),                      # the oldest wolf
    kin('Sorrel', 'fox', D, (LASHES(FOX[0]),) + FOX[1:], 'red', '#5f8050', '#f0e2c0', eyes='#3e7a3a'),                       # has seven kits
    kin('Juniper', 'fox', V, FOX, 'silver', '#a04a48', '#efe2c4', eyes='#c88a2a'),                                          # cooks for everybody
    kin('Dart', 'fox', T, BIG_EYES, 'red', '#6f92c0', '#f0cf7a', eyes='#3e7a3a', height=-4),                                 # kits
    kin('Wink', 'fox', T, BIG_EYES, 'cream', '#d8a03a', '#7a9a5a', eyes='#5a3a2a', height=-3),
    kin('Burr', 'bear', O, BEAR, 'honey', '#6f8a4a', '#f0e6cc', '#f0c050', eyes='#2b2230', height=3),                        # keeps the bees
    kin('Hazel', 'bear', D, (LASHES(BEAR[0]),) + BEAR[1:], 'bear', '#4f7a78', '#efe2c4', eyes='#2b2230', height=2),
    kin('Bumble', 'bear', T, BEAR, 'dark', '#c05a48', '#f0cf7a', eyes='#2b2230', height=-5),                                 # a cub
    kin('Mallow', 'tortoise', S, CAP, 'moss', '#a87448', '#c8b87a', '#5f8c8e', height=-1),                                   # the tortoise-folk by the lake
    kin('Pebble', 'tortoise', S, CAP, 'clay', '#6a8a5a', '#d8c88c', '#e8b04b', height=-5),
    kin('Fennel', 'tortoise', S, CAP, 'olive', '#8a5a48', '#9aa070', '#6e7a9a', hold=M.walking_stick),
    kin('Garrow', 'wolf', V, WOLF, 'brown', '#5a5a6a', '#c8a070', eyes='#d8a040', height=3),                                 # he sets the posts
    # the hares of the turf row
    kin('Clover', 'hare', D, (LASHES(HARE[0]),) + HARE[1:], 'hare', '#6f8fb0', '#f0e6cc', '#f0c050', eyes='#5a3a2a'),        # she hangs out everybody's washing
    kin('Thistle', 'hare', V, HARE, 'dusk', '#6a7f4e', '#efe2c4', eyes='#4a6a3a', height=1, arm=ROOTS, flop=True),          # roots, at the market
    kin('Skip', 'hare', T, HARE, 'snow', '#c8603e', '#f0cf7a', eyes='#4a6a9a', height=-4, flop=True),                       # two of her five
    kin('Fern', 'hare', T, (LASHES(HARE[0]),) + HARE[1:], 'hare', '#7aa05a', '#f0e0b0', eyes='#4a3a2a', height=-5),
    # badgers: they lay the stones, and they stack the wood
    kin('Brock', 'badger', O, BADGER, 'brock', '#5f6a86', '#d8c8a0', eyes='#c8923a', height=1, hold=mallet),
    kin('Willa', 'badger', D, (LASHES(BADGER[0]),) + BADGER[1:], 'sett', '#8a5a78', '#f0e2c0', eyes='#b8823a', arm=CAPS),   # mushrooms, at the market
    kin('Tibb', 'badger', O, BADGER, 'sett', '#7a6a42', '#c8a088', eyes='#c8923a', height=-1, arm=WOODS),
    # otters, where the river is
    kin('Otto', 'otter', V, OTTER, 'river', '#4f7a88', '#efe2c4', '#e8b04b', eyes='#3a2a22', height=1, hold=rod),
    kin('Minnow', 'otter', T, OTTER, 'reed', '#d8a84a', '#6f9ab0', eyes='#3a2a22', height=-4, arm=FISH),
    # and more of those that were there
    kin('Ulric', 'wolf', V, WOLF, 'brown', '#8a4f3a', '#e0c898', '#e8b04b', eyes='#d8a040', height=3, arm=hand_drum),       # he drums at the fire
    kin('Lark', 'wolf', D, (LASHES(BRAIDS[0]),) + BRAIDS[1:], 'sand', '#5f6fa0', '#f0e6cc', '#f0c050', eyes='#4a7a5a'),     # and she sings
    kin('Orsa', 'bear', D, (LASHES(BEAR[0]),) + BEAR[1:], 'honey', '#a04a52', '#f0e2c4', '#f0c050', eyes='#2b2230', height=3, arm=WOOL),    # wool, at the market
    kin('Maple', 'bear', T, (LASHES(BEAR[0]),) + BEAR[1:], 'honey', '#6f8fa8', '#f0cf7a', eyes='#2b2230', height=-5),       # a cub
    kin('Russet', 'fox', V, FOX, 'cream', '#4f7a5a', '#efe2c4', '#e07a3a', eyes='#5a3a2a', height=1),                       # makes the kites
    kin('Vesper', 'fox', J, (LASHES(FOX[0]),) + FOX[1:], 'silver', '#4a4f72', '#c8b080', eyes='#e8b04b', height=1, hold=lantern_pole),      # the night watch
    kin('Basil', 'tortoise', S, CAP, 'clay', '#5f7a6a', '#d8b878', '#a85a4a', height=-1),
]
