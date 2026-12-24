"""The Black Knight's colours (docs/characters/villains-and-bosses.md, 2): plate that is black, so what one sees of it is what it mirrors: the cold night on the edges
that look up, the violet of his own lantern on the side where he holds it. Grey-violet light in the cracks; frost on all he touches; two dying embers in the visor. Where
his cloak and his coat are torn one sees what they were: a Keeper's burgundy, with a gold thread."""

PAL = {
    'o': (13, 9, 22), 'O': (52, 58, 100),                                                                                                # the line; the line round frost
    'a': (25, 20, 36), 'b': (38, 33, 55), 'c': (57, 50, 82), 'd': (88, 79, 122), 'e': (138, 126, 176), 'f': (190, 178, 222), 'g': (238, 232, 252),      # his plate
    '1': (24, 16, 32), '2': (39, 27, 50), '3': (59, 43, 73), '4': (86, 66, 102),                                                         # his cloak
    '5': (42, 15, 34), '6': (64, 21, 41), '7': (98, 34, 50), 'y': (112, 82, 66), 'z': (184, 146, 96),                                   # what it was, and the gold
    'h': (88, 104, 156), 'i': (136, 160, 204), 'j': (190, 218, 238), 'k': (238, 249, 255),                                               # frost
    'D': (186, 70, 38), 'E': (255, 138, 61), 'F': (255, 214, 132),                                                                       # his eyes
    'p': (50, 30, 98), 'q': (98, 60, 182), 'r': (154, 106, 224), 's': (206, 170, 252), 't': (250, 240, 255),                             # the lantern's flame
    'l': (138, 122, 168), 'm': (206, 192, 236),                                                                                          # the light in the cracks
    'L': (44, 30, 44), 'M': (74, 52, 62), 'N': (112, 84, 82),                                                                            # leather
    'u': (28, 24, 42), 'v': (50, 44, 74), 'w': (104, 94, 146), 'x': (196, 186, 230),                                                     # the blade
    'G': (62, 45, 54), 'H': (104, 78, 72), 'I': (158, 122, 90), 'J': (216, 184, 128),                                                    # its guard: gold gone dark
    'B': (20, 12, 34), 'V': (72, 42, 140), 'W': (146, 96, 230), 'X': (224, 200, 255),                                                    # black fire
}

# a step darker: the soft line where one part lies on another
DARK = {'g': 'd', 'f': 'c', 'e': 'b', 'd': 'a', 'c': 'a', 'b': 'o', 'a': 'o', 'O': 'o', 'k': 'h', 'j': 'O', 'i': 'O', 'h': 'O', '4': '2', '3': '1', '2': 'o', '1': 'o', '7': '5', '6': '5', '5': 'o',
        'z': 'y', 'y': '1', 'F': 'E', 'E': 'D', 'D': 'o', 't': 'r', 's': 'q', 'r': 'p', 'q': 'p', 'p': 'o', 'm': 'c', 'l': 'b', 'N': 'L', 'M': 'L', 'L': 'o', 'x': 'v', 'w': 'u', 'v': 'u', 'u': 'o',
        'J': 'H', 'I': 'G', 'H': 'G', 'G': 'o', 'X': 'W', 'W': 'V', 'V': 'B', 'B': 'o'}
