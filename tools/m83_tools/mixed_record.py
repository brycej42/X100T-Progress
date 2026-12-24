# SPDX-License-Identifier: GPL-2.0-or-later
"""M83 Track B (X100T_M83_NATIVE_PLAYBACK.md): per-frame record of the mixed-card playback jobs (m60/qual80/m83-pb-mixed2-{G,A},
cold boots from a 13-file card), read only. For each SAVE step: the frame shown (in card order, starting on the newest),
its source file and both screens' SHA-256; frames whose screens agree are marked identical.

    python reports/m83_tools/mixed_record.py      (writes reports/m83-prov/playback/mixed2.json)"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m83_tools import PROV  # noqa: E402  (installs the write guard)

Q = Path('<HOME>/Documents/Fuji-X100T/m59-experimental/m60/qual80')
SOURCES = (['m80-pb-info-l32', 'm80-pb-info-l169', 'm82-sr-m169', 'm82-sr-m11', 'm82-sr-s32'] +
           [f'm80-pb-info-l{r}' for r in ('6524', '43', '54', '176', '235', '76')] + ['m80-pb-info-m6524', 'm80-pb-info-s6524'])


def main():
    reports = {st: json.loads((Q / f'm83-pb-mixed2-{st}' / 'report.json').read_text()) for st in 'GA'}
    saves = {st: [s for s in r['steps'] if s['step'] == 'SAVE'] for st, r in reports.items()}
    order = [len(SOURCES)] + list(range(1, len(SOURCES)))      # playback opens on the newest frame, then wraps to 0001
    rows = []
    for i, frame in enumerate(order):
        g, a = saves['G'][i], saves['A'][i]
        rows.append(dict(frame=f'DSCF{frame:04d}', source=SOURCES[frame - 1], screen_G=g.get('png'), sha_G=g.get('png_sha'),
                         screen_A=a.get('png'), sha_A=a.get('png_sha'), identical=g.get('png_sha') == a.get('png_sha'),
                         errors=[s.get('screenshot_error') for s in (g, a) if s.get('screenshot_error')]))
    out = dict(steps={st: len(r['steps']) for st, r in reports.items()},
               failures={st: [s['failure'] for s in r['steps'] if s.get('failure')] for st, r in reports.items()},
               code_sha256=reports['G']['code_sha256'], plan_blob=reports['G']['plan_blob'], frames=rows)
    p = PROV / 'playback' / 'mixed2.json'
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, indent=1) + '\n')
    for r in rows:
        print(r['frame'], r['source'], 'identical' if r['identical'] else 'differs', r['errors'] or '')


if __name__ == '__main__':
    main()
