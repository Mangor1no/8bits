"""What is written over people's and creatures' heads: the level in gold, the name in white, and, once it has been hit, a slim bar of its health (the user's reference of 2027-01-02: "Need to adjust it
so it fit our resolution better, I think the reference health bar and spacing is a little bit too big. Only show health bar of mobs that already been hit. Need to rename some mobs to shorter name").

Writes
  extras/letters.png, letters.json   our own small letters: capitals 6 px high, small ones 4, in rows: the dark line round them, white, gold
  npc/cast.json                      for everybody: `tall`
  enemies/shadows.json               for every kind: `name` (ten letters at the most), `level` (that of the first place where one meets it), `tall` (px from its feet to the top of its head)

    python3 build.py tags            (after whatever wrote shadows.json)
"""
import json

from PIL import Image

from builders.common import out

HIGH = 8                                                                     # px: six over the line, two under it
GLYPHS = {
    'A': '.##. #..# #..# #### #..# #..#', 'B': '###. #..# ###. #..# #..# ###.', 'C': '.### #... #... #... #... .###', 'D': '###. #..# #..# #..# #..# ###.', 'E': '### #.. ##. #.. #.. ###',
    'F': '### #.. ##. #.. #.. #..', 'G': '.### #... #.## #..# #..# .###', 'H': '#..# #..# #### #..# #..# #..#', 'I': '### .#. .#. .#. .#. ###', 'J': '..# ..# ..# ..# #.# .#.',
    'K': '#..# #.#. ##.. ##.. #.#. #..#', 'L': '#.. #.. #.. #.. #.. ###', 'M': '#...# ##.## #.#.# #.#.# #...# #...#', 'N': '#..# ##.# ##.# #.## #.## #..#', 'O': '.##. #..# #..# #..# #..# .##.',
    'P': '###. #..# #..# ###. #... #...', 'Q': '.##. #..# #..# #..# #.#. .#.#', 'R': '###. #..# #..# ###. #.#. #..#', 'S': '.### #... .##. ...# ...# ###.', 'T': '### .#. .#. .#. .#. .#.',
    'U': '#..# #..# #..# #..# #..# .##.', 'V': '#.# #.# #.# #.# #.# .#.', 'W': '#...# #...# #.#.# #.#.# ##.## #...#', 'X': '#..# #..# .##. .##. #..# #..#', 'Y': '#.# #.# #.# .#. .#. .#.',
    'Z': '#### ...# ..#. .#.. #... ####',
    'a': '... ... .## #.# #.# .##', 'b': '#.. #.. ##. #.# #.# ##.', 'c': '... ... .## #.. #.. .##', 'd': '..# ..# .## #.# #.# .##', 'e': '... ... .#. #.# ##. .##', 'f': '.# #. ## #. #. #.',
    'g': '... ... .## #.# #.# .## ..# ##.', 'h': '#.. #.. ##. #.# #.# #.#', 'i': '# . # # # #', 'j': '.# .. .# .# .# .# .# #.', 'k': '#.. #.. #.# ##. ##. #.#', 'l': '# # # # # #',
    'm': '..... ..... ####. #.#.# #.#.# #.#.#', 'n': '... ... ##. #.# #.# #.#', 'o': '... ... .#. #.# #.# .#.', 'p': '... ... ##. #.# #.# ##. #.. #..', 'q': '... ... .## #.# #.# .## ..# ..#',
    'r': '... ... #.# ##. #.. #..', 's': '... ... .## ##. ..# ##.', 't': '.. #. ## #. #. .#', 'u': '... ... #.# #.# #.# .##', 'v': '... ... #.# #.# .#. .#.', 'w': '..... ..... #...# #.#.# #.#.# .#.#.',
    'x': '... ... #.# .#. .#. #.#', 'y': '... ... #.# #.# #.# .## ..# ##.', 'z': '... ... ### ..# #.. ###',
    '0': '.#. #.# #.# #.# #.# .#.', '1': '.#. ##. .#. .#. .#. ###', '2': '##. ..# ..# .#. #.. ###', '3': '##. ..# .#. ..# ..# ##.', '4': '#.# #.# #.# ### ..# ..#', '5': '### #.. ##. ..# ..# ##.',
    '6': '.## #.. ##. #.# #.# .#.', '7': '### ..# ..# .#. .#. .#.', '8': '.#. #.# .#. #.# #.# .#.', '9': '.#. #.# #.# .## ..# ##.',
    '.': '. . . . . #', ',': '.. .. .. .. .. .# #.', "'": '# # . . . .', '-': '.. .. .. ## .. ..', '!': '# # # # . #', '?': '##. ..# .#. .#. ... .#.', ':': '. . # . # .', '/': '..# ..# .#. .#. #.. #..', '+': '... ... .#. ### .#. ...',
    ' ': '.. .. .. .. .. ..'}
LINE, ROWS = '#1c1622', {'white': ('#ffffff', '#dfe2ee'), 'gold': ('#ffd968', '#f0a83c')}          # each letter a little darker in its lower third

