"""The Night Herald's colours: the shadow language (docs/characters/villains-and-bosses.md, #120E1C #2A1F3D #4A3866), and over it the coat of arms of the one he speaks for: the Night's wine, that its Vanguard has on
its shields, edged in ivory, with a black sun on it. Ivory are the things of him that one has to find: his mask, his gloves, and his horn."""

PAL = {
    'o': (13, 10, 24),                                                                                                                                   # the line
    'a': (22, 18, 38), 'b': (36, 29, 60), 'c': (53, 43, 86), 'd': (76, 64, 116), 'e': (108, 94, 152),                                                     # his robe
    'f': (38, 15, 42), 'g': (62, 22, 58), 'h': (90, 31, 74), 'i': (124, 46, 90), 'j': (160, 72, 108),                                                    # his tabard
    'k': (92, 80, 108), 'l': (146, 132, 150), 'm': (196, 184, 184), 'n': (234, 224, 206), 'p': (255, 250, 234),                                           # ivory
    'q': (78, 50, 52), 'r': (128, 88, 62), 's': (188, 140, 78), 't': (238, 202, 122),                                                                     # the rings on his horn
    'u': (98, 18, 34), 'v': (166, 32, 44), 'w': (222, 62, 56), 'x': (252, 122, 84),                                                                       # the cock's comb
    'y': (17, 22, 44), 'z': (28, 42, 72), 'A': (46, 70, 104), 'B': (84, 116, 146), 'C': (140, 174, 190),                                                  # the feathers on his cap
    'D': (28, 10, 22), 'E': (150, 60, 40), 'F': (244, 154, 74), 'G': (255, 226, 160),                                                                     # what is in the horn: dark, and lit when he blows
    'H': (190, 204, 236), 'I': (118, 132, 188), 'J': (48, 46, 92),                                                                                        # his eyes, that are shut until the end
}

# a step darker: the soft line where one part lies on another
DARK = {'e': 'c', 'd': 'b', 'c': 'a', 'b': 'o', 'a': 'o', 'j': 'h', 'i': 'g', 'h': 'f', 'g': 'o', 'f': 'o', 'p': 'm', 'n': 'l', 'm': 'k', 'l': 'k', 'k': 'b', 't': 'r', 's': 'q', 'r': 'q', 'q': 'o', 'x': 'v', 'w': 'u', 'v': 'u',
        'u': 'o', 'C': 'A', 'B': 'z', 'A': 'y', 'z': 'o', 'y': 'o', 'G': 'E', 'F': 'E', 'E': 'D', 'D': 'o', 'H': 'J', 'I': 'J', 'J': 'o'}
# his far side: a tone darker
FAR = dict(zip('edcbjihgpnmltsrxwvCBAz', 'dcbaihgfnmlksrqwvuBAzy'))
