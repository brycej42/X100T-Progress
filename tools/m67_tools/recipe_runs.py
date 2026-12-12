# SPDX-License-Identifier: GPL-2.0-or-later
"""M67 active recipe, UNSELECT RECIPE and COMPARE WITH CURRENT runs (X100T_M67_ACTIVE_RECIPE.md,
X100T_M67_RECIPE_COMPARISON.md). Full emulated boots of build7 through x100t_dev.launch (approved emulator plus
code_buffer_commit), --native, the M49 library card; every action by native keys through CREATIVE EFFECTS' rows.
Peeks are read after each run ends, so every run ends in the state it checks. Emulator only; no camera.

    python reports/m67_tools/recipe_runs.py a [--workers N]
    python reports/m67_tools/recipe_runs.py check OUT.json

Library positions on the M49 card: A_PROV 0 (Bright Provia), B_CC 1 (Classic Chrome Street), C_ACROS 2 (Acros Grain,
grain STRONG LARGE). With a library the M67 rows follow CREATIVE EFFECTS (42): UNSELECT RECIPE 43, COMPARE WITH CURRENT 44.
x100t_fx_select (0x5f1800): UNSELECT's block words 0-63 (40 done, 41 refused, 43 status, 47 planned; 48-51 the active
file name), COMPARE's block words 64-127 (its word 48: differing items, 49: GLOBAL items, 50: comparisons made since boot).

Runs:
  apply            Acros Grain applied: the active file is C_ACROS.JSN
  unselect         applied, then UNSELECT RECIPE on Acros Grain, confirmed: no active recipe, live values unchanged
  unselect-cancel  the same, canceled: still active
  unselect-other   applied, UNSELECT RECIPE on Bright Provia: refused (-51), still active
  unselect-none    nothing applied, UNSELECT RECIPE on Acros Grain: refused, nothing active
  compare-same     applied, COMPARE on Acros Grain: 0 different
  compare-one      applied, Color Chrome STRONG set live: 1 different (CHROME)
  compare-many     applied, grain WEAK SMALL, Color Chrome WEAK, clarity -2 live: 3 different (GRAIN, CHROME, CLARITY)
  compare-film     applied, COMPARE on Classic Chrome Street: FILM among the differences
  compare-global   GRAIN EFFECT GLOBAL with grain WEAK SMALL live, applied (grain kept): GRAIN counted GLOBAL, not different
  delete           applied, DELETE RECIPE on Acros Grain: no active recipe
  recall           applied, C1 recalled: no active recipe"""
import argparse
import json
import os
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import LOG, RUNS  # noqa: E402
from m49_tools.runs import recipes  # noqa: E402
from m66_tools.control_runs import policy  # noqa: E402
from x100t_dev.custom_run import BACK, CREATIVE_ROW, DELETE_ROW, OK, OUT, effects, select, tab, text  # noqa: E402

CLOCK = 846_234_000
PEEK_FILE = DEV / 'reports/m67_tools/peek-select.json'
SELECT, VALUES = 0x5f1800, 0x5f2c00
LIBRARY = DEV / 'reports/m49-prov/cards/library.json'
CARD = ('--media', OUT / 'build7', '--chart', '--peek', PEEK_FILE, '--shots', 0, '--recipe-card', LIBRARY)
EFFECTS_TAB, UNSELECT_ROW, COMPARE_ROW = 5, CREATIVE_ROW + 1, CREATIVE_ROW + 2
BRIGHT_PROVIA, CLASSIC_CHROME, ACROS_GRAIN = 0, 1, 2
ACROS_VALUES = (2, 1, 0, 0, 0, 0, 0, 0)
CHROME_STRONG = (2, 1, 0, 0, 2, 0, 0, 0)
MANY = (1, 0, 0, 0, 1, 0, 0, 7)
WEAK_SMALL = (1, 0, 0, 0, 0, 0, 0, 0)
PREFIX = 'm67-r'
DONE, REFUSED, STATUS, PLANNED, ACTIVE = 40, 41, 43, 47, 48
COMPARE_BLOCK = 64
ITEMS = ("FILM", "ISO", "DR", "WB", "WB SHIFT", "HIGHLIGHT", "SHADOW", "COLOR", "SHARPNESS", "NR", "GRAIN", "HALATION",
         "CHROME", "FX BLUE", "CLARITY", "LEAKS", "BORDERS", "STAMP", "NEGATIVE", "MONO")


def manage(row, position, confirm=True):
    """UNSELECT RECIPE or DELETE RECIPE (M53's manage keys): the recipe at position, OK or CANCEL, out of the menu."""
    return tab(EFFECTS_TAB, row) + [OK, f'ROW{position}', 'SHOW', OK, 'SHOW'] + (['UP', OK] if confirm else [OK]) + \
        ['SHOW', BACK, 'EXIT', 'WAIT2']


def compare(position):
    """COMPARE WITH CURRENT on the recipe at position; its screen, OK (on stock's default CANCEL) closes it; out of the
    menu."""
    return tab(EFFECTS_TAB, COMPARE_ROW) + [OK, f'ROW{position}', 'SHOW', OK, 'SHOW', OK, 'SHOW', BACK, 'EXIT', 'WAIT2']


