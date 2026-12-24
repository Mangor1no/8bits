"""The Magma Drake's colours (docs/characters/villains-and-bosses.md: "a dragon of molten rock and shadow", with "tiny red wings"). Four blocks: basalt, plum with the night on
it, for all that is not its own; its own hide, wine-dark; the lava between the two; and one bright red that nothing else here has: its wings."""

PAL = {
    'o': (14, 8, 20),                                                                                                                    # the line
    'a': (27, 20, 38), 'b': (43, 33, 60), 'c': (65, 50, 84), 'd': (94, 75, 114), 'e': (130, 108, 148), 'f': (178, 158, 192), 'g': (226, 212, 234),      # basalt
    'p': (44, 14, 42), 'q': (78, 20, 56), 'r': (120, 28, 64), 's': (164, 42, 72), 't': (206, 74, 84), 'u': (240, 132, 112),              # its hide,
    'h': (30, 18, 44), 'i': (50, 28, 68), 'j': (76, 42, 92),                                                                             # and its back, charred
    '1': (92, 42, 52), '2': (142, 74, 62), '3': (194, 116, 78), '4': (232, 166, 106), '5': (252, 212, 150),                              # its belly
    'v': (122, 12, 34), 'w': (198, 28, 40), 'x': (244, 58, 48), 'y': (255, 122, 84), 'z': (255, 196, 150),                               # its wings
    'B': (34, 17, 30), 'C': (62, 28, 42), 'D': (124, 30, 42), 'E': (200, 56, 38), 'F': (248, 116, 42), 'G': (255, 184, 76), 'H': (255, 232, 156), 'I': (255, 252, 234),      # lava
    '6': (112, 96, 116), '7': (186, 170, 172), '8': (240, 230, 216),                                                                     # teeth and claws
    'k': (42, 34, 52), 'l': (68, 57, 80), 'm': (102, 90, 116), 'n': (146, 134, 156),                                                     # smoke
}

# a step darker: the soft line where one part lies on another
DARK = {'g': 'd', 'f': 'c', 'e': 'b', 'd': 'a', 'c': 'a', 'b': 'o', 'a': 'o', 'u': 's', 't': 'r', 's': 'q', 'r': 'p', 'q': 'p', 'p': 'o', 'j': 'h', 'i': 'o', 'h': 'o', '5': '3', '4': '2', '3': '1', '2': 'q', '1': 'p',
        'z': 'x', 'y': 'w', 'x': 'v', 'w': 'v', 'v': 'p', 'I': 'G', 'H': 'F', 'G': 'E', 'F': 'D', 'E': 'D', 'D': 'B', 'C': 'B', 'B': 'o', '8': '6', '7': '6', '6': 'b', 'n': 'l', 'm': 'k', 'l': 'k', 'k': 'o'}
