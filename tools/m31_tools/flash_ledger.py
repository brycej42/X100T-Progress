# SPDX-License-Identifier: GPL-2.0-or-later
"""M31 Gate 1: a stable ledger of the 24 flash->RAM reader call sites, one mutually exclusive category per site.

Inputs: the 24 sites of reports/m29-prov/table_copy.json and the row model of reports/m30_tools/nand_model.py.
Table rows are re-read from firmware words on every build, so a patched word (metamorphic test) changes the result.
Categories (exactly one per site; a site whose rows or callers differ takes the worst):
  OVERLAP_RETAINED      a modeled destination touches [0x4D0000,0x600000)            (hazard; must stay 0)
  LANGUAGE_BANK         all modeled rows in [0x600000,0x640000)                       (stock-covered hazard)
  FONT_BANK             all modeled rows in [0x6E0000,0x840000)
  FIXED_OTHER           all modeled rows in one other fixed range
  TABLE_ROWS_DISABLED   a table path whose every row is disabled (no write)
  EXACT                 exact destination outside the candidate (direct or by monotonic bound)
  WRAPPER               forwards its caller's destination; no effect of its own
  RUNTIME_UNKNOWN       destination formed at run time (argument, object, indirect caller)
Call chain: site -> callee (0x94cd3c -> 0x94cc64, or 0x94cc64 directly). Offline. No camera."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / 'm17_tools'))
from m29_tools.regions import RETAINED, EXCLUDED, classify
from m30_tools.nand_model import BLOCK, effect

OUT = Path('reports/m31-prov/flash_ledger.json')
READER, WRAPPER = 0x94cc64, 0x94cd3c
LANGUAGE, FONT = EXCLUDED, (0x6E0000, 0x840000)
TABLE_SITES = {  # site -> (function, table base, stride, rows, has 'enabled' word at +12)
    0x94e2f4: (0x94e248, 0xaecfb8, 12, 35, False),
    0x94e394: (0x94e35c, 0xaed180, 12, 7, False),
    0x94e498: (0x94e444, 0xaecf94, 12, 3, False),
}
FONT_MAP_SITE = 0x94e2b4                       # 0x94e248's font path: map 0xaed1d4 -> rows 0xaed260 (16 bytes, enabled)
EXACT_SITES = {  # site -> (destination, blocks or None = unknown length) located in the instructions (tests check them)
    0x94d41c: (0x449c4000, None), 0x94d3cc: (0x449c4000, None), 0x94decc: (0xc6c0e0, 1),
    0x94d75c: (0xc6c0e0, 1), 0x94d850: (0xc6c0e0, 1), 0x94df74: (0xc6c0e0, 1), 0x94e088: (0xc6c0e0, 1),
    0x94e1e8: (0x290c800, 0),
}
WRAPPER_SITES = {0x94cd50}
RUNTIME_SITES = {0x94d26c: 'argument r0 of 0x94d208 (no direct caller)', 0x94d5d0: 'argument r0 of 0x94d56c (no direct caller)',
                 0x94d808: 'argument r0 of 0x94d6ec (4 callers, all run-time)',
                 0x94df20: 'argument r0 of 0x94de5c (2 callers 0x426fe000 above, 1 run-time)',
                 0x94e1b0: 'argument r2 of 0x94e138 (1 run-time caller)', 0x94e3e4: 'argument r1 of 0x94e3a4 (no direct caller)',
                 0x94e434: 'argument r1 of 0x94e404 (no direct caller)', 0x94f984: 'argument r1 of 0x94f944 (no direct caller)',
                 0x94d4e0: 'object field [r4+4]', 0x94e23c: 'object field [obj+4] from 0x920974(3)',
                 0x94e350: 'object field [obj+4] from 0x920974(3)'}


def _range_category(spans):
    regions = {classify(lo, hi) for lo, hi in spans}
    if 'OVERLAP_RETAINED' in regions:
        return 'OVERLAP_RETAINED'
    if all(LANGUAGE[0] <= lo and hi <= LANGUAGE[1] for lo, hi in spans):
        return 'LANGUAGE_BANK'
    if all(FONT[0] <= lo and hi <= FONT[1] for lo, hi in spans):
        return 'FONT_BANK'
    if len({(lo, hi) for lo, hi in spans}) == 1:
        return 'FIXED_OTHER'
    return 'OUTSIDE_MIXED'


def build(word, sites):
    """sites: the 24 (site, callee) pairs. word: firmware word reader (patchable)."""
    ledger = []
    for site, callee in sites:
        chain = [hex(site), hex(callee)] + ([hex(READER)] if callee == WRAPPER else [])
        row = dict(id='F%02d' % (len(ledger) + 1), site=hex(site), call_chain=chain)
        if site in TABLE_SITES:
            fn, base, stride, n, _ = TABLE_SITES[site]
            spans = [(word(base + stride * i + 8), word(base + stride * i + 8) + word(base + stride * i + 4) * BLOCK) for i in range(n)]
            row.update(function=hex(fn), rows=n, table=hex(base), category=_range_category(spans),
                       span=[hex(min(lo for lo, _ in spans)), hex(max(hi for _, hi in spans))])
        elif site == FONT_MAP_SITE:
            spans = []
            for i in range(35):
                r = 0xaed260 + 16 * word(0xaed1d4 + 4 * i)
                if word(r + 12):
                    spans.append((word(r + 8), word(r + 8) + word(r + 4) * BLOCK))
            row.update(function='0x94e248', table='0xaed260', category=_range_category(spans) if spans else 'TABLE_ROWS_DISABLED',
                       enabled_rows=len(spans))
        elif site in EXACT_SITES:
            dest, blocks = EXACT_SITES[site]
            region, span = effect(dest, None if blocks is None else blocks * BLOCK)
            row.update(category='OVERLAP_RETAINED' if region == 'OVERLAP_RETAINED' else 'EXACT', destination=hex(dest), span=span, region=region)
        elif site in WRAPPER_SITES:
            row.update(category='WRAPPER')
        elif site in RUNTIME_SITES:
            row.update(category='RUNTIME_UNKNOWN', source=RUNTIME_SITES[site])
        else:
            raise ValueError('site %#x has no ledger rule' % site)
        ledger.append(row)
    return ledger


def run():
    from m25_tools.exec_units import load_units
    from m27_tools import witness_independent as W
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    units = W.Units([(u.name, u.address, u.data) for u in load_units()])
    calls = json.loads(Path('reports/m29-prov/table_copy.json').read_text())['reader_calls']
    sites = [(int(c['site'], 16), int(c['callee'], 16)) for c in calls]
    ledger = build(units.word, sites)
    from collections import Counter
    counts = dict(Counter(r['category'] for r in ledger))
    OUT.write_text(json.dumps(dict(schema='m31-flash-ledger-1', sites=len(ledger), counts=counts, ledger=ledger), indent=1))
    print(len(ledger), counts)


if __name__ == '__main__':
    run()
