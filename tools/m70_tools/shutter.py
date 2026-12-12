# SPDX-License-Identifier: GPL-2.0-or-later
"""M70 Track F: linear integration per shutter speed from RAF CFA samples (X100T_M70_SHUTTER_MODEL.md).

    python reports/m70_tools/shutter.py OUT.json RUN_DIR [RUN_DIR ...]

Each run shot the uniform m70-flat field (sRGB 40) FINE+RAW at f/8, ISO 200 (runs.py group `shutter`). The RAF's CFA
data (offset/length at RAF bytes 100/104, big endian, as reports/m47_tools/raw.py and m67_tools/conv_matrix.py) is
read as 16-bit little-endian samples; the central 50 % of the sample array is averaged (radial falloff stays out). With
black at 0 (the X100T capture color basis), the mean is proportional to the light integrated, so mean(t) / mean(1/125)
is the effective integration relative to 1/125. EXIF ExposureTime comes from the JPEG (m68_tools.exposure.exif).
Read only."""
import json
import struct
import sys
from pathlib import Path

import numpy as np

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'reports'))
from m68_tools.exposure import exif  # noqa: E402


def cfa(path):
    b = path.read_bytes()
    offset, length = struct.unpack('>II', b[100:108])
    return np.frombuffer(b[offset:offset + length - (length % 2)], dtype='<u2')


def main(out, runs):
    res = []
    for run in runs:
        run = Path(run)
        raf = sorted(run.glob('save*/*.RAF'))[-1]
        jpg = sorted(run.glob('save*/*.JPG'))[-1]
        s = cfa(raf)
        n = len(s)
        mid = s[n // 4: 3 * n // 4].astype(np.float64)
        res.append(dict(run=run.name, raf_bytes=raf.stat().st_size, samples=n, mean=round(float(mid.mean()), 3),
                        p99=float(np.percentile(mid, 99)), max=int(mid.max()), exif=exif(jpg)))
    ref = next((r['mean'] for r in res if r['run'].endswith('-125')), None)
    for r in res:
        r['relative_to_125'] = round(r['mean'] / ref, 4) if ref else None
    Path(out).write_text(json.dumps(res, indent=1, default=str))
    for r in res:
        print(r['run'], r['mean'], r['relative_to_125'], r['max'], r['exif'])


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
