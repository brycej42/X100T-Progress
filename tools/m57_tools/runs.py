# SPDX-License-Identifier: GPL-2.0-or-later
"""M57 run plan: native DATE STAMP and settings format 3. Full emulated boots of build7 through x100t_dev.launch
(approved fork plus code_buffer_commit), --native. Emulator only; no camera. The stamp is chosen through SHOOTING MENU 6 >
CREATIVE EFFECTS > DATE STAMP (custom_run.stamp). Each run's clock is fixed through X100T_CLOCK_SECONDS_2000.

Stages:
  page       CREATIVE EFFECTS and DATE STAMP pages and lists; each value set and the page reopened (value edges)
  page-final the same after the new value edges are recorded
  native     formats, styles, corners, sizes, borders, RAW+JPEG, films, recipes, SAVE, RESET, C1-C7, clocks, keep
  native-b   the cold boot from m57-n-keep
  migrate    format 2 and format 1 cards, damaged, future and missing files
Usage: python reports/m57_tools/runs.py STAGE [--workers N]"""
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
import json  # noqa: E402
from m47_tools.runs import LOG, QUALITY, RUNS, keys  # noqa: E402
from m49_tools.runs import recipes  # noqa: E402
from m50_tools.runs import films_card  # noqa: E402
from m56_tools.runs import reset  # noqa: E402
from x100t_dev.custom_run import (BACK, CREATIVE_ROW, CREATIVE_ROW_NO_LIBRARY, OK, OUT, borders, save, select, stamp, tab,  # noqa: E402
                                  text)
from m57_tools import cards  # noqa: E402

PEEK = ('--peek', DEV / 'reports/m57_tools/peek.json')
CHART = ('--media', OUT / 'build7', '--chart', *PEEK)
SCENE = ('--media', OUT / 'build7', '--film-scene', 0.67, *PEEK)
# Fixed clocks, seconds since 2000-01-01 00:00 (the camera's clock input).
CLOCKS = {
    'base': 846_234_000,        # 2026-10-25 09:00:00
    'single': 820_825_500,      # 2026-01-04 07:05:00: single-digit month, day and hour
    'leap': 762_523_200,        # 2024-02-29 12:00:00: a leap day
    'newyear': 852_076_680,     # 2026-12-31 23:58:00: the boot and shot run on into 2027
    # The emulated RTC accepts boot times before 2051-01-01 only (emulator/browser_factory.py, 0x5fee6600, the firmware's
    # limit), so 2099 and 2100 cannot be booted: those cases are host-only (tests/test_m57_stamp.py).
    'y50': 1_609_455_600,       # 2050-12-31 23:00:00: the last year the emulated clock reaches
    'zero': 0,                  # the harness's default boot clock, 2000-01-01 (what every earlier run used)
}


def run(job):
    """One launch, with its own clock."""
    name, clock, arguments = job
    output = RUNS / name
    command = [sys.executable, '-m', 'x100t_dev.launch', '--log', str(LOG), '--', '-m', 'x100t_dev.still_effects',
               '--output', str(output), '--native', *map(str, arguments)]
    env = dict(os.environ, X100T_CLOCK_SECONDS_2000=str(CLOCKS[clock]))
    with open(RUNS / f'{name}.log', 'w') as log:
        code = subprocess.run(command, cwd=DEV, stdout=log, stderr=subprocess.STDOUT, env=env).returncode
    (RUNS / f'{name}.exit').write_text(f'{code}\n')
    return name, code


def look(row=CREATIVE_ROW_NO_LIBRARY):
    """CREATIVE EFFECTS > DATE STAMP opened and shown, then out."""
    return tab(5, row) + [OK, 'ROW1', OK, 'SHOW', BACK, BACK, 'EXIT']


