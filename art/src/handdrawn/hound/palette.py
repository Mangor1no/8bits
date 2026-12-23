"""The Gloomhound's colours: a coat of smoke and night, a fire of violet, embers for eyes; and the collar and bell that were
Biscuit's. Every shadow is a hue-shifted tone, never a darker copy; no line is black."""

PAL = {
    'o': (30, 17, 42), 'O': (58, 24, 86),                       # the line round the coat; the line round the fire
    '1': (30, 25, 58), '2': (43, 37, 82), '3': (60, 54, 110), '4': (83, 77, 143), '5': (112, 107, 175),
    '6': (150, 146, 206), '7': (198, 194, 234),                 # the coat: blue in the shade, pale in the light
    'a': (78, 76, 118), 'b': (122, 122, 164), 'c': (172, 174, 208), 'd': (222, 224, 242),   # pale smoke: muzzle, chest
    'u': (66, 28, 104), 'v': (102, 42, 146), 'w': (148, 62, 188), 'y': (202, 98, 220), 'z': (242, 164, 242),     # the fire
    'e': (150, 36, 40), 'E': (246, 104, 36), 'Y': (255, 200, 84), 'W': (255, 250, 226),     # embers; W also the fangs
    'r': (112, 18, 40), 'R': (190, 34, 48), 'q': (242, 96, 80),                             # the collar
    'g': (134, 74, 28), 'G': (228, 156, 48), 'h': (255, 234, 148),                          # the bell
    'm': (74, 16, 42), 'M': (150, 42, 68), 't': (228, 106, 126),                            # the mouth and tongue
    'k': (20, 15, 34), 'K': (60, 54, 96),                                                   # the nose, the eyes' rims
    'i': (112, 46, 104), 'j': (174, 86, 138),                                               # inside the ears
}

# a step darker: the soft line where one part lies on another
DARK = {'7': '5', '6': '4', '5': '3', '4': '2', '3': '1', '2': '1', '1': 'o', 'd': 'b', 'c': 'a', 'b': '2', 'a': '2',
        'z': 'w', 'y': 'v', 'w': 'u', 'v': 'u', 'u': 'O', 'R': 'r', 'q': 'R', 'G': 'g', 'h': 'G', 'K': 'k', 'j': 'i',
        'E': 'e', 'Y': 'E', 'W': 'Y', 't': 'M', 'M': 'm'}

# the far limbs, in the body's shade: one step, or they were black blocks with nothing drawn on them
FAR = {'7': '5', '6': '4', '5': '4', '4': '3', '3': '2', '2': '1', 'd': 'b', 'c': 'a', 'b': 'a', 'z': 'w', 'y': 'v',
       'w': 'u', 'v': 'u', 'K': 'k'}
SHADE = {'7': '5', '6': '5', '5': '4'}                          # turned a little from the light
