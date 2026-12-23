"""The Mirror Knight's colours: steel polished so far that the night stands in it, gold where the statue has it, a cape of shadow
whose hem burns violet, and Lio's own face as moonlight shows it, with the embers in it that all the shadows have for eyes. Every
shadow is a hue-shifted tone; no line is black."""

PAL = {
    'o': (28, 18, 42), 'O': (30, 18, 52),                                                                       # the line; the cape's
    'a': (26, 22, 48), 'b': (40, 40, 82), 'c': (62, 70, 122), 'd': (98, 114, 170), 'e': (156, 178, 222), 'f': (246, 250, 255),      # the steel
    'g': (84, 44, 60), 'h': (140, 84, 62), 'i': (204, 144, 74), 'j': (255, 220, 140),                           # his gold
    '1': (28, 18, 52), '2': (42, 28, 80), '3': (64, 40, 116), '4': (130, 56, 178), '5': (214, 104, 238),          # his cape: shadow, and the fire in it
    'k': (52, 29, 54), 'l': (84, 47, 62), 'm': (122, 72, 74), 'n': (166, 108, 88),                               # Lio's hair
    'p': (118, 78, 118), 'q': (174, 124, 144), 'r': (216, 168, 176), 's': (244, 210, 206),                       # his skin
    't': (174, 94, 114),                                                                                       # and his freckles
    'u': (74, 26, 44), 'v': (255, 164, 56), 'w': (255, 240, 180), 'x': (126, 54, 82),                             # his eyes; his lips
    'L': (84, 48, 50), 'M': (134, 80, 62),                                                                      # the leather of his grip
    'X': (255, 246, 206), 'Y': (255, 214, 110),                                                                 # light
}

# a step darker: the soft line where one part lies on another
DARK = {'f': 'd', 'e': 'c', 'd': 'b', 'c': 'a', 'b': 'a', 'a': 'o', 'j': 'h', 'i': 'g', 'h': 'g', 'g': 'o', '5': '3', '4': '2', '3': '1', '2': 'O', '1': 'O',
        'n': 'l', 'm': 'k', 'l': 'k', 'k': 'o', 's': 'q', 'r': 'q', 'q': 'p', 'p': 'k', 't': 'p', 'w': 'q', 'v': 'u', 'u': 'o', 'x': 'k', 'M': 'L', 'L': 'o',
        'X': 'Y', 'Y': 'h'}
