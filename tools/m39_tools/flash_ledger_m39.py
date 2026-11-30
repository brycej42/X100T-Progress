# SPDX-License-Identifier: GPL-2.0-or-later
"""M39 Gate 4: the flash-site ledger after F11 and F14 were traced. Starts from M37's ledger (reports/m37-prov/
flash_ledger_m37.json, unchanged) and replaces only those two rows. Static analysis of the decoded firmware; no
emulation. Nothing is promoted to PROVEN_BOUNDED. Offline. No camera.

Usage: python reports/m39_tools/flash_ledger_m39.py"""
import json
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
SOURCE = DEV / 'reports/m37-prov/flash_ledger_m37.json'
OUT = DEV / 'reports/m39-prov/flash_ledger_m39.json'

F11 = dict(
    id='F11', site='0x94df20', category='CONDITIONAL_BOUND', observed='not hit',
    function='0x94de5c(dest r0, flash offset r1, length r2)',
    bound='[0x426FE000, 0x4271E000) for the two constant callers (physical 0x26FE000, far above the candidate)',
    evidence=['callers 0x1a0255c and 0x1a0c3ec pass dest = 0x426FE000 (movw/movt) and length = 0x20000 (mov) as constants',
              'the third route, wrapper 0x94dfa4 (its call at 0x94dfc8), has no bl caller, no data word equal to its '
              'address in any unit and no movw/movt pair forming it'],
    assumptions=['the function writes only [dest, dest + length) with an ascending fill (as for F03/F05)',
                 'code addresses are formed only by branches, data words and movw/movt (the strict checker assumption)'])
F14 = dict(
    id='F14', site='0x94e1b0', category='UNKNOWN', observed='not hit', bound=None,
    function='called from 0x99c96c in 0x99c8dc',
    evidence=['0x99c8dc has no bl caller; it is reached only through the function table word at 0xb46aac (section4 data)',
              'destination r2 = request field [req + 0xC], rounded up to an even address; length [sp] = request [req + 8], '
              'clipped to [fp-0x2c] - [fp-0x1c]: both run time'],
    assumptions=[])


def main():
    d = json.loads(SOURCE.read_text())
    sites = [F11 if s['id'] == 'F11' else F14 if s['id'] == 'F14' else s for s in d['sites']]
    counts = {}
    for s in sites:
        counts[s['category']] = counts.get(s['category'], 0) + 1
    out = dict(schema='m39-flash-ledger-1', source='reports/m37-prov/flash_ledger_m37.json', sites=sites, counts=counts,
               proven_bounded=sum(1 for s in sites if s['category'] == 'PROVEN_BOUNDED'),
               not_proven=sum(1 for s in sites if s['category'] != 'PROVEN_BOUNDED'),
               changes=dict(F11='UNKNOWN -> CONDITIONAL_BOUND', F14='UNKNOWN (new evidence)'))
    OUT.write_text(json.dumps(out, indent=1))
    print(counts, out['proven_bounded'], out['not_proven'])


if __name__ == '__main__':
    main()