def jobs(stage):
    if stage in ('page', 'page-final'):
        suffix = '' if stage == 'page' else '-final'
        page = (tab(5, CREATIVE_ROW_NO_LIBRARY) + [OK, 'SHOW', 'ROW1', OK, 'SHOW'] +
                sum(([f'ROW{r}', OK, 'SHOW', BACK] for r in range(4)), []) + [BACK, 'SHOW', BACK, 'EXIT'])
        out = [(f'm57-u-page{suffix}', 'base', (*CHART, '--shots', 0, '--drive', text(page)))]
        for i in range(4):
            out.append((f'm57-u-values{i}{suffix}', 'base',
                        (*CHART, '--shots', 0, '--drive', text(stamp(1, i % 3, i, i % 2) + look()))))
        return out
    if stage == 'native':
        return native()
    if stage == 'native-b':
        return [('m57-n-keep-b', 'base', ('--media', OUT / 'm57-n-keep', '--chart', *PEEK, '--drive', 'WAIT2'))]
    if stage == 'migrate':
        return migrate()
    raise SystemExit('unknown stage ' + stage)


EVERY = (2, 1, 4, 2, 2, 2, 2, 7, 2, 2, 1)       # M56's every-effect values (grain to leaks)
CARDS = DEV / 'reports/m57-prov/cards'


def shot(base, on=1, style=0, fmt=0, corner=0, k=0, film=0, before=(), values=None, frame=None, row=CREATIVE_ROW_NO_LIBRARY):
    drive = list(before) + (keys(values, k=k, film=film).split() if values else keys(k=k, film=film).split())
    if frame is not None:
        drive += borders(1, frame, row)
    return (*base, '--drive', text(drive + stamp(on, style, fmt, corner, row)))


def recipe_card():
    CARDS.mkdir(parents=True, exist_ok=True)
    path = CARDS / 'stamp.json'
    if not path.exists():
        body = dict(v=1, name='Dated Velvia', film_simulation='Velvia', date_stamp='on', date_stamp_style='yellow',
                    date_stamp_format='day_month_year', date_stamp_corner='left')
        bad = dict(v=1, name='Bad Date', film_simulation='Provia', date_stamp='on', date_stamp_format='iso')
        spec = {'FUJIMOD/RECIPES/A_DATED.JSN': json.dumps(body, indent=1) + chr(10),
                'FUJIMOD/RECIPES/B_BAD.JSN': json.dumps(bad, indent=1) + chr(10), 'FUJIMOD/SETTINGS.JSN': '{}' + chr(10)}
        path.write_text(json.dumps(spec, indent=1, sort_keys=True) + chr(10))
    return path


