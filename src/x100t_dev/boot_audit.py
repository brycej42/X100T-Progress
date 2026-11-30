# SPDX-License-Identifier: GPL-2.0-or-later
"""Static audit of the X100T and X70 first-stage loaders. Read-only: nothing is built or executed."""
import collections
import hashlib
import json
from pathlib import Path

import capstone

from .stock_image import INVERT, ROOT

OUTPUT = ROOT / '.tools/x100t-dev/reports/boot/loader-audit.json'
BODIES = {'x100t': ('firmware/x100t/1.11/sd-boot.json', 'firmware/x100t/1.11/original/FPUPDATE.DAT'),
          'x70': ('firmware/x70/1.10/sd-boot.json', 'firmware/original/FPUPDATE.DAT')}
NAMES = {(0, 1, 0, 0): 'SCTLR', (0, 1, 0, 1): 'ACTLR', (0, 1, 0, 2): 'CPACR', (0, 6, 1, 0): 'MPU region base',
         (0, 6, 1, 2): 'MPU region size', (0, 6, 1, 4): 'MPU region access', (0, 6, 2, 0): 'MPU region number',
         (0, 7, 5, 0): 'I-cache invalidate', (0, 7, 5, 6): 'branch predictor invalidate', (0, 7, 14, 2): 'D-cache clean+invalidate',
         (0, 7, 6, 2): 'D-cache invalidate set/way', (0, 7, 10, 4): 'DSB', (0, 7, 5, 4): 'ISB', (0, 0, 0, 5): 'MPIDR',
         (0, 0, 0, 0): 'MIDR', (0, 0, 0, 4): 'MPUIR', (0, 15, 0, 0): 'implementation defined c15'}


def loader(facts, path):
    source = facts['loader_init']['value']['source']
    raw = (ROOT / path).read_bytes()[source['dat_offset']:source['dat_offset'] + source['size']]
    for data in (raw, raw.translate(INVERT)):
        if hashlib.sha256(data).hexdigest() == source['sha256']:
            return data
    raise ValueError('Loader hash differs')


def cp15(data):
    md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
    rows = collections.Counter()
    sites = []
    for at in range(0, len(data) - 4, 4):
        word = int.from_bytes(data[at:at + 4], 'little')
        if word & 0x0f000f10 == 0x0e000f10:
            opc1, read, crn, crm, opc2 = word >> 21 & 7, word >> 20 & 1, word >> 16 & 15, word & 15, word >> 5 & 7
            key = (opc1, crn, crm, opc2)
            name = NAMES.get(key, f'c{crn},c{crm},{opc2}')
            rows[('read ' if read else 'write ') + name] += 1
            sites.append([hex(at), 'mrc' if read else 'mcr', name])
    return rows, sites


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    report, loaders = {}, []
    for name, (facts_path, path) in BODIES.items():
        document = json.loads((ROOT / facts_path).read_text())
        facts = document['facts']
        data = loader(facts, path)
        loaders.append(data)
        rows, sites = cp15(data)
        handoff = facts['handoff']['value']
        report[name] = dict(loader_sha256=hashlib.sha256(data).hexdigest(), vectors=[hex(int.from_bytes(data[i:i + 4], 'little')) for i in range(0, 32, 4)],
                            handoff={k: handoff.get(k) for k in ('entry', 'branch', 'kernel_entry_pointer', 'application_entry_pointer', 'kernels', 'application_entries', 'mmu_cache', 'secondary_release')},
                            units=[{k: unit.get(k) for k in ('id', 'address', 'declared_size', 'bss', 'bss_size', 'role')} for unit in facts['load_map']['value']['units']],
                            cp15=dict(rows.most_common()), cp15_sites=sites[:60], qualification=facts['qualification']['value'], integrity=facts['integrity']['value'])
    same = sum(a == b for a, b in zip(*loaders))
    report['loader_identical_bytes'] = same
    OUTPUT.write_text(json.dumps(report, indent=1))
    for name in ('x100t', 'x70'):
        print(name, report[name]['loader_sha256'][:12], report[name]['vectors'][:3], report[name]['handoff']['application_entries'], dict(list(report[name]['cp15'].items())[:12]))
        print(' units', [(u['id'], hex(u['address']), u['declared_size'] and hex(u['declared_size']), u['role']) for u in report[name]['units']])
        print(' mmu', str(report[name]['handoff']['mmu_cache'])[:200])
    print('identical', same, 'of 262144')


if __name__ == '__main__':
    main()
