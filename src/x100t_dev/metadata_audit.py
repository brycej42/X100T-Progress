# SPDX-License-Identifier: GPL-2.0-or-later
"""Read EXIF and Fujifilm MakerNote records from the emulated JPEGs and compare them."""
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[4]
BASE = ROOT / '.tools/x100t-dev/reports/playback'
OUTPUT = BASE / 'metadata-audit.json'
SIZES = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 7: 1, 9: 4, 10: 8}


def maker_note(data):
    """Tag -> (type, count, value bytes as hex) from the IFD after the FUJIFILM header."""
    start = data.find(b'FUJIFILM\x0c\x00\x00\x00')
    if start < 0:
        return {}
    tags = {}
    for index in range(struct.unpack_from('<H', data, start + 12)[0]):
        tag, kind, count = struct.unpack_from('<HHI', data, start + 14 + index * 12)
        raw = data[start + 22 + index * 12:start + 26 + index * 12]
        size = SIZES.get(kind, 1) * count
        if size > 4:
            raw = data[start + struct.unpack('<I', raw)[0]:][:size]
        else:
            raw = raw[:size]
        tags[hex(tag)] = [kind, count, raw[:32].hex()]
    return tags


def audit():
    rows = {}
    for run in ('stockfilms', 'added'):
        report = json.loads((BASE / run / 'run.json').read_text())
        for fsim, photo in zip(report['fsims'], report['photos']):
            data = (BASE / run / photo['file']).read_bytes()
            rows[fsim] = dict(run=run, file=photo['file'], bytes=len(data), soi=data[:2].hex(), eoi=data[-2:].hex(),
                              size=photo['size'], tags=maker_note(data))
    base = rows[0]['tags']
    differences = {}
    for fsim, row in rows.items():
        differences[fsim] = {tag: value for tag, value in row['tags'].items() if base.get(tag) != value}
    return dict(rows=rows, differences=differences, film_mode={k: v['tags'].get('0x1401') for k, v in rows.items()},
                tag_count={k: len(v['tags']) for k, v in rows.items()})


def main():
    result = audit()
    OUTPUT.write_text(json.dumps(result, indent=1))
    print(result['tag_count'])
    print(result['film_mode'])
    for fsim, diff in result['differences'].items():
        print(fsim, diff)


if __name__ == '__main__':
    main()
