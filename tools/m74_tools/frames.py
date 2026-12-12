# SPDX-License-Identifier: GPL-2.0-or-later
"""M74 multi-frame evidence: every saved frame of each run, its FilmMode (maker note 0x1401), sequence tag 0x1101,
pixel identity against named single-shot references. Usage: frames.py OUT.json QUAL RUN[=REF1,REF2,...] ...
A REF is a run whose first JPEG is the reference for the frame at that position (empty entries are skipped)."""
import glob
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'src'))
from x100t_dev.metadata_audit import maker_note  # noqa: E402


def jpegs(qual, run):
    return sorted(glob.glob(f'{qual}/{run}/save*/**/*.JPG', recursive=True))


def pixels(path):
    return np.asarray(Image.open(path)).astype(np.int16)


def tags(path):
    note = maker_note(Path(path).read_bytes())
    return {f'{k:#06x}': note.get(f'{k:#x}', [None, None, None])[2] for k in (0x1401, 0x1101, 0x1424)} if note else {}


def main(out, qual, *specs):
    result = []
    for spec in specs:
        run, _, refs = spec.partition('=')
        refs = refs.split(',') if refs else []
        frames = []
        for index, path in enumerate(jpegs(qual, run)):
            data = Path(path).read_bytes()
            row = dict(file=Path(path).name, bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), tags=tags(path))
            if index < len(refs) and refs[index]:
                ref = jpegs(qual, refs[index])[0]
                d = np.abs(pixels(path) - pixels(ref))
                row['reference'] = dict(run=refs[index], max=int(d.max()), mean=round(float(d.mean()), 4))
            frames.append(row)
        result.append(dict(run=run, frames=len(frames), detail=frames))
        print(run, len(frames), [(f['tags'].get('0x1401'), f.get('reference', {}).get('max')) for f in frames][:6])
    Path(out).write_text(json.dumps(result, indent=1, default=str))


if __name__ == '__main__':
    main(*sys.argv[1:])
