# SPDX-License-Identifier: GPL-2.0-or-later
"""M82 Track C native SMOOTH SKIN (X100T_M82_SMOOTH_SKIN.md): full emulated boots of the approved emulator through
CREATIVE EFFECTS > SMOOTH SKIN EFFECT (custom_run.smooth_skin) with the default image, which now links the engine.
Emulator only; no camera.

    python reports/m82_tools/skin_runs.py ui|native|native-b|plane [--workers N]

  ui        the CREATIVE EFFECTS page and the SMOOTH SKIN list with OFF, WEAK, STRONG chosen (screens)
  native    chart shots at each level; FINE, FINE+RAW and 65:24 at STRONG; every other effect with and without it;
            FILM EFFECTS RESET; C1 save and select both ways; recipe apply and recipe save; a saved card for the
            power cycle
  native-b  the saved card booted again (persistence)
  plane     M81's skin-tone host plane (reports/m81-prov/skin/plane-skin.bin) at OFF, WEAK and STRONG chosen natively,
            FINE: compared pixel for pixel with M81's development-build runs m81-skin-{off,weak,strong}
  compare   the smooth_skin recipe applied, then COMPARE WITH CURRENT (M67's keys) with nothing changed and with
            SMOOTH SKIN set to WEAK: the block's differing items (word 48) hold only SMOOTH SKIN (bit 21) in the second"""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import keys, run, size  # noqa: E402
from m49_tools.runs import recipes  # noqa: E402
from m79_tools.vignette_runs import EVERY, media, quality, reset_keys  # noqa: E402
from x100t_dev.custom_run import (BACK, CREATIVE_ROW, CREATIVE_ROW_NO_LIBRARY, OK, OUT, SKIN_ROW, save, select,  # noqa: E402
                                  smooth_skin, tab, text)

PROV = DEV / 'reports/m82-prov/skin'
PEEK_FILE = PROV / 'peek.json'
LEVELS = ('off', 'weak', 'strong')


def peek():
    """The live values (32 words), the settings file (512 bytes) and the SMOOTH SKIN report (x100t_fx_skin) at its
    address in the current default image."""
    from x100t_dev import still_effects
    PROV.mkdir(parents=True, exist_ok=True)
    _, symbols = still_effects.build()
    pairs = [['0x5f2c00', '0x80'], ['0x5f0c00', '0x200'], [hex(symbols['x100t_fx_skin']), '0x10']]
    PEEK_FILE.write_text(json.dumps(pairs) + '\n')
    return ('--peek', PEEK_FILE)


def recipe_card():
    """A: SMOOTH SKIN STRONG by FujiMod's smooth_skin key; B: an unknown level (the recipe is refused for that key)."""
    path = PROV / 'cards/skin.json'
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        body = dict(v=1, name='Skin Astia', film_simulation='Astia', smooth_skin='strong')
        other = dict(v=1, name='Skin Bad', film_simulation='Velvia', smooth_skin='ultra')
        spec = {'FUJIMOD/RECIPES/A_SKIN.JSN': json.dumps(body, indent=1) + chr(10),
                'FUJIMOD/RECIPES/B_BAD.JSN': json.dumps(other, indent=1) + chr(10), 'FUJIMOD/SETTINGS.JSN': '{}' + chr(10)}
        path.write_text(json.dumps(spec, indent=1, sort_keys=True) + chr(10))
    return path


def jobs(stage):
    p = peek()
    if stage == 'ui':
        page = tab(5, CREATIVE_ROW_NO_LIBRARY) + [OK, 'SHOW', f'ROW{SKIN_ROW}', 'SHOW', OK, 'SHOW', BACK]
        for level in range(3):
            page += [f'ROW{SKIN_ROW}', OK, f'ROW{level}', 'SHOW', OK, 'SHOW']
        page += [BACK, 'EXIT']
        return [('m82-k-ui', (*media(), '--shots', 0, *p, '--drive', text(page)))]
    if stage == 'native':
        chart = (*media(), '--chart', *p)
        out = [(f'm82-k-chart-{name}', (*chart, '--drive', text(smooth_skin(g)))) for g, name in enumerate(LEVELS)]
        out += [('m82-k-every-off', (*chart, '--drive', text(keys(EVERY).split()))),
                ('m82-k-every-strong', (*chart, '--drive', text(keys(EVERY).split() + smooth_skin(2)))),
                ('m82-k-fine-strong', (*chart, '--drive', text(quality(0) + smooth_skin(2)))),
                ('m82-k-fineraw-strong', (*chart, '--drive', text(quality(2) + smooth_skin(2)))),
                ('m82-k-l6524-strong', (*chart, '--drive', text(size(3) + smooth_skin(2)))),
                ('m82-k-reset', (*chart, '--drive', text(smooth_skin(2) + reset_keys()))),
                ('m82-k-c1', (*chart, '--drive', text(smooth_skin(1) + save(1) + smooth_skin(0) + select(1)))),
                ('m82-k-c1-off', (*chart, '--drive', text(smooth_skin(0) + save(1) + smooth_skin(2) + select(1)))),
                ('m82-k-recipe', (*media(), '--chart', '--recipe-card', recipe_card(), *p, '--drive', text(recipes(0)))),
                ('m82-k-recipe-save', (*media(), '--chart', '--recipe-card', recipe_card(), *p, '--save-media',
                                       '--drive', text(smooth_skin(1, CREATIVE_ROW) + tab(5, 37) + [OK, OK, 'SHOW', 'UP', OK, 'SHOW', BACK, 'EXIT', 'WAIT2']))),
                ('m82-k-keep', (*chart, '--save-media', '--drive', text(smooth_skin(2))))]
        return out
    if stage == 'plane':
        plane = DEV / 'reports/m81-prov/skin/plane-skin.bin'
        return [(f'm82-k-plane-{name}', (*media(), '--host-plane', plane, *p, '--drive', text(quality(0) + smooth_skin(g))))
                for g, name in enumerate(LEVELS)]
    if stage == 'compare':
        from m67_tools.recipe_runs import compare
        select = PROV / 'peek-select.json'
        select.write_text(json.dumps([['0x5f1800', '0x200'], ['0x5f2c00', '0x80'], [json.loads(PEEK_FILE.read_text())[2][0], '0x10']]) + '\n')
        card = (*media(), '--chart', '--peek', select, '--shots', 0, '--recipe-card', recipe_card())
        return [('m82-k-compare-same', (*card, '--drive', text(recipes(0) + compare(0)))),
                ('m82-k-compare-skin', (*card, '--drive', text(recipes(0) + smooth_skin(1, CREATIVE_ROW) + compare(0))))]
    if stage == 'native-b':
        return [('m82-k-keep-b', ('--media', OUT / 'm82-k-keep', '--chart', *p, '--drive', 'WAIT2'))]
    raise SystemExit('unknown stage ' + stage)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage')
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(run, jobs(args.stage)):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
