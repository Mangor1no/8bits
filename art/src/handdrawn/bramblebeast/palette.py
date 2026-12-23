"""The Bramblebeast's colours: a coat of night and smoke, a step nearer to violet than the Gloomhound's, paler on his muzzle, black on
his legs; brambles darker than he is, edged with the same violet that burns on the hound and leaks from the Sentinel; tusks pale as
bone, embers for eyes. Nothing on him is warm or pink but the one thing that no shadow could make: his tail. Every shadow is a
hue-shifted tone; no line is black."""

PAL = {
    'o': (28, 17, 42), 'O': (26, 13, 46),                                                                       # the line; the line round a cane
    'a': (29, 23, 52), 'b': (43, 34, 74), 'c': (61, 49, 102), 'd': (86, 71, 134), 'e': (120, 104, 168), 'f': (170, 156, 208),    # his coat
    's': (26, 19, 44), 't': (40, 31, 64), 'u': (66, 54, 94), 'k': (118, 106, 142),                               # bristles, legs, hooves
    '1': (24, 16, 44), '2': (35, 23, 66), '3': (56, 31, 102), '4': (96, 44, 150), '5': (160, 70, 204), '6': (240, 160, 246),    # brambles
    'x': (138, 112, 122), 'y': (208, 190, 170), 'z': (250, 242, 222),                                           # tusks
    'g': (52, 32, 66), 'h': (92, 62, 104), 'i': (142, 106, 146),                                                # his snout, inside his ears
    'p': (128, 50, 84), 'q': (200, 92, 124), 'r': (244, 146, 164), 'w': (255, 206, 206),                        # his tail
    'D': (168, 56, 34), 'E': (255, 138, 61), 'F': (255, 214, 120), 'W': (255, 248, 226),                        # embers
    'm': (54, 18, 46), 'n': (142, 50, 82),                                                                      # his mouth
}

# a step darker: the soft line where one part lies on another
DARK = {'f': 'd', 'e': 'c', 'd': 'b', 'c': 'a', 'b': 'a', 'a': 'o', 'k': 'u', 'u': 't', 't': 's', 's': 'o', '6': '4', '5': '3', '4': '2', '3': '1', '2': 'O',
        '1': 'O', 'z': 'x', 'y': 'x', 'x': 'g', 'i': 'g', 'h': 'g', 'g': 'o', 'w': 'q', 'r': 'q', 'q': 'p', 'p': 'a', 'W': 'E', 'F': 'E', 'E': 'D', 'D': 'a',
        'n': 'm', 'm': 'o'}

# what lies on his far side, a step into the shade
FAR = {'f': 'e', 'e': 'd', 'd': 'c', 'c': 'b', 'b': 'a', 'k': 'u', 'u': 't', 't': 's', 'z': 'y', 'y': 'x', '6': '4', '5': '4', '4': '3', '3': '2', '2': '1'}
