"""The Vanguard's colours (docs/characters/villains-and-bosses.md, the shadow language: violet-black, eyes like coals). Three blocks: the crowd, all of it the same cold night-blue iron,
standing in black water; the one whom they carry, in old bronze and wine red, so that he is seen from far off; and the banner, black, with a sun on it that has broken in two."""

PAL = {
    'o': (10, 8, 18),                                                                                                                                    # the line
    'a': (19, 16, 32), 'b': (33, 31, 54), 'c': (50, 53, 84), 'd': (77, 86, 122), 'e': (116, 131, 166), 'f': (164, 182, 206), 'g': (218, 232, 242),       # iron, at night
    'h': (38, 12, 28), 'i': (68, 18, 38), 'j': (106, 27, 46), 'k': (152, 44, 54), 'l': (208, 92, 78),                                                   # wine red: his cloak, his crest, their shields
    'm': (36, 27, 36), 'n': (64, 46, 50), 'p': (98, 73, 62), 'q': (142, 110, 78), 'r': (202, 168, 114),                                                 # old bronze
    's': (44, 30, 36), 't': (74, 52, 50), 'u': (108, 82, 68),                                                                                            # leather, and the wood of the pole
    '1': (15, 12, 25), '2': (27, 22, 41), '3': (43, 36, 62), '4': (68, 59, 92),                                                                          # the cloth of the banner
    'x': (116, 54, 34), 'y': (198, 108, 44), 'z': (246, 182, 88),                                                                                        # the sun on it
    '5': (11, 9, 21), '6': (22, 19, 41), '7': (41, 37, 74), '8': (80, 76, 132), '9': (142, 146, 202),                                                    # the flood, and its foam
    'D': (132, 38, 30), 'E': (236, 92, 36), 'F': (255, 164, 60), 'G': (255, 238, 178),                                                                   # their eyes
    'Q': (150, 92, 36), 'R': (222, 158, 62), 'S': (252, 214, 112), 'T': (255, 246, 208),                                                                 # gold: whoever has nobody beside him
}

# a step darker: the soft line where one part lies on another
DARK = {'g': 'e', 'f': 'd', 'e': 'c', 'd': 'b', 'c': 'a', 'b': 'o', 'a': 'o', 'l': 'j', 'k': 'i', 'j': 'h', 'i': 'h', 'h': 'o', 'r': 'p', 'q': 'n', 'p': 'm', 'n': 'm', 'm': 'o',
        'u': 's', 't': 's', 's': 'o', '4': '2', '3': '1', '2': 'o', '1': 'o', 'z': 'x', 'y': 'x', 'x': 'h', '9': '7', '8': '6', '7': '5', '6': '5', '5': 'o',
        'G': 'E', 'F': 'D', 'E': 'D', 'D': 'o', 'T': 'R', 'S': 'Q', 'R': 'Q', 'Q': 'm'}