def jobs(stage):
    if stage != 'a':
        raise SystemExit(stage)
    applied = recipes(ACROS_GRAIN)
    out = [
        ('apply', applied),
        ('unselect', applied + manage(UNSELECT_ROW, ACROS_GRAIN)),
        ('unselect-cancel', applied + manage(UNSELECT_ROW, ACROS_GRAIN, False)),
        ('unselect-other', applied + manage(UNSELECT_ROW, BRIGHT_PROVIA)),
        ('unselect-none', manage(UNSELECT_ROW, ACROS_GRAIN)),
        ('compare-same', applied + compare(ACROS_GRAIN)),
        ('compare-one', applied + effects(CHROME_STRONG) + compare(ACROS_GRAIN)),
        ('compare-many', applied + effects(MANY) + compare(ACROS_GRAIN)),
        ('compare-film', applied + compare(CLASSIC_CHROME)),
        ('compare-global', effects(WEAK_SMALL) + policy(0, 1, CREATIVE_ROW) + applied + compare(ACROS_GRAIN)),
        ('delete', applied + manage(DELETE_ROW, ACROS_GRAIN)),
        ('recall', applied + select(1)),
    ]
    return [(f'{PREFIX}-{name}', (*CARD, '--drive', text(drive))) for name, drive in out]


def run(job):
    name, arguments = job
    output = RUNS / name
    command = [sys.executable, '-m', 'x100t_dev.launch', '--log', str(LOG), '--', '-m', 'x100t_dev.still_effects',
               '--output', str(output), '--native', *map(str, arguments)]
    env = dict(os.environ, X100T_CLOCK_SECONDS_2000=str(CLOCK))
    with open(RUNS / f'{name}.log', 'w') as log:
        code = subprocess.run(command, cwd=DEV, stdout=log, stderr=subprocess.STDOUT, env=env).returncode
    (RUNS / f'{name}.exit').write_text(f'{code}\n')
    return name, code


def name_at(words, at):
    raw = struct.pack('<4I', *words[at:at + 4])
    return raw.split(b'\0', 1)[0].decode('latin-1')


def bits(mask):
    return [ITEMS[i] for i in range(len(ITEMS)) if mask >> i & 1]


def peeks(name):
    report = json.loads((RUNS / name / 'run.json').read_text())
    p = report.get('peek', {})
    words = struct.unpack('<128I', bytes.fromhex(p[hex(SELECT)]))
    values = struct.unpack('<32I', bytes.fromhex(p[hex(VALUES)]))
    return report, list(words), list(values)


def signed(w):
    return w - (1 << 32) if w >> 31 else w


def check(out):
    results = {}
    for name, _ in jobs('a'):
        short = name[len(PREFIX) + 1:]
        if not (RUNS / name / 'run.json').exists():
            results[short] = dict(passed=False, missing=True)
            continue
        report, w, values = peeks(name)
        c = w[COMPARE_BLOCK:]
        facts = dict(failure=report.get('failure'), active=name_at(w, ACTIVE), unselect=dict(done=w[DONE], refused=w[REFUSED],
                     status=signed(w[STATUS]), planned=w[PLANNED]),
                     compare=dict(done=c[DONE], status=signed(c[STATUS]), different=bits(c[48]), global_=bits(c[49]),
                                  compared=c[50]),
                     grain=values[0:2], chrome=values[4], clarity=values[7], policy=values[24],
                     screens=sorted(p.name for p in (RUNS / name).glob('drive-*.png')))
        ok = report.get('failure') is None
        if short.startswith('compare'):
            # read only: stock's dialog offers OK and CANCEL (CANCEL first) and either closes it; one comparison made,
            # nothing written (the UNSELECT block untouched)
            ok &= c[50] == 1 and w[DONE] == 0 and w[REFUSED] == 0
        acros = facts['active'] == 'C_ACROS.JSN'
        if short == 'apply':
            ok &= acros and values[0:2] == [2, 1]
        elif short == 'unselect':
            ok &= facts['active'] == '' and w[DONE] == 1 and w[REFUSED] == 0 and values[0:2] == [2, 1]
        elif short == 'unselect-cancel':
            ok &= acros and w[DONE] == 0
        elif short in ('unselect-other', 'unselect-none'):
            ok &= w[DONE] == 0 and w[REFUSED] == 1 and signed(w[STATUS]) == -51
            ok &= acros if short == 'unselect-other' else facts['active'] == ''
        elif short == 'compare-same':
            ok &= acros and c[48] == 0 and c[49] == 0
        elif short == 'compare-one':
            ok &= acros and facts['compare']['different'] == ['CHROME'] and values[4] == 2
        elif short == 'compare-many':
            ok &= acros and facts['compare']['different'] == ['GRAIN', 'CHROME', 'CLARITY']
        elif short == 'compare-film':
            ok &= acros and 'FILM' in facts['compare']['different']
        elif short == 'compare-global':
            ok &= (acros and values[0:2] == [1, 0] and values[24] == 1 and facts['compare']['global_'] == ['GRAIN'] and
                   'GRAIN' not in facts['compare']['different'])
        elif short in ('delete', 'recall'):
            ok &= facts['active'] == ''
        results[short] = dict(passed=bool(ok), **facts)
    summary = dict(passed=sum(r['passed'] for r in results.values()), total=len(results))
    out.write_text(json.dumps(dict(summary=summary, results=results), indent=1, default=str) + '\n')
    print(json.dumps(summary))
    for k, v in results.items():
        print(k, v['passed'], {x: v.get(x) for x in ('failure', 'active', 'unselect', 'compare')})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage')
    parser.add_argument('out', nargs='?')
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    if args.stage == 'check':
        check(Path(args.out))
        return
    PEEK_FILE.write_text(json.dumps([[hex(SELECT), '0x200'], [hex(VALUES), '0x80']]) + '\n')
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(run, jobs(args.stage)):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
