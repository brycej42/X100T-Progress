# SPDX-License-Identifier: GPL-2.0-or-later
"""M70: the still-engine words each stock setting programs (X100T_M70_EXTENDED_TONE.md, X100T_M70_NOISE_REDUCTION.md).

    python reports/m70_tools/isp_words.py OUT.json RUN_DIR [RUN_DIR ...]

Reads the exr2-isp-still-processor fingerprint (`DEV:` step after the shot, runs.py groups `isp`/`isp2`). Its register
file `r` starts at FFF30000 (still.rs reads the hue stage FFF44500 as r[(0x14000 + 0x500) / 4]). For each run: the
setting fields read back by PEEK, the still gain table FFF44100-FFF44130, the NR-contract words of the X70 FujiMod
noise-reduction design (luma texture FFF44010-28, demosaic FFF44228, dither FFF44300, modes FFF44500, wide chroma
passes FFF4462c/34/38/40) and every register that differs from the first run given. Read only."""
import json
import sys
from pathlib import Path

BASE = 0xFFF30000
GAIN = range(0xFFF44100, 0xFFF44134, 4)
NR = [0xFFF44010, 0xFFF44014, 0xFFF44018, 0xFFF4401C, 0xFFF44020, 0xFFF44024, 0xFFF44028, 0xFFF44228, 0xFFF44300,
      0xFFF44500, 0xFFF4462C, 0xFFF44634, 0xFFF44638, 0xFFF44640]


def regs(run):
    rep = json.loads((Path(run) / 'report.json').read_text())
    dev = {d['kind']: d['states'] for d in rep.get('devices', [])}
    peeks = {p['address']: int.from_bytes(bytes.fromhex(p['bytes']), 'little') for p in rep.get('peeks') or []}
    return dev['exr2-isp-still-processor'][0]['r'], peeks


def main(out, runs):
    r0, _ = regs(runs[0])
    res = []
    for run in runs:
        r, peeks = regs(run)
        w = lambda a: r[(a - BASE) // 4]  # noqa: E731
        res.append(dict(run=Path(run).name, fields=dict(highlight=peeks.get('0xca2d34'), shadow=peeks.get('0xca2d38'),
                                                         noise_reduction=peeks.get('0xca2b90')),
                        gain_table={hex(a): f'{w(a):08x}' for a in GAIN}, nr_words={hex(a): f'{w(a):08x}' for a in NR},
                        differs_from_first=[hex(BASE + 4 * i) for i, (x, y) in enumerate(zip(r0, r)) if x != y]))
    Path(out).write_text(json.dumps(res, indent=1))
    for x in res:
        print(x['run'], x['fields'], x['differs_from_first'])


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
