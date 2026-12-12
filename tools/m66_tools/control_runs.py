# SPDX-License-Identifier: GPL-2.0-or-later
"""M66 SETTING CONTROL runs (X100T_M66_RECIPE_SETTING_CONTROL.md). Full emulated boots of build7 through
x100t_dev.launch (approved emulator plus code_buffer_commit), --native; every value by native keys through
CREATIVE EFFECTS > SETTING CONTROL. Peeks are read after each run ends, so every run ends in the state it checks.
Emulator only; no camera.

    python reports/m66_tools/control_runs.py STAGE [--workers N]     # STAGE: a (boots), b (cold boots of kept cards)
    python reports/m66_tools/control_runs.py check OUT.json

Runs (GRAIN EFFECT is group 0, DATE STAMP group 7; C1 is set 0 of the settings file):
  slot-global   grain STRONG LARGE saved to C1; grain WEAK SMALL live; GRAIN EFFECT GLOBAL; C1 recalled: grain stays WEAK SMALL
  slot-from     the same, with GRAIN EFFECT set GLOBAL and back to FROM CUSTOM SETTING: C1 recalls STRONG LARGE (control)
  slot-save     grain STRONG LARGE saved to C1; GLOBAL; grain WEAK SMALL and Color Chrome STRONG saved to C1 again: C1
                keeps STRONG LARGE and takes Color Chrome STRONG
  persist       GRAIN EFFECT and DATE STAMP GLOBAL, the card kept; persist-b boots it cold: both policies load
  page          the SETTING CONTROL page, COLOR CHROME's list, GLOBAL taken, the last row (screens; value extents)
  recipe-apply  library card; grain WEAK SMALL, GLOBAL; Acros Grain (grain STRONG LARGE) applied: grain stays WEAK SMALL
  recipe-update library card; live settings changed; GLOBAL; UPDATE RECIPE on Acros Grain: its file keeps grain Strong
                Large and takes the live film and other values; update word 52 counts the 2 kept values
  recipe-update-from  the same without GLOBAL (control): the file takes the live grain"""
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
from m47_tools.runs import LOG, RUNS, keys  # noqa: E402
from m49_tools.runs import recipes  # noqa: E402
from x100t_dev.custom_run import (BACK, CREATIVE_ROW, CREATIVE_ROW_NO_LIBRARY, OK, OUT, UPDATE_ROW, choose, effects,  # noqa: E402
                                  save, select, tab, text)

CLOCK = 846_234_000
PEEK_FILE = DEV / 'reports/m66_tools/peek-control.json'
VALUES, FILE, UPDATE = 0x5f2c00, 0x5f0c00, 0x5f1400
LIBRARY = DEV / 'reports/m49-prov/cards/library.json'
CHART = ('--media', OUT / 'build7', '--chart', '--peek', PEEK_FILE, '--shots', 0)
CARD = (*CHART, '--recipe-card', LIBRARY)
EFFECTS_TAB, CONTROL_PAGE, ACROS_GRAIN = 5, 4, 2
STRONG_LARGE, WEAK_SMALL = (2, 1, 0, 0, 0, 0, 0, 0), (1, 0, 0, 0, 0, 0, 0, 0)
WEAK_SMALL_CHROME = (1, 0, 0, 0, 2, 0, 0, 0)
LIVE = (1, 0, 0, 0, 1, 0, 0, 7)          # grain WEAK SMALL, Color Chrome WEAK, clarity -2 (stored 7)
PREFIX = 'm66-c'


def policy(group, value, row=CREATIVE_ROW_NO_LIBRARY):
    """CREATIVE EFFECTS > SETTING CONTROL > the group's row: 0 FROM CUSTOM SETTING, 1 GLOBAL; out of the menu."""
    return tab(EFFECTS_TAB, row) + [OK, f'ROW{CONTROL_PAGE}', OK] + choose(group, value) + [BACK, BACK, 'EXIT']


def update(position):
    return tab(EFFECTS_TAB, UPDATE_ROW) + [OK, f'ROW{position}', OK, 'UP', OK, 'SHOW', BACK, 'EXIT', 'WAIT2']


