"""The Sandshade Scorpion's colours (docs/characters/villains-and-bosses.md: "a giant scorpion of black glass and sand"). Three blocks: black glass, violet where the sky
stands in it and wine-red below, where the desert does; packed sand, dusky, in every joint; and one bright thing, the heat: ember in its eyes, and in the five glasses of
its tail glowing sand, that gets whiter the nearer it comes to the sting."""

PAL = {
    'o': (15, 9, 20), 'O': (58, 34, 44),                                                                                                 # the line; the line round sand
    'a': (27, 19, 38), 'b': (43, 32, 60), 'c': (64, 50, 90), 'd': (96, 80, 134), 'e': (146, 130, 188), 'f': (200, 188, 232), 'g': (246, 242, 255),      # black glass
    'p': (58, 22, 42), 'q': (96, 38, 54), 'r': (148, 66, 62),                                                                            # the desert, seen in it from below
    '1': (74, 48, 60), '2': (116, 78, 76), '3': (162, 114, 94), '4': (206, 160, 118), '5': (238, 206, 156),                              # packed sand
    'D': (112, 34, 38), 'E': (184, 62, 38), 'F': (240, 118, 44), 'G': (255, 184, 78), 'H': (255, 232, 158), 'I': (255, 252, 232),        # heat
    'B': (36, 24, 44), 'C': (66, 48, 74),                                                                                                # an empty glass
}

# a step darker: the soft line where one part lies on another
DARK = {'g': 'd', 'f': 'c', 'e': 'b', 'd': 'a', 'c': 'a', 'b': 'o', 'a': 'o', 'r': 'p', 'q': 'p', 'p': 'o', '5': '3', '4': '2', '3': '1', '2': 'O', '1': 'O', 'O': 'o',
        'I': 'G', 'H': 'F', 'G': 'E', 'F': 'D', 'E': 'D', 'D': 'o', 'C': 'B', 'B': 'o'}
