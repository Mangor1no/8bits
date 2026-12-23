"""The Thornmother's colours: thorns of night with a cold edge of light, a gown of dark warm bark, a face and hands of pale ash
wood, and the amber that is left of the oak she was. Every shadow is a hue-shifted tone; no line is black."""

PAL = {
    'o': (28, 15, 36), 'O': (36, 20, 52),                                                     # the line; the line round a thorn
    '1': (27, 22, 46), '2': (40, 32, 66), '3': (58, 47, 92), '4': (84, 70, 124), '5': (120, 104, 164), '6': (164, 150, 204),
    'a': (44, 24, 38), 'b': (66, 38, 48), 'c': (94, 56, 60), 'd': (126, 80, 74), 'e': (160, 110, 92),       # the bark
    'f': (92, 74, 104), 'g': (134, 114, 138), 'h': (178, 158, 172), 'i': (216, 200, 200), 'j': (246, 236, 224),    # pale wood
    'q': (104, 44, 38), 'r': (150, 56, 26), 's': (230, 118, 36), 't': (255, 184, 64), 'u': (255, 226, 138), 'w': (255, 250, 226),    # amber
    'k': (34, 18, 40), 'm': (70, 26, 46),                                                     # the eyes' rims; inside the mouth
}

# a step darker: the soft line where one part lies on another
DARK = {'6': '4', '5': '3', '4': '2', '3': '1', '2': 'O', '1': 'O', 'e': 'c', 'd': 'b', 'c': 'a', 'b': 'a', 'a': 'o',
        'j': 'h', 'i': 'g', 'h': 'f', 'g': 'f', 'f': '2', 'w': 't', 'u': 's', 't': 's', 's': 'r', 'r': 'q', 'q': 'a', 'm': 'k'}

# what lies on her far side, a step into the shade
FAR = {'6': '4', '5': '4', '4': '3', '3': '2', '2': '1', 'e': 'd', 'd': 'c', 'c': 'b', 'b': 'a', 'j': 'i', 'i': 'h', 'h': 'g',
       'g': 'f'}
