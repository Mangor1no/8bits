"""The Ice Warden's colours: black ice, which is the night seen through a pane, dark where one looks into it and bright only along its edges; rime on all that
looks up; the wine-red wool of his travelling cloak, frozen as it blew. Warm are two things on him: the embers of his eyes, and the brass of the message tube.
Every shadow is a hue-shifted tone; no line is black."""

PAL = {
    'o': (22, 15, 40), 'O': (48, 52, 100),                                                                                               # the line; the line round rime
    'a': (21, 18, 44), 'b': (31, 30, 70), 'c': (44, 49, 102), 'd': (66, 86, 150), 'e': (110, 150, 204), 'f': (178, 214, 241), 'g': (244, 252, 255),       # his ice
    'h': (78, 88, 146), 'i': (122, 140, 192), 'j': (176, 196, 230), 'k': (232, 242, 255),                                                # rime, and the fur it lies on
    '1': (38, 18, 48), '2': (62, 24, 64), '3': (94, 34, 74), '4': (132, 50, 84), 'y': (150, 94, 70), 'z': (214, 160, 92),                 # his cloak, and the gold stripe in it
    'p': (40, 38, 74), 'q': (60, 66, 108), 'r': (90, 104, 146), 's': (136, 154, 186),                                                     # his skin
    'D': (198, 78, 44), 'E': (255, 164, 66), 'F': (255, 232, 158), 'W': (255, 252, 240),                                                   # his eyes
    'B': (88, 46, 48), 'C': (156, 92, 52), 'G': (220, 154, 72), 'H': (255, 224, 146),                                                      # the tube
    'L': (48, 29, 46), 'M': (82, 51, 58), 'N': (122, 82, 74),                                                                             # the shaft of his spear
    't': (72, 86, 136), 'u': (134, 162, 200), 'v': (222, 240, 252),                                                                       # its iron
    'X': (206, 240, 255), 'Y': (120, 196, 240),                                                                                          # cold light
}

# a step darker: the soft line where one part lies on another
DARK = {'g': 'd', 'f': 'c', 'e': 'b', 'd': 'a', 'c': 'a', 'b': 'o', 'a': 'o', 'O': 'o', 'k': 'h', 'j': 'O', 'i': 'O', 'h': 'O', '4': '2', '3': '1', '2': '1', '1': 'o', 'z': 'y', 'y': '1',
        's': 'q', 'r': 'p', 'q': 'p', 'p': 'o', 'W': 'E', 'F': 'E', 'E': 'D', 'D': 'p', 'H': 'C', 'G': 'B', 'C': 'B', 'B': 'o', 'N': 'L', 'M': 'L', 'L': 'o', 'v': 't', 'u': 't', 't': 'o',
        'X': 'Y', 'Y': 'd'}
