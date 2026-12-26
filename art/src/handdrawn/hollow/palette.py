"""The colours of the six. Each has his own, as he was at the Council seventy years ago (docs/characters/supporting-cast.md); what stands on the road is his echo, and that is the same colours at night: everything goes over into
the shadow language (docs/characters/villains-and-bosses.md, #120E1C #2A1F3D #4A3866), and only a breath of the old hue is left. So an echo and the one who sits on his chair at the end are one drawing. The tones of the day
are the letters of the night, 128 further on."""

# what the letters are for, the darkest first: abcde his robe, fghij what he has over it, klmn his skin, pqrst his hair, uvwx metal, yzA his staff, BCDEF what his Beacon is made of, GHI white fur, LMN horn and teeth, OPQ boots,
# 1234 the fire in his Beacon, W J K his eyes, o the line, 0 dark
RAMPS = {
    'king': dict(a='4a2a1c', b='7d4a20', c='b8742a', d='e8b04b', e='ffdb7e', f='4a0f1c', g='74182a', h='a02a34', i='c84840', j='e87a5c', k='6b4a3c', l='a87a5e', m='d8ac88', n='f4d6b4', p='26242c', q='3c3a44', r='56545f', s='76747e', t='9c9aa2',
                 u='6a3f1a', v='b07228', w='eab04a', x='fff0a8', y='3a2618', z='6a4628', A='9a6c3c', B='4a3410', C='8a6420', D='e0a83c', E='ffd870', F='fff6cc', G='8c8494', H='cfc6cc', I='fbf5ea', L='6a5a50', M='b8a890', N='f0e6cc', O='2a1a16', P='4a2e22', Q='6e4a34'),
    'dwarf': dict(a='3c1014', b='661a1e', c='9c2a2a', d='c4483c', e='e4785a', f='2c0e14', g='46141c', h='5c1a1a', i='7c2a28', j='a04438', k='5a3426', l='8e5a3e', m='c08860', n='e6b48a', p='4a1c10', q='7c3414', r='ae521c', s='d87c30', t='f6b058',
                  u='6a4420', v='a87434', w='d9a15a', x='fbe0a0', y='1e1c24', z='38363f', A='5c5a64', B='1c1a20', C='34323a', D='504e58', E='74727c', F='a2a0a8', G='6a5648', H='9c8068', I='c8ac8c', L='6a5a50', M='b8a890', N='f0e6cc', O='241814', P='46302a', Q='6c4c3c'),
    'orc': dict(a='2c241e', b='4a3a2c', c='6e5238', d='9a7048', e='c49a68', f='5c606c', g='8a8e98', h='b4b8c0', i='dcdfe4', j='fafafa', k='2a3428', l='3c4a3a', m='4e5a48', n='78866a', p='14141c', q='22222e', r='343444', s='4c4c60', t='6a6a80',
                u='22262e', v='3e444e', w='646c78', x='9aa4b0', y='2c1e16', z='4e3624', A='785638', B='1e4a72', C='3a7cae', D='7fc8e8', E='bfe8fa', F='f4feff', G='5c606c', H='a4a8b2', I='e6e8ec', L='6e5c48', M='b09a78', N='ece0c4', O='241a16', P='46342a', Q='705642'),
    'queen': dict(a='123634', b='1f4e4c', c='2f7672', d='3fa7a0', e='84dcd0', f='1c2c4a', g='2c4a70', h='44709a', i='6e9ec4', j='a8cfe4', k='1e3f42', l='2e5c5c', m='3f7a78', n='6cb0a4', p='0c1c18', q='14302a', r='1f4a3a', s='2f6a50', t='4c9070',
                  u='7a3a40', v='b85a56', w='e8807a', x='ffc0b0', y='3c4a5c', z='647890', A='96aec0', B='8a5668', C='c08890', D='ecc0b4', E='fbe4d4', F='fffaf0', G='8c98a8', H='c8d0d4', I='f3ede0', L='6e6a72', M='b4b0b0', N='f3ede0', O='1c3440', P='2e5464', Q='4a7c8a'),
    'chief': dict(a='3c2a1c', b='5e4228', c='7e5a38', d='9a7048', e='c09868', f='2c3420', g='46502c', h='667040', i='8c9458', j='b4b87c', k='3e444e', l='5e6673', m='8c95a3', n='bcc4ce', p='343a44', q='4c535f', r='6c7482', s='98a0ae', t='c8ced6',
                  u='7c3a18', v='b4582a', w='e07a3a', x='ffb068', y='3a2a1c', z='68492c', A='9c7548', B='4a2a1c', C='74442a', D='a4663e', E='cc8e5c', F='ecc094', G='8c95a3', H='c0c6ce', I='e8dcc0', L='6e6252', M='b4a88c', N='f0e8d0', O='2c3038', P='4a505c', Q='6e7684'),
    'elf': dict(a='23283a', b='363e52', c='4e5870', d='6e7a94', e='98a6be', f='1e2e1c', g='344a2b', h='4e6a3e', i='6e8c56', j='98b47c', k='6c6878', l='9c98a4', m='d0cac8', n='f2ece8', p='4c5668', q='78849a', r='a4b0c2', s='ccd6e2', t='f4f8fc',
                u='5c6678', v='8c98a8', w='c9d3dc', x='ffffff', y='66625c', z='a09a90', A='dcd6ca', B='4a5a86', C='7a90c0', D='b4c8ee', E='e6f0ff', F='ffffff', G='8c95a3', H='c0c6ce', I='eceef2', L='6e6a72', M='b4b0b0', N='f0ece8', O='2a2420', P='4a3e34', Q='6e5e4c'),
}
FIRES = {'king': ('8a4a14', 'e09030', 'ffd060', 'fff4c0'), 'dwarf': ('6a1408', 'c83410', 'ff7a24', 'ffd27a'), 'orc': ('1c4c80', '3f94cc', '86d4f4', 'e4fbff'), 'queen': ('0e5a58', '22a49a', '6fe8d4', 'dcfff4'), 'chief': ('7a3410', 'd8682c', 'ffa850', 'ffe6a8'), 'elf': ('4a5a92', '8ea6e0', 'c6d8ff', 'ffffff')}
EYES = {'king': ('e8e4e0', '4a5a6a', 'ffffff'), 'dwarf': ('ece4d8', '4a3420', 'ffffff'), 'orc': ('e0dcc0', '9a6a1c', 'ffffff'), 'queen': ('dff2ec', '16504e', 'ffffff'), 'chief': ('f0dca0', 'c07a1c', 'ffffff'), 'elf': ('eef2f6', '5a7ca0', 'ffffff')}
LINE = {'king': '241420', 'dwarf': '1e0e12', 'orc': '14161c', 'queen': '0c1c22', 'chief': '181a1e', 'elf': '1c1f2c'}
COLD = (40, 26, 78), (84, 56, 146), (134, 100, 204), (190, 164, 246)                                          # the fire in a Beacon that nobody lights
LOOK = (206, 190, 252), (160, 128, 236), (248, 244, 255)                                                    # and what is left of their eyes


