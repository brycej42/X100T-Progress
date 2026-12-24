# SPDX-License-Identifier: GPL-2.0-or-later
"""M81 Track F (X100T_M81_SMOOTH_SKIN.md): SMOOTH SKIN photographic validation through the approved emulator and
runner. A host plane (packed Y0 Y1 Cb Cr, written before the seam) holds skin-tone fields with fine luma texture at
three amplitudes, a hard-edged dark block, fine line pairs and a gradient; the pass runs at OFF (default build),
WEAK and STRONG (development builds, X100T_SMOOTH_SKIN_LEVEL), FINE. The same plane at L 65:24, and STRONG with
grain and VIGNETTE on (order), are run too. Measurement: skin_measure.py.
    python reports/m81_tools/skin_runs.py STAGE [--workers N]"""
import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import RUNS, LOG, size  # noqa: E402
from m80_tools.playback_runs import ROWS  # noqa: E402
from m79_tools.vignette_runs import media, quality  # noqa: E402
from x100t_dev.custom_run import text  # noqa: E402

PROV = DEV / 'reports/m81-prov/skin'
PLANE = PROV / 'plane-skin.bin'
LEVELS = {'off': '', 'weak': '1', 'strong': '2'}


def skin_plane():
    from x100t_dev.plane_probe import HEIGHT, WIDTH
    from x100t_dev.still_effects import PITCH
    if PLANE.exists():
        return PLANE
    PROV.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(81)
    half = WIDTH // 2
    y = np.full((HEIGHT, WIDTH), 168.0)
    # three textured skin fields (rows of the plane), fine white noise blurred over 2 px, sd 3, 6, 12
    for i, sd in enumerate((3.0, 6.0, 12.0)):
        n = rng.normal(0, 1, (HEIGHT // 4, WIDTH))
        n = (n + np.roll(n, 1, 0) + np.roll(n, 1, 1) + np.roll(np.roll(n, 1, 0), 1, 1)) / 2.0
        y[i * HEIGHT // 4:(i + 1) * HEIGHT // 4] += sd * n
    band = slice(3 * HEIGHT // 4, HEIGHT)
    xx = np.arange(WIDTH)
    y[band] = 40.0 + 180.0 * xx / (WIDTH - 1)                       # gradient
    y[band, WIDTH // 2:WIDTH // 2 + 600] = np.where((xx[:600] // 2) % 2, 220.0, 50.0)   # 2 px line pairs
    y[HEIGHT // 8:3 * HEIGHT // 8, WIDTH // 3:WIDTH // 3 + 800] = 45.0              # hard-edged dark block
    rows = np.zeros((HEIGHT, PITCH), np.uint8)
    packed = rows[:, :WIDTH * 2].reshape(HEIGHT, half, 4)
    yq = np.clip(np.rint(y), 0, 255).astype(np.uint8)
    packed[:, :, 0], packed[:, :, 1] = yq[:, 0::2], yq[:, 1::2]
    packed[:, :, 2], packed[:, :, 3] = 110, 152                   # skin chroma (Cb, Cr)
    packed[3 * HEIGHT // 4:, :, 2] = packed[3 * HEIGHT // 4:, :, 3] = 128
    PLANE.write_bytes(rows.tobytes())
    return PLANE


def peek():
    symbols = json.loads((DEV / 'reports/m81-prov/plan-skin2/plan.json').read_text())['symbols']
    f = PROV / 'peek.json'
    f.write_text(json.dumps([[hex(symbols['x100t_fx_skin']), '0x10'], ['0x5f2c00', '0x80']]) + '\n')
    return ('--peek', f)


def jobs(stage):
    plane = skin_plane()
    p = peek()
    if stage == 'levels':
        return [(f'm81-skin-{n}', lv, (*media(), '--host-plane', plane, *p, '--drive', text(quality(0)))) for n, lv in LEVELS.items()]
    if stage == 'wide':
        return [(f'm81-skin-l6524-{n}', lv, (*media(), '--host-plane', plane, *p, '--drive', text(quality(0) + size(ROWS['l6524']))))
                for n, lv in LEVELS.items() if n != 'weak']
    if stage == 'convert':
        # FINE+RAW with STRONG: the shot's JPEG is smoothed; the RAF is unchanged (not developed here)
        return [('m81-skin-raw-strong', '2', (*media(), '--host-plane', plane, *p, '--drive', text(quality(2))))]
    raise SystemExit('unknown stage ' + stage)


def run(job):
    name, level, arguments = job
    env = dict(os.environ)
    env.pop('X100T_SMOOTH_SKIN_LEVEL', None)
    if level:
        env['X100T_SMOOTH_SKIN_LEVEL'] = level
    command = [sys.executable, '-m', 'x100t_dev.launch', '--log', str(LOG), '--', '-m', 'x100t_dev.still_effects',
               '--output', str(RUNS / name), '--native', *map(str, arguments)]
    with open(RUNS / f'{name}.log', 'w') as log:
        code = subprocess.run(command, cwd=DEV, stdout=log, stderr=subprocess.STDOUT, env=env).returncode
    (RUNS / f'{name}.exit').write_text(f'{code}\n')
    return name, code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage')
    parser.add_argument('--workers', type=int, default=3)
    args = parser.parse_args()
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(run, jobs(args.stage)):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
