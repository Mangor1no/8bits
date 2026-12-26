"""Shadow Lio's colours (docs/characters/villains-and-bosses.md, the Book): he is made of its ink, so he is ink from head to foot: a black that goes over into blue-violet where it is wet; and the lining of his coat is made of its
pages. Tarnished silver, as on the Book's corners. And what is left of a face, the grey-violet of its cover."""

PAL = {
    'o': (9, 6, 17),                                                                                                                    # the line
    'a': (19, 15, 31), 'b': (31, 26, 50), 'c': (49, 43, 77), 'd': (80, 73, 117), 'e': (130, 124, 170), 'f': (188, 182, 220), 'g': (240, 238, 253),      # his plate, and the nib
    '1': (15, 11, 25), '2': (24, 18, 39), '3': (37, 29, 60), '4': (57, 45, 88), '5': (88, 72, 126),                                       # his coat
    'W': (92, 80, 126), 'X': (148, 136, 180), 'Y': (203, 194, 222), 'Z': (241, 236, 249), 'w': (94, 80, 128),                            # and its lining, pages; what is written on them
    'u': (50, 52, 76), 'v': (98, 104, 132), 'x': (166, 174, 196), 'y': (234, 240, 250),                                                 # silver
    'j': (62, 50, 88), 'k': (104, 88, 134), 'l': (156, 140, 180), 'm': (202, 188, 216), 'n': (234, 224, 240),                            # his face
    '6': (14, 10, 24), '7': (27, 20, 46), '8': (46, 34, 78), '9': (82, 64, 130),                                                        # his hair
    'D': (24, 16, 42), 'E': (150, 104, 246), 'F': (242, 232, 255), 'M': (88, 62, 116),                                                  # his eyes and his mouth
    'p': (50, 30, 98), 'q': (98, 60, 182), 'r': (154, 106, 224), 's': (206, 170, 252), 't': (250, 240, 255),                             # the black lantern's flame
    'N': (13, 9, 24), 'P': (84, 66, 134),                                                                                                # a drop of ink, and its light
    'B': (20, 12, 34), 'V': (72, 42, 140), 'S': (146, 96, 230), 'T': (224, 200, 255),                                                    # what a blow leaves in the air
    'G': (255, 122, 48), 'H': (120, 208, 255), 'I': (92, 236, 200), 'J': (255, 176, 84), 'K': (255, 224, 110), 'L': (236, 242, 255),    # the light of six Beacons, in his cracks
    '!': (150, 54, 34), '#': (52, 96, 156), '$': (30, 112, 112), '%': (156, 86, 46), '&': (150, 112, 48), '*': (112, 116, 160),                             # and where it goes out
}

_STEP = 'gfedcba', '54321', 'ZYXW', 'yxvu', 'nmlkj', '9876', 'tsrqp', 'TSVB'
# a step darker: the soft line where one part lies on another
DARK = {**{a: b for r in _STEP for a, b in zip(r, r[1:])}, **{r[-1]: 'o' for r in _STEP}, 'F': 'E', 'E': 'D', 'D': 'o', 'M': 'j', 'w': 'W', 'P': 'N', 'N': 'o', 'g': 'd', 'f': 'c', 'e': 'b', 'd': 'a', 'c': 'a', 'b': 'o', 'Y': 'W', 'Z': 'X',
        '4': '2', '3': '1', '2': 'o', '9': '7', '8': '6', '7': 'o', 'y': 'v', 'x': 'u', 'm': 'k', 'n': 'l', 'l': 'j'}
# his far side: a tone darker
FAR = {a: b for r in _STEP[:6] for a, b in zip(r, r[1:])}
