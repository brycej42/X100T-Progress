# SPDX-License-Identifier: GPL-2.0-or-later
"""M78: the card files a run left (JPEG pixel size, RAF bytes), the run's error and its step count.

    python reports/m78_tools/card_outputs.py RUN_DIR [RUN_DIR ...]"""
import hashlib
import json
import os
import sys

from PIL import Image


def outputs(run):
    report = json.load(open(os.path.join(run, 'report.json')))
    files = []
    for root, _, names in os.walk(run):
        for name in names:
            if name.upper().endswith(('.JPG', '.RAF')):
                path = os.path.join(root, name)
                data = open(path, 'rb').read()
                entry = dict(path=os.path.relpath(path, run).replace('\\', '/'), bytes=len(data),
                             sha256=hashlib.sha256(data).hexdigest())
                if name.upper().endswith('.JPG'):
                    entry['size'] = list(Image.open(path).size)
                files.append(entry)
    return dict(run=os.path.basename(run), error=report.get('error'), steps=len(report['steps']),
                files=sorted(files, key=lambda f: f['path']))


if __name__ == '__main__':
    for run in sys.argv[1:]:
        o = outputs(run)
        print('==', o['run'], 'error', o['error'], 'steps', o['steps'])
        for f in o['files']:
            print('   ', f['path'], f['bytes'], f.get('size', ''), f['sha256'][:12])
