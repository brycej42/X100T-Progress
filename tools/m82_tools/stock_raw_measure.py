# SPDX-License-Identifier: GPL-2.0-or-later
"""M82 §3 (X100T_M82_STOCK_RAW_BEHAVIOR.md): measure the unmodified 1.11 FINE+RAW shots (runs m82-sr-*) and their stock
RAW CONVERSION developments (m60/qual80/m82-src-{q,r,x}-*): JPEG frame and Exif dimensions, RAFData fields, the RAF's
embedded preview, sensor identity, and the developed JPEGs, compared across the Q path, the REFLECT SHOOTING COND. path
and a development after the current IMAGE SIZE was changed.

    python reports/m82_tools/stock_raw_measure.py OUT.json"""
import hashlib
import io
import json
import sys
from pathlib import Path

from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'reports'))
from m81_tools import rafdata  # noqa: E402

RUNS = DEV / 'reports/custom-run'
QUAL = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m60/qual80')
SHOTS = ('l32', 'l169', 'l11', 'm32', 'm169', 'm11', 's32')
CHANGED = {'l169': 'S 1:1', 'l32': 'L 16:9', 'l11': 'M 16:9'}


def jpeg(data):
    with Image.open(io.BytesIO(data)) as im:
        exif = im.getexif().get_ifd(0x8769)
        return dict(frame=list(im.size), exif=[exif.get(0xa002), exif.get(0xa003)], bytes=len(data),
                    pixels=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest())


def main(out):
    rows = []
    for shot in SHOTS:
        run = RUNS / f'm82-sr-{shot}'
        raf = run / 'DSCF0001.RAF'
        summary = rafdata.summary(str(raf))
        d = rafdata.directory(str(raf))
        off, length = d['jpeg']
        row = dict(shot=shot, original=jpeg((run / 'DSCF0001.JPG').read_bytes()), raf_bytes=raf.stat().st_size,
                   raf_preview=jpeg(d['b'][off:off + length]), rafdata=summary,
                   camera_id=d['b'][28:60].split(b'\0')[0].decode(errors='replace'))
        for path in ('q', 'r', 'x'):
            save = QUAL / f'm82-src-{path}-{shot}' / 'save0'
            if path == 'x' and shot not in CHANGED:
                continue
            developed = save / 'DSCF0002.JPG'
            row[path] = jpeg(developed.read_bytes()) if developed.exists() else None
            if path == 'x':
                row[path] = dict(row[path] or {}, current_size_before=CHANGED[shot])
            same = save / 'DSCF0001.RAF'
            row[path + '_raf_unchanged'] = same.exists() and same.read_bytes() == raf.read_bytes()
        rows.append(row)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(r['shot'], 'orig', r['original']['frame'], 'exif', r['original']['exif'], 'preview', r['raf_preview']['frame'],
              'rafdata code', r['rafdata']['code_d4'], 'hw', r['rafdata']['jpeg_hw'], 'sensor', r['rafdata']['sensor'],
              '| Q', r['q'] and r['q']['frame'], r['q'] and r['q']['exif'], '| R', r['r'] and r['r']['frame'],
              'R==Q px', bool(r['q'] and r['r'] and r['q']['pixels'] == r['r']['pixels']),
              '| X', r.get('x') and r['x'].get('frame'), 'X==Q px', bool(r.get('x') and r['q'] and r['x'].get('pixels') == r['q']['pixels']),
              'raf kept', r['q_raf_unchanged'], r['r_raf_unchanged'], r['camera_id'])


if __name__ == '__main__':
    main(sys.argv[1])
