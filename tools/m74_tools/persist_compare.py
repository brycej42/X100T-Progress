# SPDX-License-Identifier: GPL-2.0-or-later
"""Pixel comparison of M74 persistence runs against their uncycled twins. Usage: persist_compare.py QUAL"""
import glob
import json
import os
import sys

import numpy as np
from PIL import Image

Q = sys.argv[1]
PAIRS = [('m74-p2-a-hl+1', 'm74-p2-a-hl+1-nocycle'), ('m74-p2-g-hl+1.5', 'm74-p2-g-hl+1.5-nocycle'),
         ('m74-p2-g-sh-0.5', 'm74-p2-g-sh-0.5-nocycle'), ('m74-p2-g-hl+1.5-up', 'm74-p2-g-hl+2-nocycle'),
         ('m74-p2-g-hl+1.5', 'm74-p2-g-hl+2-nocycle'), ('m74-p2-g-hl+1.5-nocycle', 'm74-p2-a-hl+1-nocycle')]


def jpeg(run):
    return np.asarray(Image.open(sorted(glob.glob(f'{Q}/{run}/save*/**/*.JPG', recursive=True))[-1])).astype(int)


for a, b in PAIRS:
    A, B = jpeg(a), jpeg(b)
    d = np.abs(A - B)
    print(a, 'vs', b, 'max', d.max(), 'mean', round(d.mean(), 4), 'image mean', round(A.mean(), 2))
for path in sorted(glob.glob(f'{Q}/m74-p2-*')):
    run = os.path.basename(path)
    r = json.load(open(f'{path}/report.json'))
    peeks = [(p['step'], p['address'][-4:], p['bytes'][:8]) for p in r['peeks'] if p['address'] in ('0x5f2c50', '0xca2d34', '0xca2d38')]
    print(run, 'error', r.get('error'), 'scene reapplied', bool(r.get('sensor_scene_reapplied')), 'power offs', len(r.get('power_offs', [])), peeks)
