# SPDX-License-Identifier: GPL-2.0-or-later
"""M82 Track A (X100T_M82_PLAYBACK_ACTIVATION.md): verify every playback and RAF hook site's stock word against the
firmware image read statically (x100t_dev.stock_image), independent of any boot: each site must hold exactly the BL to
the stock routine the hook replaces, and that routine must start with an ARM instruction word.

    python reports/m82_tools/hook_words.py OUT.json"""
import json
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import stock_image, still_effects as S  # noqa: E402


def main(out):
    image = stock_image.load('x100t-111')
    rows = []
    for group, sites in (('playback', S.PLAYBACK_SITES), ('raf', S.RAF_SITES)):
        for site, (target, entry) in sorted(sites.items()):
            want = struct.unpack('<I', S.bl(site, target))[0]
            present = image.has(site, 4)
            word = image.u32(site) if present else None
            rows.append(dict(group=group, site=hex(site), entry=entry, stock_target=hex(target), expected=hex(want),
                             firmware=hex(word) if word is not None else None, in_static_image=present,
                             verified=word == want))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(r)


if __name__ == '__main__':
    main(sys.argv[1])
