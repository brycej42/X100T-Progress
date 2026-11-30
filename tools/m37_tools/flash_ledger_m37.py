# SPDX-License-Identifier: GPL-2.0-or-later
"""M37 Gate 3: refined classification of the ten flash sites the M34 ledger (v3) left UNKNOWN. Writes
reports/m37-prov/flash_ledger_m37.json; refuses to overwrite. Categories (the brief's, kept distinct from the M34
ledger's): PROVEN_BOUNDED (none), CONDITIONAL_BOUND (bounded under named assumptions), OBSERVED_OUTSIDE (an outside
destination observed, not bounded for all executions), UNKNOWN. In the strict sense none of the ten is proven: the
M34 count of 10 strictly-UNKNOWN sites stands; this adds evidence per site. Offline. No camera."""
import json
from pathlib import Path

OUT = Path('reports/m37-prov/flash_ledger_m37.json')
TRACE = 'reports/m37-prov/flash-trace/trace.json (boot, menu walk, photo, playback); reports/m32-prov/reader-trace (boot, language)'
SITES = [
    dict(id='F03', site='0x94d3cc', category='CONDITIONAL_BOUND', observed='r2 0x449c4000 (phys 0x49c4000), r1 0x1a blocks at boot',
         bound='[0x49c4000, ...) above the candidate',
         evidence=['r4 = 0x449c4000 observed at 0x94d3a4 and at mov r2, r4 (0x94d3c0) in the same execution',
                   'indirect targets observed: 0x9c52b4 -> 0x412c0; 0x9c52c0 -> 0xd1190, 0x41190; all pass the M28 callee-save audit',
                   '0x415a0 (blx [0xfff00004]) not taken: the pointer word was 0'],
         assumptions=['the indirect target sets are the observed ones', '0x415a0 stays untaken or calls an audited target',
                      'ascending whole-block fill']),
    dict(id='F05', site='0x94d4e0', category='CONDITIONAL_BOUND', observed='r2 0x1980000, r1 0x2e (46) blocks at boot',
         bound='[0x1980000, 0x1f40000)',
         evidence=['length and flash from section_table entry 6 (0x920974(6)): 0x5c0000 bytes = 46 blocks',
                   'destination [header word 1 + 4] = static word 0x8a01a8 = 0x1980000 (0x9209dc); gate word header 2 = 0 (0x9209c8)',
                   'static value equals the observation'],
         assumptions=['A: the section_table unit (header words, entry 6, 0x8a01a8) is unmodified when F05 runs (M37 Gate 2)',
                      'ascending whole-block fill']),
    dict(id='F08', site='0x94d808', category='OBSERVED_OUTSIDE', observed='r2 0x42068000, r1 2 blocks at boot (caller 0x9481d0)',
         bound=None,
         evidence=['destination = [0xbe0748] (+ 0x9479b4(index) for callers 0x947f7c and 0x9480fc)',
                   'the only constant-address writer of 0xbe0748 stores the constant 0x42068000 (0x948124)',
                   'the offset function 0x9479b4 is a range-checked jump table of small adds; not fully bounded'],
         assumptions=['no computed-pointer writer of 0xbe0748', 'the offset stays below the wrap']),
    dict(id='F11', site='0x94df20', category='UNKNOWN', observed='not hit',
         bound=None, evidence=['callers 0x1a0255c and 0x1a0c3ec pass 0x426fe000 (above the candidate); caller 0x94dfc8 passes a run-time r0'],
         assumptions=[]),
    dict(id='F14', site='0x94e1b0', category='UNKNOWN', observed='not hit', bound=None,
         evidence=['one caller 0x99c96c passes r2 from a stack slot (run time)'], assumptions=[]),
] + [dict(id=k, site=s, category='CONDITIONAL_BOUND', observed='not hit', bound='no write (unreachable)',
          evidence=['function %s has no direct caller, no aligned word equal to its address in any unit, no movw/movt pair forming it, '
                    'and starts after a return (no fall-through)' % f],
          assumptions=['code addresses are formed only by direct branches, data words and movw/movt (the strict checker\'s stated assumption)'])
     for k, s, f in (('F02', '0x94d26c', '0x94d208'), ('F06', '0x94d5d0', '0x94d56c'), ('F21', '0x94e3e4', '0x94e3a4'),
                     ('F22', '0x94e434', '0x94e404'), ('F24', '0x94f984', '0x94f944'))]


def run():
    if OUT.exists():
        raise SystemExit('refusing to overwrite %s' % OUT)
    from collections import Counter
    counts = dict(Counter(s['category'] for s in SITES))
    OUT.write_text(json.dumps(dict(schema='m37-flash-ledger-1', base='reports/m34-prov/flash_ledger_m34.json (10 UNKNOWN)',
                                   traces=TRACE, strictly_unknown_unchanged=10, proven_bounded=0, counts=counts, sites=SITES), indent=1))
    print(counts)


if __name__ == '__main__':
    run()
