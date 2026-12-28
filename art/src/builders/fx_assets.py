"""Projectiles and their impacts: game sheets, projectiles.json and the previews."""
import json

from effects import projectiles
from builders.common import out


def build():
    for p in projectiles.PROJECTILES:
        if p.sheet:                                 # it lies on one that is drawn already
            continue
        projectiles.projectile_sheet(p).save(out('sprites', 'fx', 'projectiles', f'{p.name}.png'))
    for imp in projectiles.IMPACTS.values():
        projectiles.impact_sheet(imp).save(out('sprites', 'fx', 'impacts', f'{imp.name}.png'))
    with open(out('sprites', 'fx', 'projectiles.json'), 'w') as f:
        json.dump(projectiles.catalogue(), f, indent=1)
    projectiles.preview_sheet(out('previews', 'fx', 'projectiles.png'))
    projectiles.preview_gif(out('previews', 'fx', 'projectiles.gif'))
