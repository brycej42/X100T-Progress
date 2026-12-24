# SPDX-License-Identifier: GPL-2.0-or-later
"""M82 Track A (X100T_M82_PLAYBACK_ACTIVATION.md): measure the m82-pb-* stage-G and stage-A jobs: which files the
saved card holds, each JPEG's frame and Exif size, and whether the source frame survived.

    python reports/m82_tools/playback_measure.py OUT.json"""
import io
import json
import sys
from pathlib import Path

from PIL import Image

QUAL = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m60/qual80')


def jpeg(path):
    with Image.open(io.BytesIO(path.read_bytes())) as im:
        exif = im.getexif().get_ifd(0x8769)
        return dict(frame=list(im.size), exif=[exif.get(0xa002), exif.get(0xa003)], bytes=path.stat().st_size)


def main(out):
    rows = []
    for name in sorted(n.strip() for n in (QUAL / 'm82-pb.txt').read_text().split()):
        job = QUAL / name
        report = json.loads((job / 'report.json').read_text()) if (job / 'report.json').exists() else {}
        saves = sorted(job.glob('save*'))
        files = {p.name: jpeg(p) for p in sorted(saves[-1].glob('*.JPG'))} if saves else {}
        rows.append(dict(job=name, outcome=json.loads((job / 'manifest.json').read_text()).get('last_output', [''])[-1][:160]
                         if (job / 'manifest.json').exists() else None, error=report.get('error'), files=files))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(r['job'], {k: (v['frame'], v['exif']) for k, v in r['files'].items()}, (r['error'] or '')[:60])


if __name__ == '__main__':
    main(sys.argv[1])
