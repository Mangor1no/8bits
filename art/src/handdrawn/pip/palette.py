"""Shadowed Pip's colours: a child's blanket the colour of night with a satin edge, the dark that has crept under it, the embers that all
the shadows have for eyes, and in it the only warm thing: a boy of eight with the toy guard that is painted like his sister. Every
shadow is a hue-shifted tone; no line is black."""

PAL = {
    'o': (26, 17, 42), 'O': (15, 9, 27),                                                                        # the line; the dark's own
    'a': (30, 21, 54), 'b': (43, 31, 77), 'c': (59, 44, 101), 'd': (80, 61, 130), 'e': (112, 89, 166),          # the blanket
    'f': (88, 44, 138), 'g': (138, 76, 190), 'h': (200, 138, 236),                                               # its satin edge, and the stars
    '1': (17, 10, 31), '2': (28, 17, 48), '3': (46, 29, 76), '4': (78, 50, 118), '5': (118, 82, 164),            # the dark under it
    'u': (126, 38, 46), 'v': (255, 122, 48), 'w': (255, 224, 132),                                              # its eyes
    'k': (30, 20, 32), 'l': (47, 32, 37), 'm': (69, 48, 45), 'n': (100, 72, 60),                                 # the boy's hair
    'p': (116, 70, 88), 'q': (176, 114, 106), 'r': (220, 162, 134), 's': (248, 208, 174),                       # his skin
    'W': (240, 246, 255), 'i': (84, 56, 62), 't': (112, 178, 238), 'T': (206, 236, 255), 'x': (150, 62, 78),     # his eyes, his tears, his mouth
    'A': (38, 56, 60), 'B': (60, 90, 74), 'C': (92, 126, 88), 'D': (186, 134, 92),                              # his patched tunic
    'E': (45, 62, 98), 'F': (75, 106, 152), 'G': (198, 206, 218), 'H': (236, 180, 76), 'I': (76, 50, 42), 'J': (124, 82, 56), 'K': (182, 130, 82),       # the toy
    'P': (150, 118, 84), 'Q': (206, 172, 126),                                                                  # the clothes-peg
    'X': (255, 246, 206), 'Y': (255, 214, 110),                                                                 # light
}

# a step darker: the soft line where one part lies on another
DARK = {'e': 'c', 'd': 'b', 'c': 'a', 'b': 'a', 'a': 'o', 'h': 'f', 'g': 'f', 'f': 'a', '5': '3', '4': '2', '3': '1', '2': '1', '1': 'O', 'w': 'v', 'v': 'u', 'u': 'O',
        'n': 'l', 'm': 'k', 'l': 'k', 'k': 'o', 's': 'q', 'r': 'p', 'q': 'p', 'p': 'k', 'W': 'q', 'i': 'k', 'T': 't', 't': 'p', 'x': 'k',
        'D': 'B', 'C': 'A', 'B': 'A', 'A': 'o', 'H': 'J', 'G': 'E', 'F': 'E', 'E': 'o', 'K': 'J', 'J': 'I', 'I': 'o', 'Q': 'P', 'P': 'l', 'X': 'Y', 'Y': 'v'}
