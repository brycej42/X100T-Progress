# SPDX-License-Identifier: GPL-2.0-or-later
"""M72: measurements of the half-step tone runs (X100T_M72_TONE_PHOTOGRAPHIC_VALIDATION.md). Read only.

    python reports/m72_tools/measure.py OUT.json RUN_DIR [RUN_DIR ...]

Per run (reports/m72_tools/runs.py): the requested HL / SH levels (from the run name; state runs from their final
selection), the stock fields 0xca2d34 (HIGHLIGHT input) and 0xca2d38 (SHADOW input) before the shot, the mod's half
values and tone report before and after the shot, EXIF exposure (m68_tools.exposure.exif), the still engine's gain table
FFF44108-130 as programmed at the shot (bus watch), every stock grid key it equals and whether it equals the half-step
definition (m72_tools.half_step.independent, variant 1, M70's shots' variant; `matches_block` lists the key blocks, 0
and 100, whose definition it equals), the JPEG and RAF hashes, the RAF CFA
sample hash and central mean (m70_tools.shutter.cfa), and the scene measurement (m70_tools.measure: tone, nature,
detail; m70-skin: each column's top and bottom band)."""
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
sys.path.insert(0, str(DEV / 'reports'))
from x100t_dev import stock_image  # noqa: E402
from m70_tools import measure as m70  # noqa: E402
from m70_tools.shutter import cfa  # noqa: E402
from m68_tools.exposure import exif  # noqa: E402
from m71_tools.gain_grid import grid  # noqa: E402
from m72_tools.bus_diff import final_writes  # noqa: E402
from m72_tools.half_step import GAIN_WORDS, independent, words_to_fields  # noqa: E402

N, ROWS = grid(stock_image.load('x100t-111'))
SCENES = json.loads((DEV / 'reports/m70-prov/scenes/scenes.json').read_text())
FINAL = {'m72-s-hl+1.5-then+1': (1, 0), 'm72-s-hl+1.5-reopen': (1.5, 0), 'm72-s-hl+0.5-then-sh-1': (0.5, -1),
         'm72-s-hl+1.5-60': (1.5, 0), 'm72-s-hl+1-60': (1, 0)}


def requested(name):
    if name in FINAL:
        return FINAL[name]
    h = re.search(r'hl([+-]?[\d.]+)', name)
    s = re.search(r'sh([+-]?[\d.]+)', name)
    return (float(h.group(1)) if h else 0.0), (float(s.group(1)) if s else 0.0)


def skin(img, layout):
    out = {}
    for i, col in enumerate(layout['columns']):
        out[col] = dict(top=m70.stats(m70.region(img, 0, 200, i * 120, (i + 1) * 120)),
                        bottom=m70.stats(m70.region(img, 280, 480, i * 120, (i + 1) * 120)))
        out[col]['top']['lab'] = m70.lab(out[col]['top']['mean'])
    return out


def peeks(rep):
    out = []
    for p in rep.get('peeks') or []:
        b = bytes.fromhex(p['bytes'])
        out.append((p['address'], list(struct.unpack('<%dI' % (len(b) // 4), b))))
    return out


def measure(run):
    run = Path(run)
    rep = json.loads((run / 'report.json').read_text())
    hl, sh = requested(run.name)
    pk = peeks(rep)
    digest = hashlib.sha256((run.parent / f'scene-{run.name}.bmp').read_bytes()).hexdigest()     # the run's copy of its scene
    scene = next(k for k, v in SCENES.items() if v['sha256'] == digest)
    writes, transactions, omitted = final_writes(run)
    fields = words_to_fields([writes[a][0] for a in GAIN_WORDS]) if all(a in writes for a in GAIN_WORDS) else None
    jpgs = sorted(run.glob('save*/DSCF*.JPG'))
    rafs = sorted(run.glob('save*/DSCF*.RAF'))
    loads = rep.get('loads') or []
    res = dict(run=run.name, stage=(run.parent / f'{run.name}-stage.txt').read_text().strip(), scene=scene,
               plan=rep.get('plan'), image_sha256=loads[0]['install']['image_readback_sha256'] if loads else None,
               requested=dict(hl=hl, sh=sh), peeks=pk, bus_transactions=transactions, bus_omitted=omitted,
               gain_fields=fields, grid_keys=[k for k, r in ROWS.items() if r == fields] if fields else None,
               matches_definition=fields == independent(ROWS, hl, sh, 1) if fields else None,
               matches_block=[b for b in (0, 100) if fields and fields == independent(ROWS, hl, sh, 1, b)])
    if jpgs:
        img = np.asarray(Image.open(jpgs[-1]).convert('RGB'))
        res['jpeg'] = dict(file=str(jpgs[-1].relative_to(run)), sha256=hashlib.sha256(jpgs[-1].read_bytes()).hexdigest(),
                           size=list(img.shape[1::-1]), exif=exif(jpgs[-1]))
        fn = {'m70-tone': m70.tone, 'm70-nature': m70.nature, 'm70-detail': m70.detail, 'm70-skin': skin}[scene]
        res['measure'] = fn(img, SCENES[scene]['layout'])
    if rafs:
        samples = cfa(rafs[-1])
        n = samples.size
        res['raf'] = dict(file=str(rafs[-1].relative_to(run)), sha256=hashlib.sha256(rafs[-1].read_bytes()).hexdigest(),
                          cfa_sha256=hashlib.sha256(samples.tobytes()).hexdigest(), samples=int(n),
                          central_mean=round(float(samples[n // 4:3 * n // 4].mean()), 3))
    return res


if __name__ == '__main__':
    out = [measure(r) for r in sys.argv[2:]]
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
    print(len(out), 'runs measured;', sum(1 for r in out if r['matches_definition']), 'gain tables equal the definition')
