# SPDX-License-Identifier: GPL-2.0-or-later
"""M51 run plan. Full emulated boots of build7 through x100t_dev.launch (approved fork plus code_buffer_commit), --native.
Emulator only; no camera.

Stages:
  watch   read-only memory watch (reads and writes, CPU and modelled bus) over upstream's X100T spill claim
          0x2488000-0x2568000 from the first instruction, on the paths upstream did not observe: every effect on the
          chart with recipe apply, save and favorite, PLAYBACK, then stock auto power-off; RAW+JPEG with every effect and
          power-off; the camera-side scene (film processing) with power-off
  validate  the M51 default build (size-optimized management code) re-running M48-M50 runs with their own arguments,
            each compared with its original (reports/m51_tools/check.py): every effect (JPEG, RAW+JPEG), card film 200
            on the scene, recipe apply, save, favorite, C2 recall, FILM EFFECTS RESET, playback and auto power-off
  spill     the same key runs with X100T_FX_SPILL=1 (emulator experiment: still-pass state at 0x2488000), each
            compared with its default-layout counterpart, one with a watch over the whole claimed range
Usage: python reports/m51_tools/runs.py STAGE [--workers N]"""
import argparse
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import QUALITY, keys, run  # noqa: E402
from m50_tools.runs import apply, favorite, save  # noqa: E402
from x100t_dev.custom_run import OUT, text  # noqa: E402

WATCH = ('--watch-ranges', DEV / 'reports/m51_tools/watch-spill.json')
LIBRARY = DEV / 'reports/m49-prov/cards/library.json'
EVERY = ((2, 1, 4, 2, 2, 2, 2, 7), 14)


def original(name):
    """An earlier milestone's job, by its run name, from its own run plan."""
    import m49_tools.runs as m49
    import m50_tools.runs as m50
    for module, stages in ((m49, ('library', 'manual')), (m50, ('films', 'save', 'fav'))):
        for stage in stages:
            for job, arguments in module.jobs(stage):
                if job == name:
                    return arguments
    raise KeyError(name)


VALIDATE = ('m49-manual-every', 'm49-manual-every-raw', 'm50-scene-card200', 'm49-lib-every', 'm50-save-every', 'm50-fav-assign',
            'm49-lib-c2', 'm49-lib-reset')
SPILL = ('m49-manual-every', 'm49-manual-every-raw', 'm50-scene-card200', 'm49-lib-every', 'm50-save-every')


def jobs(stage):
    values, film = EVERY
    if stage == 'watch':
        menus = keys(values, film=film).split() + apply(0) + save(37) + apply(1) + favorite(3) + ['PLAYBACK', 'WAIT2', 'PLAYBACK']
        return [('m51-watch-menus', ('--media', OUT / 'build7', '--chart', '--recipe-card', LIBRARY, *WATCH, '--halt', '--drive', text(menus))),
                ('m51-watch-raw', ('--media', OUT / 'build7', '--chart', '--big-card', *WATCH, '--halt', '--drive', keys(values, film=film, before=QUALITY))),
                ('m51-watch-scene', ('--media', OUT / 'build7', '--film-scene', 0.67, *WATCH, '--halt', '--drive', keys(values, film=film)))]
    if stage == 'validate':
        out = [('m51-v-' + name.split('-', 1)[1], original(name)) for name in VALIDATE]
        out.append(('m51-v-playback-off', ('--media', OUT / 'build7', '--chart', '--recipe-card', LIBRARY, '--halt',
                                           '--drive', text(apply(0) + ['PLAYBACK', 'WAIT2', 'PLAYBACK']))))
        return out
    if stage == 'spill':
        out = [('m51-s-' + name.split('-', 1)[1], original(name)) for name in SPILL]
        out.append(('m51-s-watch', (*original('m49-manual-every'), '--watch-ranges', DEV / 'reports/m51_tools/watch-spill.json')))
        # The rest of the claimed range, past the .spill extent: none of our state is there, so the watch cannot fill up.
        out.append(('m51-s-watch-rest', (*original('m49-manual-every-raw'), '--halt', '--watch-ranges', DEV / 'reports/m51_tools/watch-spill-rest.json')))
        return out
    raise SystemExit('unknown stage ' + stage)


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
