# SPDX-License-Identifier: GPL-2.0-or-later
"""M76: each added-ratio JPEG of the asp group located in its size's stock 3:2 reference shot on plan-final
(m76-ref-*3x2), with M75's locator (reports/m75_tools/evidence.py locate); and the M76 references compared byte for byte
and pixel for pixel with M75's (m75-r-a-*3x2).

    python reports/m76_tools/crops.py QUAL76 QUAL75 OUT.json"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m75_tools.evidence import last_jpeg, locate  # noqa: E402

RATIOS = ('65x24', '5x4', '17x6', '2p35x1', '7x6')


def main():
    qual, qual75, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    crops, references = {}, {}
    for letter in 'LMS':
        ref = last_jpeg(qual / f'm76-ref-{letter}3x2')
        old = last_jpeg(qual75 / f'm75-r-a-{letter}3x2')
        a, b = np.asarray(Image.open(ref)).astype(np.int16), np.asarray(Image.open(old)).astype(np.int16)
        references[letter] = dict(m76=hashlib.sha256(ref.read_bytes()).hexdigest(), m75=hashlib.sha256(old.read_bytes()).hexdigest(),
                                  bytes_equal=ref.read_bytes() == old.read_bytes(),
                                  pixels_equal=a.shape == b.shape and bool((a == b).all()), size=list(a.shape[1::-1]))
        for ratio in RATIOS:
            name = f'm76-a-{letter}{ratio}'
            crops[name] = locate(ref, last_jpeg(qual / name))
    out.write_text(json.dumps(dict(references=references, crops=crops), indent=1))
    for k, v in references.items():
        print(k, v)
    for k, v in crops.items():
        print(k, v)


if __name__ == '__main__':
    main()
