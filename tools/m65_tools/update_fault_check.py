# SPDX-License-Identifier: GPL-2.0-or-later
"""M65 UPDATE RECIPE failure-injection checks (X100T_M65_RECIPE_RECOVERY.md) over the experimental runs m65-d-*
(experimental/m63_loader/run.py, plan-m65b, the M49 library card). Opt-in and emulator-only: the ARM step declares
SD data CRC faults (build 4's card_data_fault, multi-block writes, CMD25) once UPDATE's step word (x100t_fx_update
word 51 at 0x5f14cc: 1 backup, 2 replace) reaches the phase, at the first slice the SD host accepts them.

    python reports/m65_tools/update_fault_check.py QUAL_DIR OUT.json

Expected, per run: the control and every fault count stock's driver absorbs (1, 2, 3, 5, 8 at the replace) complete
the update (done 1, status 0, 796 bytes, A_PROV.JSN the control's bytes, no UPDATE.BAK left); counts it does not
absorb (9, 10, 12 and a persistent fault at the backup or the replace) reach stock's SD error handling, which build 4
refuses ("SD PIO without request"): the mod's -47, -48 and -49 paths stay NOT EXERCISED."""
import json
import struct
import sys
from pathlib import Path

ABSORBED = {'m65-d-ok': 0, 'm65-d-replace-once': 1, 'm65-d-replace-2': 2, 'm65-d-replace-3': 3, 'm65-d-replace-5': 5,
            'm65-d-replace-8': 8}
REFUSED = ('m65-d-replace-9', 'm65-d-replace-10', 'm65-d-replace-12', 'm65-d-replace-all', 'm65-d-backup-all')
BOUNDARY = 'NativeError: SD PIO without request'


def words(hexbytes):
    b = bytes.fromhex(hexbytes)
    return list(struct.unpack(f'<{len(b) // 4}i', b))


def main():
    qual, out = Path(sys.argv[1]), Path(sys.argv[2])
    checks, control = [], None
    for name, faults in ABSORBED.items():
        r = json.loads((qual / name / 'report.json').read_text())
        update = words(next(p['bytes'] for p in r['peeks'] if p['address'] == '0x5f1400'))[40:52]
        files = {f['path'].rsplit('/', 1)[1]: f['sha256'] for f in r['saves'][-1]['files']}
        history = r['steps'][-1]['card'].get('fault_history') or []
        control = control or files['A_PROV.JSN']
        arm = (r.get('arms') or [{}])[0]
        ok = (r.get('error') is None and update[0] == 1 and update[3] == 0 and update[8] == 796 and update[9] == 0
              and update[11] == 2 and files['A_PROV.JSN'] == control and 'UPDATE.BAK' not in files
              and len(history) == faults and all(h['command'] == 25 for h in history)
              and (faults == 0 or arm.get('injected') is not None))
        checks.append(dict(run=name, faults=faults, ok=ok, words_40_51=update, sectors=[h['sector'] for h in history],
                           armed=dict((k, arm.get(k)) for k in ('matched', 'injected', 'refusals')), a_prov=files['A_PROV.JSN'][:16]))
    for name in REFUSED:
        r = json.loads((qual / name / 'report.json').read_text())
        arm = (r.get('arms') or [{}])[0]
        ok = r.get('error') == BOUNDARY and arm.get('injected') is not None
        checks.append(dict(run=name, ok=ok, error=r.get('error'), armed=dict((k, arm.get(k)) for k in ('value', 'matched', 'injected', 'refusals'))))
    passed = sum(c['ok'] for c in checks)
    out.write_text(json.dumps(dict(passed=passed, total=len(checks), control_a_prov=control, checks=checks), indent=1) + '\n')
    print(passed, 'of', len(checks))
    for c in checks:
        if not c['ok']:
            print('FAIL', c)


if __name__ == '__main__':
    main()
