"""The Avalanche Troll's colours: a pelt of the night's violet, snow as it looks at night, skin like cold slate, embers for eyes. The one warm thing on him is
his knitted nightcap, red and cream. Every shadow is a hue-shifted tone; no line is black."""

PAL = {
    'o': (20, 14, 36), 'O': (46, 50, 92),                                                                                # the line; the line round snow
    '1': (29, 22, 50), '2': (43, 33, 73), '3': (61, 47, 98), '4': (84, 67, 128), '5': (113, 95, 160),                    # his pelt
    'a': (62, 68, 118), 'b': (92, 102, 156), 'c': (131, 145, 194), 'd': (177, 192, 228), 'e': (226, 236, 252),            # snow, by night
    'p': (35, 38, 64), 'q': (54, 61, 94), 'r': (80, 92, 128), 's': (112, 129, 162), 't': (152, 171, 196),                # his skin
    'k': (24, 12, 32), 'm': (66, 22, 56), 'M': (108, 38, 74), 'n': (154, 72, 104),                                       # his mouth
    'T': (226, 216, 200), 'S': (156, 144, 152),                                                                          # his tusks
    'D': (206, 84, 42), 'E': (255, 166, 68), 'F': (255, 232, 158), 'W': (255, 252, 240),                                 # his eyes
    'u': (84, 24, 48), 'v': (134, 38, 58), 'w': (186, 60, 68), 'x': (224, 98, 86),                                       # his nightcap: red
    'C': (112, 92, 104), 'G': (166, 144, 138), 'H': (214, 196, 172), 'I': (246, 236, 212),                               # and cream
}

# a step darker: the soft line where one part lies on another
DARK = {'5': '3', '4': '2', '3': '1', '2': '1', '1': 'o', 'e': 'b', 'd': 'a', 'c': 'a', 'b': 'O', 'a': 'O', 't': 'r', 's': 'q', 'r': 'p', 'q': 'p', 'p': 'o', 'O': 'o',
        'n': 'm', 'M': 'm', 'm': 'k', 'k': 'o', 'T': 'S', 'S': 'q', 'W': 'E', 'F': 'E', 'E': 'D', 'D': 'k', 'x': 'v', 'w': 'u', 'v': 'u', 'u': 'o', 'I': 'G', 'H': 'C', 'G': 'C', 'C': 'u'}
