# SPDX-License-Identifier: GPL-2.0-or-later
"""M85 section 11 (X100T_M85_RECIPES.md; modeled on M83's recipe_runs.py, written anew): partial favorites in the slots
and the cold boot M84 left UNEXERCISED, natively, on M79's card (reports/m79-prov/vignette/cards/vignette.json, read
only: A_VIG "Vignette Provia", tone_effects "vignette medium"; B_ROLL "Rolloff", Velvia, "vignette weak, rolloff
strong": a partial recipe), default build, approved emulator, native keys. Each job applies B, assigns it, turns
VIGNETTE OFF, and recalls the slot through stock SELECT CUSTOM SETTING; the shot and the peek of x100t_fx_vignette
show what the slot restored.

  m85-rcp-fav1       FAVORITE RECIPES C1, recalled from C1
  m85-rcp-fav7       FAVORITE RECIPES C7, recalled from C7
  m85-rcp-favsave    FAVORITE RECIPES C3, VIGNETTE OFF, card and memory saved (--save-media), halted
  m85-rcp-favcold    stage b: m85-rcp-favsave's media booted cold, C3 recalled through SELECT CUSTOM SETTING, shot

    python reports/m85_tools/recipe_runs.py [--stage a|b]"""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from m85_tools import DEV, PROV  # noqa: E402  (installs the write guard)

sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import run  # noqa: E402
from m49_tools.runs import recipes  # noqa: E402
from m50_tools.runs import favorite  # noqa: E402
from m79_tools.vignette_runs import media  # noqa: E402
from x100t_dev.custom_run import CREATIVE_ROW, select, text, vignette  # noqa: E402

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
        return [('m85-rcp-favcold', ('--media', RUNS / 'm85-rcp-favsave', '--chart', *peek(), '--drive', text(select(3))))]
    slot = lambda n: text(recipes(1) + favorite(n) + vignette(0, CREATIVE_ROW) + select(n))
    return [('m85-rcp-fav1', (*base, '--drive', slot(1))),
            ('m85-rcp-fav7', (*base, '--drive', slot(7))),
            ('m85-rcp-favsave', (*base, '--save-media', '--halt', '--shots', 0,
                                 '--drive', text(recipes(1) + favorite(3) + vignette(0, CREATIVE_ROW))))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=3)
    parser.add_argument('--stage', default='a')
    args = parser.parse_args()
    planned = jobs(args.stage)
    with ThreadPoolExecutor(min(args.workers, len(planned))) as pool:
        for name, code in pool.map(run, planned):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