def jobs(stage):
    if stage == 'page':
        return [job for job in jobs('a') if job[0] == f'{PREFIX}-page']
    if stage == 'a':
        out = [
            ('slot-global', CHART, effects(STRONG_LARGE) + save(1) + effects(WEAK_SMALL) + policy(0, 1) + select(1)),
            ('slot-from', CHART, effects(STRONG_LARGE) + save(1) + policy(0, 1) + policy(0, 0) + effects(WEAK_SMALL) + select(1)),
            ('slot-save', CHART, effects(STRONG_LARGE) + save(1) + policy(0, 1) + effects(WEAK_SMALL_CHROME) + save(1)),
            ('persist', (*CHART, '--save-media'), policy(0, 1) + policy(7, 1) + ['WAIT2']),
            # (a first pass, m66-c-page-pass1, opened the page and COLOR CHROME's list and left it with BACK: no change)
            ('page', CHART, tab(EFFECTS_TAB, CREATIVE_ROW_NO_LIBRARY) + [OK, f'ROW{CONTROL_PAGE}', 'SHOW', OK, 'SHOW', 'ROW1',
                                                                       OK, 'SHOW', 'ROW1', OK, 'SHOW', 'ROW7', 'SHOW', BACK,
                                                                       BACK, 'EXIT']),
            ('recipe-apply', CARD, keys(WEAK_SMALL, film=0).split() + policy(0, 1, CREATIVE_ROW) + recipes(ACROS_GRAIN)),
            ('recipe-update', (*CARD, '--save-media', '--halt'), keys(LIVE, film=14).split() + policy(0, 1, CREATIVE_ROW) +
             update(ACROS_GRAIN)),
            ('recipe-update-from', (*CARD, '--save-media', '--halt'), keys(LIVE, film=14).split() + update(ACROS_GRAIN))]
        return [(f'{PREFIX}-{name}', (*base, '--drive', text(drive))) for name, base, drive in out]
    if stage == 'b':
        return [(f'{PREFIX}-persist-b', ('--media', RUNS / f'{PREFIX}-persist', '--chart', '--peek', PEEK_FILE, '--shots', 0,
                                         '--drive', 'WAIT2'))]
    raise SystemExit(stage)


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


def peeks(name):
    report = json.loads((RUNS / name / 'run.json').read_text())
    p = report.get('peek', {})
    values = struct.unpack('<32I', bytes.fromhex(p[hex(VALUES)]))
    file = bytes.fromhex(p[hex(FILE)])
    sets = [dict(present=struct.unpack_from('<I', file, 32 + 52 * i)[0], values=list(file[36 + 52 * i:36 + 52 * i + 20]))
            for i in range(8)]
    update_words = struct.unpack('<64I', bytes.fromhex(p[hex(UPDATE)]))
    return report, list(values), sets, struct.unpack_from('<I', file, 448)[0], update_words


def check(out):
    sys.path.insert(0, str(DEV / 'reports'))
    from m50_tools.check import card_files
    results = {}

    def record(name, condition, **facts):
        results[name] = dict(passed=bool(condition), **facts)

    for name in ('slot-global', 'slot-from', 'slot-save', 'persist', 'persist-b', 'page', 'recipe-apply', 'recipe-update',
                 'recipe-update-from'):
        run_name = f'{PREFIX}-{name}'
        if not (RUNS / run_name / 'run.json').exists():
            record(name, False, missing=True)
            continue
        report, values, sets, policies, words = peeks(run_name)
        facts = dict(failure=report.get('failure'), grain=values[0:2], chrome=values[4], policies=values[24:32],
                     file_policies=policies, c1=sets[0], current=sets[7]['values'][:8])
        ok = report.get('failure') is None
        if name == 'slot-global':
            ok &= values[0:2] == [1, 0] and values[24] == 1 and policies == 1 and sets[0]['values'][0:2] == [2, 1]
        elif name == 'slot-from':
            ok &= values[0:2] == [2, 1] and values[24] == 0 and policies == 0
        elif name == 'slot-save':
            ok &= sets[0]['values'][0:2] == [2, 1] and sets[0]['values'][4] == 2 and values[0:2] == [1, 0] and policies == 1
        elif name in ('persist', 'persist-b'):
            ok &= values[24:32] == [1, 0, 0, 0, 0, 0, 0, 1] and policies == 0x81
        elif name == 'page':
            facts['screens'] = sorted(p.name for p in (RUNS / run_name).glob('drive-*.png'))
            ok &= values[24:32] == [0, 1, 0, 0, 0, 0, 0, 0] and policies == 2      # COLOR CHROME's list: GLOBAL taken
        elif name == 'recipe-apply':
            ok &= values[0:2] == [1, 0] and values[24] == 1
        else:
            files = card_files(run_name) or {}
            body = json.loads(files.get('FUJIMOD/RECIPES/C_ACROS.JSN', '{}') or '{}')
            facts.update(recipe=body, kept=words[52], done=words[40], status=words[43])
            live = dict(film_simulation='Eterna', color_chrome_effect='Weak', clarity=-2)
            ok &= words[40] == 1 and all(body.get(k) == v for k, v in live.items())
            if name == 'recipe-update':
                ok &= body.get('grain_roughness') == 'Strong' and body.get('grain_size') == 'Large' and words[52] == 2
            else:
                ok &= body.get('grain_roughness') == 'Weak' and body.get('grain_size') == 'Small' and words[52] == 0
        record(name, ok, **facts)
    summary = dict(passed=sum(r['passed'] for r in results.values()), total=len(results))
    out.write_text(json.dumps(dict(summary=summary, results=results), indent=1, default=str) + '\n')
    print(json.dumps(summary))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage')
    parser.add_argument('out', nargs='?', type=Path)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    if args.stage == 'check':
        return check(args.out)
    PEEK_FILE.write_text(json.dumps([[hex(VALUES), '0x80'], [hex(FILE), '0x200'], [hex(UPDATE), '0x100']]) + '\n')
    with ThreadPoolExecutor(args.workers) as pool:
        for name, code in pool.map(run, jobs(args.stage)):
            print(name, code, flush=True)


if __name__ == '__main__':
    main()
