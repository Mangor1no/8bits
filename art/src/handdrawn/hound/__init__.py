"""The Gloomhound Alpha, drawn whole from one skeleton: skeleton.py (the bones, the views), poses.py (every drawing of every
action), fire.py (the mane, the tail, the streaks), drawing.py (what the views share), and a module per view."""
from . import back, front, quarter_back, quarter_front, side

DRAW = {'down': front.draw, 'down-side': quarter_front.draw, 'side': side.draw, 'up-side': quarter_back.draw, 'up': back.draw}
