# SPDX-License-Identifier: GPL-2.0-or-later
"""M66 baseline: verify records/m65-end and every historical seal.

1. Every file named in records/m65-end/sources.sha256 still hashes to its sealed digest (the M65 sealed set is intact).
2. Every file under records/ that M65's final freeze saw (reports/m65-prov/final/freeze-after.json) is unchanged, and
   no record file was added except records/m65-end itself (written after that freeze).
3. Firmware, approved emulator and runtime-correction identities equal the M65 manifest and the expected values.
4. The M65 final regression logs: counts of passed/failed/skipped, handled reports, fatal faults, mutations.

Usage: python reports/m66_tools/baseline.py > reports/m66-prov/baseline.txt"""
import hashlib
import json
import re
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
SEAL = DEV / 'records/m65-end'
FIRMWARE = DEV.parents[1] / 'firmware/x100t/1.11/original/FPUPDATE.DAT'
EXPECTED = dict(firmware='8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d',
                emulator='bd5b709ef091c25e1a86d72772dcb035fea2cc5081d2085bb9c8dbe6d550ada8',
                correction='1df1d8e81469d131b1bb24ed5787c380dc2881c4ff0450e00e67456df67dbddc')


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    lines = (SEAL / 'sources.sha256').read_text().splitlines()
    bad = []
    for line in lines:
        digest, path = line.split(' *./', 1)
        p = DEV / path
        if not p.is_file() or sha(p) != digest:
            bad.append(path)
    print('m65-end sources.sha256', sha(SEAL / 'sources.sha256'), 'entries', len(lines), 'mismatches', len(bad), bad[:10])

    freeze = json.loads((DEV / 'reports/m65-prov/final/freeze-after.json').read_text())
    sealed = {k: v for k, v in freeze.items() if k.startswith('records/')}
    now = {p.relative_to(DEV).as_posix(): p for p in (DEV / 'records').rglob('*') if p.is_file()}
    changed = sorted(k for k, v in sealed.items() if k not in now or sha(now[k]) != v)
    added = sorted(k for k in now if k not in sealed and not k.startswith('records/m65-end/'))
    dirs = sorted({k.split('/')[1] for k in now})
    print('historical record files', len(sealed), 'changed', changed, 'added outside m65-end', added)
    print('record directories', len(dirs), dirs[0], '..', dirs[-1])

    emulator = (SEAL / 'emulator.sha256').read_text().split()[0]
    firmware = (SEAL / 'firmware.sha256').read_text().split()[0]
    print('firmware manifest', firmware == EXPECTED['firmware'], 'file', sha(FIRMWARE) == EXPECTED['firmware'], FIRMWARE.stat().st_size)
    import sys
    sys.path.insert(0, str(DEV / 'src'))
    from x100t_dev import emulator_identity
    e = emulator_identity.select()
    print('emulator manifest', emulator == EXPECTED['emulator'], 'file', e['sha256'] == EXPECTED['emulator'])
    corr = sha(DEV / 'src/x100t_dev/code_buffer_commit.py')
    print('runtime correction src/x100t_dev/code_buffer_commit.py', corr == EXPECTED['correction'], corr)

    final = DEV / 'reports/m65-prov/final'
    log = (final / 'pytest.log').read_text(errors='replace')
    summary = log.strip().splitlines()[-1]
    print('pytest', summary)
    print('fatal-exception lines', log.count('Windows fatal exception'), 'Fatal Python error', log.count('Fatal Python error'))
    print('freeze', (final / 'freeze-compare.txt').read_text().strip().splitlines()[-1])
    print('integrity', (final / 'integrity.txt').read_text().strip())
    print('post', re.sub(r'\s+', ' ', (final / 'post.txt').read_text())[-400:])


if __name__ == '__main__':
    main()
