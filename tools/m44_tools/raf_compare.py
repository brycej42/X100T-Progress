# SPDX-License-Identifier: GPL-2.0-or-later
"""M44 Task H: RAW+JPEG with the still-pass effects. For each pair of runs (effects OFF, all effects), split each RAF
into its embedded JPEG preview, its CFA header (metadata) and its CFA data (the RAW sensor samples) using the RAF
directory (big-endian offset/length pairs at bytes 84, 92 and 100), and compare each part; the camera JPEGs are
compared too. Read only. Writes reports/m44-prov/raw.json.

Usage: python reports/m44_tools/raf_compare.py"""
import hashlib
import io
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
RUNS = DEV / 'reports/custom-run'
PAIRS = (('m44-raw2-L-3x2-off', 'm44-raw2-L-3x2-all'), ('m44-raw2-S-1x1-off', 'm44-raw2-S-1x1-all'))


def parts(path):
    data = path.read_bytes()
    out = dict(magic=data[:16].decode('latin1'), bytes=len(data))
    for name, at in (('preview', 84), ('cfa_header', 92), ('cfa_data', 100)):
        offset, length = struct.unpack('>II', data[at:at + 8])
        block = data[offset:offset + length]
        out[name] = dict(offset=offset, length=length, sha256=hashlib.sha256(block).hexdigest())
        if name == 'preview':
            out[name]['size'] = list(Image.open(io.BytesIO(block)).size)
    return out


def jpeg(run):
    j = sorted((RUNS / run).glob('*.JPG'))
    if not j:
        return None
    image = Image.open(j[0])
    return dict(size=list(image.size), sha256=hashlib.sha256(np.asarray(image.convert('RGB')).tobytes()).hexdigest())


def main():
    rows = []
    for off, on in PAIRS:
        if not all((RUNS / r / 'run.json').exists() for r in (off, on)):
            rows.append(dict(off=off, on=on, missing=True))
            continue
        rafs = {r: sorted((RUNS / r).glob('*.RAF')) for r in (off, on)}
        if not all(rafs.values()):
            rows.append(dict(off=off, on=on, raf_missing=[r for r, v in rafs.items() if not v]))
            continue
        a, b = parts(rafs[off][0]), parts(rafs[on][0])
        states = {r: json.loads((RUNS / r / 'run.json').read_text())['shots'][0]['state'] for r in (off, on)}
        rows.append(dict(off=off, on=on, raf_off=a, raf_on=b, jpeg_off=jpeg(off), jpeg_on=jpeg(on),
                         same=dict(cfa_data=a['cfa_data']['sha256'] == b['cfa_data']['sha256'],
                                   cfa_header=a['cfa_header']['sha256'] == b['cfa_header']['sha256'],
                                   preview=a['preview']['sha256'] == b['preview']['sha256'],
                                   jpeg=(jpeg(off) or {}).get('sha256') == (jpeg(on) or {}).get('sha256')),
                         begin_logs={r: s.get('log') for r, s in states.items()},
                         repeats={r: s.get('repeats') for r, s in states.items()}))
    (DEV / 'reports/m44-prov/raw.json').write_text(json.dumps(rows, indent=1))
    for r in rows:
        print({k: r.get(k) for k in ('off', 'on', 'missing', 'raf_missing', 'same')})


if __name__ == '__main__':
    main()
