"""Read and write Pixelorama .pxo projects (pxo_version 8, Pixelorama 1.2.x), so hand-drawn sprites open in
Pixelorama with their layers (group layers as a rig's bones), frames, animation tags and Skeletor's bone data.

The format, from Pixelorama's source (OpenSave.save_pxo_file, Project.serialize, v1.2.4): a zip holding
  data.json                               the project: size, layers, frames (a cel per layer), tags, fps
  mimetype                                "application/x-pixelorama"
  preview.png                             the first frame
  image_data/frames/<F>/layer_<L>         each pixel cel's raw RGBA8 bytes (w * h * 4), F and L counted from 1;
                                          L is the cel's place in the frame, group layers counting but having none

Layers are listed bottom to top, as Pixelorama draws them; a group comes after (above) its children, and a
layer's `parent` is its group's index (-1 for none). Any object's metadata (Object.set_meta) is saved under a
"metadata" key on its layer, cel or frame entry; Skeletor keeps its data there (see lib/rig.py).
"""
import io
import json
import zipfile

from PIL import Image

PXO_VERSION = 8
PIXEL, GROUP = 0, 1


def _layer(name, kind, parent, visible=True, metadata=None):
    d = {'name': name, 'visible': visible, 'locked': False, 'blend_mode': -2 if kind == GROUP else 0,
         'clipping_mask': False, 'opacity': 1.0, 'ui_color': '(0, 0, 0, 0)', 'use_cel_image_for_effects': False,
         'parent': parent, 'effects': [], 'type': kind, 'metadata': metadata or {}}
    if kind == GROUP:
        d['expanded'] = True
    else:
        d['new_cels_linked'] = False
    return d


def write(path, size, layers, frames, tags=(), fps=10.0, durations=None, layer_meta=None, cel_meta=None,
          current_layer=0, hidden=()):
    """size (w, h); layers [(name, kind, parent index)] bottom to top; frames [{layer name: RGBA Image}] (a missing
    pixel layer is empty); hidden: names of layers saved invisible; tags [(name, first frame, last frame)] counted from 0; durations: per-frame multipliers
    of 1 / fps. layer_meta {layer name: {key: value}}; cel_meta [{layer name: {key: value}}] per frame."""
    w, h = size
    layer_meta = layer_meta or {}
    data = {
        'pixelorama_version': 'v1.2.4', 'pxo_version': PXO_VERSION, 'size_x': w, 'size_y': h, 'color_mode': 5,
        'layers': [_layer(n, k, p, n not in hidden, layer_meta.get(n)) for n, k, p in layers],
        'frames': [], 'tags': [], 'fps': float(fps), 'current_frame': 0, 'current_layer': current_layer,
        'metadata': {},
    }
    palette = [(0.0, 0.55, 0.95), (0.33, 0.6, 0.9), (0.6, 0.55, 0.95), (0.9, 0.5, 0.9), (0.15, 0.7, 0.95), (0.75, 0.5, 0.9)]
    for k, (name, a, b) in enumerate(tags):
        r, g, bl = palette[k % len(palette)]
        data['tags'].append({'name': name, 'color': '%02x%02x%02xff' % (int(r * 255), int(g * 255), int(bl * 255)),
                             'from': a + 1, 'to': b + 1})
    blank = Image.new('RGBA', (w, h))
    zf = zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED)
    for f_i, cels in enumerate(frames):
        fd = {'duration': float(durations[f_i]) if durations else 1.0, 'cels': [], 'metadata': {}}
        meta = cel_meta[f_i] if cel_meta else {}
        for l_i, (name, kind, _) in enumerate(layers):
            fd['cels'].append({'opacity': 1.0, 'z_index': 0, 'ui_color': '(0, 0, 0, 0)', 'offset': '(0, 0)',
                               'metadata': meta.get(name, {})})
            if kind == PIXEL:
                im = cels.get(name, blank).convert('RGBA')
                assert im.size == (w, h), (name, im.size)
                zf.writestr(f'image_data/frames/{f_i + 1}/layer_{l_i + 1}', im.tobytes())
        data['frames'].append(fd)
    zf.writestr('data.json', json.dumps(data))
    zf.writestr('mimetype', 'application/x-pixelorama')
    prev = Image.new('RGBA', (w, h))
    for name, kind, _ in layers:
        if kind == PIXEL and name in frames[0]:
            prev.alpha_composite(frames[0][name])
    buf = io.BytesIO()
    prev.save(buf, 'PNG')
    zf.writestr('preview.png', buf.getvalue())
    zf.close()


def read(path):
    """A project as Pixelorama saved it: {size, layers [(name, kind, parent, visible)], frames [{name: Image}],
    durations, fps, tags [(name, first, last)] counted from 0, layer_meta {name: {}}, cel_meta [{name: {}}]}."""
    zf = zipfile.ZipFile(path)
    names = set(zf.namelist())
    data = json.loads(zf.read('data.json'))
    w, h = data['size_x'], data['size_y']
    layers = [(l['name'], l.get('type', PIXEL), l.get('parent', -1), l.get('visible', True)) for l in data['layers']]
    frames, cel_meta = [], []
    for f_i, fd in enumerate(data['frames']):
        cels, meta = {}, {}
        for l_i, (name, kind, _, _) in enumerate(layers):
            key = f'image_data/frames/{f_i + 1}/layer_{l_i + 1}'
            if kind == PIXEL and key in names:
                cels[name] = Image.frombytes('RGBA', (w, h), zf.read(key))
            if l_i < len(fd['cels']) and fd['cels'][l_i].get('metadata'):
                meta[name] = fd['cels'][l_i]['metadata']
        frames.append(cels)
        cel_meta.append(meta)
    return {
        'size': (w, h), 'layers': layers, 'frames': frames, 'cel_meta': cel_meta,
        'durations': [fd.get('duration', 1.0) for fd in data['frames']], 'fps': data.get('fps', 10.0),
        'tags': [(t['name'], t['from'] - 1, t['to'] - 1) for t in data.get('tags', [])],
        'layer_meta': {l['name']: l.get('metadata', {}) for l in data['layers']},
    }
