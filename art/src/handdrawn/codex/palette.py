"""The Codex Guardian's colours (docs/characters/villains-and-bosses.md, the Unwritten Book: cover #8A7AA8 #5A4A78, pages #E8E2F0, ink #120E1C, silver #C2C8D1). All that the Book has touched is grey-violet, and
its ink is wet: nearly black, with hard, small lights on it. The pages are the only bright thing about it."""

PAL = {
    'o': (8, 6, 14),                                                                                                                                     # the line
    'a': (18, 14, 28), 'b': (30, 25, 48), 'c': (47, 40, 74), 'd': (72, 62, 110), 'e': (112, 99, 158), 'f': (166, 154, 206), 'g': (224, 217, 244),        # ink
    'p': (84, 74, 112), 'q': (128, 116, 156), 'r': (172, 161, 196), 's': (208, 199, 225), 't': (236, 230, 246),                                          # pages
    'u': (106, 95, 134), 'v': (150, 138, 178),                                                                                                           # what is written on them: in the light it has faded
    'A': (44, 35, 62), 'B': (66, 54, 92), 'C': (92, 77, 122), 'D': (124, 108, 156), 'E': (160, 145, 192),                                                # the covers of its head
    '1': (64, 68, 88), '2': (116, 124, 146), '3': (176, 184, 200), '4': (230, 236, 246),                                                                  # silver: the corners, and the nib of its finger
    'R': (92, 58, 40), 'S': (158, 108, 52), 'T': (218, 168, 82), 'U': (248, 220, 142),                                                                    # its ribbon, that somebody once laid between the pages where he had stopped
}

# a step darker: the soft line where one part lies on another
DARK = {'g': 'e', 'f': 'd', 'e': 'c', 'd': 'b', 'c': 'a', 'b': 'o', 'a': 'o', 't': 'q', 's': 'p', 'r': 'p', 'q': 'b', 'p': 'a', 'u': 'a', 'v': 'p', 'E': 'C', 'D': 'B', 'C': 'A', 'B': 'o', 'A': 'o',
        '4': '2', '3': '1', '2': 'a', '1': 'o', 'U': 'S', 'T': 'R', 'S': 'A', 'R': 'o'}
