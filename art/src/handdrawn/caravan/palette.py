"""The Lost Caravan's colours: canvas gone grey in the fog, wood and iron as dark as the night, and in the dark under the cloth the embers
that all the shadows have for eyes: here they are its two lanterns. One thing on it has kept the colour of the day: the blue of the
company's jackets. Every shadow is a hue-shifted tone; no line is black."""

PAL = {
    'o': (26, 17, 42), 'O': (13, 8, 24),                                                                        # the line; the dark inside
    'a': (35, 27, 60), 'b': (51, 41, 83), 'c': (70, 59, 108), 'd': (95, 82, 136), 'e': (127, 114, 166), 'f': (170, 158, 202),      # canvas
    'g': (32, 21, 42), 'h': (51, 36, 60), 'i': (76, 56, 80), 'j': (108, 84, 104),                                # wood
    'k': (38, 40, 70), 'l': (74, 80, 120), 'm': (138, 148, 194),                                                # iron
    '1': (19, 12, 34), '2': (30, 19, 52), '3': (46, 29, 76), '4': (78, 50, 118), '5': (118, 82, 164), '6': (170, 134, 214),         # the dark's hands
    'A': (28, 40, 74), 'B': (44, 64, 106), 'C': (75, 106, 148), 'D': (122, 156, 194), 'E': (206, 214, 230),       # the company's blue, and its thread
    'P': (54, 33, 72), 'Q': (84, 53, 98),                                                                      # another patch
    'u': (126, 38, 46), 'v': (255, 122, 48), 'w': (255, 224, 132), 'x': (255, 248, 214),                         # its lanterns
    'r': (92, 76, 104), 's': (150, 132, 150),                                                                    # rope
    't': (50, 32, 54), 'T': (92, 60, 84), 'y': (150, 100, 66), 'Y': (232, 178, 96),                              # leather, and brass bells
    'n': (104, 102, 152), 'N': (156, 160, 206),                                                                  # fog
}

# a step darker: the soft line where one part lies on another
DARK = {'f': 'd', 'e': 'c', 'd': 'b', 'c': 'a', 'b': 'a', 'a': 'o', 'j': 'h', 'i': 'g', 'h': 'g', 'g': 'o', 'm': 'l', 'l': 'k', 'k': 'o', '6': '4', '5': '3', '4': '2', '3': '1',
        '2': '1', '1': 'O', 'E': 'C', 'D': 'B', 'C': 'A', 'B': 'A', 'A': 'o', 'Q': 'P', 'P': 'o', 'x': 'v', 'w': 'v', 'v': 'u', 'u': 'O', 's': 'r', 'r': 'a', 'T': 't', 't': 'o', 'Y': 'y', 'y': 't',
        'N': 'n', 'n': 'b'}