def native():
    out = [('m57-n-off', 'base', (*CHART, '--drive', keys())),
           ('m57-n-off-zero', 'zero', (*CHART, '--drive', keys())),
           ('m57-n-off-set', 'base', shot(CHART, on=0, style=2, fmt=3, corner=1))]          # STAMP OFF ignores the rest
    out += [(f'm57-n-format{f}', 'base', shot(CHART, fmt=f)) for f in range(4)]
    out += [(f'm57-n-style{s}', 'base', shot(CHART, style=s)) for s in (1, 2)]
    out += [('m57-n-left', 'base', shot(CHART, corner=1)), ('m57-n-left-time', 'base', shot(CHART, corner=1, fmt=3, style=1))]
    clocks = (('single', 'single', 0), ('single-time', 'single', 3), ('leap', 'leap', 1), ('newyear', 'newyear', 2),
              ('y50', 'y50', 0), ('zero', 'zero', 0))
    out += [(f'm57-n-clock-{name}', clock, shot(CHART, fmt=f)) for name, clock, f in clocks]
    out += [(f'm57-n-size{k}', 'base', shot(CHART, k=k)) for k in range(1, 9)]
    out += [(f'm57-n-border{b}', 'base', shot(CHART, frame=b)) for b in range(5)]
    out += [(f'm57-n-border{b}-s11', 'base', shot(CHART, frame=b, k=8, corner=1)) for b in (0, 2, 4)]
    out += [('m57-n-raw-l32', 'base', shot(CHART, before=QUALITY)),
            ('m57-n-raw-l32-off', 'base', (*CHART, '--drive', text(QUALITY + keys().split()))),
            ('m57-n-raw-s11', 'base', shot(CHART, k=8, before=QUALITY, frame=4)),
            ('m57-n-scene-provia', 'base', shot(SCENE)), ('m57-n-scene-acros', 'base', shot(SCENE, film=20, style=1)),
            ('m57-n-scene-card200', 'base', ('--media', OUT / 'build7', '--film-scene', 0.67, '--recipe-card', films_card(), *PEEK,
                                             '--drive', text(keys(EVERY[:8] + (2, 1, 1), film=24).split() + stamp(1, 2, 2, 0)))),
            ('m57-n-scene-every', 'base', shot(SCENE, film=14, values=EVERY, frame=4, fmt=3)),
            ('m57-n-scene-every-nostamp', 'base', (*SCENE, '--drive', text(keys(EVERY, film=14).split() + borders(1, 4)))),
            ('m57-n-recipe', 'base', ('--media', OUT / 'build7', '--chart', '--recipe-card', recipe_card(), *PEEK, '--drive', text(recipes(0)))),
            ('m57-n-manual-velvia', 'base', shot(CHART, style=2, fmt=1, corner=1, film=3)),
            ('m57-n-save', 'base', ('--media', OUT / 'build7', '--chart', '--recipe-card', recipe_card(), *PEEK, '--save-media', '--drive',
                                    text(stamp(1, 1, 3, 1, CREATIVE_ROW) + tab(5, 37) + [OK, OK, 'SHOW', 'UP', OK, 'SHOW', BACK, 'EXIT', 'WAIT2'])))]
    for choice in ('ok', 'cancel', 'back'):
        out.append((f'm57-n-reset-{choice}', 'base', (*CHART, '--drive', text(keys(EVERY).split() + borders(1, 2) + stamp(1, 2, 1, 1) + reset(choice)))))
    for slot, (style, fmt, corner) in {1: (0, 0, 0), 2: (1, 1, 1), 3: (2, 2, 0), 4: (0, 3, 1), 5: (1, 0, 0), 6: (2, 3, 0), 7: (0, 2, 1)}.items():
        out.append((f'm57-n-c{slot}', 'base', (*CHART, '--drive', text(stamp(1, style, fmt, corner) + save(slot) + stamp(0) + select(slot)))))
        # build7's ASTIA (1) and live effects (grain WEAK, FX BLUE WEAK) are saved with the stamp, as in M56.
        out.append((f'm57-n-manual-c{slot}', 'base', shot(CHART, style=style, fmt=fmt, corner=corner, film=1, values=(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0))))
    out += [('m57-n-keep', 'base', (*CHART, '--save-media', '--drive', text(stamp(1, 0, 2, 1)))),
            ('m57-n-tabs', 'base', ('--media', OUT / 'build7', '--shots', 0, '--drive', text(['OPEN', 'LEFT', 'CURSOR', 'SHOW'] + ['DOWN', 'CURSOR', 'SHOW'] * 9 + ['EXIT', 'PLAYBACK', 'WAIT2', 'OPEN', 'LEFT', 'CURSOR', 'SHOW'] + ['DOWN', 'CURSOR', 'SHOW'] * 5 + ['EXIT', 'PLAYBACK'])))]
    return out


def migrate():
    """Cards prepared by m57_tools.cards from kept M56 and M57 media; each is booted and shot as it is."""
    prepared = cards.prepare()
    out = []
    for name, path in prepared.items():
        out.append((f'm57-m-{name}', 'base', ('--media', path, '--chart', *PEEK, '--drive', 'WAIT2')))
    # A migrated card: one change, saved; then the card is booted again (stage migrate-b).
    out.append(('m57-m-m56-save', 'base', ('--media', prepared['m56'], '--chart', *PEEK, '--save-media', '--drive', text(stamp(1, 1, 0, 0)))))
    out.append(('m57-m-future-save', 'base', ('--media', prepared['future'], '--chart', *PEEK, '--save-media', '--drive', text(stamp(1, 2, 0, 0)))))
    return out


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
