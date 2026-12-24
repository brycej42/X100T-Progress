# SPDX-License-Identifier: GPL-2.0-or-later
"""M87 section 3 (X100T_M87_UPSTREAM_REVIEW.md): the tests a private upstream change (Chris Rudmin) adds to its per-development film
record, adapted to this project's photo record (M86, x100t_photo_*), approved runner, proposed default image.

  burst    FINE+RAW, CONTINUOUS: a burst on ACROS, the film changed to CLASSIC Neg., another burst
  chrome   Color Chrome STRONG: REALA ACE, then PROVIA            chromeref  PROVIA, then PROVIA
Pass: every photo of the second burst has the pixels of its last, JPEG and RAF name its film, and the PROVIA photo after REALA ACE has the
pixels of the same photo with no REALA ACE before it.

    python reports/m87_tools/record_runs.py run JOB ... [--workers N]     python reports/m87_tools/record_runs.py summary"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m87_tools import PROV  # noqa: E402  (installs the write guard)
from m87_tools.bracket_runs import FLAGS, RAW, RUNS, drive  # noqa: E402
from m87_tools.probe import launch  # noqa: E402
from x100t_dev import film_assets  # noqa: E402
from x100t_dev.custom_run import effects, text  # noqa: E402

BASE = ['--media', 'reports/custom-run/build7']
FILMS = {f.slug: f.value for f in film_assets.load()}
CHROME = text(effects((0, 0, 0, 0, 2, 0)))
OFF = text(effects((0,) * 6))
BURST = lambda slug: f'FILM{FILMS[slug]} WAIT1 BURST5 WAIT60'           # 1.5 s gave one FINE+RAW photo (run m87-rec-burst-pass1)


def jobs():
    return {'burst': (f"{OFF} {RAW} {drive(1)} {BURST('acros')} {BURST('classic-neg')}", None, 60),
            'chrome': (f"{CHROME} FILM{FILMS['reala-ace']} {drive(0)}", ['FILM0 WAIT1'], 30), 'chromeref': (f'{CHROME} FILM0 {drive(0)}', ['FILM0 WAIT1'], 30)}


def job(name):
    before, between, after = jobs()[name]
    shots = 0 if between is None else 2
    return name, launch('m87-rec-' + name, FLAGS + BASE + ['--shots', str(shots), '--after', str(after), '--drive', f'WAIT1 {before}',
                                                           '--between', '|'.join(between or ['WAIT1'])])


def summary():
    from x100t_dev.metadata_audit import maker_note
    film = lambda data: {k: maker_note(data)[k][2] for k in ('0x1401', '0x1003') if k in maker_note(data)}
    out = {}
    for name in ('burst', 'chrome', 'chromeref'):
        d = RUNS / f'm87-rec-{name}'
        run = d / 'run.json'
        rows = [dict(file=p.name, bytes=p.stat().st_size, maker=film(p.read_bytes())) for p in sorted(d.glob('*.JPG'))]
        for p in sorted(d.glob('*.RAF')):
            raf = p.read_bytes()
            at, size = (int.from_bytes(raf[i:i + 4], 'big') for i in (84, 88))
            rows.append(dict(file=p.name, bytes=len(raf), maker=film(raf[at:at + size])))
        out[name] = dict(failure=json.loads(run.read_text())['failure'] if run.exists() else 'not run', files=rows)
    pixels = lambda name, i: np.asarray(Image.open(sorted((RUNS / f'm87-rec-{name}').glob('*.JPG'))[i]).convert('RGB'), np.int16)
    n = len(list((RUNS / 'm87-rec-burst').glob('*.JPG')))
    neg = [i for i, row in enumerate(r for r in out['burst']['files'] if r['file'].endswith('.JPG')) if row['maker'] != out['burst']['files'][0]['maker']]
    pairs = [(('chrome', 1), ('chromeref', 1))] + [(('burst', i), ('burst', n - 1)) for i in neg]
    out['compare'] = []
    for a, b in pairs:
        try:
            d = np.abs(pixels(*a) - pixels(*b))
            out['compare'].append(dict(a=a, b=b, max=int(d.max())))
        except (IndexError, ValueError) as error:
            out['compare'].append(dict(a=a, b=b, error=str(error)))
    (PROV / 'record').mkdir(exist_ok=True)
    (PROV / 'record/summary.json').write_bytes(json.dumps(out, indent=1).encode() + b'\n')
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    if sys.argv[1] == 'summary':
        summary()
    else:
        names, workers = sys.argv[2:], 1
        if '--workers' in names:
            i = names.index('--workers')
            workers, names = int(names[i + 1]), names[:i]
        with ThreadPoolExecutor(workers) as pool:
            for name, code in pool.map(job, names):
                print(name, code, flush=True)
