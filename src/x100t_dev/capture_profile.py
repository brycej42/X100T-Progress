# SPDX-License-Identifier: GPL-2.0-or-later
"""In-memory X100T capture additions, taken from the X-E2 body. Catalog files stay unchanged.

X-E2 uses the same X-Trans CMOS II generation. Its blocks are declared and unmeasured
there too; on X100T they remain borrowed, unmeasured inputs. Stage 1 adds sensor
geometry and CFA data; stage 2 adds the shared still-path devices.
"""
from dataclasses import replace
import json

from emulator.boards.profile import freeze, thaw

from .stock_image import ROOT

XE2 = ROOT / 'fujimod/catalog/bodies/xe2/body.json'
X70 = ROOT / 'fujimod/catalog/bodies/x70/body.json'
SENSOR_PART = ROOT / 'fujimod/catalog/parts/x70-image-sensor/part.json'
STILL_DEVICES = ('prefilter', 'rawstatistics', 'stillisp', 'imagescaler', 'imagewarp', 'jpegencoder', 'rawreadback',
                 'jpegdecoder')


def walk(value, key):
    if isinstance(value, dict):
        if key in value:
            yield value[key]
        for item in value.values():
            yield from walk(item, key)


def donor():
    return json.loads(XE2.read_text())['hardware']['profiles']['xe2-rec']


def staged(profile, stage):
    source = donor()
    board = thaw(profile.board)
    board['sensor_capture'] = source['imaging']['sensor_capture']
    board['capture_color'] = source['imaging']['capture_color']
    if stage >= 2:
        devices = {item['name']: item for item in source['graph']['devices']}
        board['devices'] += [devices[name] for name in STILL_DEVICES]
        board['construction_order'] += list(STILL_DEVICES)
        board['attachment_order'] += list(STILL_DEVICES)
    if stage >= 3:
        # Routes set_scene_rgb through the radiometric renderer. X70 data, borrowed and unmeasured here.
        x70 = json.loads(X70.read_text())['hardware']['profiles']['x70']['imaging']['capture_color']
        part = json.loads(SENSOR_PART.read_text())
        field = next(value for value in walk(part, 'preview_field'))
        board['capture_color'] = dict(board['capture_color'], radiometry=dict(x70['radiometry'], preview_field=field))
    return replace(profile, board=freeze(board))
