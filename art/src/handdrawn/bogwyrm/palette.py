"""The Bog Wyrm's colours: wet mud of the night's violet, that shines; the same mud dried, pale and cracked; embers for eyes. The one bright thing on it
is its small blue hands, and wherever its mud breaks off, the same blue is under it. Every shadow is a hue-shifted tone; no line is black."""

PAL = {
    'o': (22, 14, 34), 'O': (34, 24, 44),                                                                                # the line; the line round what is dry
    '1': (33, 23, 50), '2': (47, 33, 69), '3': (65, 47, 91), '4': (88, 66, 116), '5': (120, 96, 148), '6': (168, 148, 194), 'W': (228, 220, 244),        # wet mud, and how it shines
    'g': (70, 50, 82), 'h': (98, 73, 106), 'i': (130, 101, 130), 'j': (164, 134, 154),                                   # its throat and belly
    'a': (64, 52, 72), 'b': (94, 79, 96), 'c': (124, 109, 120), 'd': (154, 140, 146), 'e': (182, 170, 168), 'f': (210, 202, 192),      # the mud when it is dry
    'p': (20, 44, 104), 'q': (30, 78, 158), 'r': (52, 124, 208), 's': (104, 180, 240), 't': (190, 234, 255),              # the salamander's skin
    'u': (62, 34, 72), 'v': (98, 52, 94), 'w': (150, 80, 116), 'x': (208, 124, 146), 'y': (246, 184, 190),                # her gills: muddy, and rosy where they are not
    'k': (28, 14, 34), 'm': (62, 22, 58), 'M': (100, 36, 78), 'n': (146, 62, 100),                                       # its mouth
    'E': (255, 166, 68), 'e_': (206, 84, 42), 'F': (255, 232, 158), 'D': (206, 84, 42),                                  # its eyes
    'T': (196, 184, 172), 'S': (146, 128, 138),                                                                          # its teeth: stones
    'H': (40, 52, 52), 'I': (60, 84, 68), 'J': (94, 124, 82), 'K': (142, 166, 98), 'C': (88, 54, 58), 'B': (128, 84, 74),      # what grows on it: reeds, a lily's leaf, cattails
    'A': (112, 58, 52), 'G': (190, 106, 50), 'V': (248, 178, 82),                                                         # a lantern's light, through mud
    'P': (150, 112, 138), 'Q': (196, 160, 176), 'R': (236, 214, 216),                                                     # the lily, shut
}
PAL.pop('e_')

# a step darker: the soft line where one part lies on another
DARK = {'W': '5', '6': '4', '5': '3', '4': '2', '3': '1', '2': '1', '1': 'o', 'j': 'h', 'i': 'g', 'h': 'g', 'g': '2', 'f': 'd', 'e': 'c', 'd': 'b', 'c': 'a', 'b': 'a', 'a': 'O',
        't': 'r', 's': 'q', 'r': 'q', 'q': 'p', 'p': 'o', 'y': 'w', 'x': 'v', 'w': 'u', 'v': 'u', 'u': 'o', 'n': 'm', 'M': 'm', 'm': 'k', 'F': 'E', 'E': 'D', 'D': 'k', 'T': 'S', 'S': 'a',
        'K': 'I', 'J': 'I', 'I': 'H', 'H': 'o', 'B': 'C', 'C': 'o', 'R': 'P', 'Q': 'P', 'P': 'a', 'V': 'G', 'G': 'A', 'A': '1'}
# the same thing once it is dry
DRIED = {'1': 'a', '2': 'b', '3': 'c', '4': 'd', '5': 'e', '6': 'f', 'W': 'f', 'g': 'b', 'h': 'c', 'i': 'd', 'j': 'e', 'u': 'a', 'v': 'b', 'w': 'c', 'x': 'd', 'y': 'e',
         'H': 'a', 'I': 'b', 'J': 'c', 'K': 'd', 'C': 'a', 'B': 'b', 'P': 'c', 'Q': 'd', 'R': 'e', 'n': 'M'}
