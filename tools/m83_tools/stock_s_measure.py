# SPDX-License-Identifier: GPL-2.0-or-later
"""M83 Track B (X100T_M83_NATIVE_PLAYBACK.md): stock S 16:9 and S 1:1 on unmodified 1.11, as M82 measured the other
sizes (reports/m82_tools/stock_raw_measure.py, whose helpers this reuses read only): the FINE+RAW captures (runs
m83-sr-s169, m83-sr-s11) and their stock RAW CONVERSION developments through the conversion settings screen (Q) and
through REFLECT SHOOTING COND. (R) (m60/qual80/m83-src-{q,r}-*).

    python reports/m83_tools/stock_s_measure.py      (writes reports/m83-prov/stock-raw/measure-s.json)"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m83_tools import DEV, PROV  # noqa: E402  (installs the write guard)

sys.path[:0] = [str(DEV / 'reports')]
from m81_tools import rafdata  # noqa: E402
from m82_tools.stock_raw_measure import QUAL, RUNS, jpeg  # noqa: E402

SHOTS = ('s169', 's11')


def main():
    rows = []
    for shot in SHOTS:
        run = RUNS / f'm83-sr-{shot}'
        raf = run / 'DSCF0001.RAF'
        d = rafdata.directory(str(raf))
        off, length = d['jpeg']
        row = dict(shot=shot, original=jpeg((run / 'DSCF0001.JPG').read_bytes()), raf_bytes=raf.stat().st_size,
                   raf_preview=jpeg(d['b'][off:off + length]), rafdata=rafdata.summary(str(raf)),
                   camera_id=d['b'][28:60].split(b'\0')[0].decode(errors='replace'))
        for path in ('q', 'r'):
            save = QUAL / f'm83-src-{path}-{shot}' / 'save0'
            developed = save / 'DSCF0002.JPG'
            row[path] = jpeg(developed.read_bytes()) if developed.exists() else None
            same = save / 'DSCF0001.RAF'
            row[path + '_raf_unchanged'] = same.exists() and same.read_bytes() == raf.read_bytes()
        rows.append(row)
    out = PROV / 'stock-raw' / 'measure-s.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, indent=1) + '\n')
    for r in rows:
        print(r['shot'], 'orig', r['original']['frame'], 'exif', r['original']['exif'], 'preview', r['raf_preview']['frame'],
              'code', r['rafdata']['code_d4'], 'sensor', r['rafdata']['sensor'],
              '| Q', r['q'] and (r['q']['frame'], r['q']['exif']), '| R', r['r'] and (r['r']['frame'], r['r']['exif']),
              'R==Q px', bool(r['q'] and r['r'] and r['q']['pixels'] == r['r']['pixels']),
              'raf kept', r['q_raf_unchanged'], r['r_raf_unchanged'], r['camera_id'])


if __name__ == '__main__':
    main()
