# SPDX-License-Identifier: GPL-2.0-or-later
"""M74 evidence summary for the focused tests: pixel comparisons of the persistence runs (with power cycle against their
uncycled twins) and the custom-setting runs, from the JPEGs in the experimental qualification directory. Usage:
evidence.py QUAL OUT.json"""
import glob
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

PAIRS = [('m74-p2-a-hl+1', 'm74-p2-a-hl+1-nocycle'), ('m74-p2-g-hl+1.5', 'm74-p2-g-hl+1.5-nocycle'),
         ('m74-p2-g-sh-0.5', 'm74-p2-g-sh-0.5-nocycle'), ('m74-p2-g-hl+1.5-up', 'm74-p2-g-hl+2-nocycle'),
         ('m74-p2-g-hl+1.5-nocycle', 'm74-p2-a-hl+1-nocycle'), ('m74-p2-a-hl+1-undialed', 'm74-p2-a-hl+1-nocycle'),
         ('m74-c-c7-unsaved', 'm74-c-hl0-nocycle')]
REFS = {'+1.5': 'm74-p2-g-hl+1.5-nocycle', '+2': 'm74-p2-g-hl+2-nocycle', '0': 'm74-c-hl0-nocycle'}
SEQUENCES = ['m74-c4-c2', 'm74-c3-c2', 'm74-c2-c2']


def jpegs(qual, run):
    return sorted(glob.glob(f'{qual}/{run}/save*/**/*.JPG', recursive=True))


def last_by_name(qual, run):
    out = {}
    for path in jpegs(qual, run):
        out[Path(path).name] = path
    return [out[k] for k in sorted(out)]


def pixels(path):
    return np.asarray(Image.open(path)).astype(np.int16)


def main(qual, out):
    result = dict(pairs=[], sequences={})
    for a, b in PAIRS:
        pa, pb = last_by_name(qual, a)[-1], last_by_name(qual, b)[-1]
        d = np.abs(pixels(pa) - pixels(pb))
        result['pairs'].append(dict(run=a, reference=b, max=int(d.max()), mean=round(float(d.mean()), 4),
                                    sha_run=hashlib.sha256(Path(pa).read_bytes()).hexdigest(),
                                    sha_reference=hashlib.sha256(Path(pb).read_bytes()).hexdigest()))
    refs = {k: pixels(last_by_name(qual, run)[-1]) for k, run in REFS.items()}
    for run in SEQUENCES:
        frames = []
        for path in last_by_name(qual, run):
            p = pixels(path)
            frames.append(dict(file=Path(path).name, max_to={k: int(np.abs(p - v).max()) for k, v in refs.items()}))
        result['sequences'][run] = frames
    Path(out).write_text(json.dumps(result, indent=1) + '\n')
    print(json.dumps(result, indent=1))


if __name__ == '__main__':
    main(*sys.argv[1:])
