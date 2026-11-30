# SPDX-License-Identifier: GPL-2.0-or-later
"""M43 run plan: IMAGE SIZE drives, native grain through the effects menu, stock films, films with grain, a custom
setting recall, and grain persistence over a power-off. Every run is a full emulated boot of build7 media through
custom_run.run (x100t_dev.launch, the approved fork, with the local code_buffer_commit correction), --native.

Every setting is chosen by native keys before the shot, so the card's saved values (build7 arms grain WEAK and
ASTIA) never decide a result:
- IMAGE SIZE: SHOOTING MENU 1, three rows above FILM SIMULATION (screenshots in m43-size-explore), then the picker's
  k-th entry, in stock's order L 3:2, L 16:9, L 1:1, M 3:2, M 16:9, M 1:1, S 3:2, S 16:9, S 1:1.
- Grain: the effects tab's GRAIN row, ROUGHNESS (0 OFF, 1 WEAK, 2 STRONG) and SIZE (0 SMALL, 1 LARGE).
- Film: FILM<v>, which checks the film reached (still_effects.pick_film).
The grain seed is the fixed default (seed mode 0) for reproducible comparisons. Emulator only; no camera.

Usage: python reports/m43_tools/runs.py STAGE [--workers N]   (stages: main, restart)"""
import argparse
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src')]
from x100t_dev.custom_run import EFFECTS_TAB, GRAIN_ROW, OUT, batch, group, select, tab, text  # noqa: E402

SIZES = ('L-3x2', 'L-16x9', 'L-1x1', 'M-3x2', 'M-16x9', 'M-1x1', 'S-3x2', 'S-16x9', 'S-1x1')
MEDIA = ('--media', OUT / 'build7', '--lamps')


def size(k):
    return ['OPEN', 'FILMROW', 'UP', 'UP', 'UP', 'EXE_M'] + ['DOWN'] * k + ['EXE_M', 'EXIT']


def grain(roughness, grain_size=0):
    return tab(EFFECTS_TAB, GRAIN_ROW) + group(roughness, grain_size) + ['EXIT']


def keys(k=0, roughness=0, grain_size=0, film=0, extra=()):
    return text(size(k) + grain(roughness, grain_size) + list(extra) + [f'FILM{film}'])


def jobs(stage):
    if stage == 'main':
        out = [(f'm43-size-{SIZES[k]}', (*MEDIA, '--drive', keys(k))) for k in range(9)]
        out += [('m43-grain-weak-small', (*MEDIA, '--drive', keys(0, 1, 0))),
                ('m43-grain-strong-small', (*MEDIA, '--drive', keys(0, 2, 0))),
                ('m43-grain-strong-small-repeat', (*MEDIA, '--drive', keys(0, 2, 0))),
                ('m43-grain-strong-large', (*MEDIA, '--drive', keys(0, 2, 1))),
                ('m43-grain-strong-M-16x9', (*MEDIA, '--drive', keys(4, 2, 0))),
                ('m43-grain-strong-S-1x1', (*MEDIA, '--drive', keys(8, 2, 0))),
                ('m43-film-velvia', (*MEDIA, '--drive', keys(0, 0, 0, 3))),
                ('m43-film-astia', (*MEDIA, '--drive', keys(0, 0, 0, 1))),
                ('m43-film-eterna', (*MEDIA, '--drive', keys(0, 0, 0, 14))),
                ('m43-film-eterna-strong', (*MEDIA, '--drive', keys(0, 2, 0, 14))),
                ('m43-film-acros', (*MEDIA, '--drive', keys(0, 0, 0, 20))),
                ('m43-film-acros-strong', (*MEDIA, '--drive', keys(0, 2, 0, 20))),
                ('m43-film-card200', (*MEDIA, '--drive', keys(0, 0, 0, 200))),
                ('m43-film-card200-strong', (*MEDIA, '--drive', keys(0, 2, 0, 200))),
                # C1 holds Velvia with grain STRONG LARGE (custom_run.SLOTS); recall it after setting grain OFF.
                ('m43-recall-c1', (*MEDIA, '--drive', text(size(0) + grain(0, 0) + select(1)))),
                ('m43-restart-set', (*MEDIA, '--shots', 0, '--save-media', '--halt', '--drive', text(size(0) + grain(2, 1))))]
        return out
    if stage == 'cards':
        # Card film 200 is picker value 24 when the card carries film recipes (cap16-200, M10); the main stage's
        # FILM200 was a run-plan error (not a picker value) and is kept as failed.
        card = ('--recipe-card', DEV / 'reports/native-recipes/m10/cap16.json')
        return [('m43-film-card24', (*MEDIA, *card, '--drive', keys(0, 0, 0, 24))),
                ('m43-film-card24-strong', (*MEDIA, *card, '--drive', keys(0, 2, 0, 24))),
                ('m43-film-eterna-cards', (*MEDIA, *card, '--drive', keys(0, 0, 0, 14))),
                # OFF twice: grain OFF must reproduce the baseline exactly.
                ('m43-size-L-3x2-repeat', (*MEDIA, '--drive', keys(0)))]
    if stage == 'restart':
        # The second boot keeps the first's camera memory and card: no grain keys are pressed.
        return [('m43-restart-shot', ('--media', OUT / 'm43-restart-set', '--lamps', '--drive', 'FILM0'))]
    raise SystemExit('unknown stage')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('main', 'restart', 'cards'))
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    batch(jobs(args.stage), args.workers)


if __name__ == '__main__':
    main()
