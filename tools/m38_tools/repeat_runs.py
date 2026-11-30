# SPDX-License-Identifier: GPL-2.0-or-later
"""M38 Gate 4 repeatability: the M37 P1 route (hidden Velvia, OK on the stored film, recall C1, shot, --halt) run plainly
through still_effects, several times. M37's run of this exact drive ended in a clean supply-off; M38's first plain run
ended in a model refusal at the bus1 controller. Emulator only; no camera.

Usage: python reports/m38_tools/repeat_runs.py NAME [NAME ...]"""
import json
import sys

sys.path.insert(0, 'src')
sys.path.insert(0, 'reports')
from m38_tools.crash_runs import VARIANTS  # noqa: E402
from x100t_dev.custom_run import OUT, batch, text  # noqa: E402

CARD, KEYS, _ = VARIANTS['no-change']
ARGS = ('--media', OUT / 'build7', '--lamps', '--recipe-card', CARD, '--drive', text(KEYS), '--halt', '--save-media')


def main():
    batch([(name, ARGS) for name in sys.argv[1:]], 2)
    for name in ['m37-p1-hidden-ok', 'm38-plain-no-change', *sys.argv[1:]]:
        r = json.loads((OUT / name / 'run.json').read_text())
        print(name, r['halt']['kind'], r['halt']['second'], r['halt']['modes'], r['shots'][0]['modes']['instructions'],
              r['photos'][0]['sha256'][:12], flush=True)


if __name__ == '__main__':
    main()
