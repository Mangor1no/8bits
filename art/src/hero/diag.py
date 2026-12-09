"""The hero's diagonal views: three-quarter front (facing down-right) and three-quarter back (facing
up-right). Down-left and up-left are these mirrored.

At this size a diagonal body moves like the side view: his sword arm is the near arm and the
weapon swings forward to the right in every stance. So the limbs, legs and weapon come from the side
view's own logic (and every stance's poses in armory.py for 'right'); what turns is the head, the
hair, the torso and the capelet, drawn here in three-quarter.

Heads are interior only (figure.py outlines them), 17 wide, drawn at the head origin like the side
head. Hair layers for a view are in hair.py under 'dr' and 'ur'.
"""

# ---------------------------------------------------------------------------
# Bald heads
# ---------------------------------------------------------------------------
# three-quarter front: the face turned to the viewer's right, both eyes showing (the far one
# narrower at the cheek's edge), the near ear at the left
BALD_DR = {
    'male': [
        '.................',
        '.....sssssss.....',
        '...ssWWsssssss...',
        '..ssWssssssssss..',
        '.sssssssssssssss.',
        '.sssssssssssssss.',
        '.sssssssssssssss.',
        '.sssssssbbbssbbs.',
        '.kssssssssssssss.',
        '.kskssssllssslls.',
        '.kkkssswddsssdds.',
        '..kkssxWEessseEs.',
        '..kksssfsssssxss.',
        '...kkksssss%%sk..',
        '.....kkksssssk...',
    ],
    'female': [
        '.................',
        '.....sssssss.....',
        '...ssWWsssssss...',
        '..ssWssssssssss..',
        '.sssssssssssssss.',
        '.sssssssssssssss.',
        '.sssssssssssssss.',
        '.ssssssssbbbsbbs.',
        '.kssssssssssssss.',
        '.kskssslllssllls.',
        '.kkkssswddsssdds.',
        '..kksssWEessseEs.',
        '..kkssxssssssxss.',
        '...kkksssss%%sk..',
        '.....kkksssssk...',
    ],
}
# three-quarter back: the back of the head, with the cheek and the ear's edge showing on the right
BALD_UR = [
    '................',
    '.....ssssss.....',
    '...sWWsssssss...',
    '..sWssssssssss..',
    '.ssssssssssssss.',
    '.sssssssssssssss',
    '.sssssssssssssss',
    '.ssssssssssssssk',
    '.ssssssssssksssk',
    'kssssssssskksssk',
    'kssssssssskssskk',
    '..kssssssssssk..',
    '...ksssssskkk...',
    '.....kksskk.....',
]

# ---------------------------------------------------------------------------
# Hair: the two base styles here; the others in hair.py's HAIR[style]['dr' / 'ur']
# ---------------------------------------------------------------------------
HAIR_DIAG = {
    'short': dict(
        dr=[
            '......HH.HHH.....',
            '....hHHhhHHHhh...',
            '..hHHhhhHhhhhhh..',
            '.hHhhhhhhHhhhhhj.',
            '.hhHhhhhhhhhHhhhj',
            'hhhhhjhhhhhhhjhhj',
            'hhhhjhhj.jhj.jhj.',          # the fringe stops above the brows: the face shows as in front
            'hhhjjh.........j.',
            'hhjj.............',
            'hhj..............',
            '.h...............',
        ],
        ur=[
            '......HH.HHH....',
            '....hHHhhHHHhh..',
            '..hhHHhhhHHhhhh.',
            '.hhHHhhhhhHHhhhh',
            '.hhHhhhjhhhHhhhj',
            'hhhhhhjhhhhhhhjj',
            'hhhhhjhhhjhhhjjj',
            'hHhhjhhhhjhhhjj.',
            'hhhjhhhhjhhhjj..',
            '.hhjhhhjhhhjj...',
            '.hhjjhhjjhjj....',
            '.hjjjhjjjjj.....',
            '..jjjjjjjj......',
        ],
    ),
    'long': dict(
        dr=[
            '......HH.HHH.....',
            '....hHHhhHHHhh...',
            '..rrHhhhHhhhhhh..',
            '.hHhhhhhhHhhhhhj.',
            '.hhHhhhhhhhhHhhhj',
            'hhhhhjhhhhhhhjhhj',
            'hhhhjhhj.jhj.jhhj',
            'hhhjjh.........hj',
            'hhjj...........hj',
            'hhjj...........hj',
            'hhjj...........jj',
            'hhjj............j',
            'hhjjj............',
            'hhjjj............',
            'hhjj.............',
            'hjj..............',
            '.jj..............',
        ],
        ur=[
            '......HH.HHH....',
            '....hHHhhHHHhh..',
            '..hhHHhhhHHhhhh.',
            '.hhHHhhhhhHHhhhh',
            '.hhHhhhjhhhHhhhj',
            'hhhhhhjhhhhhhhjj',
            'hhhhhjhhhjhhhhjj',
            'hHhhjhhhhjhhhhjj',
            'hhhjhhhhjhhhhjjj',
            '.hhjhhhjhhhhjjj.',
            '.hhjjhhjjhhjjjj.',
            '.hjjjhjjjjhjjjj.',
            '.hhjjjjjjjjjjhh.',
            '.hjjjjhjjhjjjjh.',
            '..hjjjjjjjjjjh..',
            '...hjjhjjhjjh...',
            '....jjjjjjjj....',
            '......rr........',
        ],
    ),
}

# ---------------------------------------------------------------------------
# The capelet and hood in three-quarter (cloth letters as figure.CAPELET: C c k G g n)
# ---------------------------------------------------------------------------
CAPELET_DR = [                  # rows 16-20, x 3-17: open at the front, to the right of centre
    "...CCCCCCCCcc..",
    "..CCCcCCCC.Cccc",
    ".CCCcCCCC...Ccck",
    ".CCcCCCCc...cCck",
    ".GgGgGgGg...GgGg",
]
HOOD_DR = [".kk.", "kcnk", "kcck", ".kk."]          # rows 14-17, x 3: the hood's rim behind the head
CAPELET_UR = [                  # rows 16-21, x 3-19
    "..CCCCCCCCCCCcc..",
    ".CCCCcCCCCCCcCcc.",
    "CCCCcCCCCCCCCcCck",
    "CCCcCCCCCCCCCcCck",
    "CCcCCCCCCCCCCCcck",
    "GgGgGgGgGgGgGgGgG",
]
HOOD_UR = [                     # rows 18-23, x 6-14: hanging on the back, a little to the left
    "CnnnnnnnC",
    "CCnnnnncc",
    "CCcCCcCck",
    ".CCcCcck.",
    "..cCcck..",
    "...kkk...",
]
SCARF_DR = [".RRRRRRRRRr.", "RRRRRRRRRrrq", ".rrRRRrrrqq."]   # wrapped round the neck, the knot at the front
SCARF_UR = ["RRRRRRRRRR", "rrRRRrrrrq"]
