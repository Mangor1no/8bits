"""How the catalogues (sprites/fx/arts.json and the like) are written."""
import json
import re


def compact(data):
    """As JSON, short rows of numbers on one line."""
    return re.sub(r'\[\s*(-?\d+(?:,\s*-?\d+)*)\s*\]', lambda m: '[' + re.sub(r'\s+', '', m[1]).replace(',', ', ') + ']', json.dumps(data, indent=1))
