# SPDX-License-Identifier: GPL-2.0-or-later
"""M83 Track C (X100T_M83_PARTIAL_RECIPES.md): B-26 natively, on M79's card (reports/m79-prov/vignette/cards/
vignette.json, read only: A_VIG "Vignette Provia", tone_effects "vignette medium"; B_ROLL "Rolloff", Velvia,
"vignette weak, rolloff strong"), default build, approved emulator, native keys.

  m83-b26-list      RECIPES listed: both rows (M79/M82: A alone)
  m83-b26-apply     B applied: Velvia, VIGNETTE WEAK, shot
  m83-b26-dup       DUPLICATE RECIPE on B: the copy keeps "rolloff strong" (card saved)
  m83-b26-dup-cold  the duplicated card booted cold: three rows
  m83-b26-compare   A applied, COMPARE WITH CURRENT on B
  m83-b26-fav       B applied, FAVORITE RECIPES C2, VIGNETTE OFF, C2 selected: WEAK again
  m83-b26-update    B applied, VIGNETTE STRONG, UPDATE RECIPE on B, OK: the file now holds what the body can express

    python reports/m83_tools/recipe_runs.py [--workers N] [--stage a|b]"""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m83_tools import DEV, PROV  # noqa: E402  (installs the write guard)

sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import run  # noqa: E402
from m49_tools.runs import recipes  # noqa: E402
from m50_tools.runs import favorite  # noqa: E402
from m53_tools.runs import manage  # noqa: E402
from m64_tools.update_jobs import update  # noqa: E402
from m67_tools.recipe_runs import compare  # noqa: E402
from m79_tools.vignette_runs import media  # noqa: E402
from x100t_dev.custom_run import CREATIVE_ROW, DUPLICATE_ROW, select, text, vignette  # noqa: E402

CARD = DEV / 'reports/m79-prov/vignette/cards/vignette.json'
RUNS = DEV / 'reports/custom-run'


def peek():
    from x100t_dev import still_effects
    _, s = still_effects.build()
    f = PROV / 'recipes' / 'peek.json'
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps([['0x5f2600', '0x40'], ['0x5f0e80', '0x20'], ['0x5f2000', '0x40'], ['0x5f2a00', '0x100'],
                             [hex(s['x100t_fx_vignette']), '0x10']]) + '\n')
    return ('--peek', f)


def jobs(stage):
    base = (*media(), '--chart', *peek(), '--recipe-card', CARD)
    if stage == 'b':
        return [('m83-b26-dup-cold', ('--media', RUNS / 'm83-b26-dup', '--chart', *peek(), '--shots', 0,
                                      '--drive', text(recipes())))]
    return [('m83-b26-list', (*base, '--shots', 0, '--drive', text(recipes()))),
            ('m83-b26-apply', (*base, '--drive', text(recipes(1)))),
            ('m83-b26-dup', (*base, '--save-media', '--halt', '--drive', text(manage(DUPLICATE_ROW, 1) + recipes()))),
            ('m83-b26-compare', (*base, '--shots', 0, '--drive', text(recipes(0) + compare(1)))),
            ('m83-b26-fav', (*base, '--drive', text(recipes(1) + favorite(2) + vignette(0, CREATIVE_ROW) + select(2)))),
            ('m83-b26-update', (*base, '--save-media', '--halt',
                                '--drive', text(recipes(1) + vignette(3, CREATIVE_ROW) + update(1) + recipes())))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=3)
    parser.add_argument('--stage', default='a')
    args = parser.parse_args()
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(run, jobs(args.stage)):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
