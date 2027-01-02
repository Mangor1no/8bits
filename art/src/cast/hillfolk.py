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


def _dark(c, k):
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02x%02x%02x' % (int(r * k), int(g * k), min(255, int(b * (k + 0.06))))


def kin(name, folk, cut, head, fur, cloth, second='#e8dcc0', band='#e07a3a', eyes='#5a4a2a', height=0, hold=None, legs='#6a5440', size=0.85):
    """`folk`: wolf, fox, bear or tortoise; `cut`: whose clothes; `cloth`: their colour; `second`: scarf, shawl or shirt; `band`: the sash or the cord, hearth-orange with most of them."""
    ch = copy.copy(cut)
    ch.name, ch.height, ch.weapon, ch._offhand, ch.fore = name, height, hold or empty_hand, None, None
    c = SHELL[fur] if folk == 'tortoise' else FUR[fur]
    pal = {**cut.pal, **c, 'n': '#2B2230', 'E': eyes, 'e': eyes, 'l': '#2B2230', 'm': c.get('k', '#4a3a44')}
    pal.update(T=cloth, t=_dark(cloth, 0.78), u=_dark(cloth, 0.58), O=band, r=_dark(band, 0.8), G=second, g=_dark(second, 0.76), B='#E8DCC0', Q=band, q=second, K=_dark(second, 0.9), R=band, Z=_dark(band, 0.76),
               C=second, c=_dark(second, 0.86), F=c.get('M', '#E8DCC0'), f=c['h'], Y=second, y=_dark(second, 0.7))
    arm = cloth if cut in (M.KIT, M.ELDER) else second if cut is M.BEAR else c.get('s' if folk != 'tortoise' else 'H')
    ch.slots = {**cut.slots, 'A': arm, 'a': _dark(arm, 0.78), 'g': c['j'] if folk == 'fox' else c['k'] if folk != 'tortoise' else c['H'], 'P': legs, 'p': _dark(legs, 0.76)}
    if cut is M.BEAR:
        ch.slots.update(P=cloth, p=_dark(cloth, 0.72))
    if folk == 'tortoise':                                                       # (their letters: a cap with a pom, heavy lids)
        pal.update(P='#F0E6CC', R=band, r=_dark(band, 0.78), d='#2B2230', E='#2B2230', e='#2B2230', c='#E6E8DC', W='#FFFFFF', w='#FFFFFF', m='#4A3E28', l='#4A3E28', Y='#E8DCC0')
        ch.slots.update(P=c['h'], p=c['k'], B=c['h'], N=c['k'])
    elif cut is M.KIT:
        pal['P'] = second                                                        # the patch on the tunic
    ch.pal = pal
    ch.head_front, ch.head_side, ch.head_back = head
    ch.extras = skirt((cloth, _dark(cloth, 0.78), _dark(cloth, 0.58)), hem_dots=band) if cut is M.WOLF else None
    if cut is M.WOLF:
        ch.slots.update(P=_dark(cloth, 0.78), p=_dark(cloth, 0.58))
    ch.back_item = M.small_shell if folk == 'tortoise' else M.stub_tail((c['H'], c['h'], c['k'])) if folk == 'bear' else M.tail((c['s'], c['k'], c['M'] if folk == 'fox' else c['j']), size=size, curl=2 * (folk == 'fox'), front=folk == 'fox')
    mouths = {'wolf': ([(10, 15, 'mmmm')], [(15, 13, 'mmmm')]), 'fox': ([(10, 15, 'mmmm')], [(14, 13, 'mmm')]), 'bear': ([(10, 16, 'mmmm')], [(16, 12, 'mm')]), 'tortoise': ([(10, 15, 'mmmm')], [(14, 10, 'm')])}[folk]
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
]
