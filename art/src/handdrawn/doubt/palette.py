"""Lio's Doubt's colours: the shadow language (docs/characters/villains-and-bosses.md, #120E1C #2A1F3D #4A3866), a little bluer, for he is made of a night that is only dreamt. His apron is the light thing
on him. Two things have a colour: Elise's red scarf, which has faded, and the cake, which is still on fire inside."""

PAL = {
    'o': (13, 11, 27),                                                                                                                                   # the line
    'a': (26, 23, 48), 'b': (40, 36, 72), 'c': (58, 53, 100), 'd': (82, 77, 134), 'e': (114, 110, 170),                                                   # his tunic, and all that is shadow
    'f': (78, 78, 118), 'g': (114, 117, 160), 'h': (154, 159, 198), 'i': (196, 203, 228),                                                                 # his apron
    'j': (88, 78, 128), 'k': (130, 121, 172), 'l': (172, 166, 208), 'm': (212, 210, 236),                                                                 # his skin
    'n': (22, 18, 38), 'p': (37, 30, 62), 'q': (56, 46, 90), 'r': (80, 68, 122), 's': (112, 98, 158),                                                    # his hair
    't': (44, 18, 40), 'u': (78, 28, 56), 'v': (118, 42, 70), 'w': (158, 62, 84), 'x': (194, 98, 108),                                                    # the scarf
    'y': (20, 17, 36), 'z': (48, 40, 66), 'A': (74, 62, 92), 'B': (106, 92, 122),                                                                         # his boots
    'C': (44, 32, 42), 'D': (72, 52, 56), 'E': (106, 80, 74), 'F': (146, 116, 96),                                                                        # the broom
    'G': (22, 13, 17), 'H': (44, 26, 27), 'I': (72, 42, 34), 'J': (106, 64, 44),                                                                          # the cake, burnt
    'K': (150, 44, 26), 'L': (236, 104, 34), 'M': (255, 186, 82), 'N': (255, 240, 184),                                                                   # and what still glows in it; a flame
    'O': (96, 100, 128), 'P': (146, 152, 178), 'Q': (206, 212, 228),                                                                                      # its tin; the candle
    'R': (255, 255, 255), 'S': (206, 224, 255), 'T': (138, 168, 226), 'U': (28, 24, 58),                                                                  # his eyes: a glint, the light in them, its lower half, and how small he sees himself
    'V': (140, 190, 244),                                                                                                                                # a tear
    'W': (92, 40, 62), 'X': (54, 20, 40), 'Y': (184, 108, 126),                                                                                           # his mouth, open; his tongue
    '1': (28, 25, 52), '2': (42, 38, 76), '3': (60, 55, 104), '4': (84, 79, 138),                                                                         # smoke
    '5': (96, 88, 148), '6': (232, 226, 246),                                                                                                             # his socks
}

# a step darker: the soft line where one part lies on another
DARK = {'e': 'c', 'd': 'b', 'c': 'a', 'b': 'o', 'a': 'o', 'i': 'g', 'h': 'f', 'g': 'c', 'f': 'b', 'm': 'k', 'l': 'j', 'k': 'c', 'j': 'b', 's': 'q', 'r': 'p', 'q': 'n', 'p': 'n', 'n': 'o', 'x': 'v', 'w': 'u', 'v': 't', 'u': 't', 't': 'o',
        'B': 'z', 'A': 'z', 'z': 'y', 'y': 'o', 'F': 'D', 'E': 'C', 'D': 'C', 'C': 'o', 'J': 'H', 'I': 'G', 'H': 'G', 'G': 'o', 'N': 'L', 'M': 'K', 'L': 'K', 'K': 'G', 'Q': 'O', 'P': 'O', 'O': 'b', 'R': 'T', 'S': 'T', 'T': 'c', 'U': 'o', 'V': 'T',
        'W': 'X', 'X': 'o', 'Y': 'W', '4': '2', '3': '1', '2': '1', '1': 'o', '6': '5', '5': 'b'}
# his far side: a tone darker
FAR = dict(zip('edcbihgfmlkjsrqpxwvuBAzFEDJIQP65', 'dcbahgfcljkbrqpnwvutAzyEDCIHPO5c'))
