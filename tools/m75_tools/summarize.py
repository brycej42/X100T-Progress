# SPDX-License-Identifier: GPL-2.0-or-later
"""M75: one line per run of a group: the shape report words, the ratio word, then every JPEG and RAF with each encoded
image's SOF and its own Exif claim (reports/m75_tools/image_geometry.py). Read only.
    python reports/m75_tools/summarize.py QUAL_DIR PREFIX"""
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m75_tools.image_geometry import describe  # noqa: E402

NAMES = ('crops', 'refused', 'in', 'out', 'refused_in', 'reason', 'exif', 'mismatch')


def run_summary(run):
    report = json.loads((run / 'report.json').read_text())
    words = []
    for peek in report.get('peeks', []):
        b = bytes.fromhex(peek['bytes'])
        if len(b) in (28, 32):
            w = struct.unpack(f'<{len(b) // 4}I', b)
            words.append({k: (hex(v) if k in ('in', 'out', 'refused_in', 'reason') else v) for k, v in zip(NAMES, w)})
        elif len(b) == 4:
            words.append({'ratio': struct.unpack('<I', b)[0]})
    files = []
    for f in sorted(run.glob('save*/*')):
        if f.suffix.upper() in ('.JPG', '.RAF'):
            d = describe(f)
            files.append(dict(file=f'{f.parent.name}/{f.name}', images=[
                dict(role=i['role'], pixels=i.get('sof') or i.get('sensor'), exif=i.get('exif'), consistent=i.get('consistent'))
                for i in d['images']]))
    return dict(run=run.name, last_report=words[-2:] if words else [], files=files)


def main():
    qual, prefix = Path(sys.argv[1]), sys.argv[2]
    for run in sorted(p for p in qual.iterdir() if p.is_dir() and p.name.startswith(prefix)):
        if (run / 'report.json').exists():
            print(json.dumps(run_summary(run)))


if __name__ == '__main__':
    main()
