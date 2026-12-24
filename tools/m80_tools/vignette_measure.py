# SPDX-License-Identifier: GPL-2.0-or-later
"""M80 Track F measurements (X100T_M80_VIGNETTE.md): M79's measurement (reports/m79_tools/vignette_measure.py, unchanged
functions) applied to the m80-v-* runs of reports/m80_tools/vignette_runs.py, each STRONG run against its OFF twin.

    python reports/m80_tools/vignette_measure.py OUT.json"""
import json
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'reports')]
from m79_tools.vignette_measure import RUNS, compare, peek  # noqa: E402


def main(out):
    runs = sorted(p.name for p in RUNS.iterdir() if p.is_dir() and p.name.startswith('m80-v-') and (p / 'run.json').exists())
    result = {}
    for run in runs:
        entry = dict(peek=peek(run))
        jpegs = sorted((RUNS / run).glob('*.JPG'))
        entry['files'] = {j.name: j.stat().st_size for j in sorted((RUNS / run).glob('DSCF*'))}
        if run.endswith('-strong') and jpegs:
            partner = run[:-len('strong')] + 'off'
            pj = sorted((RUNS / partner).glob('*.JPG')) if (RUNS / partner).is_dir() else []
            if pj:
                entry['vs_off'] = dict(compare(jpegs[0], pj[0]), partner=partner)
        result[run] = entry
    Path(out).write_text(json.dumps(result, indent=1) + '\n')
    for run, e in result.items():
        v = e.get('vs_off', {})
        print(run, e['peek'].get('failure'), e['peek'].get('live_vignette'), e['peek'].get('pass'), e['files'],
              *(round(v[k], 3) if isinstance(v.get(k), float) else v.get(k)
                for k in ('size', 'outer_falloff_ev', 'corner_spread_ev', 'largest_band_residual_ev')))


if __name__ == '__main__':
    main(sys.argv[1])
