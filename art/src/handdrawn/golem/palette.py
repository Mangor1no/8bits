"""The Cinder Golem's colours (docs/characters/villains-and-bosses.md: "black iron and lava"). Three blocks: iron, gunmetal with the night in it and dull, for it is a
stove and no mirror; the worn steel of its hammer's faces; and one bright thing, the heat, in its belly, its eyes and every joint. Where that shines on the iron it is
rust-red. Heat has the colours that smiths read it by: black, blood red, cherry, orange, yellow, white."""

PAL = {
    'o': (13, 9, 20),                                                                                                                    # the line
    'a': (27, 23, 38), 'b': (42, 38, 58), 'c': (62, 58, 84), 'd': (89, 86, 116), 'e': (130, 129, 160), 'f': (184, 188, 212), 'g': (234, 238, 248),      # black iron
    'p': (56, 24, 42), 'q': (96, 38, 48), 'r': (150, 66, 54), 's': (208, 112, 68),                                                       # and its own fire on it
    '1': (66, 66, 86), '2': (104, 106, 128), '3': (150, 154, 174), '4': (198, 204, 218), '5': (240, 245, 250),                           # worn steel
    'B': (32, 19, 30), 'C': (60, 33, 42),                                                                                                # slag gone cold
    'D': (120, 34, 38), 'E': (196, 64, 36), 'F': (248, 126, 44), 'G': (255, 192, 82), 'H': (255, 236, 164), 'I': (255, 253, 238),        # heat
    'u': (40, 34, 52), 'v': (66, 58, 80), 'w': (100, 91, 116), 'x': (142, 132, 154),                                                     # smoke
}

# a step darker: the soft line where one part lies on another
DARK = {'g': 'd', 'f': 'c', 'e': 'b', 'd': 'a', 'c': 'a', 'b': 'o', 'a': 'o', 's': 'q', 'r': 'p', 'q': 'p', 'p': 'o', '5': '3', '4': '2', '3': '1', '2': 'b', '1': 'a',
        'I': 'G', 'H': 'F', 'G': 'E', 'F': 'D', 'E': 'D', 'D': 'B', 'C': 'B', 'B': 'o', 'x': 'v', 'w': 'u', 'v': 'u', 'u': 'o'}