# who it is, short enough to be read over its head, and where one meets it first (its level): "Need to rename some mobs to shorter name so it fit the game"
NAMES = {
    'dew-slime': ('Dew Slime', 1), 'goose': ('Goose', 1), 'bumblebee': ('Bumblebee', 1), 'frog': ('Frog', 2), 'hedgehog': ('Hedgehog', 2), 'toadling': ('Toadling', 3), 'radishling': ('Radish', 3),
    'gloomling': ('Gloomling', 5), 'gloom-wolf': ('Gloom Wolf', 5), 'snuffer': ('Snuffer', 6), 'thorn-boar': ('Thorn Boar', 6), 'dusk-hare': ('Dusk Hare', 6), 'shadow-crow': ('Crow', 7),
    'shadow-scarecrow': ('Scarecrow', 7), 'long-night-shade': ('Shade', 8), 'silent-ghost': ('Ghost', 8), 'dusk-fox': ('Dusk Fox', 9), 'murk-slime': ('Slime', 9), 'mine-shade': ('Digger', 10),
    'drowned-lantern': ('Wisp', 10), 'bramble-snake': ('Adder', 11), 'hollow-knight': ('Husk', 11), 'night-drummer': ('Drummer', 12), 'rot-treant': ('Treant', 13), 'rot-stag': ('Rot Stag', 13),
    'thorn-archer': ('Archer', 14), 'cinder-slime': ('Cinder', 15), 'powder-imp': ('Powder Imp', 15), 'net-wraith': ('Netter', 16), 'fog-crab': ('Fog Crab', 16), 'frost-wolf': ('Frost Wolf', 18),
    'snow-shade': ('Snowling', 18), 'ice-bat': ('Ice Bat', 19), 'slag-imp': ('Slag Imp', 21), 'dune-shade': ('Nomad', 23), 'sand-scorpion': ('Scorpion', 23), 'page-wraith': ('Scrawl', 25),
    'ink-slime': ('Ink Slime', 26), 'ink-moth': ('Ink Moth', 26), 'ink-shade': ('Inkling', 27)}
MOST = 10                                                                    # letters


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def letters():
    """The sheet: each letter in a cell with room for its line; one row of them a colour."""
    at, x = {}, 0
    for c, g in GLYPHS.items():
        rows = g.split(' ')
        at[c] = [x, len(rows[0])]
        x += len(rows[0]) + 2
    sheet = Image.new('RGBA', (x, (HIGH + 2) * (1 + len(ROWS))))
    for c, g in GLYPHS.items():
        on = [(i, j) for j, row in enumerate(g.split(' ')) for i, k in enumerate(row) if k == '#']
        for i, j in on:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    sheet.putpixel((at[c][0] + 1 + i + dx, 1 + j + dy), rgb(LINE))
        for n, (light, low) in enumerate(ROWS.values(), 1):
            for i, j in on:
                sheet.putpixel((at[c][0] + 1 + i, n * (HIGH + 2) + 1 + j), rgb(low if j > 3 else light))
    sheet.save(out('sprites', 'extras', 'letters.png'), optimize=True)
    with open(out('sprites', 'extras', 'letters.json'), 'w') as f:
        json.dump({'sheet': 'extras/letters.png', 'high': HIGH, 'rows': ['line', *ROWS], 'at': at}, f, separators=(',', ':'), ensure_ascii=False)


def tall(e):
    """From its feet to the top of its head as it stands there, in the median of what one sees from all sides (px)."""
    im = Image.open(out('sprites', *e['sheet'].split('/'))).convert('RGBA').getchannel('A')
    w, h = e['frame'] if 'frame' in e else (e['cell'], e['cell'])
    got = []
    row, n, _ = (e['anims'].get('idle') or e['anims']['fly'])[:3]
    for d in range(len(e['dirs'])):
        for i in range(n):
            box = im.crop((i * w, (row + d) * h, i * w + w, (row + d) * h + h)).getbbox()
            if box:
                got.append(e['anchor'][1] - box[1])
    return sorted(got)[len(got) // 2]


def build():
    letters()
    path = out('sprites', 'enemies', 'shadows.json')
    with open(path) as f:
        book = json.load(f)
    lost = [k for k in book if k not in NAMES]
    assert not lost, f'no name for {lost}'
    for k, e in book.items():
        name, level = NAMES[k]
        assert len(name) <= MOST and set(name) <= set(GLYPHS), name
        e.update(name=name, level=level, tall=tall(e))
        if 'fight' in e:
            e['fight']['name'] = name
    with open(path, 'w') as f:
        json.dump(book, f, indent=1)
    path = out('sprites', 'npc', 'cast.json')                                # people have a name and no level
    with open(path) as f:
        cast = json.load(f)
    for e in [*cast['companions'], *cast['people']]:
        assert set(e['name']) <= set(GLYPHS), e['name']
        e['tall'] = tall(e)
    with open(path, 'w') as f:
        json.dump(cast, f, indent=1)
    print('  tags:', ', '.join(f"{e['name']} {e['tall']}" for e in book.values()))
