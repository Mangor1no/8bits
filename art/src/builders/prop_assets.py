"""Props: the training dummy's sheet."""
from builders.common import out, label_sheet
from props import dummy


def build():
    """sprites/props/training-dummy.png, and the same enlarged and labelled in previews/props."""
    dummy.sheet().save(out('sprites', 'props', 'training-dummy.png'))
    rows = [(act, [dummy.frame(act, i) for i in range(n)]) for act, n in dummy.ACTIONS]
    label_sheet(out('previews', 'props', 'training-dummy.png'), 'TRAINING DUMMY', rows, 3, bg=(98, 124, 84, 255))
