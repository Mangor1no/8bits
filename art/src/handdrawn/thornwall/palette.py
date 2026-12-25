"""The Thornwall Sentinel's colours (docs/characters/villains-and-bosses.md: "A guardian of woven thorns riddled with black rot"). Three blocks: living cane, blackthorn at night, plum that goes to a cold
silver where the light meets it; the two wings of the gate, which the elves wove, old willow gone grey; and the rot, as black as the Night. One bright thing: the nest in its breast, the blue of
Sylvanreach's own light. Its eyes are embers, as all the shadows' are."""

PAL = {
    'o': (15, 10, 24),                                                                                                                   # the line
    'a': (27, 20, 44), 'b': (45, 34, 68), 'c': (69, 54, 98), 'd': (100, 82, 130), 'e': (141, 122, 163), 'f': (193, 178, 204),            # living cane
    '1': (30, 37, 54), '2': (50, 64, 82), '3': (80, 98, 112), '4': (121, 141, 148), '5': (169, 186, 184), '6': (219, 230, 222),          # the gate: willow gone grey
    't': (122, 104, 130), 'u': (182, 164, 176), 'v': (234, 224, 218),                                                                    # thorns
    'p': (17, 13, 24), 'q': (31, 26, 38), 'r': (52, 47, 60), 's': (92, 90, 98),                                                          # rot, and the mould on it
    'B': (32, 48, 92), 'C': (56, 98, 160), 'D': (106, 174, 220), 'E': (186, 234, 250), 'F': (250, 255, 255),                             # the nest's light, and the silver leaf
    'G': (140, 40, 38), 'H': (240, 104, 42), 'I': (255, 196, 96), 'J': (255, 244, 200),                                                  # its eyes
    'g': (86, 58, 58), 'h': (140, 98, 78), 'i': (202, 160, 124),                                                                         # the nest itself, and the bird in it
    'k': (36, 66, 72), 'l': (56, 104, 96), 'm': (98, 156, 122),                                                                          # leaves
    'w': (190, 180, 214), 'x': (232, 226, 244), 'y': (255, 253, 255), 'z': (246, 206, 120),                                              # blossom
}

# a step darker: the soft line where one part lies on another
DARK = {'f': 'd', 'e': 'c', 'd': 'b', 'c': 'a', 'b': 'o', 'a': 'o', '6': '4', '5': '3', '4': '2', '3': '1', '2': 'o', '1': 'o', 'v': 't', 'u': 'c', 't': 'b', 's': 'q', 'r': 'p', 'q': 'o', 'p': 'o',
        'F': 'D', 'E': 'C', 'D': 'B', 'C': 'B', 'B': 'o', 'J': 'H', 'I': 'H', 'H': 'G', 'G': 'o', 'i': 'g', 'h': 'g', 'g': 'a', 'm': 'k', 'l': 'k', 'k': 'o', 'y': 'w', 'x': 'w', 'w': 'c', 'z': 'g'}
