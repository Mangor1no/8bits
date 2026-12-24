"""The Siren's colours: hair of deep water, dark violet in its shade and sea green in its light; a tail of night violet scales that runs out into
a pale green fin; a face as white as one long under water, with embers for eyes. The one bright thing on her is the white flag. Every shadow is a
hue-shifted tone; no line is black."""

PAL = {
    'o': (24, 15, 38), 'O': (24, 22, 50),                                                                          # the line; the line round her hair and her fin
    '1': (28, 26, 58), '2': (35, 43, 82), '3': (40, 68, 106), '4': (47, 104, 128), '5': (80, 152, 154), '6': (150, 212, 196),      # hair
    'f': (76, 70, 112), 'g': (112, 112, 152), 'h': (152, 160, 188), 'i': (192, 204, 214), 'j': (228, 234, 232),       # skin
    'a': (54, 62, 110), 'b': (82, 102, 152), 'c': (126, 154, 192),                                                       # her blouse
    'A': (27, 27, 62), 'B': (43, 47, 94), 'C': (74, 82, 138),                                                            # her bodice
    'p': (36, 24, 60), 'q': (52, 37, 86), 'r': (74, 54, 118), 's': (102, 80, 152), 't': (144, 126, 194),                 # the scales
    'u': (40, 60, 98), 'v': (54, 100, 130), 'w': (92, 158, 166), 'x': (164, 220, 206),                                   # fins
    'W': (255, 252, 244), 'X': (240, 233, 224), 'Y': (202, 196, 208), 'Z': (146, 140, 176),                              # the flag
    'm': (62, 44, 64), 'n': (104, 78, 88), 'N': (148, 118, 114),                                                         # its staff, of driftwood
    'k': (32, 20, 46), 'e': (206, 84, 42), 'E': (255, 166, 68), 'F': (255, 232, 158), 'l': (126, 72, 114), 'M': (58, 24, 58),      # eyes and mouth
    'G': (58, 196, 138), 'T': (62, 150, 164), 'V': (116, 232, 212), 'U': (218, 255, 240),                                # her earrings; her voice
    'R': (22, 22, 38), 'S': (34, 37, 57), 'P': (52, 57, 80), 'Q': (80, 89, 113), 'D': (128, 146, 166), 'H': (32, 58, 58), 'I': (52, 94, 78),      # the rock; weed
}

# a step darker: the soft line where one part lies on another
DARK = {'6': '4', '5': '3', '4': '2', '3': '1', '2': 'O', '1': 'O', 'j': 'h', 'i': 'g', 'h': 'f', 'g': 'f', 'f': '2', 'c': 'b', 'b': 'a', 'a': 'A', 'C': 'B', 'B': 'A', 'A': 'o',
        't': 'r', 's': 'q', 'r': 'p', 'q': 'p', 'p': 'o', 'x': 'v', 'w': 'u', 'v': 'u', 'u': 'O', 'W': 'Y', 'X': 'Z', 'Y': 'Z', 'Z': 'a', 'N': 'n', 'n': 'm', 'm': 'o',
        'F': 'E', 'E': 'e', 'e': 'k', 'l': 'k', 'M': 'k', 'V': 'T', 'U': 'V', 'T': 'u', 'D': 'Q', 'Q': 'P', 'P': 'S', 'S': 'R', 'R': 'o', 'I': 'H', 'H': 'R', 'G': 'H'}
