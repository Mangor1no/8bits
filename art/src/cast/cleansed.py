"""The cleansed creatures, as village NPCs (they all come back to defend Wickhaven in Ch 24):
Old Grumbles the troll, the Marshmother, the Forge Warden and Ember. beasts.Beast sprites on
their own frame sizes, idle and talk. Ember, being small and always about, also walks, and is drawn from all four sides.
All of them are drawn by hand, and all but Ember from the front alone, the old runner, the small scorpion, the empty armour that is left of the Shade
Sentinel, the Council Stone that is left of the Echo, the Banner of Concord that is left of the Vanguard, the Book, that comes when the Shadows of Despair have gone, the Gate of Sylvanreach that is left of its Sentinel, the Empty Pedestal that the Codex Guardian stood by, and Lio at Sixteen, who was Lio's Doubt, too (handdrawn/troll/freed.py, handdrawn/bogwyrm/freed.py, handdrawn/golem/freed.py, handdrawn/drake/freed.py, handdrawn/warden/freed.py,
handdrawn/scorpion/freed.py, handdrawn/sentinel/remains.py, handdrawn/echo/freed.py, handdrawn/vanguard/freed.py, handdrawn/despair/freed.py,
handdrawn/thornwall/freed.py, handdrawn/codex/freed.py, handdrawn/doubt/freed.py).
"""
from cast.beasts import Beast, hand_drawn

GRUMBLES = Beast('Old Grumbles', hand_drawn('old-grumbles', (88, 104, 40, 5)), [('idle', 8), ('talk', 6), ('shake', 8), ('wag', 8)], dirs=('down',),
                 size=(176, 128), anchor=(88, 104), ms={'idle': 167, 'talk': 125, 'shake': 125, 'wag': 167})
MARSHMOTHER = Beast('The Marshmother', hand_drawn('marshmother', (66, 68, 36, 5)), [('idle', 8), ('talk', 6), ('shake', 8), ('wag', 8)], dirs=('down',),
                    size=(136, 88), anchor=(66, 68), ms={'idle': 167, 'talk': 125, 'shake': 125, 'wag': 125})
WARDEN = Beast('The Forge Warden', hand_drawn('forge-warden', (80, 116, 50, 6)), [('idle', 8), ('talk', 6), ('shake', 26), ('wag', 12)], dirs=('down',), size=(176, 136), anchor=(80, 116),
               ms={'idle': 167, 'talk': 125, 'shake': 110, 'wag': 100})
EMBER = Beast('Ember', hand_drawn({'down': 'ember-down', 'left': 'ember-side-left', 'right': 'ember', 'up': 'ember-up'}, (44, 56, 8, 2)), [('idle', 8), ('walk', 8), ('talk', 6), ('shake', 26), ('wag', 12)], size=(88, 72), anchor=(44, 56),
              ms={'idle': 167, 'talk': 150, 'shake': 100, 'wag': 125})
ARMOUR = Beast('The Empty Armour', hand_drawn('empty-armour', (64, 52, 30, 4)), [('idle', 8)], dirs=('down',), size=(128, 72), anchor=(64, 52),
               ms={'idle': 167})
RUNNER = Beast('The Old Runner', hand_drawn('old-runner', (58, 86, 35, 5)), [('idle', 8), ('talk', 6), ('shake', 8)], dirs=('down',), size=(112, 104), anchor=(58, 86),
               ms={'idle': 167, 'talk': 125, 'shake': 125})
SCORPION = Beast('A Small Scorpion', hand_drawn('small-scorpion', (44, 48, 11, 2.6)), [('idle', 8), ('shake', 26), ('wag', 12)], dirs=('down',), size=(112, 64), anchor=(44, 48),
                 ms={'idle': 167, 'shake': 100, 'wag': 250})
STONE = Beast('The Council Stone', hand_drawn('council-stone', (48, 62, 27, 7)), [('idle', 12), ('shake', 18)], dirs=('down',), size=(96, 88), anchor=(48, 62),
              ms={'idle': 167, 'shake': 167})
BANNER = Beast('The Banner of Concord', hand_drawn('banner-of-concord', (30, 82, 9, 3)), [('idle', 12), ('shake', 18)], dirs=('down',), size=(88, 96), anchor=(30, 82),
               ms={'idle': 125, 'shake': 167})
BOOK = Beast('The Book', hand_drawn('the-book', (36, 72, 14, 4)), [('idle', 16), ('shake', 18)], dirs=('down',), size=(72, 80), anchor=(36, 72), ms={'idle': 167, 'shake': 125})
GATE = Beast('The Gate of Sylvanreach', hand_drawn('gate-of-sylvanreach', (88, 114, 44, 4)), [('idle', 16), ('shake', 20)], dirs=('down',), size=(176, 136), anchor=(88, 116), ms={'idle': 167, 'shake': 125})
PEDESTAL = Beast('The Empty Pedestal', hand_drawn('empty-pedestal', (40, 62, 21, 5)), [('idle', 16), ('shake', 20)], dirs=('down',), size=(80, 72), anchor=(40, 62), ms={'idle': 167, 'shake': 125})
SIXTEEN = Beast('Lio at Sixteen', hand_drawn('lio-at-sixteen', (32, 46, 8, 2.4)), [('idle', 16), ('shake', 26)], dirs=('down',), size=(64, 56), anchor=(32, 46), ms={'idle': 167, 'shake': 150})
CREATURES = [GRUMBLES, MARSHMOTHER, WARDEN, EMBER, ARMOUR, RUNNER, SCORPION, STONE, BANNER, BOOK, GATE, PEDESTAL, SIXTEEN]
PEOPLE = []
