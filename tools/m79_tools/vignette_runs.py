# SPDX-License-Identifier: GPL-2.0-or-later
"""M79 native VIGNETTE (X100T_M79_NATIVE_VIGNETTE.md). Full emulated boots of the approved emulator through
x100t_dev.launch, --native, with the current sources. Every setting is chosen by native keys: CREATIVE EFFECTS >
VIGNETTE (custom_run.vignette), and the other effects through their pages. Emulator only; no camera.

Stages:
  ui        CREATIVE EFFECTS, the VIGNETTE list, each of OFF, WEAK, MEDIUM, STRONG chosen (screens)
  scenes    host-written planes (flat 128, flat 200, low 40, smooth gradient, texture), OFF and each grade
  native    the chart: OFF, WEAK, MEDIUM, STRONG; with GRAIN, HALATION, CLARITY and Color Chrome; NORMAL, FINE and
            ULTRAFINE; FINE+RAW; L 65:24, L 4:3, L 5:4; FILM EFFECTS RESET; C1 save and recall; a recipe with
            tone_effects; persistence (keep, then the cold boot in native-b)
  native-b  the cold boots of the kept cards

Usage: python reports/m79_tools/vignette_runs.py STAGE [--workers N]"""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import keys, run, size  # noqa: E402
from m49_tools.runs import recipes  # noqa: E402
from x100t_dev.custom_run import (BACK, CREATIVE_ROW, CREATIVE_ROW_NO_LIBRARY, OK, OUT, VIGNETTE_ROW, save, select,  # noqa: E402
                                  tab, text, vignette)

PROV = DEV / 'reports/m79-prov/vignette'
PEEK_FILE = PROV / 'peek.json'
GRADES = ('off', 'weak', 'medium', 'strong')
OFF = (0,) * 8
EVERY = (2, 1, 3, 0, 2, 2, 1, 3)          # grain STRONG LARGE, halation STRONG WARM MEDIUM, Chrome and FX Blue STRONG, clarity +3
QUALITY_ROWS = {'fine': 0, 'normal': 1, 'fineraw': 2}
NATIVE_SIZES = {'l6524': 3, 'l43': 4, 'l54': 5}    # IMAGE SIZE picker rows (M75/M76 native list: L 3:2, 16:9, 1:1, 65:24, 4:3, 5:4, ...)


def peek():
    """The live values (32 words), the settings file (512 bytes) and the VIGNETTE report (x100t_fx_vignette)."""
    PROV.mkdir(parents=True, exist_ok=True)
    symbols = json.loads((DEV / 'reports/m79-prov/plan-vig1/plan.json').read_text())['symbols']
    pairs = [['0x5f2c00', '0x80'], ['0x5f0c00', '0x200'], [hex(symbols['x100t_fx_vignette']), '0x10']]
    PEEK_FILE.write_text(json.dumps(pairs) + '\n')
    return ('--peek', PEEK_FILE)


def quality(row):
    """IMAGE QUALITY from SHOOTING 1: FILMROW then UP x2, picker row (0 FINE, 1 NORMAL, 2 FINE+RAW; ULTRAFINE separately)."""
    return ['OPEN', 'FILMROW', 'UP', 'UP', 'EXE_M'] + ['DOWN'] * row + ['EXE_M', 'EXIT']


