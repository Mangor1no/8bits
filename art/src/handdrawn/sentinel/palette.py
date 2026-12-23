"""The Shade Sentinel's colours: iron, its bronze trims gone green, rust where it weeps, a faded shield of the Keepers, and the
shadow that fills him. Every shadow is a hue-shifted tone; no line is black."""

PAL = {
    'o': (26, 18, 36), 'O': (35, 26, 56),                                                                   # the line; the smoke's line
    '1': (24, 18, 38), '2': (52, 36, 86), '3': (86, 54, 134), '4': (130, 82, 186), '5': (178, 126, 226),       # the shadow in him
    'a': (38, 38, 58), 'b': (60, 64, 84), 'c': (90, 98, 112), 'd': (128, 140, 144), 'e': (176, 190, 180), 'f': (232, 240, 216),    # iron
    'g': (28, 68, 78), 'h': (46, 112, 104), 'i': (92, 164, 134), 'j': (164, 214, 170),                       # bronze gone green
    'p': (82, 44, 44), 'q': (132, 72, 50), 'r': (182, 112, 66),                                             # rust
    's': (78, 88, 118), 't': (128, 144, 170), 'u': (184, 200, 214), 'v': (240, 246, 246),                     # his blade
    'k': (36, 40, 78), 'l': (54, 66, 112), 'm': (82, 100, 148),                                             # the Keepers' blue,
    'x': (124, 92, 60), 'y': (184, 146, 84), 'z': (230, 200, 128),                                          # and their sun
    'D': (168, 56, 34), 'E': (255, 138, 61), 'F': (255, 214, 120), 'W': (255, 248, 226),                      # embers
    'J': (74, 44, 40), 'K': (128, 78, 52), 'L': (178, 120, 74), 'P': (236, 220, 184),                         # Aldric's journal
}

# a step darker: the soft line where one part lies on another
DARK = {'f': 'd', 'e': 'c', 'd': 'b', 'c': 'a', 'b': 'a', 'a': 'o', 'j': 'h', 'i': 'g', 'h': 'g', 'g': 'o', 'r': 'q', 'q': 'p', 'p': 'o',
        'v': 't', 'u': 's', 't': 's', 's': 'a', 'm': 'k', 'l': 'k', 'k': 'o', 'z': 'x', 'y': 'x', 'x': 'J', '5': '3', '4': '2', '3': '1',
        '2': 'O', '1': 'O', 'L': 'J', 'K': 'J', 'J': 'o', 'P': 'L', 'W': 'E', 'F': 'E', 'E': 'D', 'D': 'p'}

# what lies on his far side, a step into the shade
FAR = {'f': 'e', 'e': 'd', 'd': 'c', 'c': 'b', 'b': 'a', 'j': 'i', 'i': 'h', 'h': 'g', 'r': 'q', 'q': 'p'}
