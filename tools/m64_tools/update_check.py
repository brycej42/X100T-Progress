# SPDX-License-Identifier: GPL-2.0-or-later
"""M64 checks: UPDATE RECIPE on the kept emulator runs (reports/custom-run/m64-u-*, update_jobs.py). The card files
before (the M49 library card spec) and after, the operation's report words (x100t_fx_update, peeked at 0x5f1400), the
library row, and the pictures. Read only. Usage: python reports/m64_tools/update_check.py [--json OUT]"""
import argparse
import json
import struct
import sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(DEV / 'src'), str(DEV / 'reports')]
from m47_tools.runs import RUNS  # noqa: E402
from m50_tools.check import card_files  # noqa: E402
from m57_tools.check import digest, jpeg, report  # noqa: E402

LIBRARY = json.loads((DEV / 'reports/m49-prov/cards/library.json').read_text())
FIELDS = ('done', 'refused', 'failed', 'status', 'stage', 'position', 'number', 'planned', 'bytes', 'restores', 'bak',
          'step')
EXPECTED = {'v': 1, 'name': 'Bright Provia', 'film_simulation': 'Eterna', 'grain_roughness': 'Strong',
            'grain_size': 'Small', 'color_chrome_effect': 'Weak', 'clarity': -2, 'monochromatic_color': 'WC +5 MG -3'}


def words(run):
    w = struct.unpack('<64I', bytes.fromhex(report(run)['peek']['0x5f1400']))
    out = dict(zip(FIELDS, w[40:52]))
    out['status'] = out['status'] - (1 << 32) if out['status'] >> 31 else out['status']
    return out


def signed(v):
    return v - (1 << 32) if v >> 31 else v


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    checks, out = [], {}

    def check(name, condition):
        checks.append((name, bool(condition)))

    runs = sorted(p.name for p in RUNS.iterdir() if p.is_dir() and p.name.startswith("m64-u-") and not p.name.endswith(("-pass1", "-pass2", "-pass3")))
    out['runs'] = runs
    out['failed'] = sorted(r for r in runs if (report(r) or {'failure': 'no report'}).get('failure'))
    check('no M64 UPDATE run failed', not out['failed'])
    out['words'] = {r: words(r) for r in runs if r not in out['failed']}
    original = LIBRARY['FUJIMOD/RECIPES/A_PROV.JSN']

    if 'm64-u-update' in out['words']:
        w = out['words']['m64-u-update']
        files = card_files('m64-u-update') or {}
        text = files.get('FUJIMOD/RECIPES/A_PROV.JSN', '')
        out['updated_text'] = text
        body = json.loads(text) if text else {}
        check('UPDATE: done once, status 0, no restore', (w['done'], w['failed'], w['status'], w['restores']) == (1, 0, 0, 0))
        check('UPDATE: A_PROV.JSN keeps its file and its name "Bright Provia"', body.get('name') == 'Bright Provia')
        check('UPDATE: the file holds the live settings (ETERNA, grain STRONG SMALL, Color Chrome WEAK, clarity -2, '
              'WC +5 MG -3)', all(body.get(k) == v for k, v in EXPECTED.items()))
        check('UPDATE: UPDATE.BAK deleted, no other file added or removed',
              'FUJIMOD/RECIPES/UPDATE.BAK' not in files and
              sorted(p for p in files if p.startswith('FUJIMOD/RECIPES/')) == sorted(p for p in LIBRARY if p.startswith('FUJIMOD/RECIPES/')))
        check('UPDATE: every other recipe file is byte-identical',
              all(files.get(p) == t for p, t in LIBRARY.items() if p.startswith('FUJIMOD/RECIPES/') and p != 'FUJIMOD/RECIPES/A_PROV.JSN'))
        check('UPDATE: the shot after it equals the same settings set by hand', digest('m64-u-update') == digest('m64-u-manual'))
    if 'm64-u-update-b' in out['words']:
        check('cold boot: the updated A_PROV applied gives the same picture', digest('m64-u-update-b') == digest('m64-u-manual'))
    if 'm64-u-fav' in out['words']:
        files = card_files('m64-u-fav') or {}
        body = json.loads(files.get('FUJIMOD/RECIPES/B_CC.JSN', '{}'))
        check('favorite: B_CC (C2) updated, its name kept', body.get('name') == json.loads(LIBRARY['FUJIMOD/RECIPES/B_CC.JSN'])['name']
              and body.get('film_simulation') == 'Eterna')
        check('favorite: SETTINGS.JSN unchanged (C2 still names B_CC.JSN)', files.get('FUJIMOD/SETTINGS.JSN') == LIBRARY['FUJIMOD/SETTINGS.JSN'])
        check('favorite: C2 recalled after other settings gives the updated look', digest('m64-u-fav') == digest('m64-u-manual'))
    for run, label in (('m64-u-cancel', 'CANCEL'), ('m64-u-back', 'BACK')):
        if run in out['words']:
            files = card_files(run) or {}
            w = out['words'][run]
            check(f'{label}: no update ran and A_PROV.JSN is unchanged', w['done'] == w['failed'] == 0 and
                  files.get('FUJIMOD/RECIPES/A_PROV.JSN') == original and 'FUJIMOD/RECIPES/UPDATE.BAK' not in files)
    if 'm64-u-nocard' in out['words']:
        w = out['words']['m64-u-nocard']
        lib = struct.unpack('<16I', bytes.fromhex(report('m64-u-nocard')['peek']['0x5f2600']))
        out['nocard_library'] = lib[:3]
        check('no card: no library, so UPDATE RECIPE is not listed and nothing ran', lib[0] == 0 and w['done'] == w['failed'] == w['refused'] == 0)
    if 'm64-u-locked' in out['words']:
        w = out['words']['m64-u-locked']
        files = card_files('m64-u-locked')
        out['locked_files'] = sorted(files) if files else None
        check('write-protected card: the backup fails, the recipe is never opened for writing (failed, status -48, step 0)',
              w['failed'] == 1 and w['status'] == -48 and w['step'] == 0 and w['done'] == 0)
    # The write-failure case is an emulator boundary, recorded, not a check: a card locked at boot keeps stock's menu
    # closed (pass1), locked after boot the emulator refuses stock's CMD25 (pass2), and a write data fault is met by an
    # earlier settings write whose stock error handling the emulator refuses (pass3).
    out['write_failure_boundary'] = {}
    for run in ('m64-u-locked-pass1', 'm64-u-locked-pass2', 'm64-u-locked-pass3'):
        log = RUNS / f'{run}.log'
        lines = [l for l in log.read_text(errors='replace').splitlines() if 'Error' in l] if log.exists() else []
        out['write_failure_boundary'][run] = lines[-1] if lines else None
        print('BOUNDARY', run, out['write_failure_boundary'][run])
    out['checks'] = checks
    failed = [n for n, c in checks if not c]
    for name, c in checks:
        print('PASS' if c else 'FAIL', name)
    print(f'{len(checks) - len(failed)} of {len(checks)} checks pass')
    if args.json:
        args.json.write_text(json.dumps(out, indent=1, default=str) + '\n')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
