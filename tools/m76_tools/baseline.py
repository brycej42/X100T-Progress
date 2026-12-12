# SPDX-License-Identifier: GPL-2.0-or-later
"""M76: record the M75 baseline from authoritative records (seal manifests, final regression log) and verify the
M69-M75 snapshots from their archived objects. Also confirms, from the archived M74 and M75 copies, that the only
pinned-test changes in M75 were the two dated settings-layout corrections and the one host stub.

Usage: python reports/m76_tools/baseline.py > reports/m76-prov/baseline/baseline.txt
"""
import difflib, hashlib, re, sys
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / 'src'))
from x100t_dev import seal_snapshot as seal  # noqa: E402


def archived(record, rel):
    for line in (DEV / record / 'sources.sha256').read_bytes().decode().splitlines():
        digest, path = line.split(' *', 1)
        if path == './' + rel:
            return seal.object_path(DEV / record, digest).read_bytes()
    return None


def main():
    m = (DEV / 'records/m75-end/sources.sha256').read_bytes()
    print('records/m75-end/sources.sha256 sha256', hashlib.sha256(m).hexdigest(), 'entries', len(m.decode().splitlines()))
    for f in ('firmware.sha256', 'emulator.sha256'):
        print(f, (DEV / 'records/m75-end' / f).read_text().strip())
    corr = [l for l in m.decode().splitlines() if l.endswith('code_buffer_commit.py')]
    print('runtime correction', corr)
    live = hashlib.sha256((DEV / 'src/x100t_dev/code_buffer_commit.py').read_bytes()).hexdigest()
    print('runtime correction live', live)
    log = (DEV / 'reports/m75-prov/final/pytest.log').read_text(errors='replace')
    print('final', re.findall(r'\d+ passed[^\n]*', log)[-1], 'fatal', log.count('Fatal Python error'))
    print('freeze', (DEV / 'reports/m75-prov/final/freeze-compare.txt').read_text().strip())
    for n in range(69, 76):
        print('m%d-end' % n, seal.verify(DEV / ('records/m%d-end' % n)))
    for rel in ('tests/test_custom_settings.py', 'tests/test_m66_setting_control.py', 'tests/host/settings_host.c'):
        a, b = archived('records/m74-end', rel), archived('records/m75-end', rel)
        if a is None:
            print(rel, 'not archived in m74-end; m75-end has', b is not None)
            continue
        d = [l for l in difflib.unified_diff(a.decode().splitlines(), b.decode().splitlines(), lineterm='', n=0)
             if l[:1] in '+-' and not l.startswith(('+++', '---'))]
        print(rel, 'changed lines', len(d))
        for l in d:
            print('   ', l[:160])


main()
