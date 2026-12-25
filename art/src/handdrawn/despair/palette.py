"""The Shadows of Despair's colours (docs/characters/villains-and-bosses.md, the shadow language: #120E1C #2A1F3D #4A3866, eyes like coals). They are night all over. Two things only have a colour:
Elise's red scarf, and the light of the lantern, which falls on their backs and never on their faces."""

PAL = {
    'o': (10, 8, 18),                                                                                                                                    # the line
    'a': (18, 14, 30), 'b': (31, 24, 49), 'c': (47, 37, 72), 'd': (68, 54, 98), 'e': (94, 78, 128), 'f': (132, 116, 166),                                # shadow
    'A': (44, 24, 48), 'B': (72, 36, 56), 'C': (114, 56, 62), 'D': (168, 92, 70), 'E': (226, 152, 92),                                                   # the same, where the lantern shines on it
    'h': (48, 10, 26), 'i': (94, 20, 38), 'j': (148, 34, 46), 'k': (196, 58, 58), 'l': (238, 110, 88),                                                   # the scarf
    'm': (30, 16, 32), 'n': (52, 26, 42), 'p': (82, 40, 50), 'q': (126, 64, 56), 'r': (184, 104, 70),                                                    # her hair
    's': (40, 31, 60), 't': (60, 47, 84), 'u': (88, 70, 114), 'v': (128, 106, 148),                                                                      # their faces and hands, in their own shadow
    'x': (54, 47, 86), 'y': (78, 70, 116), 'z': (112, 104, 154),                                                                                         # an apron
    '1': (13, 10, 24), '2': (21, 17, 37), '3': (32, 26, 54),                                                                                             # what runs out from under them over the floor
    'G': (132, 38, 30), 'H': (236, 92, 36), 'I': (255, 164, 60), 'J': (255, 238, 178),                                                                   # their eyes, when they open; and embers
    'w': (150, 140, 168), 'W': (206, 198, 214),                                                                                                          # Mae's candle
}

# a step darker: the soft line where one part lies on another
DARK = {'f': 'd', 'e': 'c', 'd': 'b', 'c': 'a', 'b': 'o', 'a': 'o', 'E': 'C', 'D': 'B', 'C': 'A', 'B': 'a', 'A': 'o', 'l': 'j', 'k': 'i', 'j': 'h', 'i': 'h', 'h': 'o', 'r': 'p', 'q': 'n', 'p': 'm', 'n': 'm', 'm': 'o',
        'v': 't', 'u': 's', 't': 'a', 's': 'o', 'z': 'x', 'y': 'c', 'x': 'b', '3': '1', '2': '1', '1': 'o', 'J': 'H', 'I': 'G', 'H': 'G', 'G': 'o', 'W': 'e', 'w': 'd'}
