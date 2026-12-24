# SPDX-License-Identifier: GPL-2.0-or-later
"""M82 Track G measurements (X100T_M82_VIGNETTE_RECIPES.md): the settings and the pass's report of each m82-v-* run
(M79's peek reader: live value 22, the file's current set, x100t_fx_vignette), the recipe SAVE RECIPE wrote, and each
JPEG compared with M79's run of the same keys where one exists (m79-v-recipe).

    python reports/m82_tools/vignette_measure.py"""
import hashlib
import json
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'reports'))
from m79_tools.vignette_measure import peek  # noqa: E402

RUNS = DEV / 'reports/custom-run'
OUT = DEV / 'reports/m82-prov/vignette/runs.json'
REPORT = json.loads((DEV / 'reports/m82-prov/vignette/peek.json').read_text())[-1][0]


def jpeg(run):
    j = sorted((RUNS / run).glob('*.JPG'))
    return hashlib.sha256(j[0].read_bytes()).hexdigest() if j else None


def main():
    result = {}
    for run in ('m82-v-recipe', 'm82-v-recipe-b', 'm82-v-recipe-save', 'm82-v-compare', 'm82-v-c3'):
        if not (RUNS / run / 'run.json').exists():
            result[run] = dict(run_json=False, log_tail=(RUNS / (run + '.log')).read_text(errors='replace')[-200:])
            continue
        e = dict(peek=peek(run), jpeg_sha256=jpeg(run))
        # M79's reader takes the first other peeked range as the pass report; M82's peek also reads 0x5f1800, so the
        # report is read here from the address the peek file names last (x100t_fx_vignette)
        report = bytes.fromhex(json.loads((RUNS / run / 'run.json').read_text())['peek'][REPORT])
        status, grade, window, passes = struct.unpack('<4I', report[:16])
        e['peek']['pass'] = dict(status=status, grade=grade, window=[window & 0xffff, window >> 16], passes=passes)
        result[run] = e
    result['m82-v-recipe']['m79_jpeg_sha256'] = jpeg('m79-v-recipe')
    from fujimod._native.emulator import CardMedium
    card = CardMedium.restored((RUNS / 'm82-v-recipe-save/card.bin').read_bytes())
    result['m82-v-recipe-save']['saved_recipe'] = json.loads(bytes(card.read('/FUJIMOD/RECIPES/REC00001.JSN')))
    OUT.write_text(json.dumps(result, indent=1) + '\n')
    for run, e in result.items():
        print(run, json.dumps(e)[:400])


if __name__ == '__main__':
    main()
