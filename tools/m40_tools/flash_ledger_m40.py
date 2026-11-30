# SPDX-License-Identifier: GPL-2.0-or-later
"""M40 Gate 6: the flash-site ledger with F14's dispatch traced. Starts from M39's ledger (reports/m39-prov/
flash_ledger_m39.json, unchanged) and replaces only F14's evidence; its class stays UNKNOWN. Static analysis; no
emulation. Nothing is promoted. Offline. No camera.

Usage: python reports/m40_tools/flash_ledger_m40.py"""
import json
from pathlib import Path

DEV = Path(__file__).resolve().parents[2]
SOURCE = DEV / 'reports/m39-prov/flash_ledger_m39.json'
OUT = DEV / 'reports/m40-prov/flash_ledger_m40.json'

F14 = dict(
    id='F14', site='0x94e1b0', category='UNKNOWN', observed='not hit', bound=None,
    function='called from 0x99c96c in 0x99c8dc, the storage handler for request code 0x2C18',
    evidence=[
        'the storage command table at 0xb46aa0 pairs codes with handlers: 0x2C17 -> 0x98f0c4, 0x2C18 -> 0x99c8dc, '
        '0x2C19 -> 0x98f204, ...; it is referenced from 0x99e31c, beside the request sender 0x99e1cc',
        'code 0x2C18 is built by 0x9999b4 (0x2C2E when its stack argument is 1), which fills the request body '
        '[callback, handle, length, buffer] from its arguments r0-r3 and sends it through 0x99e1cc',
        '0x9999b4 is called from 0x99a254, 0x99a290 and 0x99abc8; 0x99a254 lies in stock storage_read_async_wrapper '
        '(0x99a23c, arguments callback, handle, length, buffer): 0x2C18 is the asynchronous file read',
        'so F14 copies file data to the buffer of whichever code reads a file; the destination is any caller buffer, '
        'including the mod\'s own recipe and film reads into its buffers inside the candidate (by design)'],
    assumptions=[])


def main():
    d = json.loads(SOURCE.read_text())
    sites = [F14 if s['id'] == 'F14' else s for s in d['sites']]
    counts = {}
    for s in sites:
        counts[s['category']] = counts.get(s['category'], 0) + 1
    out = dict(schema='m40-flash-ledger-1', source='reports/m39-prov/flash_ledger_m39.json', sites=sites, counts=counts,
               proven_bounded=sum(1 for s in sites if s['category'] == 'PROVEN_BOUNDED'),
               not_proven=sum(1 for s in sites if s['category'] != 'PROVEN_BOUNDED'),
               changes=dict(F14='UNKNOWN (dispatch traced: storage file read 0x2C18; destination = caller buffer)'))
    OUT.write_text(json.dumps(out, indent=1))
    print(counts, out['proven_bounded'], out['not_proven'])


if __name__ == '__main__':
    main()