def planes():
    """Host planes (packed Y0 Y1 Cb Cr, still_effects' layout): flat 128 and 200, low 40, a smooth diagonal gradient."""
    from x100t_dev.plane_probe import HEIGHT, WIDTH
    from x100t_dev.still_effects import PITCH
    out = {}
    PROV.mkdir(parents=True, exist_ok=True)
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH // 2]
    for name, luma in (('flat128', np.full((HEIGHT, WIDTH // 2), 128.0)), ('flat200', np.full((HEIGHT, WIDTH // 2), 200.0)),
                       ('low40', np.full((HEIGHT, WIDTH // 2), 40.0)),
                       ('gradient', 60.0 + 140.0 * (xx / (WIDTH // 2 - 1) * 0.5 + yy / (HEIGHT - 1) * 0.5))):
        path = PROV / f'plane-{name}.bin'
        if not path.exists():
            rows = np.zeros((HEIGHT, PITCH), np.uint8)
            packed = rows[:, :WIDTH * 2].reshape(HEIGHT, WIDTH // 2, 4)
            packed[:, :, 0] = packed[:, :, 1] = np.clip(np.rint(luma), 0, 255).astype(np.uint8)
            packed[:, :, 2] = packed[:, :, 3] = 128
            path.write_bytes(rows.tobytes())
        out[name] = path
    return out


def media():
    return ('--media', OUT / 'build7')


def jobs(stage):
    p = peek()
    if stage == 'ui':
        page = tab(5, CREATIVE_ROW_NO_LIBRARY) + [OK, 'SHOW', f'ROW{VIGNETTE_ROW}', 'SHOW', OK, 'SHOW', BACK]
        for grade in range(4):
            page += [f'ROW{VIGNETTE_ROW}', OK, f'ROW{grade}', 'SHOW', OK, 'SHOW']
        page += [BACK, 'EXIT']
        return [('m79-v-ui', (*media(), '--shots', 0, *p, '--drive', text(page)))]
    if stage == 'scenes':
        out = []
        for scene, path in planes().items():
            for g, grade in enumerate(GRADES):
                out.append((f'm79-v-{scene}-{grade}', (*media(), '--host-plane', path, *p, '--drive', text(vignette(g)))))
        for g in (0, 3):
            out.append((f'm79-v-texture-{GRADES[g]}', (*media(), '--texture', 24, *p, '--drive', text(vignette(g)))))
        return out
    if stage == 'native':
        chart = (*media(), '--chart', *p)
        out = [(f'm79-v-chart-{grade}', (*chart, '--drive', text(vignette(g)))) for g, grade in enumerate(GRADES)]
        out += [('m79-v-every-off', (*chart, '--drive', text(keys(EVERY).split()))),
                ('m79-v-every-strong', (*chart, '--drive', text(keys(EVERY).split() + vignette(3))))]
        for q, row in QUALITY_ROWS.items():
            for g in (0, 3):
                out.append((f'm79-v-{q}-{GRADES[g]}', (*chart, '--drive', text(quality(row) + vignette(g)))))
        for s, row in NATIVE_SIZES.items():
            for g in (0, 3):
                out.append((f'm79-v-{s}-{GRADES[g]}', (*chart, '--drive', text(size(row) + vignette(g)))))
        out += [('m79-v-reset', (*chart, '--drive', text(vignette(3) + reset_keys()))),
                ('m79-v-c1', (*chart, '--drive', text(vignette(2) + save(1) + vignette(0) + select(1)))),
                ('m79-v-c1-off', (*chart, '--drive', text(vignette(0) + save(1) + vignette(3) + select(1)))),
                ('m79-v-recipe', (*media(), '--chart', '--recipe-card', recipe_card(), *p, '--drive', text(recipes(0)))),
                ('m79-v-recipe-save', (*media(), '--chart', '--recipe-card', recipe_card(), *p, '--save-media',
                                       '--drive', text(vignette(1, CREATIVE_ROW) + tab(5, 37) + [OK, OK, 'SHOW', 'UP', OK, 'SHOW', BACK, 'EXIT', 'WAIT2']))),
                ('m79-v-keep', (*chart, '--save-media', '--drive', text(vignette(2))))]
        return out
    if stage == 'native-b':
        return [('m79-v-keep-b', ('--media', OUT / 'm79-v-keep', '--chart', *p, '--drive', 'WAIT2'))]
    raise SystemExit('unknown stage ' + stage)


def reset_keys():
    """FILM EFFECTS RESET (custom_run.PAGE_RESET_ROW on FILM EFFECTS), OK on OK in stock's confirmation."""
    from x100t_dev.custom_run import PAGE_RESET_ROW
    return tab(5, 35) + [OK, f'ROW{PAGE_RESET_ROW}', OK, OK, 'SHOW', 'UP', OK, BACK, 'EXIT']


def recipe_card():
    """A: VIGNETTE MEDIUM by FujiMod's tone_effects text; B: a tone text this body cannot apply (skipped, partial)."""
    path = PROV / 'cards/vignette.json'
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        body = dict(v=1, name='Vignette Provia', film_simulation='Provia', tone_effects='vignette medium')
        other = dict(v=1, name='Rolloff', film_simulation='Velvia', tone_effects='vignette weak, rolloff strong')
        spec = {'FUJIMOD/RECIPES/A_VIG.JSN': json.dumps(body, indent=1) + chr(10),
                'FUJIMOD/RECIPES/B_ROLL.JSN': json.dumps(other, indent=1) + chr(10), 'FUJIMOD/SETTINGS.JSN': '{}' + chr(10)}
        path.write_text(json.dumps(spec, indent=1, sort_keys=True) + chr(10))
    return path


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