def rgb(s):
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


NIGHT = ((0, (10, 8, 19)), (.10, (20, 16, 35)), (.26, (35, 28, 58)), (.46, (54, 44, 88)), (.68, (80, 67, 122)), (.86, (114, 99, 160)), (1, (150, 136, 192)))


def night(c, hue=.24, up=1.0):
    """What is left of a colour in an echo: how bright it is, on the violet of the Night, and a breath of its hue."""
    k = min(1.0, up * (.30 * c[0] + .59 * c[1] + .11 * c[2]) / 255)
    for (a, p), (b, q) in zip(NIGHT, NIGHT[1:]):
        if k <= b:
            base = [x + (y - x) * (k - a) / (b - a) for x, y in zip(p, q)]
            break
    grey = sum(c) / 3
    return tuple(max(0, min(255, round(v + hue * (.35 + .5 * k) * (w - grey)))) for v, w in zip(base, c))


DAY = 128


# some of what they wear was so dark by day that at night one would not find it on that road
UP = {'abcde': {'queen': 1.36, 'elf': 1.32, 'orc': 1.34, 'dwarf': 1.62, 'king': 1.12, 'chief': 1.24}, 'fghij': {'king': 1.62, 'dwarf': 1.6, 'queen': 1.2, 'chief': 1.42}, 'klmn': {'queen': 1.4, 'orc': 1.42, 'king': 1.1, 'dwarf': 1.14, 'elf': 1.04},
      'pqrst': {'elf': 1.16, 'dwarf': 1.2, 'queen': 1.2, 'king': 1.1}, 'uvwx': {'king': 1.18, 'dwarf': 1.2, 'orc': 1.24, 'queen': 1.16, 'chief': 1.18, 'elf': 1.04}, 'yzA': {'dwarf': 1.5, 'orc': 1.3, 'king': 1.3, 'chief': 1.2}, 'BCDEF': {'dwarf': 1.4}, 'GHI': dict.fromkeys(RAMPS, .92),
      'OPQ': dict.fromkeys(RAMPS, 1.2)}


def pal(who):
    p = {'o': (11, 8, 20), '0': (7, 5, 13)}
    for ch, c in RAMPS[who].items():
        up = next((of.get(who, 1.0) for chs, of in UP.items() if ch in chs), 1.0)
        p[ch] = night(rgb(c), up=up)
        p[chr(ord(ch) + DAY)] = rgb(c)
    for i in range(4):
        p['1234'[i]], p[chr(ord('1234'[i]) + DAY)] = COLD[i], rgb(FIRES[who][i])
    for i in range(3):
        p['WJK'[i]], p[chr(ord('WJK'[i]) + DAY)] = LOOK[i], rgb(EYES[who][i])
    p[chr(ord('o') + DAY)], p[chr(ord('0') + DAY)] = rgb(LINE[who]), tuple(round(.6 * v) for v in rgb(LINE[who]))
    return p


STONE = '56789', ('0f0c1a', '1a1629', '272139', '37304e', '4b4268')                                        # the six chairs


def _with_chair(p):
    for ch, c in zip(*STONE):
        p[ch] = p[chr(ord(ch) + DAY)] = rgb(c)
    return p


PALS = {who: _with_chair(pal(who)) for who in RAMPS}
# a step darker: the soft line where one part lies on another
_STEP = 'edcba', 'jihgf', 'nmlk', 'tsrqp', 'xwvu', 'Azy', 'FEDCB', 'IHG', 'NML', 'QPO', '98765'
DARK = {**{a: b for r in _STEP for a, b in zip(r, r[1:])}, **{r[-1]: 'o' for r in _STEP}, '4': '2', '3': '1', '2': 'o', '1': 'o'}
# his far side: a tone darker
FAR = {a: b for r in _STEP for a, b in zip(r, r[1:])}
