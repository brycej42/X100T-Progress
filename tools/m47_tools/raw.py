# SPDX-License-Identifier: GPL-2.0-or-later
"""M47: RAW+JPEG with halation STRONG WARM LARGE, and with clarity +3, against OFF, at L 3:2 and S 1:1 (read only). RAF parts by M45's
offsets (as reports/m45_tools/analyze.raf_parts); the embedded preview and camera JPEG decoded. Writes
reports/m47-prov/raw.json."""
import hashlib
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]


def raf_parts(path):
    """Preview, CFA header and CFA data bytes, at the RAF offset table M45 used (offsets 84, 92, 100)."""
    data = path.read_bytes()
    out = {}
    for name, at in (('preview', 84), ('cfa_header', 92), ('cfa_data', 100)):
        offset, length = struct.unpack('>II', data[at:at + 8])
        out[name] = data[offset:offset + length]
    return out

R = DEV / 'reports/custom-run'


def main():
    out = {}
    for label in ('L-3x2', 'S-1x1'):
        parts, jpegs = {}, {}
        for name in ('off', 'large', 'clarity'):
            run = R / f'm47-raw-{label}-{name}'
            parts[name] = raf_parts(sorted(run.glob('*.RAF'))[-1])
            jpegs[name] = np.asarray(Image.open(sorted(run.glob('*.JPG'))[-1]).convert('L')).astype(int)
        for effect in ('large', 'clarity'):
            row = {}
            for part in ('cfa_data', 'cfa_header', 'preview'):
                a, b = parts['off'][part], parts[effect][part]
                row[part + '_identical'] = hashlib.sha256(a).digest() == hashlib.sha256(b).digest()
            pa = np.asarray(Image.open(io.BytesIO(parts['off']['preview'])).convert('L')).astype(int)
            pb = np.asarray(Image.open(io.BytesIO(parts[effect]['preview'])).convert('L')).astype(int)
            row['preview_mean_abs_diff'] = round(float(np.abs(pa - pb).mean()), 3)
            row['jpeg_mean_abs_diff'] = round(float(np.abs(jpegs['off'] - jpegs[effect]).mean()), 3)
            out[f'{label} {effect}'] = row
            print(label, effect, row)
    (DEV / 'reports/m47-prov/raw.json').write_text(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
