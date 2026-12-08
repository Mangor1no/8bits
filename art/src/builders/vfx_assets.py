"""The effects drawn with pixelfx (pixelfx/src/fx/8bits): game sheets in sprites/fx/vfx/, vfx.json, and the
page data. Needs Node 18+. How an effect is written: pixelfx/AUTHORING.md; the sheet format: sprites/README.md."""
import subprocess
import sys
from pathlib import Path

from builders import art_assets

HERE = Path(__file__).resolve().parent.parent


def build(names=()):
    r = subprocess.run(['node', str(HERE / 'pixelfx' / 'tools' / 'export.mjs'), *names])
    if r.returncode:
        sys.exit('vfx export failed')
    art_assets.page_data()
